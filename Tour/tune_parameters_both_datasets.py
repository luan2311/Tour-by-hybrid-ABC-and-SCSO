import os
import sys
import time
import random
import itertools
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

# Import modules from tour_optimization_comparison
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tour_optimization_comparison as toc

def evaluate_solution(solution: np.ndarray, pois: list, num_days: int = 3):
    """Đánh giá chi tiết chất lượng thực tế của nghiệm (không phụ thuộc trọng số phạt)"""
    route = [int(idx) for idx in solution if idx > 0]
    if len(route) == 0:
        return 1e10, 1e10, 999, 1e10
    
    stops_per_day = max(1, len(route) // num_days)
    days_routes = [route[d * stops_per_day : (d + 1) * stops_per_day if d < num_days - 1 else len(route)] for d in range(num_days)]
    
    total_distance = 0.0
    total_time = 0.0
    viol_count = 0
    Phard = 0.0
    
    for day_route in days_routes:
        if len(day_route) == 0:
            continue
        current_poi = pois[0]
        for poi_idx in day_route:
            if poi_idx >= len(pois):
                viol_count += 1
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
        dup_count = len(route) - unique_pois
        viol_count += dup_count
        Phard += dup_count * 50.0
        
    for day_route in days_routes:
        current_time = 8.0
        for i, poi_idx in enumerate(day_route):
            if poi_idx >= len(pois):
                continue
            poi = pois[poi_idx]
            if i == 0:
                dist = toc.calculate_distance(pois[0], poi)
            else:
                prev_poi = pois[day_route[i - 1]]
                dist = toc.calculate_distance(prev_poi, poi)
                
            travel_hours = toc.get_travel_time(dist) / 60.0
            current_time += travel_hours
            
            open_time = poi.get('open', 8.0)
            close_time = poi.get('close', 20.0)
            visit_hours = poi.get('visit', 60.0) / 60.0
            
            if current_time < open_time:
                total_time += (open_time - current_time) * 60.0
                current_time = open_time
                
            if current_time + visit_hours > close_time:
                viol_count += 1
                Phard += 30.0
                
            current_time += visit_hours
            
    day_times = []
    for day_route in days_routes:
        d_time = sum(pois[p].get('visit', 60.0) / 60.0 for p in day_route if p < len(pois))
        day_times.append(d_time)
        
    p_balance = 0.0
    if len(day_times) > 0:
        avg_t = np.mean(day_times)
        p_balance = float((1.0 / num_days) * np.sum([(t - avg_t) ** 2 for t in day_times]))
        
    return total_distance, total_time, viol_count, p_balance

def evaluate_params(M, BETA, wd, k_val, pois_csv, pois_json, num_runs=2):
    """Chạy thử nghiệm bộ tham số trên cả 2 dataset và tính điểm tổng hợp"""
    wt = round(1.0 - wd, 4)
    toc.M = M
    toc.BETA = BETA
    toc.wd = wd
    toc.wt = wt
    toc.K = int(k_val)
    
    # 1. Dataset CSV (Toàn quốc - 1,755 POIs)
    csv_dists, csv_times, csv_viols, csv_fits = [], [], [], []
    for _ in range(num_runs):
        fit, sol, _ = toc.Hybrid_ABC_SCSO_Tour(toc.N, toc.T, pois_csv, 3, k=int(k_val))
        dist, t_time, viols, bal = evaluate_solution(sol, pois_csv, 3)
        csv_dists.append(dist)
        csv_times.append(t_time)
        csv_viols.append(viols)
        csv_fits.append(fit)
        
    # 2. Dataset JSON (Quận 1 TPHCM - 275 POIs)
    json_dists, json_times, json_viols, json_fits = [], [], [], []
    for _ in range(num_runs):
        fit, sol, _ = toc.Hybrid_ABC_SCSO_Tour(toc.N, toc.T, pois_json, 3, k=int(k_val))
        dist, t_time, viols, bal = evaluate_solution(sol, pois_json, 3)
        json_dists.append(dist)
        json_times.append(t_time)
        json_viols.append(viols)
        json_fits.append(fit)
        
    m_csv_dist = np.mean(csv_dists)
    m_csv_time = np.mean(csv_times)
    m_csv_viols = np.mean(csv_viols)
    m_csv_fit = np.mean(csv_fits)
    
    m_json_dist = np.mean(json_dists)
    m_json_time = np.mean(json_times)
    m_json_viols = np.mean(json_viols)
    m_json_fit = np.mean(json_fits)
    
    # Chuẩn hóa để kết hợp công bằng giữa 2 dataset:
    # JSON: D_ref = 20km, T_ref = 600m
    # CSV:  D_ref = 2500km, T_ref = 4000m
    score_json = (m_json_dist / 20.0) + (m_json_time / 600.0) + 100.0 * m_json_viols
    score_csv = (m_csv_dist / 2500.0) + (m_csv_time / 4000.0) + 100.0 * m_csv_viols
    combined_score = 0.5 * score_json + 0.5 * score_csv
    
    return {
        'M': M,
        'BETA': BETA,
        'wd': wd,
        'wt': wt,
        'K': int(k_val),
        'combined_score': combined_score,
        'csv_dist': m_csv_dist,
        'csv_time': m_csv_time,
        'csv_viols': m_csv_viols,
        'csv_fit': m_csv_fit,
        'json_dist': m_json_dist,
        'json_time': m_json_time,
        'json_viols': m_json_viols,
        'json_fit': m_json_fit
    }

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_csv = os.path.join(script_dir, 'data_locations', 'data_VN_clean', 'data', 'diem_du_lich_schema_nhom.csv')
    data_json = os.path.join(script_dir, 'data_locations', 'vietnam_tour_final.json')
    
    print("="*75)
    print("TỐI ƯU HÓA BỘ THAM SỐ CHO HYBRID_ABC_SCSO TRÊN CẢ 2 BỘ DỮ LIỆU")
    print("="*75)
    print(f"1. Dataset CSV : {os.path.basename(data_csv)}")
    print(f"2. Dataset JSON: {os.path.basename(data_json)}")
    print("="*75)
    
    pois_csv = toc.load_data(data_csv)['POIs']
    pois_json = toc.load_data(data_json)['POIs']
    print(f"Loaded: CSV={len(pois_csv)} POIs, JSON={len(pois_json)} POIs\n")
    
    # Đánh giá bộ tham số Baseline hiện tại
    baseline_M = 8.2850
    baseline_BETA = 0.0795
    baseline_wd = 0.6565
    baseline_K = 5
    print(f"Đang đánh giá Baseline (M={baseline_M}, BETA={baseline_BETA}, wd={baseline_wd}, K={baseline_K})...")
    baseline_res = evaluate_params(baseline_M, baseline_BETA, baseline_wd, baseline_K, pois_csv, pois_json, num_runs=3)
    print(f"-> Baseline Combined Score: {baseline_res['combined_score']:.4f}")
    print(f"   CSV : viols={baseline_res['csv_viols']:.1f}, dist={baseline_res['csv_dist']:.1f}km, fit={baseline_res['csv_fit']:.2f}")
    print(f"   JSON: viols={baseline_res['json_viols']:.1f}, dist={baseline_res['json_dist']:.2f}km, fit={baseline_res['json_fit']:.2f}\n")
    
    # Giai đoạn 1: Khảo sát thông minh (Smart Latin/Grid Sampling)
    M_candidates = [6.2500, 8.2850, 10.5000, 13.2500]
    BETA_candidates = [0.0385, 0.0795, 0.1250]
    wd_candidates = [0.5525, 0.6565, 0.7450]
    K_candidates = [4, 5, 6]
    
    # Tạo danh sách các tổ hợp đại diện (Orthogonal / Selected Representative Samples)
    grid_all = list(itertools.product(M_candidates, BETA_candidates, wd_candidates, K_candidates))
    # Chọn ~24 tổ hợp đa dạng bao phủ không gian tìm kiếm
    random.seed(42)
    selected_grid = [grid_all[i] for i in range(0, len(grid_all), max(1, len(grid_all) // 24))]
    # Đảm bảo có cấu hình baseline
    if (8.2850, 0.0795, 0.6565, 5) not in selected_grid:
        selected_grid.append((8.2850, 0.0795, 0.6565, 5))
        
    print(f"Giai đoạn 1: Khảo sát {len(selected_grid)} tổ hợp thông số đại diện...")
    
    grid_results = []
    start_time = time.time()
    for idx, (m_val, b_val, wd_val, k_val) in enumerate(selected_grid, 1):
        res = evaluate_params(m_val, b_val, wd_val, k_val, pois_csv, pois_json, num_runs=1)
        grid_results.append(res)
        print(f" [{idx:02d}/{len(selected_grid):02d}] M={m_val:.4f}, B={b_val:.4f}, wd={wd_val:.4f}, K={k_val} "
              f"-> Score={res['combined_score']:.4f} (CSV viols={res['csv_viols']:.0f}, dist={res['csv_dist']:.0f}km | JSON viols={res['json_viols']:.0f}, dist={res['json_dist']:.1f}km)")
              
    grid_results.sort(key=lambda x: x['combined_score'])
    top_candidate = grid_results[0]
    print("\nTop 3 cấu hình từ Giai đoạn 1:")
    for i in range(min(3, len(grid_results))):
        c = grid_results[i]
        print(f" Top {i+1}: M={c['M']:.4f}, BETA={c['BETA']:.4f}, wd={c['wd']:.4f}, K={c['K']} -> Score={c['combined_score']:.4f}")
        
    # Giai đoạn 2: Tinh chỉnh cục bộ (Fine Tuning 4 số thập phân)
    print("\nGiai đoạn 2: Tinh chỉnh cục bộ 4 chữ số thập phân xung quanh Top cấu hình...")
    best_M = top_candidate['M']
    best_BETA = top_candidate['BETA']
    best_wd = top_candidate['wd']
    best_K = top_candidate['K']
    
    fine_candidates = []
    # Sinh các bước dao động nhỏ
    dM_list = [-0.6250, -0.2185, 0.0000, 0.2845, 0.6420]
    dBETA_list = [-0.0185, -0.0055, 0.0000, 0.0068, 0.0175]
    dwd_list = [-0.0385, -0.0125, 0.0000, 0.0145, 0.0365]
    
    for dm, db, dwd in itertools.product(dM_list, dBETA_list, dwd_list):
        m_fine = round(max(3.0, best_M + dm), 4)
        b_fine = round(max(0.005, best_BETA + db), 4)
        wd_fine = round(min(0.95, max(0.20, best_wd + dwd)), 4)
        fine_candidates.append((m_fine, b_fine, wd_fine, best_K))
        
    # Lấy mẫu các tổ hợp tinh chỉnh hứa hẹn nhất
    fine_candidates = list(set(fine_candidates))
    # Sắp xếp và chọn ~15 tổ hợp đa dạng
    random.shuffle(fine_candidates)
    fine_candidates = fine_candidates[:15]
    # Đảm bảo có ứng viên gốc
    if (best_M, best_BETA, best_wd, best_K) not in fine_candidates:
        fine_candidates.append((best_M, best_BETA, best_wd, best_K))
        
    fine_results = []
    for idx, (m_f, b_f, wd_f, k_f) in enumerate(fine_candidates, 1):
        res = evaluate_params(m_f, b_f, wd_f, k_f, pois_csv, pois_json, num_runs=2)
        fine_results.append(res)
        print(f" [Fine {idx:02d}/{len(fine_candidates):02d}] M={m_f:.4f}, BETA={b_f:.4f}, wd={wd_f:.4f}, wt={res['wt']:.4f}, K={k_f} -> Score={res['combined_score']:.4f}")
        
    fine_results.sort(key=lambda x: x['combined_score'])
    optimal = fine_results[0]
    
    # Giai đoạn 3: Kiểm chứng thống kê (Verification Run với 5 runs)
    print("\n" + "="*75)
    print("GIAI ĐOẠN 3: KIỂM CHỨNG THỐNG KÊ (5 LẦN CHẠY ĐỘC LẬP)")
    print("="*75)
    print(f"Bộ tham số tối ưu đề xuất:")
    print(f"  M    = {optimal['M']:.4f}")
    print(f"  BETA = {optimal['BETA']:.4f}")
    print(f"  wd   = {optimal['wd']:.4f}")
    print(f"  wt   = {optimal['wt']:.4f}  (wd + wt = 1.0000)")
    print(f"  K    = {optimal['K']}")
    print("="*75)
    
    verif_res = evaluate_params(optimal['M'], optimal['BETA'], optimal['wd'], optimal['K'], pois_csv, pois_json, num_runs=5)
    
    print("\nKẾT QUẢ ĐỐI SÁNH VỚI BASELINE (5 RUNS):")
    print(f"-> Combined Score: Baseline = {baseline_res['combined_score']:.4f}  VS  Tối Ưu = {verif_res['combined_score']:.4f}")
    print(f"-> Dataset CSV (1,755 POIs):")
    print(f"   Baseline: Viols={baseline_res['csv_viols']:.1f}, Dist={baseline_res['csv_dist']:.1f}km, Fit={baseline_res['csv_fit']:.2f}")
    print(f"   Tối Ưu  : Viols={verif_res['csv_viols']:.1f}, Dist={verif_res['csv_dist']:.1f}km, Fit={verif_res['csv_fit']:.2f}")
    print(f"-> Dataset JSON (275 POIs - Q1_TPHCM):")
    print(f"   Baseline: Viols={baseline_res['json_viols']:.1f}, Dist={baseline_res['json_dist']:.2f}km, Fit={baseline_res['json_fit']:.2f}")
    print(f"   Tối Ưu  : Viols={verif_res['json_viols']:.1f}, Dist={verif_res['json_dist']:.2f}km, Fit={verif_res['json_fit']:.2f}")
    
    # Lưu kết quả tuning vào file CSV
    out_csv = os.path.join(script_dir, 'data_converge_tour', 'tuning_hybrid_abc_scso_both_datasets.csv')
    df_out = pd.DataFrame(fine_results + grid_results)
    df_out.to_csv(out_csv, index=False)
    print(f"\n✓ Đã lưu toàn bộ lịch sử tuning vào: {out_csv}")
    print(f"Tổng thời gian: {time.time() - start_time:.1f} giây")

if __name__ == '__main__':
    main()
