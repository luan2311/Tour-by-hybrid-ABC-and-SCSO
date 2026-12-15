import os
import sys
import itertools
import numpy as np
import warnings
warnings.filterwarnings('ignore')

sys.stdout.reconfigure(encoding='utf-8')
warnings.filterwarnings('ignore')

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
            
            open_time = poi['open']
            close_time = poi['close']
            visit_hours = poi['visit'] / 60.0
            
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
                day_time += pois[poi_idx]['visit'] / 60.0
        day_times.append(day_time)
        
    Pbalance = 0
    if len(day_times) > 0:
        avg_time = np.mean(day_times)
        Pbalance = (1.0 / num_days) * np.sum([(t - avg_time)**2 for t in day_times])
        
    return total_distance, total_time, Phard, Pbalance

def tune_hyperparameters():
    data_file = os.path.join(os.path.dirname(os.path.abspath(toc.__file__)), './data_locations/singapore_tour_final.json')
    data = toc.load_data(data_file)
    pois = data['POIs']
    
    # Sử dụng cấu hình tiêu chuẩn N=50, T=100
    toc.N = 50
    toc.T = 100
    
    # Thử nghiệm với các M: Cũ (0.7), và các M cao hơn (5.0, 10.0) để ép ràng buộc cứng
    M_values = [0.7, 5.0, 10.0]
    BETA_values = [0.1, 0.3]
    wd_values = [0.4, 0.6, 0.8]
    
    combinations = list(itertools.product(M_values, BETA_values, wd_values))
    print(f"Tổng số tổ hợp: {len(combinations)}")
    
    results = []
    baseline = None
    
    for M, BETA, wd in combinations:
        wt = round(1.0 - wd, 2)
        toc.M = M
        toc.BETA = BETA
        toc.wd = wd
        toc.wt = wt
        
        avg_distance = 0
        avg_hard = 0
        avg_time = 0
        
        num_runs = 2
        for _ in range(num_runs):
            best_fit, PopPos, _ = toc.ABC_Tour(toc.N, toc.T, pois, num_days=3)
            # Find the best route in PopPos
            pop_fit = np.array([toc.calculate_fitness(PopPos[i], pois, 3) for i in range(toc.N)])
            best_idx = np.argmin(pop_fit)
            best_sol = PopPos[best_idx]
            
            dist, time, hard_viols, soft_viols = evaluate_route(best_sol, pois, 3)
            avg_distance += dist
            avg_hard += hard_viols
            avg_time += time
            
        results.append({
            'M': M, 'BETA': BETA, 'wd': wd, 'wt': wt,
            'avg_hard': avg_hard / num_runs,
            'avg_distance': avg_distance / num_runs,
            'avg_time': avg_time / num_runs
        })
        
        # Lưu lại kết quả của tham số mặc định hiện tại để so sánh
        if M == 0.7 and BETA == 0.3 and wd == 0.6:
            baseline = results[-1]
            
        print(f"M={M}, BETA={BETA}, wd={wd} -> Vi Phạm: {avg_hard/num_runs:.1f}, Q.Đường: {avg_distance/num_runs:.2f}km, T.Gian: {avg_time/num_runs:.1f}p")

    print("\n" + "="*40)
    print("KẾT QUẢ SO SÁNH TỐI ƯU")
    print("="*40)
    print(f"Tham số hiện tại (M=0.7, BETA=0.3, wd=0.6):")
    if baseline:
        print(f" - Số lần vi phạm ràng buộc cứng (TB): {baseline['avg_hard']:.1f}")
        print(f" - Quãng đường di chuyển (TB): {baseline['avg_distance']:.2f} km")
    
    valid_results = [r for r in results if r['avg_hard'] == 0]
    
    print("\nTham số TỐI ƯU TÌM ĐƯỢC (ưu tiên 0 vi phạm, sau đó xét quãng đường):")
    if valid_results:
        best_params = sorted(valid_results, key=lambda x: x['avg_distance'])[0]
        print(f" - M={best_params['M']}, BETA={best_params['BETA']}, wd={best_params['wd']}, wt={best_params['wt']}")
        print(f" - Số lần vi phạm ràng buộc cứng (TB): {best_params['avg_hard']:.1f}")
        print(f" - Quãng đường di chuyển (TB): {best_params['avg_distance']:.2f} km")
    else:
        print(" Rất tiếc, với N=20 và T=30, không có bộ nào hoàn toàn 0 vi phạm.")
        best_params = sorted(results, key=lambda x: (x['avg_hard'], x['avg_distance']))[0]
        print(f" - Bộ ít vi phạm nhất: M={best_params['M']}, BETA={best_params['BETA']}, wd={best_params['wd']}")
        print(f" - Số lần vi phạm ràng buộc cứng (TB): {best_params['avg_hard']:.1f}")
        print(f" - Quãng đường di chuyển (TB): {best_params['avg_distance']:.2f} km")

if __name__ == '__main__':
    tune_hyperparameters()
