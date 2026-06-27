import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import random
import os
from datetime import datetime
from typing import List, Dict, Tuple

# =============================================================================
# 1. CẤU HÌNH VÀ THIẾT LẬP CƠ BẢN
# =============================================================================
N = 50          # Số cá thể
T = 100         # Số vòng lặp
M = 0.7         # Trọng số phạt ràng buộc cứng
BETA = 0.3      # Trọng số phạt ràng buộc mềm
K = 10         # Khoảng trao đổi
wd = 0.6  # Trọng số quãng đường
wt = 0.4  # Trọng số thời gian

# =============================================================================
# 2. ĐỌC DỮ LIỆU
# =============================================================================

def load_data(json_file: str) -> Dict:
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data

def calculate_distance(poi1: Dict, poi2: Dict) -> float:
    """Tính khoảng cách Euclidean giữa 2 POI (km)"""
    # Hệ số chuyển đổi độ -> km (xấp xỉ)
    lat_to_km = 111.0
    lon_to_km = 111.0 * np.cos(np.radians(poi1['y']))
    
    dx = (poi2['x'] - poi1['x']) * lon_to_km
    dy = (poi2['y'] - poi1['y']) * lat_to_km
    
    return np.sqrt(dx**2 + dy**2)

def get_travel_time(distance_km: float, speed_kmh: float = 30.0) -> int:
    """Tính thời gian di chuyển (phút)"""
    return int((distance_km / speed_kmh) * 60)

# =============================================================================
# 3. HÀM FITNESS VỚI RÀNG BUỘC CỨNG VÀ MỀM
# =============================================================================

# Hàm helper: Đảm bảo fitness chỉ giảm (monotonic)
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

def calculate_fitness(solution: np.ndarray, pois: List[Dict], num_days: int = 3) -> float:
    """
    Hàm thích nghi: Fitness(X) = FCost + M*Phard + β*Psoft
    
    Args:
        solution: Mảng numpy đại diện lộ trình (các index của POI)
        pois: Danh sách các điểm tham quan
        num_days: Số ngày tour
    
    Returns:
        fitness: Giá trị fitness (càng nhỏ càng tốt)
    """
    # Chuyển solution thành danh sách POI indices (loại bỏ giá trị âm và 0)
    route = [int(idx) for idx in solution if idx > 0]
    
    if len(route) == 0:
        return 1e10  # Phạt nặng nếu không có điểm nào
    
    # Chia route thành các ngày
    stops_per_day = len(route) // num_days
    if stops_per_day == 0:
        stops_per_day = 1
    
    days_routes = []
    for d in range(num_days):
        start_idx = d * stops_per_day
        end_idx = start_idx + stops_per_day if d < num_days - 1 else len(route)
        days_routes.append(route[start_idx:end_idx])
    
    # Khởi tạo các thành phần
    FCost = 0.0
    Phard = 0.0
    Psoft = 0.0
    
    # === TÍNH CHI PHÍ TỔNG (FCost) ===
    total_distance = 0.0
    total_time = 0.0
    
    for day_route in days_routes:
        if len(day_route) == 0:
            continue
            
        # Bắt đầu từ điểm 0 (hotel)
        current_poi = pois[0]
        
        for poi_idx in day_route:
            if poi_idx >= len(pois):
                Phard += 100  # POI không tồn tại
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
    
    FCost = wd * total_distance + wt * (total_time / 60.0)
    
    # === RÀNG BUỘC CỨNG (Phard) ===
    
    # HC1: Mỗi địa điểm chỉ xuất hiện tối đa 1 lần
    unique_pois = len(set(route))
    if unique_pois < len(route):
        Phard += (len(route) - unique_pois) * 50
    
    # HC2: Thời điểm bắt đầu tham quan phải trong giờ mở cửa
    for day_idx, day_route in enumerate(days_routes):
        current_time = 8.0  # Bắt đầu lúc 8:00
        
        for poi_idx in day_route:
            if poi_idx >= len(pois):
                continue
                
            poi = pois[poi_idx]
            
            # Tính thời gian đến
            if day_route.index(poi_idx) == 0:
                # Từ hotel đến điểm đầu tiên
                dist = calculate_distance(pois[0], poi)
            else:
                prev_poi_idx = day_route[day_route.index(poi_idx) - 1]
                dist = calculate_distance(pois[prev_poi_idx], poi)
            
            travel_time_hours = get_travel_time(dist) / 60.0
            current_time += travel_time_hours
            
            # Kiểm tra giờ mở cửa
            open_time = poi['open']
            close_time = poi['close']
            visit_hours = poi['visit'] / 60.0
            
            # Đảm bảo đến trong giờ mở cửa
            if current_time < open_time:
                current_time = open_time  # Đợi đến khi mở cửa
            
            # Kiểm tra có đủ thời gian tham quan không
            if current_time + visit_hours > close_time:
                Phard += 30  # Vi phạm giờ đóng cửa
            
            current_time += visit_hours
    
    # HC3: Tour bắt đầu từ điểm 0 và kết thúc tại điểm 0
    # (Đã đảm bảo trong cấu trúc)
    
    # === RÀNG BUỘC MỀM (Psoft) ===
    
    # Tối ưu hóa chi phí đã được tính trong FCost
    
    # Cân bằng số lượng điểm và thời gian giữa các ngày
    day_times = []
    day_counts = []
    
    for day_route in days_routes:
        day_time = 0.0
        for poi_idx in day_route:
            if poi_idx < len(pois):
                day_time += pois[poi_idx]['visit'] / 60.0
        day_times.append(day_time)
        day_counts.append(len(day_route))
    
    if len(day_times) > 0:
        avg_time = np.mean(day_times)
        Pbalance = (1.0 / num_days) * np.sum([(t - avg_time)**2 for t in day_times])
        Psoft += Pbalance * 5  # Trọng số cho sự cân bằng
    
    # === TỔNG HỢP FITNESS ===
    fitness = FCost + M * Phard + BETA * Psoft
    
    return fitness

# =============================================================================
# 4. THUẬT TOÁN ABC (Artificial Bee Colony)
# =============================================================================

def ABC_Tour(N, T, pois, num_days=3, PopPos_in=None):
    """Thuật toán ABC cho bài toán tour"""
    dim = num_days * 10  # Mỗi ngày tối đa 10 điểm
    limit = dim
    
    # Khởi tạo quần thể
    if PopPos_in is not None:
        PopPos = PopPos_in.copy()
    else:
        PopPos = np.zeros((N, dim))
        for i in range(N):
            # Tạo tour ngẫu nhiên
            available_pois = list(range(1, len(pois)))  # Loại trừ hotel (0)
            random.shuffle(available_pois)
            tour_length = min(len(available_pois), dim)
            PopPos[i, :tour_length] = available_pois[:tour_length]
    
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days) for i in range(N)])
    trial = np.zeros(N, dtype=int)
    
    best_idx = np.argmin(pop_fit)
    best_f = pop_fit[best_idx]
    history = []
    
    for it in range(T):
        # Employed Bee Phase
        for i in range(N):
            k = np.random.choice([j for j in range(N) if j != i])
            j = np.random.randint(0, dim)
            
            new_pos = PopPos[i].copy()
            # Swap hoặc thay thế
            if np.random.rand() < 0.5:
                # Swap 2 vị trí
                if j < dim - 1:
                    new_pos[j], new_pos[j+1] = new_pos[j+1], new_pos[j]
            else:
                # Thay thế bằng giá trị từ solution k
                new_pos[j] = PopPos[k, j]
            
            new_fit = calculate_fitness(new_pos, pois, num_days)
            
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
            j = np.random.randint(0, dim)
            
            new_pos = PopPos[i].copy()
            if np.random.rand() < 0.5:
                if j < dim - 1:
                    new_pos[j], new_pos[j+1] = new_pos[j+1], new_pos[j]
            else:
                new_pos[j] = PopPos[k, j]
            
            new_fit = calculate_fitness(new_pos, pois, num_days)
            
            if new_fit < pop_fit[i]:
                PopPos[i] = new_pos
                pop_fit[i] = new_fit
                trial[i] = 0
            else:
                trial[i] += 1
        
        # Scout Bee Phase
        for i in range(N):
            if trial[i] >= limit:
                # Tạo lại solution ngẫu nhiên
                available_pois = list(range(1, len(pois)))
                random.shuffle(available_pois)
                tour_length = min(len(available_pois), dim)
                PopPos[i] = np.zeros(dim)
                PopPos[i, :tour_length] = available_pois[:tour_length]
                pop_fit[i] = calculate_fitness(PopPos[i], pois, num_days)
                trial[i] = 0
        
        # Update best
        current_best_idx = np.argmin(pop_fit)
        if pop_fit[current_best_idx] < best_f:
            best_f = pop_fit[current_best_idx]
            best_idx = current_best_idx
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    return best_f, PopPos, history

# =============================================================================
# 5. THUẬT TOÁN SCSO (Sand Cat Swarm Optimization)
# =============================================================================

def SCSO_Tour(N, T, pois, num_days=3, S_M=2.0, PopPos_in=None):
    """Thuật toán SCSO cho bài toán tour"""
    dim = num_days * 10
    
    # Khởi tạo
    if PopPos_in is not None:
        PopPos = PopPos_in.copy()
    else:
        PopPos = np.zeros((N, dim))
        for i in range(N):
            available_pois = list(range(1, len(pois)))
            random.shuffle(available_pois)
            tour_length = min(len(available_pois), dim)
            PopPos[i, :tour_length] = available_pois[:tour_length]
    
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days) for i in range(N)])
    best_idx = np.argmin(pop_fit)
    best_f = pop_fit[best_idx]
    best_x = PopPos[best_idx].copy()
    history = []
    
    for it in range(T):
        rG = S_M - (S_M * it / T)
        
        for i in range(N):
            R = 2 * rG * np.random.rand() - rG
            r = rG * np.random.rand()
            
            rand_idx = np.random.randint(0, N)
            while rand_idx == i:
                rand_idx = np.random.randint(0, N)
            
            pos_c = PopPos[rand_idx]
            theta = np.random.uniform(0, 360)
            
            new_pos = PopPos[i].copy()
            
            if abs(R) > 1:
                # Exploration
                for d in range(dim):
                    if np.random.rand() < abs(r):
                        new_pos[d] = best_x[d] if np.random.rand() < 0.5 else pos_c[d]
            else:
                # Exploitation
                num_swaps = max(1, int(dim * abs(r)))
                for _ in range(num_swaps):
                    j = np.random.randint(0, dim)
                    if np.random.rand() < 0.5:
                        new_pos[j] = best_x[j]
            
            new_fit = calculate_fitness(new_pos, pois, num_days)
            
            if new_fit < pop_fit[i]:
                PopPos[i] = new_pos
                pop_fit[i] = new_fit
        
        # Update best
        if np.min(pop_fit) < best_f:
            best_idx = np.argmin(pop_fit)
            best_f = pop_fit[best_idx]
            best_x = PopPos[best_idx].copy()
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    return best_f, PopPos, history

# =============================================================================
# 6. THUẬT TOÁN HYBRID ABC-SCSO
# =============================================================================

def Hybrid_ABC_SCSO_Tour(N, T, pois, num_days=3, k=K):
    """Thuật toán lai ABC-SCSO song song với chia sẻ (PA5 Logic)"""
    dim = num_days * 10
    
    # Khởi tạo 2 quần thể riêng biệt cho ABC và SCSO
    pop_abc = np.zeros((N, dim))
    pop_scso = np.zeros((N, dim))
    
    for i in range(N):
        # Tạo tour ngẫu nhiên cho ABC
        available_pois = list(range(1, len(pois)))
        random.shuffle(available_pois)
        tour_length = min(len(available_pois), dim)
        pop_abc[i, :tour_length] = available_pois[:tour_length]
        
        # Tạo tour ngẫu nhiên cho SCSO
        available_pois = list(range(1, len(pois)))
        random.shuffle(available_pois)
        tour_length = min(len(available_pois), dim)
        pop_scso[i, :tour_length] = available_pois[:tour_length]
    
    full_log = []
    
    # Chạy song song ABC và SCSO với khoảng trao đổi k
    for curr_it in range(0, T, k):
        # Chạy ABC trong k iterations
        _, pop_abc, log_abc = ABC_Tour(N, k, pois, num_days, PopPos_in=pop_abc)
        
        # Chạy SCSO trong k iterations
        _, pop_scso, log_scso = SCSO_Tour(N, k, pois, num_days, PopPos_in=pop_scso)
        
        # Cập nhật iteration numbers và gộp logs
        for r, s in zip(log_abc, log_scso):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
        
        # Sharing logic: Chia sẻ cá thể tốt nhất giữa 2 quần thể
        fit_abc = [calculate_fitness(p, pois, num_days) for p in pop_abc]
        fit_scso = [calculate_fitness(p, pois, num_days) for p in pop_scso]
        
        # ABC nhận cá thể tốt nhất từ SCSO
        best_scso_idx = np.argmin(fit_scso)
        random_abc_idx = np.random.randint(0, N)
        pop_abc[random_abc_idx] = pop_scso[best_scso_idx].copy()
        
        # SCSO nhận cá thể tốt nhất từ ABC
        best_abc_idx = np.argmin(fit_abc)
        random_scso_idx = np.random.randint(0, N)
        pop_scso[random_scso_idx] = pop_abc[best_abc_idx].copy()
    
    # Merge logs và lấy giá trị tốt nhất cho mỗi iteration
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
    
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    # Tìm best solution cuối cùng
    final_fit_abc = [calculate_fitness(p, pois, num_days) for p in pop_abc]
    final_fit_scso = [calculate_fitness(p, pois, num_days) for p in pop_scso]
    
    if min(final_fit_abc) < min(final_fit_scso):
        best_idx = np.argmin(final_fit_abc)
        best_f = final_fit_abc[best_idx]
        best_x = pop_abc[best_idx]
    else:
        best_idx = np.argmin(final_fit_scso)
        best_f = final_fit_scso[best_idx]
        best_x = pop_scso[best_idx]
    
    return best_f, best_x, monotonic_log

# =============================================================================
# 7. THUẬT TOÁN PSO (Particle Swarm Optimization)
# =============================================================================

def PSO_Tour(N, T, pois, num_days=3):
    """Thuật toán PSO cho bài toán tour"""
    dim = num_days * 10
    
    # Khởi tạo
    PopPos = np.zeros((N, dim))
    Velocity = np.zeros((N, dim))
    
    for i in range(N):
        available_pois = list(range(1, len(pois)))
        random.shuffle(available_pois)
        tour_length = min(len(available_pois), dim)
        PopPos[i, :tour_length] = available_pois[:tour_length]
    
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days) for i in range(N)])
    
    # Personal best
    pBest = PopPos.copy()
    pBest_fit = pop_fit.copy()
    
    # Global best
    gBest_idx = np.argmin(pop_fit)
    gBest = PopPos[gBest_idx].copy()
    gBest_fit = pop_fit[gBest_idx]
    
    history = []
    
    w = 0.9  # Inertia weight
    c1 = 2.0  # Cognitive parameter
    c2 = 2.0  # Social parameter
    
    for it in range(T):
        w = 0.9 - (0.5 * it / T)  # Linearly decreasing inertia
        
        for i in range(N):
            # Update velocity (simplified for discrete problem)
            r1 = np.random.rand()
            r2 = np.random.rand()
            
            new_pos = PopPos[i].copy()
            
            # Cognitive component: move towards personal best
            if r1 < c1 / (c1 + c2):
                num_changes = max(1, int(dim * 0.3))
                for _ in range(num_changes):
                    j = np.random.randint(0, dim)
                    new_pos[j] = pBest[i, j]
            
            # Social component: move towards global best
            if r2 < c2 / (c1 + c2):
                num_changes = max(1, int(dim * 0.3))
                for _ in range(num_changes):
                    j = np.random.randint(0, dim)
                    new_pos[j] = gBest[j]
            
            # Random mutation
            if np.random.rand() < 0.1:
                j = np.random.randint(0, dim - 1)
                new_pos[j], new_pos[j+1] = new_pos[j+1], new_pos[j]
            
            new_fit = calculate_fitness(new_pos, pois, num_days)
            PopPos[i] = new_pos
            pop_fit[i] = new_fit
            
            # Update personal best
            if new_fit < pBest_fit[i]:
                pBest[i] = new_pos.copy()
                pBest_fit[i] = new_fit
            
            # Update global best
            if new_fit < gBest_fit:
                gBest = new_pos.copy()
                gBest_fit = new_fit
        
        history.append({'Iteration': it + 1, 'Best_Fitness': gBest_fit})
    
    return gBest_fit, gBest, history

# =============================================================================
# 8. THUẬT TOÁN ACO (Ant Colony Optimization)
# =============================================================================

def ACO_Tour(N, T, pois, num_days=3):
    """Thuật toán ACO cho bài toán tour"""
    num_pois = len(pois)
    
    # Ma trận pheromone
    pheromone = np.ones((num_pois, num_pois))
    
    # Tham số ACO
    alpha = 1.0  # Pheromone importance
    beta = 2.0   # Heuristic importance
    rho = 0.5    # Evaporation rate
    Q = 100      # Pheromone deposit factor
    
    best_tour = None
    best_fit = float('inf')
    history = []
    
    for it in range(T):
        # Tạo các tour cho N con kiến
        tours = []
        fits = []
        
        for ant in range(N):
            tour = [0]  # Bắt đầu từ hotel
            available = list(range(1, num_pois))
            
            # Xây dựng tour
            tour_length = min(num_days * 10, len(available))
            
            for step in range(tour_length):
                if len(available) == 0:
                    break
                
                current = tour[-1]
                
                # Tính xác suất chọn điểm tiếp theo
                probs = []
                for next_poi in available:
                    # Heuristic: nghịch đảo khoảng cách
                    dist = calculate_distance(pois[current], pois[next_poi])
                    if dist == 0:
                        dist = 0.001
                    heuristic = 1.0 / dist
                    
                    prob = (pheromone[current][next_poi] ** alpha) * (heuristic ** beta)
                    probs.append(prob)
                
                # Chuẩn hóa xác suất
                total_prob = sum(probs)
                if total_prob > 0:
                    probs = [p / total_prob for p in probs]
                else:
                    probs = [1.0 / len(available)] * len(available)
                
                # Chọn điểm tiếp theo
                next_idx = np.random.choice(len(available), p=probs)
                next_poi = available[next_idx]
                
                tour.append(next_poi)
                available.remove(next_poi)
            
            tour.append(0)  # Về hotel
            
            # Chuyển tour thành solution format
            solution = np.zeros(num_days * 10)
            for idx, poi_id in enumerate(tour[1:-1]):  # Loại bỏ hotel đầu và cuối
                if idx < len(solution):
                    solution[idx] = poi_id
            
            fit = calculate_fitness(solution, pois, num_days)
            tours.append(tour)
            fits.append(fit)
            
            # Update best
            if fit < best_fit:
                best_fit = fit
                best_tour = solution.copy()
        
        # Evaporate pheromone
        pheromone *= (1 - rho)
        
        # Deposit pheromone
        for tour, fit in zip(tours, fits):
            if fit > 0:
                deposit = Q / fit
                for i in range(len(tour) - 1):
                    pheromone[tour[i]][tour[i+1]] += deposit
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_fit})
    
    return best_fit, best_tour, history

# =============================================================================
# 9. THUẬT TOÁN GA (Genetic Algorithm)
# =============================================================================

def GA_Tour(N, T, pois, num_days=3):
    """Thuật toán GA cho bài toán tour"""
    dim = num_days * 10
    
    # Khởi tạo quần thể
    PopPos = np.zeros((N, dim))
    for i in range(N):
        available_pois = list(range(1, len(pois)))
        random.shuffle(available_pois)
        tour_length = min(len(available_pois), dim)
        PopPos[i, :tour_length] = available_pois[:tour_length]
    
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days) for i in range(N)])
    
    best_idx = np.argmin(pop_fit)
    best_f = pop_fit[best_idx]
    best_x = PopPos[best_idx].copy()
    history = []
    
    # Tham số GA
    crossover_rate = 0.8
    mutation_rate = 0.2
    
    for it in range(T):
        # Selection (Tournament)
        new_pop = []
        
        for _ in range(N):
            # Tournament selection
            tournament_size = 3
            tournament_idx = np.random.choice(N, tournament_size, replace=False)
            winner_idx = tournament_idx[np.argmin(pop_fit[tournament_idx])]
            new_pop.append(PopPos[winner_idx].copy())
        
        # Crossover
        offspring = []
        for i in range(0, N, 2):
            parent1 = new_pop[i]
            parent2 = new_pop[i+1] if i+1 < N else new_pop[0]
            
            if np.random.rand() < crossover_rate:
                # Order crossover (OX)
                point1 = np.random.randint(0, dim // 2)
                point2 = np.random.randint(dim // 2, dim)
                
                child1 = parent1.copy()
                child2 = parent2.copy()
                
                # Swap segments
                child1[point1:point2] = parent2[point1:point2]
                child2[point1:point2] = parent1[point1:point2]
                
                offspring.append(child1)
                offspring.append(child2)
            else:
                offspring.append(parent1)
                offspring.append(parent2)
        
        # Mutation
        for i in range(len(offspring)):
            if np.random.rand() < mutation_rate:
                # Swap mutation
                j = np.random.randint(0, dim - 1)
                offspring[i][j], offspring[i][j+1] = offspring[i][j+1], offspring[i][j]
        
        # Update population
        PopPos = np.array(offspring[:N])
        pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days) for i in range(N)])
        
        # Update best
        current_best_idx = np.argmin(pop_fit)
        if pop_fit[current_best_idx] < best_f:
            best_f = pop_fit[current_best_idx]
            best_x = PopPos[current_best_idx].copy()
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    return best_f, best_x, history

# =============================================================================
# 10. CHẠY THỰC NGHIỆM VÀ VẼ BIỂU ĐỒ
# =============================================================================

def run_experiments():
    """Chạy tất cả các thuật toán và so sánh"""
    print("="*70)
    print("BẮT ĐẦU THỰC NGHIỆM TỐI ƯU TOUR SINGAPORE")
    print("="*70)
    print(f"Tham số: N={N}, T={T}, M={M}, β={BETA}, k={K}")
    print("="*70)
    
    # Load dữ liệu
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = os.path.join(script_dir, './data_locations/DuLieuDuLich_OSM.json')
    data = load_data(data_file)
    pois = data['POIs']
    num_days = 3
    
    print(f"\nĐã tải {len(pois)} điểm tham quan từ Việt Nam")
    print(f"Tối ưu tour {num_days} ngày\n")
    
    # Dictionary để lưu kết quả
    results = {}
    
    # 1. Hybrid ABC-SCSO
    print(" Đang chạy Hybrid ABC-SCSO...")
    best_fit, best_sol, history = Hybrid_ABC_SCSO_Tour(N, T, pois, num_days)
    results['Hybrid_ABC_SCSO'] = pd.DataFrame(history)
    print(f"   ✓ Hoàn thành! Best Fitness: {best_fit:.4f}\n")

    # 2. ABC
    print(" Đang chạy ABC...")
    best_fit, best_sol, history = ABC_Tour(N, T, pois, num_days)
    results['ABC'] = pd.DataFrame(history)
    print(f"   ✓ Hoàn thành! Best Fitness: {best_fit:.4f}\n")

    # 3. SCSO
    print(" Đang chạy SCSO...")
    best_fit, best_sol, history = SCSO_Tour(N, T, pois, num_days)
    results['SCSO'] = pd.DataFrame(history)
    print(f"   ✓ Hoàn thành! Best Fitness: {best_fit:.4f}\n")
    
    # 4. PSO
    print(" Đang chạy PSO...")
    best_fit, best_sol, history = PSO_Tour(N, T, pois, num_days)
    results['PSO'] = pd.DataFrame(history)
    print(f"   ✓ Hoàn thành! Best Fitness: {best_fit:.4f}\n")
    
    # 5. GA
    print(" Đang chạy GA...")
    best_fit, best_sol, history = GA_Tour(N, T, pois, num_days)
    results['GA'] = pd.DataFrame(history)
    print(f"   ✓ Hoàn thành! Best Fitness: {best_fit:.4f}\n")
    
    # # 4. ACO
    # print(" Đang chạy ACO...")
    # best_fit, best_sol, history = ACO_Tour(N, T, pois, num_days)
    # results['ACO'] = pd.DataFrame(history)
    # print(f"   ✓ Hoàn thành! Best Fitness: {best_fit:.4f}\n")
    
    # Lưu kết quả vào CSV
    csv_dir = os.path.join(script_dir, 'data_converge_tour')
    os.makedirs(csv_dir, exist_ok=True)  # Tạo thư mục nếu chưa có
    for alg_name, df in results.items():
        output_file = os.path.join(csv_dir, f'{alg_name}_tour_result_24kData.csv')
        df.to_csv(output_file, index=False)
        print(f"✓ Đã lưu {alg_name}_tour_result_24kData.csv")
    
    # Vẽ biểu đồ so sánh
    print("\nĐang vẽ biểu đồ so sánh...")
    plt.figure(figsize=(12, 7))
    
    colors = {
        'Hybrid_ABC_SCSO': '#FF6B6B',
        'ABC': '#5F27CD',
        'SCSO': '#10AC84',
        'PSO': '#4ECDC4',
        'GA': '#FFA07A',
        # 'ACO': '#576574',
    }
    
    linestyles = {
        'Hybrid_ABC_SCSO': '-',
        'ABC': '--',
        'SCSO': ':',
        'PSO': '-.',
        'GA': (0, (3, 1, 1, 1)),
        # 'ACO': (0, (5, 10)),
    }
    
    for alg_name, df in results.items():
        plt.plot(df['Iteration'], df['Best_Fitness'], 
                label=alg_name, linewidth=2, 
                color=colors.get(alg_name, 'gray'),
                linestyle=linestyles.get(alg_name, '-'))
    
    plt.xlabel('Iteration', fontsize=12, fontweight='bold')
    plt.ylabel('Best Fitness', fontsize=12, fontweight='bold')
    plt.title('So sánh hiệu năng với Tour 3 ngày Việt Nam (24K Data)\n',
             fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    # Lưu biểu đồ
    img_dir = os.path.join(script_dir, 'images_converge_tour')
    os.makedirs(img_dir, exist_ok=True)
    chart_file = os.path.join(img_dir, 'Vietnam_tour_comparison_chart_24kData.png')
    plt.savefig(chart_file, dpi=300, bbox_inches='tight')
    print("Da luu bieu do: Vietnam_tour_comparison_chart_24kData.png")
    
    plt.show()
    
    print("\n" + "="*70)
    print("HOÀN THÀNH TẤT CẢ THỰC NGHIỆM!")
    print("="*70)

# =============================================================================
# 11. CHƯƠNG TRÌNH CHÍNH
# =============================================================================

if __name__ == "__main__":
    run_experiments()