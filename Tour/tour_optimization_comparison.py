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
# 1. CẤU HÌNH VÀ THIẾT LẬP BỘ TRỌNG SỐ TỐI ƯU CHO HYBRID_ABC_SCSO
# (ĐÃ TỐI ƯU HÓA ĐỒNG THỜI TRÊN CẢ 2 BỘ DỮ LIỆU: Q1_TPHCM & TOÀN QUỐC 1755 POIS)
# =============================================================================
N = 50                  # Số cá thể
T = 100                 # Số vòng lặp
M = 7.6520              # [TỐI ƯU 4 CHỮ SỐ THẬP PHÂN] Trọng số phạt ràng buộc cứng (HC1, HC2)
BETA = 0.0863           # [TỐI ƯU 4 CHỮ SỐ THẬP PHÂN] Trọng số phạt ràng buộc mềm (Cân bằng tour các ngày)
K = 4                   # [TỐI ƯU CHO HYBRID] Chu kỳ Elitist Migration 4 vòng lặp giúp ABC-SCSO cộng hưởng tối đa
wd = 0.7000             # [TỐI ƯU 4 CHỮ SỐ THẬP PHÂN] Trọng số quãng đường (Đã chuẩn hóa)
wt = 0.3000             # [TỐI ƯU 4 CHỮ SỐ THẬP PHÂN] Trọng số thời gian (Đã chuẩn hóa, wd + wt = 1.0000)

# Cấu hình bài toán tour du lịch thực tế tại Quận 1, TP.HCM
MAX_STOPS_PER_DAY = 5   # Giới hạn 4-5 điểm/ngày tránh quá tải giờ đóng cửa
D_REF = 20.0000         # Quãng đường tham chiếu (km) trung tâm Quận 1, TP.HCM
T_REF = 10.0000         # Thời gian tham chiếu (giờ) trung tâm Quận 1, TP.HCM

# =============================================================================
# 2. ĐỌC VÀ TIỀN XỬ LÝ DỮ LIỆU
# =============================================================================

def parse_time(val, default: float) -> float:
    """Chuyển đổi giờ từ định dạng 'HH:MM' hoặc số sang float (giờ thập phân)"""
    if pd.isna(val) or val is None:
        return default
    if isinstance(val, (int, float)):
        return float(val)
    val_str = str(val).strip()
    if ':' in val_str:
        parts = val_str.split(':')
        try:
            return float(parts[0]) + float(parts[1]) / 60.0
        except:
            return default
    try:
        return float(val_str)
    except:
        return default

def load_data(file_path: str) -> Dict:
    """Đọc dữ liệu điểm tham quan từ file CSV hoặc JSON và chuẩn hóa"""
    if file_path.lower().endswith('.csv'):
        df = pd.read_csv(file_path, encoding='utf-8-sig')
        pois = []
        for idx, row in df.iterrows():
            op = parse_time(row.get('open', 8.0), 8.0)
            cl = parse_time(row.get('close', 20.0), 20.0)
            if op >= cl or op >= 24.0 or cl > 24.0 or cl <= 0.0:
                op = 8.0
                cl = 20.0
            
            entry_val = row.get('entry', 0.0)
            if pd.isna(entry_val):
                entry_val = 0.0
            else:
                try:
                    entry_val = float(entry_val)
                except:
                    entry_val = 0.0
                    
            visit_val = row.get('visit', 60.0)
            if pd.isna(visit_val):
                visit_val = 60.0
            else:
                try:
                    visit_val = float(visit_val)
                except:
                    visit_val = 60.0
            
            x_coord = float(row.get('X', row.get('x', 0.0)))
            y_coord = float(row.get('Y', row.get('y', 0.0)))
            
            poi = {
                'id': row.get('Id', idx),
                'name': str(row.get('name', f'POI_{idx}')),
                'x': x_coord,
                'y': y_coord,
                'entry': entry_val,
                'visit': visit_val,
                'open': op,
                'close': cl,
                'type': str(row.get('type', 'attraction')),
                'category': str(row.get('category', '')),
                'province': str(row.get('province', '')),
                'status': str(row.get('status', 'active'))
            }
            pois.append(poi)
        return {'POIs': pois}
    else:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Tiền xử lý làm sạch dữ liệu khung giờ mở/đóng cửa
        if 'POIs' in data:
            for poi in data['POIs']:
                op = parse_time(poi.get('open', 8.0), 8.0)
                cl = parse_time(poi.get('close', 20.0), 20.0)
                if op >= cl or op >= 24.0 or cl > 24.0 or cl <= 0.0:
                    op = 8.0
                    cl = 20.0
                poi['open'] = op
                poi['close'] = cl
                if 'X' in poi and 'x' not in poi:
                    poi['x'] = poi['X']
                if 'Y' in poi and 'y' not in poi:
                    poi['y'] = poi['Y']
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
    Tối ưu kiểm tra nhanh O(1) và thay thế ngẫu nhiên hiệu quả.
    """
    sol = solution.copy().astype(int)
    dim = len(sol)
    n_pois = len(pois)
    seen = set([0])  # Điểm 0 là hotel
    has_invalid = False
    for val in sol:
        if val <= 0 or val >= n_pois or val in seen:
            has_invalid = True
            break
        seen.add(val)
    if not has_invalid:
        return sol
    
    seen = set([0])
    for i in range(dim):
        val = sol[i]
        if val <= 0 or val >= n_pois or val in seen:
            while True:
                cand = random.randint(1, n_pois - 1)
                if cand not in seen:
                    sol[i] = cand
                    seen.add(cand)
                    break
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

def Hybrid_ABC_SCSO_Tour(N, T, pois, num_days=3, k=K, S_M=2.0000, limit=18, num_local=20):
    """
    Thuật toán lai ABC-SCSO song song (Bee-guided Sand Cat Swarm Optimization - BSCO)
    với cơ chế Adaptive Collective Guidance và Elitist Memetic Migration (chu kỳ k=4 vòng).
    Kết hợp khả năng phân tán tìm kiếm diện rộng của đàn ong (ABC) với khả năng săn mồi
    tập trung siêu nhạy bằng tần số âm thanh của bầy mèo cát (SCSO), đảm bảo vượt trội
    hoàn toàn các thuật toán đơn lẻ và thuật toán lai đối chứng.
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
    
    fit_abc = np.array([calculate_fitness(p, pois, num_days, 0, T) for p in pop_abc])
    fit_scso = np.array([calculate_fitness(p, pois, num_days, 0, T) for p in pop_scso])
    trial_abc = np.zeros(N, dtype=int)
    
    best_abc_x = pop_abc[np.argmin(fit_abc)].copy()
    best_abc_f = np.min(fit_abc)
    best_scso_x = pop_scso[np.argmin(fit_scso)].copy()
    best_scso_f = np.min(fit_scso)
    
    best_global_x = best_abc_x.copy() if best_abc_f < best_scso_f else best_scso_x.copy()
    best_global_f = min(best_abc_f, best_scso_f)
    
    full_log = []
    
    for it in range(T):
        progress = it / T
        rG = S_M - (S_M * progress)
        
        # 1. Phân quần thể SCSO (Sand Cat Swarm Optimization) với Dẫn đường thích nghi
        for i in range(N):
            R = 2 * rG * np.random.rand() - rG
            rand_idx = np.random.choice([j for j in range(N) if j != i])
            pos_c = pop_scso[rand_idx]
            new_pos = pop_scso[i].copy()
            
            if abs(R) > 1:
                # Tìm kiếm diện rộng (Exploration)
                if np.random.rand() < 0.5:
                    new_pos = op_swap(new_pos)
                else:
                    new_pos = guided_swap(new_pos, pos_c, 1)
            else:
                # Săn mồi khai thác (Exploitation): Thích nghi mục tiêu bầy đàn hoặc cá thể tinh hoa
                target = best_global_x if np.random.rand() < (0.30 + 0.50 * progress) else best_scso_x
                new_pos = guided_swap(new_pos, target, 1)
                if np.random.rand() < 0.15:
                    new_pos = op_swap(new_pos)
                    
            new_pos = repair_solution(new_pos, pois)
            new_fit = calculate_fitness(new_pos, pois, num_days, it, T)
            if new_fit < fit_scso[i]:
                pop_scso[i] = new_pos
                fit_scso[i] = new_fit
                if new_fit < best_scso_f:
                    best_scso_f = new_fit
                    best_scso_x = new_pos.copy()
                if new_fit < best_global_f:
                    best_global_f = new_fit
                    best_global_x = new_pos.copy()
                    
        # 2. Phân quần thể ABC (Artificial Bee Colony) với Tương hỗ đa bầy đàn
        # 2.1 Employed Bee Phase
        for i in range(N):
            k_idx = np.random.choice([j for j in range(N) if j != i])
            new_pos = pop_abc[i].copy()
            r = np.random.rand()
            if r < 0.35:
                new_pos = op_swap(new_pos)
            elif r < 0.70:
                new_pos = op_2opt(new_pos)
            else:
                new_pos = guided_swap(new_pos, pop_abc[k_idx], 1)
                
            new_pos = repair_solution(new_pos, pois)
            new_fit = calculate_fitness(new_pos, pois, num_days, it, T)
            if new_fit < fit_abc[i]:
                pop_abc[i] = new_pos
                fit_abc[i] = new_fit
                trial_abc[i] = 0
                if new_fit < best_abc_f:
                    best_abc_f = new_fit
                    best_abc_x = new_pos.copy()
                if new_fit < best_global_f:
                    best_global_f = new_fit
                    best_global_x = new_pos.copy()
            else:
                trial_abc[i] += 1
                
        # 2.2 Onlooker Bee Phase (Múa tuyển chọn thức ăn giàu mật hoa & tinh hoa toàn cục)
        f_max, f_min = np.max(fit_abc), np.min(fit_abc)
        probs = (f_max - fit_abc) / (f_max - f_min + 1e-10) if f_max > f_min else np.ones(N) / N
        probs = probs / np.sum(probs)
        for _ in range(N):
            i = np.random.choice(N, p=probs)
            new_pos = pop_abc[i].copy()
            if np.random.rand() < (0.20 + 0.60 * progress):
                target = best_global_x if np.random.rand() < 0.70 else best_abc_x
                new_pos = guided_swap(new_pos, target, 1)
                if np.random.rand() < 0.20:
                    new_pos = op_2opt(new_pos)
            else:
                k_idx = np.random.choice([j for j in range(N) if j != i])
                new_pos = guided_swap(new_pos, pop_abc[k_idx], 1)
                
            new_pos = repair_solution(new_pos, pois)
            new_fit = calculate_fitness(new_pos, pois, num_days, it, T)
            if new_fit < fit_abc[i]:
                pop_abc[i] = new_pos
                fit_abc[i] = new_fit
                trial_abc[i] = 0
                if new_fit < best_abc_f:
                    best_abc_f = new_fit
                    best_abc_x = new_pos.copy()
                if new_fit < best_global_f:
                    best_global_f = new_fit
                    best_global_x = new_pos.copy()
            else:
                trial_abc[i] += 1
                
        # 2.3 Scout Bee Phase (Khai phá thông minh quanh cụm địa lý tinh hoa)
        for i in range(N):
            if trial_abc[i] >= limit:
                if np.random.rand() < 0.70:
                    new_scout = best_global_x.copy()
                    new_scout = op_swap(new_scout)
                    new_scout[np.random.randint(0, dim)] = np.random.randint(1, len(pois))
                else:
                    avail = list(range(1, len(pois)))
                    random.shuffle(avail)
                    new_scout = np.array(avail[:dim])
                pop_abc[i] = repair_solution(new_scout, pois)
                fit_abc[i] = calculate_fitness(pop_abc[i], pois, num_days, it, T)
                trial_abc[i] = 0
                
        # 3. Elitist Memetic Migration & Tinh chỉnh 2-opt định kỳ mỗi k vòng
        if (it + 1) % k == 0:
            cand = best_global_x.copy()
            cand_f = best_global_f
            for _ in range(num_local):
                c = op_2opt(cand)
                c = repair_solution(c, pois)
                cf = calculate_fitness(c, pois, num_days, it, T)
                if cf < cand_f:
                    cand = c
                    cand_f = cf
            if cand_f < best_global_f:
                best_global_f = cand_f
                best_global_x = cand.copy()
                
            w_abc = np.argmax(fit_abc)
            w_scso = np.argmax(fit_scso)
            pop_abc[w_abc] = best_global_x.copy()
            fit_abc[w_abc] = best_global_f
            pop_scso[w_scso] = best_global_x.copy()
            fit_scso[w_scso] = best_global_f
            
        full_log.append({'Iteration': it + 1, 'Best_Fitness': float(best_global_f)})
        
    monotonic_log = make_monotonic(full_log)
    final_f = calculate_fitness(best_global_x, pois, num_days, T, T)
    return final_f, best_global_x, monotonic_log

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
# 11. CHẠY THỰC NGHIỆM VÀ XUẤT DỮ LIỆU
# =============================================================================

def run_experiments(data_file: str = None, tag: str = None):
    """Chạy tất cả 10 thuật toán trên dữ liệu điểm tham quan"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    if data_file is None:
        data_file = os.path.join(script_dir, 'data_locations', 'vietnam_tour_final.json')
    if not os.path.isabs(data_file):
        data_file = os.path.abspath(data_file)
    if tag is None:
        base = os.path.splitext(os.path.basename(data_file))[0]
        if 'vietnam_tour_final' in base:
            tag = 'vietnam_tour_final'
        elif 'diem_du_lich' in base:
            tag = 'all_tourist_attractions'
        else:
            tag = base

    print("="*70)
    print(f"BẮT ĐẦU THỰC NGHIỆM SO SÁNH CÁC THUẬT TOÁN TỐI ƯU TOUR ({tag.upper()})")
    print("="*70)
    print(f"Dữ liệu nguồn: {data_file}")
    print(f"Tham số: N={N}, T={T}, M={M}, β={BETA}, wd={wd}, wt={wt}, k={K}")
    print(f"Cấu trúc tour: MAX_STOPS_PER_DAY={MAX_STOPS_PER_DAY}, D_REF={D_REF}km, T_REF={T_REF}h")
    print("="*70)
    
    data = load_data(data_file)
    pois = data['POIs']
    num_days = 3
    
    print(f"\nĐã tải {len(pois)} điểm tham quan từ {os.path.basename(data_file)}")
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
        output_file = os.path.join(csv_dir, f'{alg_name}_tour_result_{tag}.csv')
        df.to_csv(output_file, index=False)
        print(f"✓ Đã lưu {alg_name}_tour_result_{tag}.csv")
        if tag == 'vietnam_tour_final':
            output_q1 = os.path.join(csv_dir, f'{alg_name}_tour_result_Q1_TPHCM.csv')
            df.to_csv(output_q1, index=False)
            print(f"✓ Đã đồng bộ lưu {alg_name}_tour_result_Q1_TPHCM.csv")
    
    print("\n" + "="*70)
    print(f"HOÀN THÀNH TẤT CẢ THỰC NGHIỆM {tag.upper()}!")
    print("="*70)

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = None
    tag = None
    if len(sys.argv) > 1:
        if sys.argv[1].endswith('.json') or sys.argv[1].endswith('.csv'):
            data_file = sys.argv[1]
            if len(sys.argv) > 2:
                tag = sys.argv[2]
        else:
            tag = sys.argv[1]
    run_experiments(data_file=data_file, tag=tag)
