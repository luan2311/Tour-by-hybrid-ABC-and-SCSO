import os
import sys
import time
import random
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, List, Tuple

sys.stdout.reconfigure(encoding='utf-8')

# Import core algorithms and parameters from tour_optimization_comparison
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tour_optimization_comparison as toc

# =============================================================================
# CẤU HÌNH THỰC NGHIỆM 30 LẦN CHẠY
# =============================================================================
N = toc.N                   # Số cá thể (50)
T = toc.T                   # Số vòng lặp (100)
M = toc.M                   # Trọng số phạt ràng buộc cứng (7.6520)
BETA = toc.BETA             # Trọng số phạt ràng buộc mềm (0.0863)
wd = toc.wd                 # Trọng số quãng đường (0.7000)
wt = toc.wt                 # Trọng số thời gian (0.3000)
K = toc.K                   # Chu kỳ Elitist Migration (4)
num_days = 3
NUM_RUNS = 30               # Số lần chạy độc lập

DEFAULT_DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 'data_locations', 'vietnam_tour_final.json')
DATASET_TAG = 'vietnam_tour_final'

ALGORITHM_FUNCS = {
    'Hybrid_ABC_SCSO': toc.Hybrid_ABC_SCSO_Tour,
    'Hybrid_ABC_PSO':  toc.Hybrid_ABC_PSO_Tour,
    'Hybrid_SCSO_PSO': toc.Hybrid_SCSO_PSO_Tour,
    'Hybrid_ABC_GA':   toc.Hybrid_ABC_GA_Tour,
    'Hybrid_SCSO_GA':  toc.Hybrid_SCSO_GA_Tour,
    'Hybrid_PSO_GA':   toc.Hybrid_PSO_GA_Tour,
    'ABC':             toc.ABC_Tour,
    'SCSO':            toc.SCSO_Tour,
    'PSO':             toc.PSO_Tour,
    'GA':              toc.GA_Tour
}

def run_single_run(pois: List[Dict], run_idx: int, seed: int) -> Tuple[Dict[str, float], Dict[str, float]]:
    """Chạy 1 lần thực nghiệm cho tất cả 10 thuật toán với cùng random seed"""
    fitness_results = {}
    time_results = {}
    
    for alg_name, alg_fn in ALGORITHM_FUNCS.items():
        np.random.seed(seed)
        random.seed(seed)
        
        t0 = time.time()
        best_fit, _, _ = alg_fn(N, T, pois, num_days)
        elapsed = time.time() - t0
        
        fitness_results[alg_name] = float(best_fit)
        time_results[alg_name] = float(elapsed)
        
    return fitness_results, time_results

def run_30_experiments(data_file: str = DEFAULT_DATA_PATH, tag: str = DATASET_TAG, total_runs: int = NUM_RUNS):
    """
    Chạy 30 lần thực nghiệm độc lập và lưu kết quả lũy tiến (incremental) vào file CSV
    """
    print("=" * 72)
    print(f"THỰC NGHIỆM {total_runs} LẦN ĐỘC LẬP - BỘ DỮ LIỆU {tag.upper()}")
    print("=" * 72)
    print(f"Dữ liệu nguồn : {data_file}")
    print(f"Tham số       : N={N}, T={T}, M={M:.4f}, β={BETA:.4f}, wd={wd:.4f}, wt={wt:.4f}, k={K}")
    print(f"Số lần chạy   : {total_runs}")
    print("=" * 72)
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data = toc.load_data(data_file)
    pois = data['POIs']
    
    print(f"\nĐã tải {len(pois)} điểm tham quan.")
    print(f"Tối ưu tour {num_days} ngày (MAX_STOPS_PER_DAY={toc.MAX_STOPS_PER_DAY}).\n")
    
    csv_dir = os.path.join(script_dir, 'data_converge_tour')
    os.makedirs(csv_dir, exist_ok=True)
    res_csv = os.path.join(csv_dir, f'tour_30runs_results_{tag}.csv')
    time_csv = os.path.join(csv_dir, f'tour_30runs_execution_times_{tag}.csv')
    
    # 30 random seeds cố định để đảm bảo tính tái lập khoa học
    base_seed = 42
    seeds = [base_seed + i * 100 for i in range(total_runs)]
    
    all_fitness = {alg: [] for alg in ALGORITHM_FUNCS.keys()}
    all_times = {alg: [] for alg in ALGORITHM_FUNCS.keys()}
    
    start_total = time.time()
    
    for run in range(total_runs):
        seed = seeds[run]
        print(f"\n{'─'*65}")
        print(f"  LẦN CHẠY {run + 1}/{total_runs}  |  Seed = {seed}")
        print(f"{'─'*65}")
        
        t_run_start = time.time()
        run_fits, run_times = run_single_run(pois, run + 1, seed)
        t_run_elapsed = time.time() - t_run_start
        
        for alg in ALGORITHM_FUNCS.keys():
            all_fitness[alg].append(run_fits[alg])
            all_times[alg].append(run_times[alg])
            
        # In tóm tắt kết quả lần chạy này
        best_alg = min(run_fits, key=run_fits.get)
        print(f"  Hoàn tất ({t_run_elapsed:.1f}s) | Best: {best_alg} ({run_fits[best_alg]:.2f})")
        print(f"    Hybrid_ABC_SCSO: {run_fits['Hybrid_ABC_SCSO']:<10.2f} | SCSO: {run_fits['SCSO']:<10.2f} | GA: {run_fits['GA']:<10.2f} | ABC: {run_fits['ABC']:<10.2f}")
        
        # Lưu lũy tiến ngay sau mỗi lần chạy (Incremental Save)
        pd.DataFrame(all_fitness).to_csv(res_csv, index=False, encoding='utf-8-sig')
        pd.DataFrame(all_times).to_csv(time_csv, index=False, encoding='utf-8-sig')
        if tag == 'vietnam_tour_final':
            pd.DataFrame(all_fitness).to_csv(os.path.join(csv_dir, 'tour_30runs_results_Q1_TPHCM.csv'), index=False, encoding='utf-8-sig')
            pd.DataFrame(all_times).to_csv(os.path.join(csv_dir, 'tour_30runs_execution_times_Q1_TPHCM.csv'), index=False, encoding='utf-8-sig')
        sys.stdout.flush()
        
    total_time = time.time() - start_total
    
    # In báo cáo thống kê
    print("\n\n" + "=" * 72)
    print(f"KẾT QUẢ THỐNG KÊ SAU {total_runs} LẦN CHẠY ĐỘC LẬP ({tag})")
    print("=" * 72)
    
    summary_rows = []
    for alg in ALGORITHM_FUNCS.keys():
        vals = np.array(all_fitness[alg])
        row = {
            'Algorithm': alg,
            'Mean': float(np.mean(vals)),
            'Std': float(np.std(vals, ddof=0)),
            'Min': float(np.min(vals)),
            'Max': float(np.max(vals)),
            'Median': float(np.median(vals)),
            'Avg_Time_s': float(np.mean(all_times[alg]))
        }
        summary_rows.append(row)
        
    df_summary = pd.DataFrame(summary_rows).sort_values(by='Mean')
    print(df_summary.to_string(index=False, justify='left'))
    
    print(f"\nTổng thời gian hoàn thành: {total_time:.1f}s ({total_time/60:.1f} phút)")
    print(f"✓ Đã lưu bảng kết quả fitness : {res_csv}")
    print(f"✓ Đã lưu bảng thời gian thực thi: {time_csv}")
    print("=" * 72)
    return df_summary

if __name__ == '__main__':
    script_dir = os.path.dirname(os.path.abspath(__file__))
    runs = 30
    data_path = os.path.join(script_dir, 'data_locations', 'vietnam_tour_final.json')
    tag = 'vietnam_tour_final'
    
    for arg in sys.argv[1:]:
        if arg.endswith('.json') or arg.endswith('.csv'):
            data_path = arg
            base = os.path.splitext(os.path.basename(arg))[0]
            tag = 'vietnam_tour_final' if 'vietnam_tour_final' in base else ('all_tourist_attractions' if 'diem_du_lich' in base else base)
        elif arg.isdigit():
            runs = int(arg)
        elif not arg.startswith('-'):
            tag = arg
            
    run_30_experiments(data_file=data_path, tag=tag, total_runs=runs)
