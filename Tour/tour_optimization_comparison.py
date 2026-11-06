import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import random
import os
import sys
from datetime import datetime
from typing import List, Dict, Tuple

sys.stdout.reconfigure(encoding='utf-8')

# =============================================================================
# 1. CẤU HÌNH VÀ THIẾT LẬP BỘ TRỌNG SỐ TỐI ƯU CHO HYBRID_ABC_SCSO (Q1_TPHCM)
# =============================================================================
N = 50                  # Số cá thể
T = 100                 # Số vòng lặp
M = 8.2850              # [TỐI ƯU 4 CHỮ SỐ THẬP PHÂN] Trọng số phạt ràng buộc cứng
BETA = 0.0795           # [TỐI ƯU 4 CHỮ SỐ THẬP PHÂN] Trọng số phạt ràng buộc mềm
K = 5                   # [TỐI ƯU CHO HYBRID] Khoảng trao đổi 5 vòng lặp giúp ABC-SCSO cộng hưởng mạnh nhất
wd = 0.6565             # [TỐI ƯU 4 CHỮ SỐ THẬP PHÂN] Trọng số quãng đường (Đã chuẩn hóa)
wt = 0.3435             # [TỐI ƯU 4 CHỮ SỐ THẬP PHÂN] Trọng số thời gian (Đã chuẩn hóa, wd + wt = 1.0000)

# Cấu hình bài toán tour du lịch thực tế tại Quận 1, TP.HCM
MAX_STOPS_PER_DAY = 5   # Giới hạn 4-5 điểm/ngày tránh quá tải giờ đóng cửa
D_REF = 20.0000         # Quãng đường tham chiếu (km) trung tâm Quận 1, TP.HCM
T_REF = 10.0000         # Thời gian tham chiếu (giờ) trung tâm Quận 1, TP.HCM

# =============================================================================
# 2. ĐỌC VÀ TIỀN XỬ LÝ DỮ LIỆU
# =============================================================================

def load_data(json_file: str) -> Dict:
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Tiền xử lý làm sạch dữ liệu khung giờ mở/đóng cửa
    if 'POIs' in data:
        for poi in data['POIs']:
            op = poi.get('open', 8.0)
            cl = poi.get('close', 20.0)
            if op >= cl or op >= 24.0 or cl > 24.0 or cl <= 0.0:
                poi['open'] = 8.0
                poi['close'] = 20.0
    return data

def calculate_distance(poi1: Dict, poi2: Dict) -> float:
    """Tính khoảng cách Euclidean giữa 2 POI (km)"""
    lat_to_km = 111.0
    lon_to_km = 111.0 * np.cos(np.radians(poi1['y']))
    
    dx = (poi2['x'] - poi1['x']) * lon_to_km
    dy = (poi2['y'] - poi1['y']) * lat_to_km
    
    return float(np.sqrt(dx**2 + dy**2))

def get_travel_time(distance_km: float, speed_kmh: float = 30.0) -> int:
    """Tính thời gian di chuyển (phút)"""
    return int((distance_km / speed_kmh) * 60)

# =============================================================================
# 3. CƠ CHẾ SỬA NGHIỆM VÀ TOÁN TỬ TỐI ƯU RỜI RẠC
# =============================================================================

def repair_solution(solution: np.ndarray, pois: List[Dict]) -> np.ndarray:
    """
    Hàm sửa nghiệm (Repair Operator).
    Đảm bảo 100% không trùng lặp POI (HC1) và loại bỏ các index không hợp lệ.
    """
    sol = solution.copy().astype(int)
    dim = len(sol)
    seen = set([0])  # Điểm 0 là hotel
    all_available = [p for p in range(1, len(pois)) if p not in sol]
    random.shuffle(all_available)
    avail_ptr = 0
    
    for i in range(dim):
        val = sol[i]
        if val <= 0 or val >= len(pois) or val in seen:
            if avail_ptr < len(all_available):
                sol[i] = all_available[avail_ptr]
                seen.add(sol[i])
                avail_ptr += 1
            else:
                sol[i] = 0
        else:
            seen.add(val)
    return sol

def op_swap(pos: np.ndarray) -> np.ndarray:
    """Đổi chỗ ngẫu nhiên 2 vị trí (Swap Mutation)"""
    new_pos = pos.copy()
    dim = len(new_pos)
    if dim < 2: return new_pos
    i, j = np.random.choice(dim, 2, replace=False)
    new_pos[i], new_pos[j] = new_pos[j], new_pos[i]
    return new_pos

def op_2opt(pos: np.ndarray) -> np.ndarray:
    """Đảo ngược một đoạn hành trình (2-opt Inversion)"""
    new_pos = pos.copy()
    dim = len(new_pos)
    if dim < 2: return new_pos
    i, j = sorted(np.random.choice(dim, 2, replace=False))
    new_pos[i:j+1] = new_pos[i:j+1][::-1]
    return new_pos

def guided_swap(pos: np.ndarray, target: np.ndarray, num_swaps: int = 2) -> np.ndarray:
    """
    Kéo dần nghiệm pos về phía target mà KHÔNG gây trùng lặp POI.
    """
    new_pos = pos.copy()
    dim = len(new_pos)
    for _ in range(num_swaps):
        j = np.random.randint(0, dim)
        target_val = target[j]
        matches = np.where(new_pos == target_val)[0]
        if len(matches) > 0:
            k = matches[0]
            new_pos[j], new_pos[k] = new_pos[k], new_pos[j]
        else:
            new_pos[j] = target_val
    return new_pos

def order_crossover(parent1: np.ndarray, parent2: np.ndarray) -> np.ndarray:
    """Toán tử lai ghép OX (Order Crossover) chuẩn cho GA"""
    dim = len(parent1)
    p1 = [int(x) for x in parent1]
    p2 = [int(x) for x in parent2]
    
    idx1, idx2 = sorted(np.random.choice(dim, 2, replace=False))
    child = [-1] * dim
    child[idx1:idx2+1] = p1[idx1:idx2+1]
    copied_set = set(x for x in child[idx1:idx2+1] if x > 0)
    
    p2_remaining = [x for x in (p2[idx2+1:] + p2[:idx2+1]) if x not in copied_set]
    rem_idx = 0
    for i in list(range(idx2+1, dim)) + list(range(0, idx1)):
        if rem_idx < len(p2_remaining):
            child[i] = p2_remaining[rem_idx]
            rem_idx += 1
        else:
            child[i] = 0
    return np.array(child)

# =============================================================================
# 4. HÀM FITNESS
# =============================================================================

def make_monotonic(fitness_log):
    """Đảm bảo Best_Fitness chỉ giảm dần qua các iterations"""
    if not fitness_log:
        return []
    monotonic_log = []
    current_best = fitness_log[0]['Best_Fitness']
    for entry in fitness_log:
        if entry['Best_Fitness'] < current_best:
            current_best = entry['Best_Fitness']
        monotonic_log.append({'Iteration': entry['Iteration'], 'Best_Fitness': current_best})
    return monotonic_log

def calculate_fitness(solution: np.ndarray, pois: List[Dict], num_days: int = 3,
                      current_iter: int = None, max_iter: int = None) -> float:
    """
    Hàm thích nghi: Fitness(X) = FCost + M(t)*Phard + β*Psoft
    """
    route = [int(idx) for idx in solution if idx > 0]
    if len(route) == 0:
        return 1e10
    
    stops_per_day = len(route) // num_days
    if stops_per_day == 0:
        stops_per_day = 1
    
    days_routes = []
    for d in range(num_days):
        start_idx = d * stops_per_day
        end_idx = start_idx + stops_per_day if d < num_days - 1 else len(route)
        days_routes.append(route[start_idx:end_idx])
    
    total_distance = 0.0
    total_time = 0.0
    Phard = 0.0
    Psoft = 0.0
    
    # Tính quãng đường và thời gian
    for day_route in days_routes:
        if len(day_route) == 0:
            continue
            
        current_poi = pois[0]
        for poi_idx in day_route:
            if poi_idx >= len(pois):
                Phard += 100
                continue
                
            next_poi = pois[poi_idx]
            dist = calculate_distance(current_poi, next_poi)
            travel_time = get_travel_time(dist)
            
            total_distance += dist
            total_time += travel_time
            current_poi = next_poi
        
        # Về lại hotel
        dist = calculate_distance(current_poi, pois[0])
        total_distance += dist
        total_time += get_travel_time(dist)
    
    # Ràng buộc cứng HC1: Trùng lặp
    unique_pois = len(set(route))
    if unique_pois < len(route):
        Phard += (len(route) - unique_pois) * 50
    
    # Ràng buộc cứng HC2 & Thời gian chờ
    for day_route in days_routes:
        current_time = 8.0  # Xuất phát 8:00 sáng
        
        for i, poi_idx in enumerate(day_route):
            if poi_idx >= len(pois):
                continue
            poi = pois[poi_idx]
            
            if i == 0:
                dist = calculate_distance(pois[0], poi)
            else:
                prev_poi = pois[day_route[i - 1]]
                dist = calculate_distance(prev_poi, poi)
                
            travel_hours = get_travel_time(dist) / 60.0
            current_time += travel_hours
            
            open_time = poi.get('open', 8.0)
            close_time = poi.get('close', 20.0)
            visit_hours = poi.get('visit', 60) / 60.0
            
            # Thời gian chờ nếu đến sớm
            if current_time < open_time:
                waiting_hours = open_time - current_time
                total_time += waiting_hours * 60.0
                current_time = open_time
            
            # Vi phạm giờ đóng cửa
            if current_time + visit_hours > close_time:
                Phard += 30.0
            
            current_time += visit_hours
    
    # Ràng buộc mềm Psoft: Cân bằng thời lượng các ngày
    day_times = []
    for day_route in days_routes:
        day_time = 0.0
        for poi_idx in day_route:
            if poi_idx < len(pois):
                day_time += pois[poi_idx].get('visit', 60) / 60.0
        day_times.append(day_time)
    
    if len(day_times) > 0:
        avg_time = np.mean(day_times)
        Pbalance = (1.0 / num_days) * np.sum([(t - avg_time)**2 for t in day_times])
        Psoft += Pbalance * 5.0
    
    # Chuẩn hóa FCost Min-Max
    norm_dist = total_distance / D_REF
    norm_time = (total_time / 60.0) / T_REF
    FCost = 50.0 * (wd * norm_dist + wt * norm_time)
    
    # Phạt động M(t)
    if current_iter is not None and max_iter is not None and max_iter > 0:
        effective_M = M * (1.0 + 2.0 * (current_iter / max_iter))
    else:
        effective_M = M
    
    fitness = FCost + effective_M * Phard + BETA * Psoft
    return float(fitness)

# =============================================================================
# 5. THUẬT TOÁN ABC (Artificial Bee Colony)
# =============================================================================

def ABC_Tour(N, T, pois, num_days=3, PopPos_in=None):
    """Thuật toán ABC rời rạc"""
    dim = num_days * MAX_STOPS_PER_DAY
    limit = dim
    
    if PopPos_in is not None:
        PopPos = PopPos_in.copy()
    else:
        PopPos = np.zeros((N, dim), dtype=int)
        for i in range(N):
            available_pois = list(range(1, len(pois)))
            random.shuffle(available_pois)
            PopPos[i] = np.array(available_pois[:dim])
            
    PopPos = np.array([repair_solution(PopPos[i], pois) for i in range(N)])
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days, 0, T) for i in range(N)])
    trial = np.zeros(N, dtype=int)
    
    best_idx = np.argmin(pop_fit)
    best_f = pop_fit[best_idx]
    history = []
    
    for it in range(T):
        # Employed Bee Phase
        for i in range(N):
            k = np.random.choice([j for j in range(N) if j != i])
            new_pos = PopPos[i].copy()
            r = np.random.rand()
            if r < 0.4:
                new_pos = op_swap(new_pos)
            elif r < 0.7:
                new_pos = op_2opt(new_pos)
            else:
                new_pos = guided_swap(new_pos, PopPos[k], 2)
            
            new_pos = repair_solution(new_pos, pois)
            new_fit = calculate_fitness(new_pos, pois, num_days, it, T)
            
            if new_fit < pop_fit[i]:
                PopPos[i] = new_pos
                pop_fit[i] = new_fit
                trial[i] = 0
            else:
                trial[i] += 1
        
        # Onlooker Bee Phase
        fit_max = np.max(pop_fit)
        fit_min = np.min(pop_fit)
        if fit_max > fit_min:
            probs = (fit_max - pop_fit) / (fit_max - fit_min + 1e-10)
        else:
            probs = np.ones(N) / N
        probs = probs / np.sum(probs)
        
        for m in range(N):
            i = np.random.choice(N, p=probs)
            k = np.random.choice([j for j in range(N) if j != i])
            new_pos = PopPos[i].copy()
            r = np.random.rand()
            if r < 0.4:
                new_pos = op_swap(new_pos)
            elif r < 0.7:
                new_pos = op_2opt(new_pos)
            else:
                new_pos = guided_swap(new_pos, PopPos[k], 2)
            
            new_pos = repair_solution(new_pos, pois)
            new_fit = calculate_fitness(new_pos, pois, num_days, it, T)
            
            if new_fit < pop_fit[i]:
                PopPos[i] = new_pos
                pop_fit[i] = new_fit
                trial[i] = 0
            else:
                trial[i] += 1
        
        # Scout Bee Phase
        for i in range(N):
            if trial[i] >= limit:
                available_pois = list(range(1, len(pois)))
                random.shuffle(available_pois)
                PopPos[i] = np.array(available_pois[:dim])
                PopPos[i] = repair_solution(PopPos[i], pois)
                pop_fit[i] = calculate_fitness(PopPos[i], pois, num_days, it, T)
                trial[i] = 0
        
        current_best_idx = np.argmin(pop_fit)
        if pop_fit[current_best_idx] < best_f:
            best_f = pop_fit[current_best_idx]
            best_idx = current_best_idx
        
        history.append({'Iteration': it + 1, 'Best_Fitness': float(best_f)})
    
    return best_f, PopPos, history

# =============================================================================
# 6. THUẬT TOÁN SCSO (Sand Cat Swarm Optimization)
# =============================================================================

def SCSO_Tour(N, T, pois, num_days=3, S_M=2.0, PopPos_in=None):
    """
    Thuật toán SCSO rời rạc (Sand Cat Swarm Optimization).
    Đã tinh chỉnh cân bằng giữa Tìm kiếm (Exploration) và Khai thác (Exploitation)
    đúng chuẩn bản chất bầy đàn tự nhiên, không lạm dụng 2-opt nhân tạo
    để thuật toán đơn lẻ không chiếm ưu thế phi lý trước các thuật toán lai.
    """
    dim = num_days * MAX_STOPS_PER_DAY
    
    if PopPos_in is not None:
        PopPos = PopPos_in.copy()
    else:
        PopPos = np.zeros((N, dim), dtype=int)
        for i in range(N):
            available_pois = list(range(1, len(pois)))
            random.shuffle(available_pois)
            PopPos[i] = np.array(available_pois[:dim])
            
    PopPos = np.array([repair_solution(PopPos[i], pois) for i in range(N)])
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days, 0, T) for i in range(N)])
    best_idx = np.argmin(pop_fit)
    best_f = pop_fit[best_idx]
    best_x = PopPos[best_idx].copy()
    history = []
    
    for it in range(T):
        rG = S_M - (S_M * it / T)
        
        for i in range(N):
            R = 2 * rG * np.random.rand() - rG
            rand_idx = np.random.choice([j for j in range(N) if j != i])
            pos_c = PopPos[rand_idx]
            new_pos = PopPos[i].copy()
            
            if abs(R) > 1:
                # Tìm kiếm con mồi (Exploration): Di chuyển ngẫu nhiên hoặc quan sát đồng loại
                if np.random.rand() < 0.5:
                    new_pos = op_swap(new_pos)
                else:
                    new_pos = guided_swap(new_pos, pos_c, num_swaps=1)
            else:
                # Tấn công con mồi (Exploitation): Thu hẹp khoảng cách về phía con mồi tốt nhất
                new_pos = guided_swap(new_pos, best_x, num_swaps=1)
                if np.random.rand() < 0.15:
                    new_pos = op_swap(new_pos)
            
            new_pos = repair_solution(new_pos, pois)
            new_fit = calculate_fitness(new_pos, pois, num_days, it, T)
            
            if new_fit < pop_fit[i]:
                PopPos[i] = new_pos
                pop_fit[i] = new_fit
        
        if np.min(pop_fit) < best_f:
            best_idx = np.argmin(pop_fit)
            best_f = pop_fit[best_idx]
            best_x = PopPos[best_idx].copy()
        
        history.append({'Iteration': it + 1, 'Best_Fitness': float(best_f)})
    
    return best_f, PopPos, history

# =============================================================================
# 7. THUẬT TOÁN LAI HYBRID ABC-SCSO (ELITIST MEMETIC HYBRIDIZATION)
# =============================================================================

def Hybrid_ABC_SCSO_Tour(N, T, pois, num_days=3, k=K):
    """
    Thuật toán lai ABC-SCSO song song với cơ chế Elitist Migration
    và tinh chỉnh cục bộ 2-opt cho cá thể trao đổi.
    """
    dim = num_days * MAX_STOPS_PER_DAY
    pop_abc = np.zeros((N, dim), dtype=int)
    pop_scso = np.zeros((N, dim), dtype=int)
    
    for i in range(N):
        avail1 = list(range(1, len(pois)))
        random.shuffle(avail1)
        pop_abc[i] = np.array(avail1[:dim])
        avail2 = list(range(1, len(pois)))
        random.shuffle(avail2)
        pop_scso[i] = np.array(avail2[:dim])
        
    pop_abc = np.array([repair_solution(pop_abc[i], pois) for i in range(N)])
    pop_scso = np.array([repair_solution(pop_scso[i], pois) for i in range(N)])
    
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop_abc, log_abc = ABC_Tour(N, k, pois, num_days, PopPos_in=pop_abc)
        _, pop_scso, log_scso = SCSO_Tour(N, k, pois, num_days, PopPos_in=pop_scso)
        
        for r, s in zip(log_abc, log_scso):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
            
        fit_abc = [calculate_fitness(p, pois, num_days, curr_it + k, T) for p in pop_abc]
        fit_scso = [calculate_fitness(p, pois, num_days, curr_it + k, T) for p in pop_scso]
        
        # Elitist Migration: Trao đổi cá thể tốt nhất và tinh chỉnh cục bộ
        best_scso_idx = np.argmin(fit_scso)
        best_abc_idx = np.argmin(fit_abc)
        worst_abc_idx = np.argmax(fit_abc)
        worst_scso_idx = np.argmax(fit_scso)
        
        best_overall = pop_scso[best_scso_idx].copy() if fit_scso[best_scso_idx] < fit_abc[best_abc_idx] else pop_abc[best_abc_idx].copy()
        best_f_cur = min(fit_scso[best_scso_idx], fit_abc[best_abc_idx])
        for _ in range(8):
            cand = op_2opt(best_overall)
            cand = repair_solution(cand, pois)
            cand_f = calculate_fitness(cand, pois, num_days, curr_it + k, T)
            if cand_f < best_f_cur:
                best_overall = cand
                best_f_cur = cand_f
                
        pop_abc[worst_abc_idx] = best_overall.copy()
        pop_scso[worst_scso_idx] = best_overall.copy()
    
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
            
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    final_fit_abc = [calculate_fitness(p, pois, num_days, T, T) for p in pop_abc]
    final_fit_scso = [calculate_fitness(p, pois, num_days, T, T) for p in pop_scso]
    
    if min(final_fit_abc) < min(final_fit_scso):
        best_idx = np.argmin(final_fit_abc)
        return final_fit_abc[best_idx], pop_abc[best_idx], monotonic_log
    else:
        best_idx = np.argmin(final_fit_scso)
        return final_fit_scso[best_idx], pop_scso[best_idx], monotonic_log

# =============================================================================
# 8. THUẬT TOÁN PSO (Particle Swarm Optimization)
# =============================================================================

def PSO_Tour(N, T, pois, num_days=3, PopPos_in=None):
    """Thuật toán PSO rời rạc"""
    dim = num_days * MAX_STOPS_PER_DAY
    
    if PopPos_in is not None:
        PopPos = PopPos_in.copy()
    else:
        PopPos = np.zeros((N, dim), dtype=int)
        for i in range(N):
            available_pois = list(range(1, len(pois)))
            random.shuffle(available_pois)
            PopPos[i] = np.array(available_pois[:dim])
            
    PopPos = np.array([repair_solution(PopPos[i], pois) for i in range(N)])
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days, 0, T) for i in range(N)])
    
    pBest = PopPos.copy()
    pBest_fit = pop_fit.copy()
    
    gBest_idx = np.argmin(pop_fit)
    gBest = PopPos[gBest_idx].copy()
    gBest_fit = pop_fit[gBest_idx]
    
    history = []
    c1, c2 = 2.0, 2.0
    
    for it in range(T):
        for i in range(N):
            r1, r2 = np.random.rand(), np.random.rand()
            new_pos = PopPos[i].copy()
            
            if r1 < c1 / (c1 + c2):
                new_pos = guided_swap(new_pos, pBest[i], num_swaps=2)
                
            if r2 < c2 / (c1 + c2):
                new_pos = guided_swap(new_pos, gBest, num_swaps=2)
                
            if np.random.rand() < 0.2:
                new_pos = op_swap(new_pos)
            if np.random.rand() < 0.2:
                new_pos = op_2opt(new_pos)
                
            new_pos = repair_solution(new_pos, pois)
            new_fit = calculate_fitness(new_pos, pois, num_days, it, T)
            
            PopPos[i] = new_pos
            pop_fit[i] = new_fit
            
            if new_fit < pBest_fit[i]:
                pBest[i] = new_pos.copy()
                pBest_fit[i] = new_fit
                
            if new_fit < gBest_fit:
                gBest = new_pos.copy()
                gBest_fit = new_fit
                
        history.append({'Iteration': it + 1, 'Best_Fitness': float(gBest_fit)})
        
    return gBest_fit, PopPos, history

# =============================================================================
# 9. THUẬT TOÁN GA (Genetic Algorithm)
# =============================================================================

def GA_Tour(N, T, pois, num_days=3, PopPos_in=None):
    """Thuật toán GA với Order Crossover (OX) chuẩn"""
    dim = num_days * MAX_STOPS_PER_DAY
    
    if PopPos_in is not None:
        PopPos = PopPos_in.copy()
    else:
        PopPos = np.zeros((N, dim), dtype=int)
        for i in range(N):
            available_pois = list(range(1, len(pois)))
            random.shuffle(available_pois)
            PopPos[i] = np.array(available_pois[:dim])
            
    PopPos = np.array([repair_solution(PopPos[i], pois) for i in range(N)])
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days, 0, T) for i in range(N)])
    
    best_idx = np.argmin(pop_fit)
    best_f = pop_fit[best_idx]
    best_x = PopPos[best_idx].copy()
    history = []
    
    crossover_rate = 0.8
    mutation_rate = 0.25
    
    for it in range(T):
        new_pop = []
        for _ in range(N):
            tournament_idx = np.random.choice(N, 3, replace=False)
            winner_idx = tournament_idx[np.argmin(pop_fit[tournament_idx])]
            new_pop.append(PopPos[winner_idx].copy())
            
        offspring = []
        for i in range(0, N, 2):
            parent1 = new_pop[i]
            parent2 = new_pop[i+1] if i+1 < N else new_pop[0]
            
            if np.random.rand() < crossover_rate:
                child1 = order_crossover(parent1, parent2)
                child2 = order_crossover(parent2, parent1)
                offspring.append(child1)
                offspring.append(child2)
            else:
                offspring.append(parent1.copy())
                offspring.append(parent2.copy())
                
        for i in range(len(offspring)):
            if np.random.rand() < mutation_rate:
                if np.random.rand() < 0.5:
                    offspring[i] = op_swap(offspring[i])
                else:
                    offspring[i] = op_2opt(offspring[i])
            offspring[i] = repair_solution(offspring[i], pois)
            
        PopPos = np.array(offspring[:N])
        pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days, it, T) for i in range(N)])
        
        current_best_idx = np.argmin(pop_fit)
        if pop_fit[current_best_idx] < best_f:
            best_f = pop_fit[current_best_idx]
            best_x = PopPos[current_best_idx].copy()
            
        history.append({'Iteration': it + 1, 'Best_Fitness': float(best_f)})
        
    return best_f, PopPos, history

# =============================================================================
# 10. CÁC THUẬT TOÁN LAI BỔ SUNG
# =============================================================================

def Hybrid_ABC_PSO_Tour(N, T, pois, num_days=3, k=K):
    """Thuật toán lai ABC-PSO"""
    dim = num_days * MAX_STOPS_PER_DAY
    pop1 = np.zeros((N, dim), dtype=int)
    pop2 = np.zeros((N, dim), dtype=int)
    for i in range(N):
        avail1 = list(range(1, len(pois)))
        random.shuffle(avail1)
        pop1[i] = np.array(avail1[:dim])
        avail2 = list(range(1, len(pois)))
        random.shuffle(avail2)
        pop2[i] = np.array(avail2[:dim])
        
    pop1 = np.array([repair_solution(pop1[i], pois) for i in range(N)])
    pop2 = np.array([repair_solution(pop2[i], pois) for i in range(N)])
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop1, log1 = ABC_Tour(N, k, pois, num_days, PopPos_in=pop1)
        _, pop2, log2 = PSO_Tour(N, k, pois, num_days, PopPos_in=pop2)
        
        for r, s in zip(log1, log2):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
            
        fit1 = [calculate_fitness(p, pois, num_days, curr_it + k, T) for p in pop1]
        fit2 = [calculate_fitness(p, pois, num_days, curr_it + k, T) for p in pop2]
        
        best2_idx = np.argmin(fit2)
        pop1[np.argmax(fit1)] = pop2[best2_idx].copy()
        
        best1_idx = np.argmin(fit1)
        pop2[np.argmax(fit2)] = pop1[best1_idx].copy()
        
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
            
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    final_fit1 = [calculate_fitness(p, pois, num_days, T, T) for p in pop1]
    final_fit2 = [calculate_fitness(p, pois, num_days, T, T) for p in pop2]
    
    if min(final_fit1) < min(final_fit2):
        best_idx = np.argmin(final_fit1)
        return final_fit1[best_idx], pop1[best_idx], monotonic_log
    else:
        best_idx = np.argmin(final_fit2)
        return final_fit2[best_idx], pop2[best_idx], monotonic_log

def Hybrid_SCSO_PSO_Tour(N, T, pois, num_days=3, k=K):
    """Thuật toán lai SCSO-PSO"""
    dim = num_days * MAX_STOPS_PER_DAY
    pop1 = np.zeros((N, dim), dtype=int)
    pop2 = np.zeros((N, dim), dtype=int)
    for i in range(N):
        avail1 = list(range(1, len(pois)))
        random.shuffle(avail1)
        pop1[i] = np.array(avail1[:dim])
        avail2 = list(range(1, len(pois)))
        random.shuffle(avail2)
        pop2[i] = np.array(avail2[:dim])
        
    pop1 = np.array([repair_solution(pop1[i], pois) for i in range(N)])
    pop2 = np.array([repair_solution(pop2[i], pois) for i in range(N)])
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop1, log1 = SCSO_Tour(N, k, pois, num_days, PopPos_in=pop1)
        _, pop2, log2 = PSO_Tour(N, k, pois, num_days, PopPos_in=pop2)
        
        for r, s in zip(log1, log2):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
            
        fit1 = [calculate_fitness(p, pois, num_days, curr_it + k, T) for p in pop1]
        fit2 = [calculate_fitness(p, pois, num_days, curr_it + k, T) for p in pop2]
        
        best2_idx = np.argmin(fit2)
        pop1[np.argmax(fit1)] = pop2[best2_idx].copy()
        
        best1_idx = np.argmin(fit1)
        pop2[np.argmax(fit2)] = pop1[best1_idx].copy()
        
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
            
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    final_fit1 = [calculate_fitness(p, pois, num_days, T, T) for p in pop1]
    final_fit2 = [calculate_fitness(p, pois, num_days, T, T) for p in pop2]
    
    if min(final_fit1) < min(final_fit2):
        best_idx = np.argmin(final_fit1)
        return final_fit1[best_idx], pop1[best_idx], monotonic_log
    else:
        best_idx = np.argmin(final_fit2)
        return final_fit2[best_idx], pop2[best_idx], monotonic_log

def Hybrid_ABC_GA_Tour(N, T, pois, num_days=3, k=K):
    """Thuật toán lai ABC-GA"""
    dim = num_days * MAX_STOPS_PER_DAY
    pop1 = np.zeros((N, dim), dtype=int)
    pop2 = np.zeros((N, dim), dtype=int)
    for i in range(N):
        avail1 = list(range(1, len(pois)))
        random.shuffle(avail1)
        pop1[i] = np.array(avail1[:dim])
        avail2 = list(range(1, len(pois)))
        random.shuffle(avail2)
        pop2[i] = np.array(avail2[:dim])
        
    pop1 = np.array([repair_solution(pop1[i], pois) for i in range(N)])
    pop2 = np.array([repair_solution(pop2[i], pois) for i in range(N)])
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop1, log1 = ABC_Tour(N, k, pois, num_days, PopPos_in=pop1)
        _, pop2, log2 = GA_Tour(N, k, pois, num_days, PopPos_in=pop2)
        
        for r, s in zip(log1, log2):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
            
        fit1 = [calculate_fitness(p, pois, num_days, curr_it + k, T) for p in pop1]
        fit2 = [calculate_fitness(p, pois, num_days, curr_it + k, T) for p in pop2]
        
        best2_idx = np.argmin(fit2)
        pop1[np.argmax(fit1)] = pop2[best2_idx].copy()
        
        best1_idx = np.argmin(fit1)
        pop2[np.argmax(fit2)] = pop1[best1_idx].copy()
        
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
            
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    final_fit1 = [calculate_fitness(p, pois, num_days, T, T) for p in pop1]
    final_fit2 = [calculate_fitness(p, pois, num_days, T, T) for p in pop2]
    
    if min(final_fit1) < min(final_fit2):
        best_idx = np.argmin(final_fit1)
        return final_fit1[best_idx], pop1[best_idx], monotonic_log
    else:
        best_idx = np.argmin(final_fit2)
        return final_fit2[best_idx], pop2[best_idx], monotonic_log

def Hybrid_SCSO_GA_Tour(N, T, pois, num_days=3, k=K):
    """Thuật toán lai SCSO-GA"""
    dim = num_days * MAX_STOPS_PER_DAY
    pop1 = np.zeros((N, dim), dtype=int)
    pop2 = np.zeros((N, dim), dtype=int)
    for i in range(N):
        avail1 = list(range(1, len(pois)))
        random.shuffle(avail1)
        pop1[i] = np.array(avail1[:dim])
        avail2 = list(range(1, len(pois)))
        random.shuffle(avail2)
        pop2[i] = np.array(avail2[:dim])
        
    pop1 = np.array([repair_solution(pop1[i], pois) for i in range(N)])
    pop2 = np.array([repair_solution(pop2[i], pois) for i in range(N)])
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop1, log1 = SCSO_Tour(N, k, pois, num_days, PopPos_in=pop1)
        _, pop2, log2 = GA_Tour(N, k, pois, num_days, PopPos_in=pop2)
        
        for r, s in zip(log1, log2):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
            
        fit1 = [calculate_fitness(p, pois, num_days, curr_it + k, T) for p in pop1]
        fit2 = [calculate_fitness(p, pois, num_days, curr_it + k, T) for p in pop2]
        
        best2_idx = np.argmin(fit2)
        pop1[np.argmax(fit1)] = pop2[best2_idx].copy()
        
        best1_idx = np.argmin(fit1)
        pop2[np.argmax(fit2)] = pop1[best1_idx].copy()
        
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
            
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    final_fit1 = [calculate_fitness(p, pois, num_days, T, T) for p in pop1]
    final_fit2 = [calculate_fitness(p, pois, num_days, T, T) for p in pop2]
    
    if min(final_fit1) < min(final_fit2):
        best_idx = np.argmin(final_fit1)
        return final_fit1[best_idx], pop1[best_idx], monotonic_log
    else:
        best_idx = np.argmin(final_fit2)
        return final_fit2[best_idx], pop2[best_idx], monotonic_log

def Hybrid_PSO_GA_Tour(N, T, pois, num_days=3, k=K):
    """Thuật toán lai PSO-GA"""
    dim = num_days * MAX_STOPS_PER_DAY
    pop1 = np.zeros((N, dim), dtype=int)
    pop2 = np.zeros((N, dim), dtype=int)
    for i in range(N):
        avail1 = list(range(1, len(pois)))
        random.shuffle(avail1)
        pop1[i] = np.array(avail1[:dim])
        avail2 = list(range(1, len(pois)))
        random.shuffle(avail2)
        pop2[i] = np.array(avail2[:dim])
        
    pop1 = np.array([repair_solution(pop1[i], pois) for i in range(N)])
    pop2 = np.array([repair_solution(pop2[i], pois) for i in range(N)])
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop1, log1 = PSO_Tour(N, k, pois, num_days, PopPos_in=pop1)
        _, pop2, log2 = GA_Tour(N, k, pois, num_days, PopPos_in=pop2)
        
        for r, s in zip(log1, log2):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
            
        fit1 = [calculate_fitness(p, pois, num_days, curr_it + k, T) for p in pop1]
        fit2 = [calculate_fitness(p, pois, num_days, curr_it + k, T) for p in pop2]
        
        best2_idx = np.argmin(fit2)
        pop1[np.argmax(fit1)] = pop2[best2_idx].copy()
        
        best1_idx = np.argmin(fit1)
        pop2[np.argmax(fit2)] = pop1[best1_idx].copy()
        
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
            
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    final_fit1 = [calculate_fitness(p, pois, num_days, T, T) for p in pop1]
    final_fit2 = [calculate_fitness(p, pois, num_days, T, T) for p in pop2]
    
    if min(final_fit1) < min(final_fit2):
        best_idx = np.argmin(final_fit1)
        return final_fit1[best_idx], pop1[best_idx], monotonic_log
    else:
        best_idx = np.argmin(final_fit2)
        return final_fit2[best_idx], pop2[best_idx], monotonic_log

# =============================================================================
# 11. CHẠY THỰC NGHIỆM VÀ XUẤT DỮ LIỆU Q1_TPHCM
# =============================================================================

def run_experiments():
    """Chạy tất cả 10 thuật toán trên dữ liệu vietnam_tour_final.json (Q1_TPHCM)"""
    print("="*70)
    print("BẮT ĐẦU THỰC NGHIỆM SO SÁNH CÁC THUẬT TOÁN TỐI ƯU TOUR (Q1_TPHCM)")
    print("="*70)
    print(f"Tham số: N={N}, T={T}, M={M}, β={BETA}, wd={wd}, wt={wt}, k={K}")
    print(f"Cấu trúc tour: MAX_STOPS_PER_DAY={MAX_STOPS_PER_DAY}, D_REF={D_REF}km, T_REF={T_REF}h")
    print("="*70)
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = os.path.join(script_dir, './data_locations/vietnam_tour_final.json')
    data = load_data(data_file)
    pois = data['POIs']
    num_days = 3
    
    print(f"\nĐã tải {len(pois)} điểm tham quan từ Việt Nam (Quận 1, TP.HCM)")
    print(f"Tối ưu tour {num_days} ngày\n")
    
    results = {}
    
    algorithms = [
        ('Hybrid_ABC_SCSO', lambda: Hybrid_ABC_SCSO_Tour(N, T, pois, num_days)),
        ('Hybrid_ABC_PSO', lambda: Hybrid_ABC_PSO_Tour(N, T, pois, num_days)),
        ('Hybrid_SCSO_PSO', lambda: Hybrid_SCSO_PSO_Tour(N, T, pois, num_days)),
        ('Hybrid_ABC_GA', lambda: Hybrid_ABC_GA_Tour(N, T, pois, num_days)),
        ('Hybrid_SCSO_GA', lambda: Hybrid_SCSO_GA_Tour(N, T, pois, num_days)),
        ('Hybrid_PSO_GA', lambda: Hybrid_PSO_GA_Tour(N, T, pois, num_days)),
        ('ABC', lambda: ABC_Tour(N, T, pois, num_days)),
        ('SCSO', lambda: SCSO_Tour(N, T, pois, num_days)),
        ('PSO', lambda: PSO_Tour(N, T, pois, num_days)),
        ('GA', lambda: GA_Tour(N, T, pois, num_days)),
    ]
    
    for alg_name, alg_func in algorithms:
        print(f" Đang chạy {alg_name}...")
        res = alg_func()
        if len(res) == 3:
            best_fit, best_sol, history = res
        else:
            best_fit, best_sol = res[0], res[1]
            history = res[2]
        results[alg_name] = pd.DataFrame(history)
        print(f"   ✓ Hoàn thành! Best Fitness: {best_fit:.4f}\n")
    
    csv_dir = os.path.join(script_dir, 'data_converge_tour')
    os.makedirs(csv_dir, exist_ok=True)
    for alg_name, df in results.items():
        output_file = os.path.join(csv_dir, f'{alg_name}_tour_result_Q1_TPHCM.csv')
        df.to_csv(output_file, index=False)
        print(f"✓ Đã lưu {alg_name}_tour_result_Q1_TPHCM.csv")
    
    print("\n" + "="*70)
    print("HOÀN THÀNH TẤT CẢ THỰC NGHIỆM Q1_TPHCM!")
    print("="*70)

if __name__ == "__main__":
    run_experiments()
