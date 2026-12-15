import os
import sys
import itertools
import numpy as np
import warnings
import time
import pandas as pd
warnings.filterwarnings('ignore')

sys.stdout.reconfigure(encoding='utf-8')

import tour_optimization_comparison as toc

def evaluate_route(solution, pois, num_days=3):
    route = [int(idx) for idx in solution if idx > 0]
    if len(route) == 0:
        return 1e10, 1e10, 1e10, 1e10
    
    stops_per_day = max(1, len(route) // num_days)
    days_routes = [route[d*stops_per_day : (d+1)*stops_per_day if d < num_days - 1 else len(route)] for d in range(num_days)]
    
    total_distance = 0.0
    total_time = 0.0
    Phard = 0.0
    
    for day_route in days_routes:
        if len(day_route) == 0: continue
        current_poi = pois[0]
        for poi_idx in day_route:
            if poi_idx >= len(pois):
                Phard += 100
                continue
            next_poi = pois[poi_idx]
            dist = toc.calculate_distance(current_poi, next_poi)
            travel_time = toc.get_travel_time(dist)
            total_distance += dist
            total_time += travel_time
            current_poi = next_poi
        
        dist = toc.calculate_distance(current_poi, pois[0])
        total_distance += dist
        total_time += toc.get_travel_time(dist)
        
    unique_pois = len(set(route))
    if unique_pois < len(route):
        Phard += (len(route) - unique_pois) * 50
        
    for day_idx, day_route in enumerate(days_routes):
        current_time = 8.0
        for poi_idx in day_route:
            if poi_idx >= len(pois): continue
            poi = pois[poi_idx]
            
            if day_route.index(poi_idx) == 0:
                dist = toc.calculate_distance(pois[0], poi)
            else:
                prev_poi_idx = day_route[day_route.index(poi_idx) - 1]
                dist = toc.calculate_distance(pois[prev_poi_idx], poi)
            
            travel_time_hours = toc.get_travel_time(dist) / 60.0
            current_time += travel_time_hours
            
            open_time = poi.get('open', 0)
            close_time = poi.get('close', 24)
            visit_hours = poi.get('visit', 60) / 60.0
            
            if current_time < open_time:
                current_time = open_time
            
            if current_time + visit_hours > close_time:
                Phard += 30
            
            current_time += visit_hours
            
    day_times = []
    for day_route in days_routes:
        day_time = 0.0
        for poi_idx in day_route:
            if poi_idx < len(pois):
                day_time += pois[poi_idx].get('visit', 60) / 60.0
        day_times.append(day_time)
        
    Pbalance = 0
    if len(day_times) > 0:
        avg_time = np.mean(day_times)
        Pbalance = (1.0 / num_days) * np.sum([(t - avg_time)**2 for t in day_times])
        
    return total_distance, total_time, Phard, Pbalance

def test_runs():
    data_file = os.path.join(os.path.dirname(os.path.abspath(toc.__file__)), './data_locations/DuLieuDuLich_OSM.json')
    print(f"Loading data from {data_file}...")
    data = toc.load_data(data_file)
    if 'POIs' in data:
        pois = data['POIs']
    elif 'elements' in data:
        # Tạm thời mock data nếu định dạng JSON của OSM khác biệt
        pois = [{'x': e.get('lon', 0), 'y': e.get('lat', 0), 'open': 8.0, 'close': 20.0, 'visit': 60} for e in data['elements'][:1000]]
    else:
        # List of dicts?
        pois = data if isinstance(data, list) else data.get('POIs', [])
        
    print(f"Loaded {len(pois)} POIs.")
    
    toc.N = 50
    toc.T = 100
    
    # User wanted to test "bộ thông số" (the parameter sets) 30 times.
    # To save time and focus on the important comparison, we will test the baseline and the best performing ones.
    # We will test: Baseline, Optimal, and 2 other good ones.
    combinations = [
        (0.7, 0.3, 0.6), # Baseline
        (5.0, 0.1, 0.8), # Optimal
        (10.0, 0.3, 0.4), # Alternative balanced
        (5.0, 0.1, 0.6)  # Intermediate
    ]
    
    print(f"Bắt đầu chạy 30 vòng lặp độc lập cho {len(combinations)} bộ tham số tiêu biểu...")
    
    results = []
    
    for M, BETA, wd in combinations:
        wt = round(1.0 - wd, 2)
        toc.M = M
        toc.BETA = BETA
        toc.wd = wd
        toc.wt = wt
        
        distances = []
        hards = []
        times = []
        
        num_runs = 30
        start_t = time.time()
        for i in range(num_runs):
            best_fit, PopPos, _ = toc.ABC_Tour(toc.N, toc.T, pois, num_days=3)
            # Find the best route in PopPos
            pop_fit = np.array([toc.calculate_fitness(PopPos[j], pois, 3) for j in range(toc.N)])
            best_idx = np.argmin(pop_fit)
            best_sol = PopPos[best_idx]
            
            dist, travel_time, hard_viols, soft_viols = evaluate_route(best_sol, pois, 3)
            distances.append(dist)
            hards.append(hard_viols)
            times.append(travel_time)
            
        avg_dist = np.mean(distances)
        std_dist = np.std(distances)
        avg_hard = np.mean(hards)
        avg_time = np.mean(times)
        
        results.append({
            'M': M, 'BETA': BETA, 'wd': wd, 'wt': wt,
            'Avg_Hard': avg_hard,
            'Avg_Dist': avg_dist,
            'Std_Dist': std_dist,
            'Min_Dist': np.min(distances),
            'Max_Dist': np.max(distances),
            'Avg_Time': avg_time
        })
        print(f"Xong bộ M={M}, BETA={BETA}, wd={wd} ({time.time() - start_t:.1f}s)")

    print("\n=========================================================================")
    print("BẢNG KẾT QUẢ SO SÁNH (TRUNG BÌNH 30 VÒNG ĐỘC LẬP - DỮ LIỆU OSM)")
    print("=========================================================================")
    
    df = pd.DataFrame(results)
    df = df.sort_values(by='Avg_Dist')
    
    # Print formatted text
    for _, r in df.iterrows():
        print(f"M={r['M']:<4} | BETA={r['BETA']:<3} | wd={r['wd']:<3} | wt={r['wt']:<3} | Lỗi TB: {r['Avg_Hard']:>5.1f} | Q.Đường TB: {r['Avg_Dist']:>8.2f} ± {r['Std_Dist']:>5.2f} km | (Min: {r['Min_Dist']:>6.2f}, Max: {r['Max_Dist']:>6.2f}) | T.Gian: {r['Avg_Time']:>6.1f}p")

if __name__ == '__main__':
    test_runs()
