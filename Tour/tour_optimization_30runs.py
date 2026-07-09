import json
import numpy as np
import pandas as pd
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
K = 10          # Khoảng trao đổi
wd = 0.6        # Trọng số quãng đường
wt = 0.4        # Trọng số thời gian

NUM_RUNS = 30   # Số lần chạy độc lập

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
# 3. HÀM FITNESS VỚI RÀNG BUỘC CỨNG VÀ MỀM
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

def calculate_fitness(solution: np.ndarray, pois: List[Dict], num_days: int = 3) -> float:
    """
    Hàm thích nghi: Fitness(X) = FCost + M*Phard + β*Psoft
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
    
    FCost = 0.0
    Phard = 0.0
    Psoft = 0.0
    
    total_distance = 0.0
    total_time = 0.0
    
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
        
        dist = calculate_distance(current_poi, pois[0])
        total_distance += dist
        total_time += get_travel_time(dist)
    
    FCost = wd * total_distance + wt * (total_time / 60.0)
    
    # === RÀNG BUỘC CỨNG (Phard) ===
    unique_pois = len(set(route))
    if unique_pois < len(route):
        Phard += (len(route) - unique_pois) * 50
    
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
    
    return fitness

# =============================================================================
# 4. THUẬT TOÁN ABC (Artificial Bee Colony)
# =============================================================================

def ABC_Tour(N, T, pois, num_days=3, PopPos_in=None):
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
# 5. THUẬT TOÁN SCSO (Sand Cat Swarm Optimization)
# =============================================================================

def SCSO_Tour(N, T, pois, num_days=3, S_M=2.0, PopPos_in=None):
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

def Hybrid_ABC_SCSO_Tour(N, T, pois, num_days=3, k=K):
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
# 7. THUẬT TOÁN PSO (Particle Swarm Optimization)
# =============================================================================

def PSO_Tour(N, T, pois, num_days=3, PopPos_in=None):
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
            
    Velocity = np.zeros((N, dim))
    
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
    
    return gBest_fit, PopPos, history

# =============================================================================
# 8. THUẬT TOÁN ACO (Ant Colony Optimization)
# =============================================================================

def ACO_Tour(N, T, pois, num_days=3):
    num_pois = len(pois)
    
    pheromone = np.ones((num_pois, num_pois))
    
    alpha = 1.0
    beta = 2.0
    rho = 0.5
    Q = 100
    
    best_tour = None
    best_fit = float('inf')
    history = []
    
    for it in range(T):
        tours = []
        fits = []
        
        for ant in range(N):
            tour = [0]
            available = list(range(1, num_pois))
            
            tour_length = min(num_days * 10, len(available))
            
            for step in range(tour_length):
                if len(available) == 0:
                    break
                
                current = tour[-1]
                
                probs = []
                for next_poi in available:
                    dist = calculate_distance(pois[current], pois[next_poi])
                    if dist == 0:
                        dist = 0.001
                    heuristic = 1.0 / dist
                    
                    prob = (pheromone[current][next_poi] ** alpha) * (heuristic ** beta)
                    probs.append(prob)
                
                total_prob = sum(probs)
                if total_prob > 0:
                    probs = [p / total_prob for p in probs]
                else:
                    probs = [1.0 / len(available)] * len(available)
                
                next_idx = np.random.choice(len(available), p=probs)
                next_poi = available[next_idx]
                
                tour.append(next_poi)
                available.remove(next_poi)
            
            tour.append(0)
            
            solution = np.zeros(num_days * 10)
            for idx, poi_id in enumerate(tour[1:-1]):
                if idx < len(solution):
                    solution[idx] = poi_id
            
            fit = calculate_fitness(solution, pois, num_days)
            tours.append(tour)
            fits.append(fit)
            
            if fit < best_fit:
                best_fit = fit
                best_tour = solution.copy()
        
        pheromone *= (1 - rho)
        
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

def GA_Tour(N, T, pois, num_days=3, PopPos_in=None):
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
    
    return best_f, PopPos, history

# =============================================================================
# CÁC THUẬT TOÁN LAI MỚI
# =============================================================================

def Hybrid_ABC_PSO_Tour(N, T, pois, num_days=3, k=K):
    """Thuật toán lai ABC-PSO"""
    dim = num_days * 10
    pop1 = np.zeros((N, dim))
    pop2 = np.zeros((N, dim))
    for i in range(N):
        avail1 = list(range(1, len(pois)))
        random.shuffle(avail1)
        pop1[i, :min(len(avail1), dim)] = avail1[:min(len(avail1), dim)]
        
        avail2 = list(range(1, len(pois)))
        random.shuffle(avail2)
        pop2[i, :min(len(avail2), dim)] = avail2[:min(len(avail2), dim)]
        
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop1, log1 = ABC_Tour(N, k, pois, num_days, PopPos_in=pop1)
        _, pop2, log2 = PSO_Tour(N, k, pois, num_days, PopPos_in=pop2)
        
        for r, s in zip(log1, log2):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
            
        fit1 = [calculate_fitness(p, pois, num_days) for p in pop1]
        fit2 = [calculate_fitness(p, pois, num_days) for p in pop2]
        
        best2_idx = np.argmin(fit2)
        rand1_idx = np.random.randint(0, N)
        pop1[rand1_idx] = pop2[best2_idx].copy()
        
        best1_idx = np.argmin(fit1)
        rand2_idx = np.random.randint(0, N)
        pop2[rand2_idx] = pop1[best1_idx].copy()
        
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
            
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    final_fit1 = [calculate_fitness(p, pois, num_days) for p in pop1]
    final_fit2 = [calculate_fitness(p, pois, num_days) for p in pop2]
    
    if min(final_fit1) < min(final_fit2):
        best_idx = np.argmin(final_fit1)
        return final_fit1[best_idx], pop1[best_idx], monotonic_log
    else:
        best_idx = np.argmin(final_fit2)
        return final_fit2[best_idx], pop2[best_idx], monotonic_log

def Hybrid_SCSO_PSO_Tour(N, T, pois, num_days=3, k=K):
    """Thuật toán lai SCSO-PSO"""
    dim = num_days * 10
    pop1 = np.zeros((N, dim))
    pop2 = np.zeros((N, dim))
    for i in range(N):
        avail1 = list(range(1, len(pois)))
        random.shuffle(avail1)
        pop1[i, :min(len(avail1), dim)] = avail1[:min(len(avail1), dim)]
        
        avail2 = list(range(1, len(pois)))
        random.shuffle(avail2)
        pop2[i, :min(len(avail2), dim)] = avail2[:min(len(avail2), dim)]
        
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop1, log1 = SCSO_Tour(N, k, pois, num_days, PopPos_in=pop1)
        _, pop2, log2 = PSO_Tour(N, k, pois, num_days, PopPos_in=pop2)
        
        for r, s in zip(log1, log2):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
            
        fit1 = [calculate_fitness(p, pois, num_days) for p in pop1]
        fit2 = [calculate_fitness(p, pois, num_days) for p in pop2]
        
        best2_idx = np.argmin(fit2)
        rand1_idx = np.random.randint(0, N)
        pop1[rand1_idx] = pop2[best2_idx].copy()
        
        best1_idx = np.argmin(fit1)
        rand2_idx = np.random.randint(0, N)
        pop2[rand2_idx] = pop1[best1_idx].copy()
        
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
            
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    final_fit1 = [calculate_fitness(p, pois, num_days) for p in pop1]
    final_fit2 = [calculate_fitness(p, pois, num_days) for p in pop2]
    
    if min(final_fit1) < min(final_fit2):
        best_idx = np.argmin(final_fit1)
        return final_fit1[best_idx], pop1[best_idx], monotonic_log
    else:
        best_idx = np.argmin(final_fit2)
        return final_fit2[best_idx], pop2[best_idx], monotonic_log

def Hybrid_ABC_GA_Tour(N, T, pois, num_days=3, k=K):
    """Thuật toán lai ABC-GA"""
    dim = num_days * 10
    pop1 = np.zeros((N, dim))
    pop2 = np.zeros((N, dim))
    for i in range(N):
        avail1 = list(range(1, len(pois)))
        random.shuffle(avail1)
        pop1[i, :min(len(avail1), dim)] = avail1[:min(len(avail1), dim)]
        
        avail2 = list(range(1, len(pois)))
        random.shuffle(avail2)
        pop2[i, :min(len(avail2), dim)] = avail2[:min(len(avail2), dim)]
        
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop1, log1 = ABC_Tour(N, k, pois, num_days, PopPos_in=pop1)
        _, pop2, log2 = GA_Tour(N, k, pois, num_days, PopPos_in=pop2)
        
        for r, s in zip(log1, log2):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
            
        fit1 = [calculate_fitness(p, pois, num_days) for p in pop1]
        fit2 = [calculate_fitness(p, pois, num_days) for p in pop2]
        
        best2_idx = np.argmin(fit2)
        rand1_idx = np.random.randint(0, N)
        pop1[rand1_idx] = pop2[best2_idx].copy()
        
        best1_idx = np.argmin(fit1)
        rand2_idx = np.random.randint(0, N)
        pop2[rand2_idx] = pop1[best1_idx].copy()
        
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
            
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    final_fit1 = [calculate_fitness(p, pois, num_days) for p in pop1]
    final_fit2 = [calculate_fitness(p, pois, num_days) for p in pop2]
    
    if min(final_fit1) < min(final_fit2):
        best_idx = np.argmin(final_fit1)
        return final_fit1[best_idx], pop1[best_idx], monotonic_log
    else:
        best_idx = np.argmin(final_fit2)
        return final_fit2[best_idx], pop2[best_idx], monotonic_log

def Hybrid_SCSO_GA_Tour(N, T, pois, num_days=3, k=K):
    """Thuật toán lai SCSO-GA"""
    dim = num_days * 10
    pop1 = np.zeros((N, dim))
    pop2 = np.zeros((N, dim))
    for i in range(N):
        avail1 = list(range(1, len(pois)))
        random.shuffle(avail1)
        pop1[i, :min(len(avail1), dim)] = avail1[:min(len(avail1), dim)]
        
        avail2 = list(range(1, len(pois)))
        random.shuffle(avail2)
        pop2[i, :min(len(avail2), dim)] = avail2[:min(len(avail2), dim)]
        
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop1, log1 = SCSO_Tour(N, k, pois, num_days, PopPos_in=pop1)
        _, pop2, log2 = GA_Tour(N, k, pois, num_days, PopPos_in=pop2)
        
        for r, s in zip(log1, log2):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
            
        fit1 = [calculate_fitness(p, pois, num_days) for p in pop1]
        fit2 = [calculate_fitness(p, pois, num_days) for p in pop2]
        
        best2_idx = np.argmin(fit2)
        rand1_idx = np.random.randint(0, N)
        pop1[rand1_idx] = pop2[best2_idx].copy()
        
        best1_idx = np.argmin(fit1)
        rand2_idx = np.random.randint(0, N)
        pop2[rand2_idx] = pop1[best1_idx].copy()
        
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
            
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    final_fit1 = [calculate_fitness(p, pois, num_days) for p in pop1]
    final_fit2 = [calculate_fitness(p, pois, num_days) for p in pop2]
    
    if min(final_fit1) < min(final_fit2):
        best_idx = np.argmin(final_fit1)
        return final_fit1[best_idx], pop1[best_idx], monotonic_log
    else:
        best_idx = np.argmin(final_fit2)
        return final_fit2[best_idx], pop2[best_idx], monotonic_log

def Hybrid_PSO_GA_Tour(N, T, pois, num_days=3, k=K):
    """Thuật toán lai PSO-GA"""
    dim = num_days * 10
    pop1 = np.zeros((N, dim))
    pop2 = np.zeros((N, dim))
    for i in range(N):
        avail1 = list(range(1, len(pois)))
        random.shuffle(avail1)
        pop1[i, :min(len(avail1), dim)] = avail1[:min(len(avail1), dim)]
        
        avail2 = list(range(1, len(pois)))
        random.shuffle(avail2)
        pop2[i, :min(len(avail2), dim)] = avail2[:min(len(avail2), dim)]
        
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop1, log1 = PSO_Tour(N, k, pois, num_days, PopPos_in=pop1)
        _, pop2, log2 = GA_Tour(N, k, pois, num_days, PopPos_in=pop2)
        
        for r, s in zip(log1, log2):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
            
        fit1 = [calculate_fitness(p, pois, num_days) for p in pop1]
        fit2 = [calculate_fitness(p, pois, num_days) for p in pop2]
        
        best2_idx = np.argmin(fit2)
        rand1_idx = np.random.randint(0, N)
        pop1[rand1_idx] = pop2[best2_idx].copy()
        
        best1_idx = np.argmin(fit1)
        rand2_idx = np.random.randint(0, N)
        pop2[rand2_idx] = pop1[best1_idx].copy()
        
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
            
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    final_fit1 = [calculate_fitness(p, pois, num_days) for p in pop1]
    final_fit2 = [calculate_fitness(p, pois, num_days) for p in pop2]
    
    if min(final_fit1) < min(final_fit2):
        best_idx = np.argmin(final_fit1)
        return final_fit1[best_idx], pop1[best_idx], monotonic_log
    else:
        best_idx = np.argmin(final_fit2)
        return final_fit2[best_idx], pop2[best_idx], monotonic_log

# =============================================================================
# 10. CHẠY THỰC NGHIỆM 30 LẦN ĐỘC LẬP VÀ TÍNH THỐNG KÊ
# =============================================================================

def run_single_experiment(pois, num_days, run_id, seed):
    """
    Chạy 1 lần thực nghiệm đầy đủ tất cả thuật toán với 1 random seed.
    Trả về dict {algorithm_name: best_fitness}
    """
    # Đặt hạt giống ngẫu nhiên cho lần chạy này
    random.seed(seed)
    np.random.seed(seed)
    
    results = {}
    
    # 1. Hybrid ABC-SCSO
    best_fit, _, _ = Hybrid_ABC_SCSO_Tour(N, T, pois, num_days)
    results['Hybrid_ABC_SCSO'] = best_fit
    
    # 1b. New Hybrids
    best_fit, _, _ = Hybrid_ABC_PSO_Tour(N, T, pois, num_days)
    results['Hybrid_ABC_PSO'] = best_fit

    best_fit, _, _ = Hybrid_SCSO_PSO_Tour(N, T, pois, num_days)
    results['Hybrid_SCSO_PSO'] = best_fit

    best_fit, _, _ = Hybrid_ABC_GA_Tour(N, T, pois, num_days)
    results['Hybrid_ABC_GA'] = best_fit

    best_fit, _, _ = Hybrid_SCSO_GA_Tour(N, T, pois, num_days)
    results['Hybrid_SCSO_GA'] = best_fit

    best_fit, _, _ = Hybrid_PSO_GA_Tour(N, T, pois, num_days)
    results['Hybrid_PSO_GA'] = best_fit
    
    # 2. ABC
    best_fit, _, _ = ABC_Tour(N, T, pois, num_days)
    results['ABC'] = best_fit
    
    # 3. SCSO
    best_fit, _, _ = SCSO_Tour(N, T, pois, num_days)
    results['SCSO'] = best_fit
    
    # 4. PSO
    best_fit, _, _ = PSO_Tour(N, T, pois, num_days)
    results['PSO'] = best_fit
    
    # 5. GA
    best_fit, _, _ = GA_Tour(N, T, pois, num_days)
    results['GA'] = best_fit
    
    # # 6. ACO
    # best_fit, _, _ = ACO_Tour(N, T, pois, num_days)
    # results['ACO'] = best_fit
    
    return results


def run_30_experiments():
    """
    Chạy 30 lần thực nghiệm độc lập và in kết quả thống kê ra terminal.
    """
    print("=" * 70)
    print("THỰC NGHIỆM 30 LẦN ĐỘC LẬP - TỐI ƯU TOUR SINGAPORE")
    print("=" * 70)
    print(f"Tham số: N={N}, T={T}, M={M}, β={BETA}, k={K}")
    print(f"Số lần chạy độc lập: {NUM_RUNS}")
    print("=" * 70)
    
    # Load dữ liệu
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_file = os.path.join(script_dir, 'data_locations', 'singapore_tour_final.json')
    data = load_data(data_file)
    pois = data['POIs']
    num_days = 3
    
    print(f"\nĐã tải {len(pois)} điểm tham quan từ Singapore")
    print(f"Tối ưu tour {num_days} ngày\n")
    
    # Danh sách thuật toán
    algorithm_names = [
        'Hybrid_ABC_SCSO', 
        'Hybrid_ABC_PSO', 
        'Hybrid_SCSO_PSO', 
        'Hybrid_ABC_GA', 
        'Hybrid_SCSO_GA', 
        'Hybrid_PSO_GA', 
        'ABC', 
        'SCSO', 
        'PSO', 
        'GA'
    ]
    
    # Tạo 30 random seeds khác nhau (cố định để tái lặp được)
    base_seed = 42
    seeds = [base_seed + i * 100 for i in range(NUM_RUNS)]
    
    # Dictionary lưu kết quả: {alg_name: [best_fit_run1, best_fit_run2, ...]}
    all_results = {alg: [] for alg in algorithm_names}
    
    # =====================================================================
    # VÒNG LẶP CHÍNH: CHẠY 30 LẦN ĐỘC LẬP
    # =====================================================================
    start_time = datetime.now()
    
    for run in range(NUM_RUNS):
        seed = seeds[run]
        print(f"\n{'─'*60}")
        print(f"  LẦN CHẠY {run + 1}/{NUM_RUNS}  |  Seed = {seed}")
        print(f"{'─'*60}")
        
        run_start = datetime.now()
        
        # Chạy tất cả thuật toán với cùng 1 seed
        run_results = run_single_experiment(pois, num_days, run + 1, seed)
        
        run_elapsed = (datetime.now() - run_start).total_seconds()
        
        # Lưu kết quả
        for alg in algorithm_names:
            all_results[alg].append(run_results[alg])
            
        # In kết quả lần chạy này
        print(f"  Kết quả (thời gian: {run_elapsed:.1f}s):")
        for alg in algorithm_names:
            print(f"    {alg:20s}: {run_results[alg]:.4f}")
    
    total_elapsed = (datetime.now() - start_time).total_seconds()
    
    # =====================================================================
    # TÍNH THỐNG KÊ: MEAN VÀ STD
    # =====================================================================
    print("\n\n" + "=" * 70)
    print("KẾT QUẢ THỐNG KÊ SAU 30 LẦN CHẠY ĐỘC LẬP")
    print("=" * 70)
    
    for alg in algorithm_names:
        values = np.array(all_results[alg])
        mean_val = np.mean(values)
        std_val = np.std(values, ddof=0)  # Population std
        min_val = np.min(values)
        max_val = np.max(values)
        median_val = np.median(values)
        
        print(f"\n  {alg}:")
        print(f"    Mean   = {mean_val:.6f}")
        print(f"    Std    = {std_val:.6f}")
        print(f"    Min    = {min_val:.6f}")
        print(f"    Max    = {max_val:.6f}")
        print(f"    Median = {median_val:.6f}")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    print(f"\nTổng thời gian chạy: {total_elapsed:.1f}s ({total_elapsed/60:.1f} phút)")
    # Lưu kết quả thô của 30 lần chạy vào file CSV
    df_results = pd.DataFrame(all_results)
    csv_dir = os.path.join(script_dir, 'data_converge_tour')
    os.makedirs(csv_dir, exist_ok=True)
    csv_file = os.path.join(csv_dir, 'tour_30runs_results_Singapore.csv')
    df_results.to_csv(csv_file, index=False)
    print(f"\n✓ Đã lưu kết quả 30 lần chạy vào: {csv_file}")
    
    print("\n" + "=" * 70)
    print("HOÀN THÀNH THỰC NGHIỆM 30 LẦN ĐỘC LẬP!")
    print("=" * 70)


# =============================================================================
# 11. CHƯƠNG TRÌNH CHÍNH
# ============================================================================= 

if __name__ == "__main__":
    run_30_experiments()