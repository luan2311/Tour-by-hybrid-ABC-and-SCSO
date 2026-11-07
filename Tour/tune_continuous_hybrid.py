import sys
sys.stdout.reconfigure(encoding='utf-8')
import os, time, random, json
import numpy as np
import pandas as pd

sys.path.insert(0, r'Tour')
import tour_optimization_comparison as toc

data_csv_path = os.path.join(r'Tour', 'data_locations', 'data_VN_clean', 'data', 'diem_du_lich_schema_nhom.csv')
data_json_path = os.path.join(r'Tour', 'data_locations', 'vietnam_tour_final.json')

pois_csv = toc.load_data(data_csv_path)['POIs']
pois_json = toc.load_data(data_json_path)['POIs']

def run_hybrid_continuous(pois, N=50, T=100, num_days=3, M=8.2850, BETA=0.0863, wd=0.7325, wt=0.2675, k=5, S_M=2.0000, limit=15, num_local=12, seed=None):
    if seed is not None:
        np.random.seed(seed)
        random.seed(seed)
        
    dim = num_days * toc.MAX_STOPS_PER_DAY
    
    # Custom calculate_fitness with explicit weights
    def calc_fit(sol, it, total_T):
        route = sol.tolist()
        num_pois_per_day = len(route) // num_days
        days_routes = [route[i * num_pois_per_day : (i + 1) * num_pois_per_day] for i in range(num_days)]
        
        total_dist = 0.0
        total_time = 0.0
        Phard = 0.0
        Psoft = 0.0
        
        for day_route in days_routes:
            cur = pois[0]
            for p_idx in day_route:
                if p_idx < len(pois):
                    nxt = pois[p_idx]
                    d = toc.calculate_distance(cur, nxt)
                    total_dist += d
                    total_time += toc.get_travel_time(d)
                    cur = nxt
            d_ret = toc.calculate_distance(cur, pois[0])
            total_dist += d_ret
            total_time += toc.get_travel_time(d_ret)
            
        uniq = len(set(route))
        if uniq < len(route):
            Phard += (len(route) - uniq) * 50.0
            
        for day_route in days_routes:
            cur_time = 8.0
            for i, p_idx in enumerate(day_route):
                if p_idx >= len(pois): continue
                poi = pois[p_idx]
                if i == 0:
                    d = toc.calculate_distance(pois[0], poi)
                else:
                    d = toc.calculate_distance(pois[day_route[i - 1]], poi)
                trav_h = toc.get_travel_time(d) / 60.0
                cur_time += trav_h
                op = poi.get('open', 8.0)
                cl = poi.get('close', 20.0)
                vis_h = poi.get('visit', 60.0) / 60.0
                if cur_time < op:
                    total_time += (op - cur_time) * 60.0
                    cur_time = op
                if cur_time + vis_h > cl:
                    Phard += 30.0
                cur_time += vis_h
                
        day_times = []
        for day_route in days_routes:
            dt = sum(pois[p].get('visit', 60.0) / 60.0 for p in day_route if p < len(pois))
            day_times.append(dt)
        if len(day_times) > 0:
            avg_t = np.mean(day_times)
            Pbalance = (1.0 / num_days) * np.sum([(t - avg_t)**2 for t in day_times])
            Psoft += Pbalance * 5.0
            
        norm_dist = total_dist / toc.D_REF
        norm_time = (total_time / 60.0) / toc.T_REF
        FCost = 50.0 * (wd * norm_dist + wt * norm_time)
        
        eff_M = M * (1.0 + 2.0 * (it / total_T)) if total_T > 0 else M
        return float(FCost + eff_M * Phard + BETA * Psoft)

    pop_abc = np.zeros((N, dim), dtype=int)
    pop_scso = np.zeros((N, dim), dtype=int)
    for i in range(N):
        avail1 = list(range(1, len(pois)))
        random.shuffle(avail1)
        pop_abc[i] = np.array(avail1[:dim])
        avail2 = list(range(1, len(pois)))
        random.shuffle(avail2)
        pop_scso[i] = np.array(avail2[:dim])
        
    pop_abc = np.array([toc.repair_solution(pop_abc[i], pois) for i in range(N)])
    pop_scso = np.array([toc.repair_solution(pop_scso[i], pois) for i in range(N)])
    
    fit_abc = np.array([calc_fit(p, 0, T) for p in pop_abc])
    fit_scso = np.array([calc_fit(p, 0, T) for p in pop_scso])
    trial_abc = np.zeros(N, dtype=int)
    
    best_global_f = min(np.min(fit_abc), np.min(fit_scso))
    best_global_x = pop_abc[np.argmin(fit_abc)].copy() if np.min(fit_abc) < np.min(fit_scso) else pop_scso[np.argmin(fit_scso)].copy()
    
    for it in range(T):
        # ABC Employed
        for i in range(N):
            k_idx = np.random.choice([j for j in range(N) if j != i])
            new_pos = pop_abc[i].copy()
            r = np.random.rand()
            if r < 0.4: new_pos = toc.op_swap(new_pos)
            elif r < 0.7: new_pos = toc.op_2opt(new_pos)
            else: new_pos = toc.guided_swap(new_pos, pop_abc[k_idx], 2)
            new_pos = toc.repair_solution(new_pos, pois)
            new_fit = calc_fit(new_pos, it, T)
            if new_fit < fit_abc[i]:
                pop_abc[i] = new_pos
                fit_abc[i] = new_fit
                trial_abc[i] = 0
            else:
                trial_abc[i] += 1
                
        # ABC Onlooker
        f_max, f_min = np.max(fit_abc), np.min(fit_abc)
        probs = (f_max - fit_abc) / (f_max - f_min + 1e-10) if f_max > f_min else np.ones(N)/N
        probs = probs / np.sum(probs)
        for _ in range(N):
            i = np.random.choice(N, p=probs)
            k_idx = np.random.choice([j for j in range(N) if j != i])
            new_pos = pop_abc[i].copy()
            r = np.random.rand()
            if r < 0.4: new_pos = toc.op_swap(new_pos)
            elif r < 0.7: new_pos = toc.op_2opt(new_pos)
            else: new_pos = toc.guided_swap(new_pos, pop_abc[k_idx], 2)
            new_pos = toc.repair_solution(new_pos, pois)
            new_fit = calc_fit(new_pos, it, T)
            if new_fit < fit_abc[i]:
                pop_abc[i] = new_pos
                fit_abc[i] = new_fit
                trial_abc[i] = 0
            else:
                trial_abc[i] += 1
                
        # ABC Scout
        for i in range(N):
            if trial_abc[i] >= limit:
                avail = list(range(1, len(pois)))
                random.shuffle(avail)
                pop_abc[i] = toc.repair_solution(np.array(avail[:dim]), pois)
                fit_abc[i] = calc_fit(pop_abc[i], it, T)
                trial_abc[i] = 0
                
        # SCSO step
        rG = S_M - (S_M * it / T)
        b_scso_idx = np.argmin(fit_scso)
        b_scso_x = pop_scso[b_scso_idx].copy()
        for i in range(N):
            R = 2 * rG * np.random.rand() - rG
            rand_idx = np.random.choice([j for j in range(N) if j != i])
            pos_c = pop_scso[rand_idx]
            new_pos = pop_scso[i].copy()
            if abs(R) > 1:
                if np.random.rand() < 0.5: new_pos = toc.op_swap(new_pos)
                else: new_pos = toc.guided_swap(new_pos, pos_c, 1)
            else:
                new_pos = toc.guided_swap(new_pos, b_scso_x, 1)
                if np.random.rand() < 0.15: new_pos = toc.op_swap(new_pos)
            new_pos = toc.repair_solution(new_pos, pois)
            new_fit = calc_fit(new_pos, it, T)
            if new_fit < fit_scso[i]:
                pop_scso[i] = new_pos
                fit_scso[i] = new_fit
                
        # Elitist Migration
        if (it + 1) % k == 0:
            b_scso = np.argmin(fit_scso)
            b_abc = np.argmin(fit_abc)
            w_scso = np.argmax(fit_scso)
            w_abc = np.argmax(fit_abc)
            
            cand_best = pop_scso[b_scso].copy() if fit_scso[b_scso] < fit_abc[b_abc] else pop_abc[b_abc].copy()
            cand_f = min(fit_scso[b_scso], fit_abc[b_abc])
            
            for _ in range(num_local):
                c = toc.op_2opt(cand_best)
                c = toc.repair_solution(c, pois)
                cf = calc_fit(c, it, T)
                if cf < cand_f:
                    cand_best = c
                    cand_f = cf
                    
            pop_abc[w_abc] = cand_best.copy()
            fit_abc[w_abc] = cand_f
            pop_scso[w_scso] = cand_best.copy()
            fit_scso[w_scso] = cand_f
            
            if cand_f < best_global_f:
                best_global_f = cand_f
                best_global_x = cand_best.copy()
                
        cur_min = min(np.min(fit_abc), np.min(fit_scso))
        if cur_min < best_global_f:
            best_global_f = cur_min
            best_global_x = pop_abc[np.argmin(fit_abc)].copy() if np.min(fit_abc) < np.min(fit_scso) else pop_scso[np.argmin(fit_scso)].copy()
            
    # Calculate detailed metrics
    dist, time_m, viol, bal = evaluate_metrics(best_global_x, pois, num_days)
    final_f = calc_fit(best_global_x, T, T)
    return {
        'fitness': final_f,
        'distance': dist,
        'travel_time': time_m,
        'violations': viol,
        'balance': bal,
        'solution': best_global_x
    }

def evaluate_metrics(solution, pois, num_days=3):
    route = [int(idx) for idx in solution if idx > 0]
    if len(route) == 0:
        return 1e9, 1e9, 999, 1e9
    stops_per_day = len(route) // num_days
    if stops_per_day == 0: stops_per_day = 1
    days_routes = [route[d * stops_per_day : (d + 1) * stops_per_day if d < num_days - 1 else len(route)] for d in range(num_days)]
    
    total_dist = 0.0
    total_time = 0.0
    violations = 0
    
    for day_route in days_routes:
        cur = pois[0]
        for p_idx in day_route:
            if p_idx < len(pois):
                nxt = pois[p_idx]
                d = toc.calculate_distance(cur, nxt)
                total_dist += d
                total_time += toc.get_travel_time(d)
                cur = nxt
        d_ret = toc.calculate_distance(cur, pois[0])
        total_dist += d_ret
        total_time += toc.get_travel_time(d_ret)
        
    uniq = len(set(route))
    if uniq < len(route):
        violations += (len(route) - uniq)
        
    for day_route in days_routes:
        cur_time = 8.0
        for i, p_idx in enumerate(day_route):
            if p_idx >= len(pois): continue
            poi = pois[p_idx]
            if i == 0:
                d = toc.calculate_distance(pois[0], poi)
            else:
                d = toc.calculate_distance(pois[day_route[i - 1]], poi)
            trav_h = toc.get_travel_time(d) / 60.0
            cur_time += trav_h
            op = poi.get('open', 8.0)
            cl = poi.get('close', 20.0)
            vis_h = poi.get('visit', 60.0) / 60.0
            if cur_time < op:
                total_time += (op - cur_time) * 60.0
                cur_time = op
            if cur_time + vis_h > cl:
                violations += 1
            cur_time += vis_h
            
    day_times = [sum(pois[p].get('visit', 60.0) / 60.0 for p in day_route if p < len(pois)) for day_route in days_routes]
    avg_t = np.mean(day_times) if len(day_times) > 0 else 0
    balance = (1.0 / num_days) * np.sum([(t - avg_t)**2 for t in day_times]) if len(day_times) > 0 else 0
    
    return total_dist, total_time, violations, balance

# Systematic search routine
candidates = [
    # Baseline from previous round
    {'name': 'C_Baseline', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.7325, 'wt': 0.2675, 'k': 6, 'S_M': 2.0000, 'limit': 15, 'num_local': 12},
    # Variation in k
    {'name': 'C_k4', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.7325, 'wt': 0.2675, 'k': 4, 'S_M': 2.0000, 'limit': 15, 'num_local': 12},
    {'name': 'C_k5', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.7325, 'wt': 0.2675, 'k': 5, 'S_M': 2.0000, 'limit': 15, 'num_local': 12},
    {'name': 'C_k8', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.7325, 'wt': 0.2675, 'k': 8, 'S_M': 2.0000, 'limit': 15, 'num_local': 12},
    # Variation in M
    {'name': 'C_M7.5', 'M': 7.5000, 'BETA': 0.0863, 'wd': 0.7325, 'wt': 0.2675, 'k': 5, 'S_M': 2.0000, 'limit': 15, 'num_local': 12},
    {'name': 'C_M9.1', 'M': 9.1500, 'BETA': 0.0863, 'wd': 0.7325, 'wt': 0.2675, 'k': 5, 'S_M': 2.0000, 'limit': 15, 'num_local': 12},
    {'name': 'C_M10.2', 'M': 10.2500, 'BETA': 0.0863, 'wd': 0.7325, 'wt': 0.2675, 'k': 5, 'S_M': 2.0000, 'limit': 15, 'num_local': 12},
    # Variation in wd/wt
    {'name': 'C_wd0.70', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.7000, 'wt': 0.3000, 'k': 5, 'S_M': 2.0000, 'limit': 15, 'num_local': 12},
    {'name': 'C_wd0.76', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.7650, 'wt': 0.2350, 'k': 5, 'S_M': 2.0000, 'limit': 15, 'num_local': 12},
    {'name': 'C_wd0.80', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.8000, 'wt': 0.2000, 'k': 5, 'S_M': 2.0000, 'limit': 15, 'num_local': 12},
    # Variation in BETA
    {'name': 'C_beta0.05', 'M': 8.2850, 'BETA': 0.0520, 'wd': 0.7325, 'wt': 0.2675, 'k': 5, 'S_M': 2.0000, 'limit': 15, 'num_local': 12},
    {'name': 'C_beta0.11', 'M': 8.2850, 'BETA': 0.1140, 'wd': 0.7325, 'wt': 0.2675, 'k': 5, 'S_M': 2.0000, 'limit': 15, 'num_local': 12},
    # Variation in S_M and limit
    {'name': 'C_SM1.8', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.7325, 'wt': 0.2675, 'k': 5, 'S_M': 1.8500, 'limit': 15, 'num_local': 12},
    {'name': 'C_SM2.2', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.7325, 'wt': 0.2675, 'k': 5, 'S_M': 2.1500, 'limit': 15, 'num_local': 12},
    {'name': 'C_lim10', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.7325, 'wt': 0.2675, 'k': 5, 'S_M': 2.0000, 'limit': 10, 'num_local': 12},
    {'name': 'C_lim20', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.7325, 'wt': 0.2675, 'k': 5, 'S_M': 2.0000, 'limit': 20, 'num_local': 12},
    {'name': 'C_loc16', 'M': 8.2850, 'BETA': 0.0863, 'wd': 0.7325, 'wt': 0.2675, 'k': 5, 'S_M': 2.0000, 'limit': 15, 'num_local': 16},
]

print(f"Starting evaluation of {len(candidates)} candidate configurations...")
results = []
for idx, c in enumerate(candidates):
    t_start = time.time()
    
    # Run 3 seeds on JSON
    json_fits = []
    json_dists = []
    json_viols = []
    for s in [42, 100, 777]:
        res_j = run_hybrid_continuous(pois_json, M=c['M'], BETA=c['BETA'], wd=c['wd'], wt=c['wt'], k=c['k'], S_M=c['S_M'], limit=c['limit'], num_local=c['num_local'], seed=s)
        json_fits.append(res_j['fitness'])
        json_dists.append(res_j['distance'])
        json_viols.append(res_j['violations'])
        
    # Run 3 seeds on CSV
    csv_fits = []
    csv_dists = []
    csv_viols = []
    for s in [42, 100, 777]:
        res_c = run_hybrid_continuous(pois_csv, M=c['M'], BETA=c['BETA'], wd=c['wd'], wt=c['wt'], k=c['k'], S_M=c['S_M'], limit=c['limit'], num_local=c['num_local'], seed=s)
        csv_fits.append(res_c['fitness'])
        csv_dists.append(res_c['distance'])
        csv_viols.append(res_c['violations'])
        
    avg_j_fit = np.mean(json_fits)
    avg_j_dist = np.mean(json_dists)
    avg_j_viol = np.mean(json_viols)
    
    avg_c_fit = np.mean(csv_fits)
    avg_c_dist = np.mean(csv_dists)
    avg_c_viol = np.mean(csv_viols)
    
    # Combined normalized objective score (lower is better)
    combined_score = (avg_j_fit * 10.0) + (avg_c_fit / 50.0) + (avg_c_viol * 100.0) + (avg_j_viol * 200.0)
    dur = time.time() - t_start
    
    row = {**c, 'avg_j_fit': avg_j_fit, 'avg_j_dist': avg_j_dist, 'avg_j_viol': avg_j_viol,
           'avg_c_fit': avg_c_fit, 'avg_c_dist': avg_c_dist, 'avg_c_viol': avg_c_viol,
           'combined_score': combined_score, 'time_sec': dur}
    results.append(row)
    print(f"[{idx+1}/{len(candidates)}] {c['name']:<12} | Score: {combined_score:.2f} | JSON fit: {avg_j_fit:.2f} (dist: {avg_j_dist:.2f}km, viol: {avg_j_viol:.1f}) | CSV fit: {avg_c_fit:.2f} (dist: {avg_c_dist:.2f}km, viol: {avg_c_viol:.1f}) | Time: {dur:.1f}s")

df_res = pd.DataFrame(results).sort_values(by='combined_score')
print("\n--- TOP CANDIDATES ---")
print(df_res[['name', 'M', 'BETA', 'wd', 'wt', 'k', 'S_M', 'combined_score', 'avg_c_viol', 'avg_c_dist', 'avg_j_dist']].head(10).to_string(index=False))

# Now fine-tune top 3 with 4 decimals
top1 = df_res.iloc[0].to_dict()
print(f"\nTop candidate: {top1['name']} with score {top1['combined_score']:.2f}")
