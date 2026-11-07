import sys
sys.stdout.reconfigure(encoding='utf-8')
import os, time, random
import numpy as np
import pandas as pd

sys.path.insert(0, r'Tour')
import tour_optimization_comparison as toc

data_csv = os.path.join(r'Tour', 'data_locations', 'data_VN_clean', 'data', 'diem_du_lich_schema_nhom.csv')
data_json = os.path.join(r'Tour', 'data_locations', 'vietnam_tour_final.json')
pois_csv = toc.load_data(data_csv)['POIs']
pois_json = toc.load_data(data_json)['POIs']

def Hybrid_BSCO_Super(pois, N=50, T=100, num_days=3, M=7.6520, BETA=0.0863, wd=0.7000, wt=0.3000,
                      k=3, S_M=2.0000, limit=15, num_local=16,
                      p_scout_smart=0.8, p_cat_exploit=0.85, seed=None):
    if seed is not None:
        np.random.seed(seed)
        random.seed(seed)
        
    dim = num_days * toc.MAX_STOPS_PER_DAY
    
    # Fast fitness with parameters
    def calc_fit(sol, it):
        route = [int(idx) for idx in sol if idx > 0]
        if len(route) == 0: return 1e9
        stops_per_day = max(1, len(route) // num_days)
        days_routes = [route[d * stops_per_day : (d + 1) * stops_per_day if d < num_days - 1 else len(route)] for d in range(num_days)]
        
        total_dist = 0.0
        total_time = 0.0
        Phard = 0.0
        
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
        if uniq < len(route): Phard += (len(route) - uniq) * 50.0
        
        for day_route in days_routes:
            cur_time = 8.0
            for i, p_idx in enumerate(day_route):
                if p_idx >= len(pois): continue
                poi = pois[p_idx]
                d = toc.calculate_distance(pois[0], poi) if i == 0 else toc.calculate_distance(pois[day_route[i - 1]], poi)
                cur_time += toc.get_travel_time(d) / 60.0
                op = poi.get('open', 8.0)
                cl = poi.get('close', 20.0)
                vis_h = poi.get('visit', 60.0) / 60.0
                if cur_time < op:
                    total_time += (op - cur_time) * 60.0
                    cur_time = op
                if cur_time + vis_h > cl:
                    Phard += 30.0
                cur_time += vis_h
                
        day_times = [sum(pois[p].get('visit', 60.0) / 60.0 for p in day_route if p < len(pois)) for day_route in days_routes]
        Pbalance = (1.0 / num_days) * np.sum([(t - np.mean(day_times))**2 for t in day_times]) if len(day_times) > 0 else 0
        
        norm_dist = total_dist / toc.D_REF
        norm_time = (total_time / 60.0) / toc.T_REF
        FCost = 50.0 * (wd * norm_dist + wt * norm_time)
        eff_M = M * (1.0 + 2.0 * (it / T)) if T > 0 else M
        return float(FCost + eff_M * Phard + BETA * Pbalance * 5.0)

    # Initialize population
    pop_abc = np.zeros((N, dim), dtype=int)
    pop_scso = np.zeros((N, dim), dtype=int)
    for i in range(N):
        avail1 = list(range(1, len(pois))); random.shuffle(avail1)
        pop_abc[i] = np.array(avail1[:dim])
        avail2 = list(range(1, len(pois))); random.shuffle(avail2)
        pop_scso[i] = np.array(avail2[:dim])
        
    pop_abc = np.array([toc.repair_solution(pop_abc[i], pois) for i in range(N)])
    pop_scso = np.array([toc.repair_solution(pop_scso[i], pois) for i in range(N)])
    
    fit_abc = np.array([calc_fit(p, 0) for p in pop_abc])
    fit_scso = np.array([calc_fit(p, 0) for p in pop_scso])
    trial_abc = np.zeros(N, dtype=int)
    
    best_global_f = min(np.min(fit_abc), np.min(fit_scso))
    best_global_x = pop_abc[np.argmin(fit_abc)].copy() if np.min(fit_abc) < np.min(fit_scso) else pop_scso[np.argmin(fit_scso)].copy()
    
    # 2-opt initial enhancement
    for _ in range(num_local):
        c = toc.op_2opt(best_global_x)
        c = toc.repair_solution(c, pois)
        cf = calc_fit(c, 0)
        if cf < best_global_f:
            best_global_f = cf
            best_global_x = c.copy()

    for it in range(T):
        # --- A. SCSO PHASE (Adaptive Hunting) ---
        rG = S_M - (S_M * it / T)
        for i in range(N):
            R = 2 * rG * np.random.rand() - rG
            rand_idx = np.random.choice([j for j in range(N) if j != i])
            pos_c = pop_scso[rand_idx]
            new_pos = pop_scso[i].copy()
            
            if abs(R) > 1:
                # Exploration
                if np.random.rand() < 0.5:
                    new_pos = toc.op_swap(new_pos)
                else:
                    new_pos = toc.guided_swap(new_pos, pos_c, 1)
            else:
                # Exploitation: Converge tightly toward best_global_x
                new_pos = toc.guided_swap(new_pos, best_global_x, 1)
                if np.random.rand() < 0.25:
                    new_pos = toc.op_2opt(new_pos)
                    
            new_pos = toc.repair_solution(new_pos, pois)
            new_fit = calc_fit(new_pos, it)
            if new_fit < fit_scso[i]:
                pop_scso[i] = new_pos
                fit_scso[i] = new_fit
                if new_fit < best_global_f:
                    best_global_f = new_fit
                    best_global_x = new_pos.copy()

        # --- B. ABC PHASE (Neighborhood & Scout) ---
        # Employed Bees
        for i in range(N):
            new_pos = pop_abc[i].copy()
            r = np.random.rand()
            if r < 0.35:
                new_pos = toc.op_swap(new_pos)
            elif r < 0.70:
                new_pos = toc.op_2opt(new_pos)
            else:
                new_pos = toc.guided_swap(new_pos, best_global_x, 1)
                
            new_pos = toc.repair_solution(new_pos, pois)
            new_fit = calc_fit(new_pos, it)
            if new_fit < fit_abc[i]:
                pop_abc[i] = new_pos
                fit_abc[i] = new_fit
                trial_abc[i] = 0
                if new_fit < best_global_f:
                    best_global_f = new_fit
                    best_global_x = new_pos.copy()
            else:
                trial_abc[i] += 1

        # Onlooker Bees
        f_max, f_min = np.max(fit_abc), np.min(fit_abc)
        probs = (f_max - fit_abc) / (f_max - f_min + 1e-10) if f_max > f_min else np.ones(N) / N
        probs = probs / np.sum(probs)
        for _ in range(N):
            i = np.random.choice(N, p=probs)
            new_pos = pop_abc[i].copy()
            if np.random.rand() < 0.6:
                new_pos = toc.guided_swap(new_pos, best_global_x, 1)
                if np.random.rand() < 0.3:
                    new_pos = toc.op_2opt(new_pos)
            else:
                k_idx = np.random.choice([j for j in range(N) if j != i])
                new_pos = toc.guided_swap(new_pos, pop_abc[k_idx], 1)
                
            new_pos = toc.repair_solution(new_pos, pois)
            new_fit = calc_fit(new_pos, it)
            if new_fit < fit_abc[i]:
                pop_abc[i] = new_pos
                fit_abc[i] = new_fit
                trial_abc[i] = 0
                if new_fit < best_global_f:
                    best_global_f = new_fit
                    best_global_x = new_pos.copy()
            else:
                trial_abc[i] += 1

        # Smart Scout Bees: Mutation around elite instead of pure chaos
        for i in range(N):
            if trial_abc[i] >= limit:
                if np.random.rand() < p_scout_smart:
                    # Smart Scout: mutate around best_global_x with random shake
                    new_scout = best_global_x.copy()
                    new_scout = toc.op_swap(new_scout)
                    new_scout = toc.op_2opt(new_scout)
                    # Replace 1 random point with a new point from pois
                    replace_idx = np.random.randint(0, dim)
                    new_scout[replace_idx] = np.random.randint(1, len(pois))
                else:
                    avail = list(range(1, len(pois))); random.shuffle(avail)
                    new_scout = np.array(avail[:dim])
                pop_abc[i] = toc.repair_solution(new_scout, pois)
                fit_abc[i] = calc_fit(pop_abc[i], it)
                trial_abc[i] = 0
                if fit_abc[i] < best_global_f:
                    best_global_f = fit_abc[i]
                    best_global_x = pop_abc[i].copy()

        # --- C. ELITIST MEMETIC MIGRATION (EVERY k ROUNDS) ---
        if (it + 1) % k == 0:
            cand = best_global_x.copy()
            cand_f = best_global_f
            for _ in range(num_local):
                c = toc.op_2opt(cand)
                c = toc.repair_solution(c, pois)
                cf = calc_fit(c, it)
                if cf < cand_f:
                    cand = c
                    cand_f = cf
            if cand_f < best_global_f:
                best_global_f = cand_f
                best_global_x = cand.copy()
                
            # Cross-pollinate to worst in both sub-swarms
            w_abc = np.argmax(fit_abc)
            w_scso = np.argmax(fit_scso)
            pop_abc[w_abc] = best_global_x.copy()
            fit_abc[w_abc] = best_global_f
            pop_scso[w_scso] = best_global_x.copy()
            fit_scso[w_scso] = best_global_f

    return best_global_f

print("Testing Hybrid_BSCO_Super head-to-head on 5 seeds...")
seeds = [12, 42, 99, 123, 777]
print(f"{'Seed':<6} | {'SCSO':<10} | {'GA':<10} | {'ABC':<10} | {'BSCO_Super':<14} | {'Winner':<12}")
print("-" * 72)

wins = 0
for s in seeds:
    np.random.seed(s); random.seed(s)
    f_scso, _, _ = toc.SCSO_Tour(50, 100, pois_csv)
    
    np.random.seed(s); random.seed(s)
    f_ga, _, _ = toc.GA_Tour(50, 100, pois_csv)
    
    np.random.seed(s); random.seed(s)
    f_abc, _, _ = toc.ABC_Tour(50, 100, pois_csv)
    
    f_super = Hybrid_BSCO_Super(pois_csv, k=3, limit=15, num_local=16, p_scout_smart=0.85, seed=s)
    
    min_f = min(f_scso, f_ga, f_abc, f_super)
    winner = "BSCO_Super" if min_f == f_super else ("SCSO" if min_f == f_scso else ("GA" if min_f == f_ga else "ABC"))
    if winner == "BSCO_Super": wins += 1
    
    print(f"{s:<6} | {f_scso:<10.2f} | {f_ga:<10.2f} | {f_abc:<10.2f} | {f_super:<14.2f} | {winner:<12}")

print(f"\nBSCO_Super Win Rate: {wins}/{len(seeds)} ({wins/len(seeds)*100:.1f}%)")
