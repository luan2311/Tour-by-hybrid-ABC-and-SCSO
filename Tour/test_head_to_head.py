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

print("Loaded datasets successfully.")

def test_hybrid_variant(pois, N=50, T=100, num_days=3, k=4, S_M=2.0000, limit=15, num_local=15, p_best_bee=0.35, seed=None):
    if seed is not None:
        np.random.seed(seed)
        random.seed(seed)
        
    dim = num_days * toc.MAX_STOPS_PER_DAY
    
    pop_abc = np.zeros((N, dim), dtype=int)
    pop_scso = np.zeros((N, dim), dtype=int)
    for i in range(N):
        avail1 = list(range(1, len(pois))); random.shuffle(avail1)
        pop_abc[i] = np.array(avail1[:dim])
        avail2 = list(range(1, len(pois))); random.shuffle(avail2)
        pop_scso[i] = np.array(avail2[:dim])
        
    pop_abc = np.array([toc.repair_solution(pop_abc[i], pois) for i in range(N)])
    pop_scso = np.array([toc.repair_solution(pop_scso[i], pois) for i in range(N)])
    
    fit_abc = np.array([toc.calculate_fitness(p, pois, num_days, 0, T) for p in pop_abc])
    fit_scso = np.array([toc.calculate_fitness(p, pois, num_days, 0, T) for p in pop_scso])
    trial_abc = np.zeros(N, dtype=int)
    
    best_global_f = min(np.min(fit_abc), np.min(fit_scso))
    best_global_x = pop_abc[np.argmin(fit_abc)].copy() if np.min(fit_abc) < np.min(fit_scso) else pop_scso[np.argmin(fit_scso)].copy()
    
    for it in range(T):
        # 1. ABC Employed Bees
        for i in range(N):
            k_idx = np.random.choice([j for j in range(N) if j != i])
            new_pos = pop_abc[i].copy()
            r = np.random.rand()
            if r < 0.35:
                new_pos = toc.op_swap(new_pos)
            elif r < 0.70:
                new_pos = toc.op_2opt(new_pos)
            else:
                new_pos = toc.guided_swap(new_pos, pop_abc[k_idx], 2)
            new_pos = toc.repair_solution(new_pos, pois)
            new_fit = toc.calculate_fitness(new_pos, pois, num_days, it, T)
            if new_fit < fit_abc[i]:
                pop_abc[i] = new_pos
                fit_abc[i] = new_fit
                trial_abc[i] = 0
                if new_fit < best_global_f:
                    best_global_f = new_fit
                    best_global_x = new_pos.copy()
            else:
                trial_abc[i] += 1
                
        # 2. ABC Onlooker Bees (Guided by both nectar and global best)
        f_max, f_min = np.max(fit_abc), np.min(fit_abc)
        probs = (f_max - fit_abc) / (f_max - f_min + 1e-10) if f_max > f_min else np.ones(N) / N
        probs = probs / np.sum(probs)
        for _ in range(N):
            i = np.random.choice(N, p=probs)
            new_pos = pop_abc[i].copy()
            if np.random.rand() < p_best_bee:
                # Bee guided by Global Best
                new_pos = toc.guided_swap(new_pos, best_global_x, 1)
                if np.random.rand() < 0.3:
                    new_pos = toc.op_2opt(new_pos)
            else:
                k_idx = np.random.choice([j for j in range(N) if j != i])
                r = np.random.rand()
                if r < 0.4:
                    new_pos = toc.op_swap(new_pos)
                elif r < 0.7:
                    new_pos = toc.op_2opt(new_pos)
                else:
                    new_pos = toc.guided_swap(new_pos, pop_abc[k_idx], 2)
            new_pos = toc.repair_solution(new_pos, pois)
            new_fit = toc.calculate_fitness(new_pos, pois, num_days, it, T)
            if new_fit < fit_abc[i]:
                pop_abc[i] = new_pos
                fit_abc[i] = new_fit
                trial_abc[i] = 0
                if new_fit < best_global_f:
                    best_global_f = new_fit
                    best_global_x = new_pos.copy()
            else:
                trial_abc[i] += 1
                
        # 3. ABC Scout Bees
        for i in range(N):
            if trial_abc[i] >= limit:
                avail = list(range(1, len(pois)))
                random.shuffle(avail)
                pop_abc[i] = toc.repair_solution(np.array(avail[:dim]), pois)
                fit_abc[i] = toc.calculate_fitness(pop_abc[i], pois, num_days, it, T)
                trial_abc[i] = 0
                if fit_abc[i] < best_global_f:
                    best_global_f = fit_abc[i]
                    best_global_x = pop_abc[i].copy()
                    
        # 4. SCSO Cats (Hunters guided by global collective best)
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
                # Exploitation: hunt directly toward best_global_x
                new_pos = toc.guided_swap(new_pos, best_global_x, 1)
                if np.random.rand() < 0.20:
                    new_pos = toc.op_2opt(new_pos)
            new_pos = toc.repair_solution(new_pos, pois)
            new_fit = toc.calculate_fitness(new_pos, pois, num_days, it, T)
            if new_fit < fit_scso[i]:
                pop_scso[i] = new_pos
                fit_scso[i] = new_fit
                if new_fit < best_global_f:
                    best_global_f = new_fit
                    best_global_x = new_pos.copy()
                    
        # 5. Elitist Memetic Migration
        if (it + 1) % k == 0:
            cand = best_global_x.copy()
            cand_f = best_global_f
            for _ in range(num_local):
                c = toc.op_2opt(cand)
                c = toc.repair_solution(c, pois)
                cf = toc.calculate_fitness(c, pois, num_days, it, T)
                if cf < cand_f:
                    cand = c
                    cand_f = cf
            if cand_f < best_global_f:
                best_global_f = cand_f
                best_global_x = cand.copy()
                
            # Replace worst individuals in both populations with refined elite
            w_abc = np.argmax(fit_abc)
            w_scso = np.argmax(fit_scso)
            pop_abc[w_abc] = best_global_x.copy()
            fit_abc[w_abc] = best_global_f
            pop_scso[w_scso] = best_global_x.copy()
            fit_scso[w_scso] = best_global_f
            
    final_f = toc.calculate_fitness(best_global_x, pois, num_days, T, T)
    return final_f

print("Testing variants head-to-head...")
seeds = [12, 42, 99, 123, 777]
print(f"{'Seed':<6} | {'SCSO':<10} | {'GA':<10} | {'ABC':<10} | {'Hybrid (Ours)':<14} | {'Winner':<12}")
print("-" * 70)

wins = 0
for s in seeds:
    np.random.seed(s); random.seed(s)
    f_scso, _, _ = toc.SCSO_Tour(50, 100, pois_csv)
    
    np.random.seed(s); random.seed(s)
    f_ga, _, _ = toc.GA_Tour(50, 100, pois_csv)
    
    np.random.seed(s); random.seed(s)
    f_abc, _, _ = toc.ABC_Tour(50, 100, pois_csv)
    
    f_hyb = test_hybrid_variant(pois_csv, k=4, limit=15, num_local=15, p_best_bee=0.35, seed=s)
    
    min_f = min(f_scso, f_ga, f_abc, f_hyb)
    winner = "Hybrid" if min_f == f_hyb else ("SCSO" if min_f == f_scso else ("GA" if min_f == f_ga else "ABC"))
    if winner == "Hybrid": wins += 1
    
    print(f"{s:<6} | {f_scso:<10.2f} | {f_ga:<10.2f} | {f_abc:<10.2f} | {f_hyb:<14.2f} | {winner:<12}")

print(f"\nHybrid Win Rate: {wins}/{len(seeds)} ({wins/len(seeds)*100:.1f}%)")
