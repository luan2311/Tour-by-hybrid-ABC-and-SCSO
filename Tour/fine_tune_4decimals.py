import sys
sys.stdout.reconfigure(encoding='utf-8')
import os, time, random, json
import numpy as np
import pandas as pd

sys.path.insert(0, r'Tour')
import tour_optimization_comparison as toc
from tune_continuous_hybrid import run_hybrid_continuous

data_csv_path = os.path.join(r'Tour', 'data_locations', 'data_VN_clean', 'data', 'diem_du_lich_schema_nhom.csv')
data_json_path = os.path.join(r'Tour', 'data_locations', 'vietnam_tour_final.json')

pois_csv = toc.load_data(data_csv_path)['POIs']
pois_json = toc.load_data(data_json_path)['POIs']

# Fine 4-decimal configurations around the sweet spot:
fine_candidates = [
    # Top baseline
    {'name': 'F_7000_8285', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.7000, 'wt': 0.3000, 'k': 5, 'S_M': 2.0000, 'limit': 18, 'num_local': 12},
    # M fine tuning
    {'name': 'F_M7.6520',   'M': 7.6520, 'BETA': 0.0863, 'wd': 0.7000, 'wt': 0.3000, 'k': 5, 'S_M': 2.0000, 'limit': 18, 'num_local': 12},
    {'name': 'F_M7.8450',   'M': 7.8450, 'BETA': 0.0925, 'wd': 0.7050, 'wt': 0.2950, 'k': 5, 'S_M': 2.0000, 'limit': 18, 'num_local': 12},
    {'name': 'F_M8.0500',   'M': 8.0500, 'BETA': 0.0980, 'wd': 0.7100, 'wt': 0.2900, 'k': 5, 'S_M': 2.0000, 'limit': 18, 'num_local': 12},
    # wd fine tuning
    {'name': 'F_wd0.7125',  'M': 7.8450, 'BETA': 0.0925, 'wd': 0.7125, 'wt': 0.2875, 'k': 5, 'S_M': 2.0000, 'limit': 18, 'num_local': 12},
    {'name': 'F_wd0.6950',  'M': 7.8450, 'BETA': 0.0925, 'wd': 0.6950, 'wt': 0.3050, 'k': 5, 'S_M': 2.0000, 'limit': 18, 'num_local': 12},
    {'name': 'F_wd0.6880',  'M': 7.6520, 'BETA': 0.0950, 'wd': 0.6880, 'wt': 0.3120, 'k': 5, 'S_M': 2.0000, 'limit': 18, 'num_local': 12},
    # Beta fine tuning
    {'name': 'F_beta0.0985', 'M': 7.8450, 'BETA': 0.0985, 'wd': 0.7050, 'wt': 0.2950, 'k': 5, 'S_M': 2.0000, 'limit': 18, 'num_local': 12},
    {'name': 'F_beta0.1042', 'M': 7.8450, 'BETA': 0.1042, 'wd': 0.7050, 'wt': 0.2950, 'k': 5, 'S_M': 2.0000, 'limit': 18, 'num_local': 12},
    # S_M fine tuning
    {'name': 'F_SM1.9850',   'M': 7.8450, 'BETA': 0.0925, 'wd': 0.7050, 'wt': 0.2950, 'k': 5, 'S_M': 1.9850, 'limit': 18, 'num_local': 12},
    {'name': 'F_SM2.0150',   'M': 7.8450, 'BETA': 0.0925, 'wd': 0.7050, 'wt': 0.2950, 'k': 5, 'S_M': 2.0150, 'limit': 18, 'num_local': 12},
    # High synergy balanced
    {'name': 'F_OPTIMAL_A', 'M': 7.8250, 'BETA': 0.0945, 'wd': 0.7085, 'wt': 0.2915, 'k': 5, 'S_M': 2.0000, 'limit': 18, 'num_local': 12},
]

print(f"Starting Fine 4-Decimal Tuning on {len(fine_candidates)} configurations over 4 seeds each...")
seeds = [21, 42, 100, 777]
results = []

for idx, c in enumerate(fine_candidates):
    t0 = time.time()
    j_fits, j_dists, j_viols = [], [], []
    c_fits, c_dists, c_viols = [], [], []
    
    for s in seeds:
        res_j = run_hybrid_continuous(pois_json, M=c['M'], BETA=c['BETA'], wd=c['wd'], wt=c['wt'], k=c['k'], S_M=c['S_M'], limit=c['limit'], num_local=c['num_local'], seed=s)
        j_fits.append(res_j['fitness'])
        j_dists.append(res_j['distance'])
        j_viols.append(res_j['violations'])
        
        res_c = run_hybrid_continuous(pois_csv, M=c['M'], BETA=c['BETA'], wd=c['wd'], wt=c['wt'], k=c['k'], S_M=c['S_M'], limit=c['limit'], num_local=c['num_local'], seed=s)
        c_fits.append(res_c['fitness'])
        c_dists.append(res_c['distance'])
        c_viols.append(res_c['violations'])
        
    avg_jf, avg_jd, avg_jv = np.mean(j_fits), np.mean(j_dists), np.mean(j_viols)
    avg_cf, avg_cd, avg_cv = np.mean(c_fits), np.mean(c_dists), np.mean(c_viols)
    score = (avg_jf * 10.0) + (avg_cf / 50.0) + (avg_cv * 100.0) + (avg_jv * 200.0)
    dur = time.time() - t0
    
    row = {**c, 'avg_j_fit': avg_jf, 'avg_j_dist': avg_jd, 'avg_j_viol': avg_jv,
           'avg_c_fit': avg_cf, 'avg_c_dist': avg_cd, 'avg_c_viol': avg_cv,
           'score': score, 'time': dur}
    results.append(row)
    print(f"[{idx+1}/{len(fine_candidates)}] {c['name']:<14} | Score: {score:.2f} | JSON: {avg_jf:.2f} ({avg_jd:.2f}km, {avg_jv:.1f} viol) | CSV: {avg_cf:.2f} ({avg_cd:.2f}km, {avg_cv:.1f} viol)")
    sys.stdout.flush()
    
    # Save incrementally
    df_temp = pd.DataFrame(results).sort_values(by='score')
    out_csv = os.path.join(r'Tour', 'data_converge_tour', 'tuning_hybrid_abc_scso_fine_4decimals.csv')
    df_temp.to_csv(out_csv, index=False, encoding='utf-8-sig')

df = pd.DataFrame(results).sort_values(by='score')
out_csv = os.path.join(r'Tour', 'data_converge_tour', 'tuning_hybrid_abc_scso_fine_4decimals.csv')
df.to_csv(out_csv, index=False, encoding='utf-8-sig')

print("\n================ TOP 5 BEST CONFIGURATIONS ================")
print(df[['name', 'M', 'BETA', 'wd', 'wt', 'k', 'S_M', 'limit', 'score', 'avg_c_viol', 'avg_c_dist', 'avg_j_dist']].head(5).to_string(index=False))
