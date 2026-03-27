import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import random
import os
import time
from datetime import datetime
from typing import List, Dict, Tuple

# =============================================================================
# 1. CẤU HÌNH VÀ THIẾT LẬP CƠ BẢN
# =============================================================================
N = 50          # Số cá thể
T = 100         # Số vòng lặp
M = 0.7         # Trọng số phạt ràng buộc cứng
BETA = 0.3      # Trọng số phạt ràng buộc mềm
K = 10          # Khoảng trao đổi
wd = 0.6        # Trọng số quãng đường
wt = 0.4        # Trọng số thời gian

# =============================================================================
# 2. ĐỌC DỮ LIỆU
# =============================================================================

def load_data(json_file: str) -> Dict:
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data

def calculate_distance(poi1: Dict, poi2: Dict) -> float:
    """Tính khoảng cách Euclidean giữa 2 POI (km)"""
    lat_to_km = 111.0
    lon_to_km = 111.0 * np.cos(np.radians(poi1['y']))
    
    dx = (poi2['x'] - poi1['x']) * lon_to_km
    dy = (poi2['y'] - poi1['y']) * lat_to_km
    
    return np.sqrt(dx**2 + dy**2)

def get_travel_time(distance_km: float, speed_kmh: float = 30.0) -> int:
    """Tính thời gian di chuyển (phút)"""
    return int((distance_km / speed_kmh) * 60)

# =============================================================================
# 3. HÀM FITNESS VỚI PHÂN TÍCH VI PHẠM RÀNG BUỘC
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

def calculate_fitness_detailed(solution: np.ndarray, pois: List[Dict], num_days: int = 3) -> Dict:
    """
    Hàm thích nghi chi tiết với phân tích vi phạm ràng buộc
    
    Returns:
        dict: {
            'fitness': float,
            'fcost': float,
            'phard': float,
            'psoft': float,
            'violations': {
                'duplicate_pois': int,
                'time_violations': int,
                'invalid_pois': int
            }
        }
    """
    # Chuyển solution thành danh sách POI indices
    route = [int(idx) for idx in solution if idx > 0]
    
    violations = {
        'duplicate_pois': 0,
        'time_violations': 0,
        'invalid_pois': 0
    }
    
    if len(route) == 0:
        return {
            'fitness': 1e10,
            'fcost': 0.0,
            'phard': 1e10,
            'psoft': 0.0,
            'violations': violations
        }
    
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
            
        current_poi = pois[0]
        
        for poi_idx in day_route:
            if poi_idx >= len(pois):
                Phard += 100
                violations['invalid_pois'] += 1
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
        duplicate_count = len(route) - unique_pois
        Phard += duplicate_count * 50
        violations['duplicate_pois'] = duplicate_count
    
    # HC2: Thời điểm bắt đầu tham quan phải trong giờ mở cửa
    for day_idx, day_route in enumerate(days_routes):
        current_time = 8.0
        
        for poi_idx in day_route:
            if poi_idx >= len(pois):
                continue
                
            poi = pois[poi_idx]
            
            if day_route.index(poi_idx) == 0:
                dist = calculate_distance(pois[0], poi)
            else:
                prev_poi_idx = day_route[day_route.index(poi_idx) - 1]
                dist = calculate_distance(pois[prev_poi_idx], poi)
            
            travel_time_hours = get_travel_time(dist) / 60.0
            current_time += travel_time_hours
            
            open_time = poi['open']
            close_time = poi['close']
            visit_hours = poi['visit'] / 60.0
            
            if current_time < open_time:
                current_time = open_time
            
            if current_time + visit_hours > close_time:
                Phard += 30
                violations['time_violations'] += 1
            
            current_time += visit_hours
    
    # === RÀNG BUỘC MỀM (Psoft) ===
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
        Psoft += Pbalance * 5
    
    fitness = FCost + M * Phard + BETA * Psoft
    
    return {
        'fitness': fitness,
        'fcost': FCost,
        'phard': Phard,
        'psoft': Psoft,
        'violations': violations
    }

def calculate_fitness(solution: np.ndarray, pois: List[Dict], num_days: int = 3) -> float:
    """Hàm fitness đơn giản (để tương thích với các thuật toán)"""
    result = calculate_fitness_detailed(solution, pois, num_days)
    return result['fitness']

# =============================================================================
# 4. THUẬT TOÁN ABC
# =============================================================================

def ABC_Tour(N, T, pois, num_days=3, PopPos_in=None):
    """Thuật toán ABC cho bài toán tour"""
    dim = num_days * 10
    limit = dim
    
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
                available_pois = list(range(1, len(pois)))
                random.shuffle(available_pois)
                tour_length = min(len(available_pois), dim)
                PopPos[i] = np.zeros(dim)
                PopPos[i, :tour_length] = available_pois[:tour_length]
                pop_fit[i] = calculate_fitness(PopPos[i], pois, num_days)
                trial[i] = 0
        
        current_best_idx = np.argmin(pop_fit)
        if pop_fit[current_best_idx] < best_f:
            best_f = pop_fit[current_best_idx]
            best_idx = current_best_idx
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    return best_f, PopPos, history

# =============================================================================
# 5. THUẬT TOÁN SCSO
# =============================================================================

def SCSO_Tour(N, T, pois, num_days=3, S_M=2.0, PopPos_in=None):
    """Thuật toán SCSO cho bài toán tour"""
    dim = num_days * 10
    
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
                for d in range(dim):
                    if np.random.rand() < abs(r):
                        new_pos[d] = best_x[d] if np.random.rand() < 0.5 else pos_c[d]
            else:
                num_swaps = max(1, int(dim * abs(r)))
                for _ in range(num_swaps):
                    j = np.random.randint(0, dim)
                    if np.random.rand() < 0.5:
                        new_pos[j] = best_x[j]
            
            new_fit = calculate_fitness(new_pos, pois, num_days)
            
            if new_fit < pop_fit[i]:
                PopPos[i] = new_pos
                pop_fit[i] = new_fit
        
        if np.min(pop_fit) < best_f:
            best_idx = np.argmin(pop_fit)
            best_f = pop_fit[best_idx]
            best_x = PopPos[best_idx].copy()
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    return best_f, PopPos, history

# =============================================================================
# 6. THUẬT TOÁN HYBRID ABC-SCSO
# =============================================================================

def Hybrid_ABC_SCSO_Tour(N, T, pois, num_days=3, k=10):
    """Thuật toán lai ABC-SCSO song song với chia sẻ (PA5 Logic)"""
    dim = num_days * 10
    
    pop_abc = np.zeros((N, dim))
    pop_scso = np.zeros((N, dim))
    
    for i in range(N):
        available_pois = list(range(1, len(pois)))
        random.shuffle(available_pois)
        tour_length = min(len(available_pois), dim)
        pop_abc[i, :tour_length] = available_pois[:tour_length]
        
        available_pois = list(range(1, len(pois)))
        random.shuffle(available_pois)
        tour_length = min(len(available_pois), dim)
        pop_scso[i, :tour_length] = available_pois[:tour_length]
    
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop_abc, log_abc = ABC_Tour(N, k, pois, num_days, PopPos_in=pop_abc)
        _, pop_scso, log_scso = SCSO_Tour(N, k, pois, num_days, PopPos_in=pop_scso)
        
        for r, s in zip(log_abc, log_scso):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
        
        fit_abc = [calculate_fitness(p, pois, num_days) for p in pop_abc]
        fit_scso = [calculate_fitness(p, pois, num_days) for p in pop_scso]
        
        best_scso_idx = np.argmin(fit_scso)
        random_abc_idx = np.random.randint(0, N)
        pop_abc[random_abc_idx] = pop_scso[best_scso_idx].copy()
        
        best_abc_idx = np.argmin(fit_abc)
        random_scso_idx = np.random.randint(0, N)
        pop_scso[random_scso_idx] = pop_abc[best_abc_idx].copy()
    
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
    
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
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
# 7. THUẬT TOÁN PSO
# =============================================================================

def PSO_Tour(N, T, pois, num_days=3):
    """Thuật toán PSO cho bài toán tour"""
    dim = num_days * 10
    
    PopPos = np.zeros((N, dim))
    Velocity = np.zeros((N, dim))
    
    for i in range(N):
        available_pois = list(range(1, len(pois)))
        random.shuffle(available_pois)
        tour_length = min(len(available_pois), dim)
        PopPos[i, :tour_length] = available_pois[:tour_length]
    
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days) for i in range(N)])
    
    pBest = PopPos.copy()
    pBest_fit = pop_fit.copy()
    
    gBest_idx = np.argmin(pop_fit)
    gBest = PopPos[gBest_idx].copy()
    gBest_fit = pop_fit[gBest_idx]
    
    history = []
    
    w = 0.9
    c1 = 2.0
    c2 = 2.0
    
    for it in range(T):
        w = 0.9 - (0.5 * it / T)
        
        for i in range(N):
            r1 = np.random.rand()
            r2 = np.random.rand()
            
            new_pos = PopPos[i].copy()
            
            if r1 < c1 / (c1 + c2):
                num_changes = max(1, int(dim * 0.3))
                for _ in range(num_changes):
                    j = np.random.randint(0, dim)
                    new_pos[j] = pBest[i, j]
            
            if r2 < c2 / (c1 + c2):
                num_changes = max(1, int(dim * 0.3))
                for _ in range(num_changes):
                    j = np.random.randint(0, dim)
                    new_pos[j] = gBest[j]
            
            if np.random.rand() < 0.1:
                j = np.random.randint(0, dim - 1)
                new_pos[j], new_pos[j+1] = new_pos[j+1], new_pos[j]
            
            new_fit = calculate_fitness(new_pos, pois, num_days)
            PopPos[i] = new_pos
            pop_fit[i] = new_fit
            
            if new_fit < pBest_fit[i]:
                pBest[i] = new_pos.copy()
                pBest_fit[i] = new_fit
            
            if new_fit < gBest_fit:
                gBest = new_pos.copy()
                gBest_fit = new_fit
        
        history.append({'Iteration': it + 1, 'Best_Fitness': gBest_fit})
    
    return gBest_fit, gBest, history

# # =============================================================================
# # 8. THUẬT TOÁN ACO
# # =============================================================================

# def ACO_Tour(N, T, pois, num_days=3):
#     """Thuật toán ACO cho bài toán tour"""
#     num_pois = len(pois)
    
#     pheromone = np.ones((num_pois, num_pois))
    
#     alpha = 1.0
#     beta = 2.0
#     rho = 0.5
#     Q = 100
    
#     best_tour = None
#     best_fit = float('inf')
#     history = []
    
#     for it in range(T):
#         tours = []
#         fits = []
        
#         for ant in range(N):
#             tour = [0]
#             available = list(range(1, num_pois))
            
#             tour_length = min(num_days * 10, len(available))
            
#             for step in range(tour_length):
#                 if len(available) == 0:
#                     break
                
#                 current = tour[-1]
                
#                 probs = []
#                 for next_poi in available:
#                     dist = calculate_distance(pois[current], pois[next_poi])
#                     if dist == 0:
#                         dist = 0.001
#                     heuristic = 1.0 / dist
                    
#                     prob = (pheromone[current][next_poi] ** alpha) * (heuristic ** beta)
#                     probs.append(prob)
                
#                 total_prob = sum(probs)
#                 if total_prob > 0:
#                     probs = [p / total_prob for p in probs]
#                 else:
#                     probs = [1.0 / len(available)] * len(available)
                
#                 next_idx = np.random.choice(len(available), p=probs)
#                 next_poi = available[next_idx]
                
#                 tour.append(next_poi)
#                 available.remove(next_poi)
            
#             tour.append(0)
            
#             solution = np.zeros(num_days * 10)
#             for idx, poi_id in enumerate(tour[1:-1]):
#                 if idx < len(solution):
#                     solution[idx] = poi_id
            
#             fit = calculate_fitness(solution, pois, num_days)
#             tours.append(tour)
#             fits.append(fit)
            
#             if fit < best_fit:
#                 best_fit = fit
#                 best_tour = solution.copy()
        
#         pheromone *= (1 - rho)
        
#         for tour, fit in zip(tours, fits):
#             if fit > 0:
#                 deposit = Q / fit
#                 for i in range(len(tour) - 1):
#                     pheromone[tour[i]][tour[i+1]] += deposit
        
#         history.append({'Iteration': it + 1, 'Best_Fitness': best_fit})
    
#     return best_fit, best_tour, history

# =============================================================================
# 9. THUẬT TOÁN GA
# =============================================================================

def GA_Tour(N, T, pois, num_days=3):
    """Thuật toán GA cho bài toán tour"""
    dim = num_days * 10
    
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
    
    crossover_rate = 0.8
    mutation_rate = 0.2
    
    for it in range(T):
        new_pop = []
        
        for _ in range(N):
            tournament_size = 3
            tournament_idx = np.random.choice(N, tournament_size, replace=False)
            winner_idx = tournament_idx[np.argmin(pop_fit[tournament_idx])]
            new_pop.append(PopPos[winner_idx].copy())
        
        offspring = []
        for i in range(0, N, 2):
            parent1 = new_pop[i]
            parent2 = new_pop[i+1] if i+1 < N else new_pop[0]
            
            if np.random.rand() < crossover_rate:
                point1 = np.random.randint(0, dim // 2)
                point2 = np.random.randint(dim // 2, dim)
                
                child1 = parent1.copy()
                child2 = parent2.copy()
                
                child1[point1:point2] = parent2[point1:point2]
                child2[point1:point2] = parent1[point1:point2]
                
                offspring.append(child1)
                offspring.append(child2)
            else:
                offspring.append(parent1)
                offspring.append(parent2)
        
        for i in range(len(offspring)):
            if np.random.rand() < mutation_rate:
                j = np.random.randint(0, dim - 1)
                offspring[i][j], offspring[i][j+1] = offspring[i][j+1], offspring[i][j]
        
        PopPos = np.array(offspring[:N])
        pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days) for i in range(N)])
        
        current_best_idx = np.argmin(pop_fit)
        if pop_fit[current_best_idx] < best_f:
            best_f = pop_fit[current_best_idx]
            best_x = PopPos[current_best_idx].copy()
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    return best_f, best_x, history

# =============================================================================
# 10. PHÂN TÍCH CHI TIẾT
# =============================================================================

def analyze_algorithm(algorithm_name, algorithm_func, pois, num_days=3):
    """
    Phân tích chi tiết một thuật toán
    
    Returns:
        dict: {
            'name': str,
            'best_fitness': float,
            'execution_time': float,
            'violations': dict,
            'components': dict
        }
    """
    print(f"🔄 Đang phân tích {algorithm_name}...")
    
    # Đo thời gian thực thi
    start_time = time.time()
    best_fit, best_sol, history = algorithm_func(N, T, pois, num_days)
    execution_time = time.time() - start_time
    
    # Phân tích chi tiết solution tốt nhất
    details = calculate_fitness_detailed(best_sol, pois, num_days)
    
    result = {
        'name': algorithm_name,
        'best_fitness': best_fit,
        'execution_time': execution_time,
        'fcost': details['fcost'],
        'phard': details['phard'],
        'psoft': details['psoft'],
        'violations': details['violations'],
        'total_violations': sum(details['violations'].values())
    }
    
    print(f"   ✓ Hoàn thành! Thời gian: {execution_time:.2f}s, Best Fitness: {best_fit:.4f}")
    print(f"      Vi phạm: {result['total_violations']} lần")
    
    return result, history

# =============================================================================
# 11. CHẠY PHÂN TÍCH
# =============================================================================

def run_detailed_analysis():
    """Chạy phân tích chi tiết tất cả các thuật toán"""
    print("="*80)
    print("PHÂN TÍCH CHI TIẾT - TỐI ƯU TOUR SINGAPORE")
    print("="*80)
    print(f"Tham số: N={N}, T={T}, M={M}, β={BETA}, k={K}")
    print("="*80)
    
    # Load dữ liệu
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = os.path.join(script_dir, 'singapore_tour_final.json')
    data = load_data(data_file)
    pois = data['POIs']
    num_days = 3
    
    print(f"\nĐã tải {len(pois)} điểm tham quan từ Singapore")
    print(f"Tối ưu tour {num_days} ngày\n")
    
    # Danh sách thuật toán
    algorithms = [
        ('Hybrid_ABC_SCSO', Hybrid_ABC_SCSO_Tour),
        ('PSO', PSO_Tour),
        ('GA', GA_Tour),
        # ('ACO', ACO_Tour)
    ]
    
    results = []
    histories = {}
    
    # Phân tích từng thuật toán
    for alg_name, alg_func in algorithms:
        result, history = analyze_algorithm(alg_name, alg_func, pois, num_days)
        results.append(result)
        histories[alg_name] = pd.DataFrame(history)
    
    # Tạo bảng tổng hợp
    print("\n" + "="*80)
    print("BẢNG TỔNG HỢP KẾT QUẢ")
    print("="*80)
    
    df_results = pd.DataFrame(results)
    
    # In bảng kết quả
    print("\n1. HIỆU NĂNG VÀ THỜI GIAN THỰC THI:")
    print("-" * 80)
    print(f"{'Thuật toán':<20} {'Best Fitness':<15} {'Thời gian (s)':<15} {'Tổng vi phạm':<15}")
    print("-" * 80)
    for _, row in df_results.iterrows():
        print(f"{row['name']:<20} {row['best_fitness']:<15.4f} {row['execution_time']:<15.2f} {row['total_violations']:<15}")
    
    print("\n2. PHÂN TÍCH CHI TIẾT CÁC THÀNH PHẦN FITNESS:")
    print("-" * 80)
    print(f"{'Thuật toán':<20} {'FCost':<12} {'PHard':<12} {'PSoft':<12}")
    print("-" * 80)
    for _, row in df_results.iterrows():
        print(f"{row['name']:<20} {row['fcost']:<12.4f} {row['phard']:<12.4f} {row['psoft']:<12.4f}")
    
    print("\n3. PHÂN TÍCH VI PHẠM RÀNG BUỘC:")
    print("-" * 80)
    print(f"{'Thuật toán':<20} {'POI trùng':<15} {'Vi phạm giờ':<15} {'POI không hợp lệ':<15}")
    print("-" * 80)
    for _, row in df_results.iterrows():
        v = row['violations']
        print(f"{row['name']:<20} {v['duplicate_pois']:<15} {v['time_violations']:<15} {v['invalid_pois']:<15}")
    
    # Lưu kết quả vào CSV
    output_file = os.path.join(script_dir, 'tour_analysis_detailed_results.csv')
    
    # Làm phẳng violations dict
    df_export = df_results.copy()
    df_export['duplicate_pois'] = df_export['violations'].apply(lambda x: x['duplicate_pois'])
    df_export['time_violations'] = df_export['violations'].apply(lambda x: x['time_violations'])
    df_export['invalid_pois'] = df_export['violations'].apply(lambda x: x['invalid_pois'])
    df_export = df_export.drop('violations', axis=1)
    
    df_export.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"\n✓ Đã lưu kết quả chi tiết: tour_analysis_detailed_results.csv")
    
    # Vẽ biểu đồ so sánh
    plot_analysis(df_results, histories, script_dir)
    
    print("\n" + "="*80)
    print("HOÀN THÀNH PHÂN TÍCH!")
    print("="*80)

def plot_analysis(df_results, histories, script_dir):
    """Vẽ các biểu đồ phân tích"""
    
    # 1. Biểu đồ convergence
    plt.figure(figsize=(14, 10))
    
    # Subplot 1: Convergence curves
    plt.subplot(2, 2, 1)
    colors = {
        'Hybrid_ABC_SCSO': '#FF6B6B',
        'PSO': '#4ECDC4',
        'GA': '#45B7D1',
        'ACO': '#FFA07A'
    }
    
    for alg_name, df in histories.items():
        plt.plot(df['Iteration'], df['Best_Fitness'], 
                label=alg_name, linewidth=2, color=colors.get(alg_name, 'gray'))
    
    plt.xlabel('Iteration', fontsize=11, fontweight='bold')
    plt.ylabel('Best Fitness', fontsize=11, fontweight='bold')
    plt.title('Convergence Curves', fontsize=12, fontweight='bold')
    plt.legend(fontsize=9)
    plt.grid(True, alpha=0.3)
    
    # Subplot 2: Execution time
    plt.subplot(2, 2, 2)
    alg_names = df_results['name'].tolist()
    exec_times = df_results['execution_time'].tolist()
    bars = plt.bar(alg_names, exec_times, color=[colors.get(name, 'gray') for name in alg_names])
    plt.ylabel('Thời gian (giây)', fontsize=11, fontweight='bold')
    plt.title('Thời gian thực thi', fontsize=12, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    for bar, time in zip(bars, exec_times):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                f'{time:.2f}s', ha='center', va='bottom', fontsize=9)
    plt.grid(True, alpha=0.3, axis='y')
    
    # Subplot 3: Violations comparison
    plt.subplot(2, 2, 3)
    total_violations = df_results['total_violations'].tolist()
    bars = plt.bar(alg_names, total_violations, color=[colors.get(name, 'gray') for name in alg_names])
    plt.ylabel('Số lần vi phạm', fontsize=11, fontweight='bold')
    plt.title('Tổng số vi phạm ràng buộc', fontsize=12, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    for bar, viol in zip(bars, total_violations):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                f'{int(viol)}', ha='center', va='bottom', fontsize=9)
    plt.grid(True, alpha=0.3, axis='y')
    
    # Subplot 4: Fitness components
    plt.subplot(2, 2, 4)
    x = np.arange(len(alg_names))
    width = 0.25
    
    fcosts = df_results['fcost'].tolist()
    phards = df_results['phard'].tolist()
    psofts = df_results['psoft'].tolist()
    
    plt.bar(x - width, fcosts, width, label='FCost', color='#95E1D3')
    plt.bar(x, phards, width, label='PHard', color='#F38181')
    plt.bar(x + width, psofts, width, label='PSoft', color='#AA96DA')
    
    plt.ylabel('Giá trị', fontsize=11, fontweight='bold')
    plt.title('Phân tích các thành phần Fitness', fontsize=12, fontweight='bold')
    plt.xticks(x, alg_names, rotation=45, ha='right')
    plt.legend(fontsize=9)
    plt.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    # Lưu biểu đồ
    chart_file = os.path.join(script_dir, 'tour_analysis_detailed_charts.png')
    plt.savefig(chart_file, dpi=300, bbox_inches='tight')
    print(f"✓ Đã lưu biểu đồ phân tích: tour_analysis_detailed_charts.png")
    
    plt.show()

# =============================================================================
# 12. CHƯƠNG TRÌNH CHÍNH
# =============================================================================

if __name__ == "__main__":
    run_detailed_analysis()
