import numpy as np
import pandas as pd
from benchmark_func import (
    sphere, schwefel_2_22, schwefel_2_21, max_absolute, quartic_noise, 
    generalized_power, weighted_sphere, composite_quadratic, quartic_noise_simple, 
    rastrigin, rastrigin_modified, ackley, griewank, schwefel_2_6_simple, 
    weierstrass, michalewicz_modified, multimodal, branin
)

# =============================================================================
# 1. CẤU HÌNH VÀ THIẾT LẬP CƠ BẢN
# =============================================================================
N = 50          # Số cá thể
T = 1000        # Số vòng lặp
dim = 30        # Số chiều


# CÁC HÀM BENCHMARK V3 (6 hàm còn lại chưa được sử dụng)
benchmark_names = [
    "max_absolute", "composite_quadratic", "schwefel_2_6_simple", 
    "michalewicz_modified", "multimodal", "branin"
]

def benchmark_functions(x, fun_index):
    functions = [
        sphere, schwefel_2_22, schwefel_2_21, max_absolute, quartic_noise, 
        generalized_power, weighted_sphere, composite_quadratic, quartic_noise_simple, 
        rastrigin, rastrigin_modified, ackley, griewank, schwefel_2_6_simple, 
        weierstrass, michalewicz_modified, multimodal, branin
    ]
    return functions[fun_index](x)

def set_bounds(fun_index, dim):
    bounds = {
        0: (-5, 5), 1: (-10, 10), 2: (-100, 100), 3: (-100, 100), 4: (-1.28, 1.28),
        5: (-2, 2), 6: (-5.12, 5.12), 7: (-100, 100), 8: (-1.28, 1.28), 9: (-5.12, 5.12),
        10: (-5.12, 5.12), 11: (-32, 32), 12: (-600, 600), 13: (-100, 100),
        14: (-0.5, 0.5), 15: (-100, 100), 16: (-10, 10), 17: ([-5, 0], [10, 15])
    }
    if fun_index == 17:
        lb, ub = np.zeros(dim), np.zeros(dim)
        lb[0], ub[0], lb[1], ub[1] = -5, 10, 0, 15
        if dim > 2: lb[2:], ub[2:] = -5, 10
        return lb, ub
    lb_val, ub_val = bounds[fun_index]
    return np.full(dim, lb_val), np.full(dim, ub_val)

def SpaceBound(pos, ub, lb):
    return np.clip(pos, lb, ub)

# Hàm bổ trợ quan trọng nhất: Đảm bảo fitness chỉ giảm (Chống nhiễu Quartic Noise)
def make_monotonic(fitness_log):
    if not fitness_log: return []
    monotonic_log = []
    current_best = fitness_log[0]['Best_Fitness']
    for entry in fitness_log:
        if entry['Best_Fitness'] < current_best:
            current_best = entry['Best_Fitness']
        monotonic_log.append({'Iteration': entry['Iteration'], 'Best_Fitness': current_best})
    return monotonic_log

# =============================================================================
# 2. KHỞI TẠO QUẦN THỂ ĐỐI CHỨNG (Fair Start)
# =============================================================================
lb_gen, ub_gen = set_bounds(3, dim)  # Dùng max_absolute (index 3) để init bounds
PopPos_init_root = np.random.rand(N, dim) * (ub_gen - lb_gen) + lb_gen

# Mỗi PA và thuật toán gốc sẽ dùng một bản copy riêng để đảm bảo khách quan
Init_Pops = [PopPos_init_root.copy() for _ in range(9)]

# =============================================================================
# 3. THUẬT TOÁN GỐC
# =============================================================================

def SCSO(N, T, lb, ub, dim, fobj, PopPos_in=None, S_M=2.0):
    """
    Sand Cat Swarm Optimization Algorithm
    """
    PopPos = PopPos_in.copy() if PopPos_in is not None else np.random.uniform(lb, ub, (N, dim))
    pop_fit = np.array([fobj(p) for p in PopPos])
    best_idx = np.argmin(pop_fit)
    best_f, best_x = pop_fit[best_idx], PopPos[best_idx, :].copy()
    history = []

    for it in range(T):
        # Equations 1-3: Update parameters
        rG = S_M - (S_M * it / T)
        
        for i in range(N):
            R = 2 * rG * np.random.rand() - rG
            r = rG * np.random.rand()
            
            # Select random individual
            rand_idx = np.random.randint(0, N)
            while rand_idx == i:
                rand_idx = np.random.randint(0, N)
            pos_c = PopPos[rand_idx]
            
            theta = np.random.uniform(0, 360)
            
            # Equation 4 or 5
            if abs(R) > 1:
                # Exploration: eq. 4
                new_pos = r * (best_x - np.random.rand() * pos_c)
            else:
                # Exploitation: eq. 5
                pos_rnd = np.abs(np.random.rand() * best_x - pos_c)
                new_pos = best_x - r * pos_rnd * np.cos(np.radians(theta))
            
            new_pos = SpaceBound(new_pos, ub, lb)
            new_fit = fobj(new_pos)
            
            if new_fit < pop_fit[i]:
                PopPos[i, :], pop_fit[i] = new_pos, new_fit
        
        # Update best solution
        if np.min(pop_fit) < best_f:
            best_idx = np.argmin(pop_fit)
            best_f, best_x = pop_fit[best_idx], PopPos[best_idx, :].copy()
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    return best_f, PopPos, history


def ABC(N, T, lb, ub, dim, fobj, PopPos_in=None, limit=None):
    """
    Artificial Bee Colony Algorithm
    """
    if limit is None:
        limit = N * dim  # Default limit
    
    PopPos = PopPos_in.copy() if PopPos_in is not None else np.random.rand(N, dim) * (ub - lb) + lb
    pop_fit = np.array([fobj(p) for p in PopPos])
    
    # Fitness normalization for probability calculation
    def fitness_norm(fitness):
        return 1 / (1 + fitness) if fitness >= 0 else 1 + abs(fitness)
    
    pop_fit_norm = np.array([fitness_norm(f) for f in pop_fit])
    trial = np.zeros(N, dtype=int)
    
    best_idx = np.argmin(pop_fit)
    best_f, best_x = pop_fit[best_idx], PopPos[best_idx, :].copy()
    history = []

    for it in range(T):
        # --- 1. Employed Bee Phase ---
        for i in range(N):
            # Select a random solution k != i
            k = np.random.choice([j for j in range(N) if j != i])
            j = np.random.randint(0, dim)
            phi = np.random.uniform(-1, 1)
            
            new_pos = PopPos[i, :].copy()
            new_pos[j] = PopPos[i, j] + phi * (PopPos[i, j] - PopPos[k, j])
            new_pos = SpaceBound(new_pos, ub, lb)
            
            new_fit = fobj(new_pos)
            new_fit_norm = fitness_norm(new_fit)
            
            if new_fit_norm > pop_fit_norm[i]:
                PopPos[i, :] = new_pos
                pop_fit[i] = new_fit
                pop_fit_norm[i] = new_fit_norm
                trial[i] = 0
            else:
                trial[i] += 1
        
        # --- 2. Onlooker Bee Phase ---
        # Calculate selection probabilities
        probs = pop_fit_norm / np.sum(pop_fit_norm)
        m, n = 0, 0
        
        while m < N:
            r = np.random.rand()
            if r < probs[n]:
                k = np.random.choice([j for j in range(N) if j != n])
                j = np.random.randint(0, dim)
                phi = np.random.uniform(-1, 1)
                
                new_pos = PopPos[n, :].copy()
                new_pos[j] = PopPos[n, j] + phi * (PopPos[n, j] - PopPos[k, j])
                new_pos = SpaceBound(new_pos, ub, lb)
                
                new_fit = fobj(new_pos)
                new_fit_norm = fitness_norm(new_fit)
                
                if new_fit_norm > pop_fit_norm[n]:
                    PopPos[n, :] = new_pos
                    pop_fit[n] = new_fit
                    pop_fit_norm[n] = new_fit_norm
                    trial[n] = 0
                else:
                    trial[n] += 1
                m += 1
            n = (n + 1) % N
        
        # --- 3. Scout Bee Phase ---
        best_idx = np.argmin(pop_fit)
        for i in range(N):
            if trial[i] > limit:
                if i != best_idx:  # Don't reset the best solution
                    PopPos[i, :] = lb + np.random.rand(dim) * (ub - lb)
                    pop_fit[i] = fobj(PopPos[i, :])
                    pop_fit_norm[i] = fitness_norm(pop_fit[i])
                trial[i] = 0
        
        # Update best solution
        if np.min(pop_fit) < best_f:
            best_idx = np.argmin(pop_fit)
            best_f, best_x = pop_fit[best_idx], PopPos[best_idx, :].copy()
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    return best_f, PopPos, history


# =============================================================================
# 4. LOGIC CÁC PHƯƠNG ÁN LAI (PA1 - PA6) VỚI MONOTONIC LOGGING
# =============================================================================

def logic_pa1(idx, lb, ub, fobj):
    """PA1: ABC (T/2) -> SCSO (T/2)"""
    _, pop, log1 = ABC(N, T//2, lb, ub, dim, fobj, PopPos_in=Init_Pops[2].copy())
    _, _, log2 = SCSO(N, T//2, lb, ub, dim, fobj, PopPos_in=pop)
    for r in log2: r['Iteration'] += T//2
    return make_monotonic(log1 + log2)

def logic_pa2(idx, lb, ub, fobj):
    """PA2: SCSO (T/2) -> ABC (T/2)"""
    _, pop, log1 = SCSO(N, T//2, lb, ub, dim, fobj, PopPos_in=Init_Pops[3].copy())
    _, _, log2 = ABC(N, T//2, lb, ub, dim, fobj, PopPos_in=pop)
    for r in log2: r['Iteration'] += T//2
    return make_monotonic(log1 + log2)

def logic_interleaved(idx, lb, ub, fobj, init_pop, start_abc=True):
    """PA3/PA4: Xen kẽ ABC và SCSO từng vòng"""
    pop = init_pop.copy()
    full_log = []
    g_best = float('inf')
    for i in range(1, T + 1):
        if (i % 2 != 0) == start_abc:
            _, pop, _ = ABC(N, 1, lb, ub, dim, fobj, PopPos_in=pop)
        else:
            _, pop, _ = SCSO(N, 1, lb, ub, dim, fobj, PopPos_in=pop)
        
        # Đánh giá lại để lấy Best_Fitness chính xác cho log
        current_f = np.min([fobj(p) for p in pop])
        g_best = min(g_best, current_f)
        if i % 5 == 0 or i == T:
            full_log.append({'Iteration': i, 'Best_Fitness': g_best})
    return make_monotonic(full_log)

def logic_pa5(idx, lb, ub, fobj, k=10):
    """PA5: Song song ABC và SCSO với chia sẻ"""
    pop_a, pop_s = Init_Pops[6].copy(), Init_Pops[7].copy()
    full_log = []
    for curr_it in range(0, T, k):
        _, pop_a, log_a = ABC(N, k, lb, ub, dim, fobj, PopPos_in=pop_a)
        _, pop_s, log_s = SCSO(N, k, lb, ub, dim, fobj, PopPos_in=pop_s)
        
        for r, s in zip(log_a, log_s):
            r['Iteration'] += curr_it; s['Iteration'] += curr_it
            full_log.append(r); full_log.append(s)

        # Sharing logic: Chia sẻ cá thể tốt nhất
        fit_a = [fobj(p) for p in pop_a]; fit_s = [fobj(p) for p in pop_s]
        pop_a[np.random.randint(0, N)] = pop_s[np.argmin(fit_s)].copy()
        pop_s[np.random.randint(0, N)] = pop_a[np.argmin(fit_a)].copy()

    # Merge và lấy giá trị tốt nhất cho mỗi iteration
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]: 
            merged[it] = e['Best_Fitness']
    
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    return make_monotonic(sorted_log)

def logic_pa6_adaptive(idx, lb, ub, fobj):
    """
    PA6: Adaptive Stagnation Strategy (SCSO Dominant + ABC Rescue)
    - Chạy SCSO là chính.
    - Nếu Fitness không cải thiện sau 'patience' vòng lặp -> Kích hoạt ABC Scout để phá kẹt.
    """
    # Khởi tạo
    PopPos = Init_Pops[8].copy() # Dùng init pop riêng để công bằng
    pop_fit = np.array([fobj(p) for p in PopPos])
    
    # Tracking
    best_idx = np.argmin(pop_fit)
    best_f, best_x = pop_fit[best_idx], PopPos[best_idx, :].copy()
    history = []
    
    # Tham số Adaptive
    patience = 20          # Số vòng lặp chấp nhận không cải thiện
    stagnation_count = 0   
    scso_sensitivity = 2.0 # S_M của SCSO
    
    for it in range(T):
        prev_best_f = best_f
        
        # --- PHASE 1: SCSO UPDATE (Mặc định) ---
        rG = scso_sensitivity - (scso_sensitivity * it / T)
        for i in range(N):
            # Logic SCSO rút gọn
            r = rG * np.random.rand()
            theta = np.random.uniform(0, 360)
            rand_idx = np.random.randint(0, N)
            pos_c = PopPos[rand_idx]
            
            # Sensitivity range check (SCSO core logic)
            R = 2 * rG * np.random.rand() - rG
            
            if abs(R) > 1: # Exploration logic of SCSO
                 new_pos = r * (best_x - np.random.rand() * pos_c)
            else:          # Exploitation logic of SCSO
                 pos_rnd = np.abs(np.random.rand() * best_x - pos_c)
                 new_pos = best_x - r * pos_rnd * np.cos(np.radians(theta))
                 
            new_pos = SpaceBound(new_pos, ub, lb)
            new_fit = fobj(new_pos)
            
            if new_fit < pop_fit[i]:
                PopPos[i, :], pop_fit[i] = new_pos, new_fit

        # Cập nhật Best Global
        current_best_val = np.min(pop_fit)
        if current_best_val < best_f:
            best_idx = np.argmin(pop_fit)
            best_f = current_best_val
            best_x = PopPos[best_idx, :].copy()
            stagnation_count = 0 # Reset đếm nếu tìm được cái tốt hơn
        else:
            stagnation_count += 1
            
        # --- PHASE 2: ADAPTIVE RESCUE (ABC SCOUT) ---
        # Nếu bị kẹt quá lâu (stagnation_count > patience), kích hoạt "Cứu hộ"
        if stagnation_count > patience:
            # Chỉ thay thế 20% cá thể tệ nhất bằng cá thể ngẫu nhiên (Scout Bee behavior)
            # Hoặc dùng logic ABC Employed Bee để lắc nhẹ xung quanh
            worst_indices = np.argsort(pop_fit)[-int(N*0.2):] # Lấy 20% tệ nhất
            
            for bad_idx in worst_indices:
                # Scout Bee: Random lại hoàn toàn trong không gian
                PopPos[bad_idx, :] = np.random.uniform(lb, ub, dim)
                pop_fit[bad_idx] = fobj(PopPos[bad_idx, :])
            
            # Reset lại bộ đếm để cho SCSO cơ hội hội tụ tiếp
            stagnation_count = 0
            
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})

    return make_monotonic(history)

# =============================================================================
# 5. MAPPING CHỈ SỐ HÀM BENCHMARK V3
# =============================================================================
# Các hàm benchmark V3 sử dụng (6 hàm còn lại):
# - max_absolute (index 3)
# - composite_quadratic (index 7)
# - schwefel_2_6_simple (index 13)
# - michalewicz_modified (index 15)
# - multimodal (index 16)
# - branin (index 17)

BENCHMARK_INDICES = [3, 7, 13, 15, 16, 17]

# =============================================================================
# 6. THỰC THI VÀ LƯU TRỮ
# =============================================================================
def run_experiment(pa_name, pa_logic_func):
    all_results = []
    for idx_position, idx in enumerate(BENCHMARK_INDICES):
        lb, ub = set_bounds(idx, dim)
        fobj = lambda x: benchmark_functions(x, idx)
        print(f"Đang chạy {pa_name} - {benchmark_names[idx_position]}...")
        
        log = pa_logic_func(idx, lb, ub, fobj)
        df = pd.DataFrame(log)
        df['Function'] = benchmark_names[idx_position]
        all_results.append(df)
    
    pd.concat(all_results).to_csv(f'{pa_name}_v3.csv', index=False)
    print(f"✓ Đã lưu {pa_name}_v3.csv")

if __name__ == "__main__":
    print("="*60)
    print("BẮT ĐẦU THỰC NGHIỆM COMBINE ABC-SCSO V3")
    print("Các hàm benchmark V3 (6 hàm còn lại):")
    print("  1. Max Absolute")
    print("  2. Composite Quadratic")
    print("  3. Schwefel 2.6 Simple")
    print("  4. Michalewicz Modified")
    print("  5. Multimodal")
    print("  6. Branin")
    print("="*60)
    
    run_experiment("ORIGINAL_ABC", lambda i, l, u, f: make_monotonic(ABC(N, T, l, u, dim, f, Init_Pops[0].copy())[2]))
    run_experiment("ORIGINAL_SCSO", lambda i, l, u, f: make_monotonic(SCSO(N, T, l, u, dim, f, Init_Pops[1].copy())[2]))
    run_experiment("PA1_abc_scso", logic_pa1)
    run_experiment("PA2_scso_abc", logic_pa2)
    run_experiment("PA3_interleaved_abc", lambda i, l, u, f: logic_interleaved(i, l, u, f, Init_Pops[4], True))
    run_experiment("PA4_interleaved_scso", lambda i, l, u, f: logic_interleaved(i, l, u, f, Init_Pops[5], False))
    run_experiment("PA5_parallel_share", logic_pa5)
    run_experiment("PA6_adaptive_rescue", logic_pa6_adaptive)
    
    print("\n" + "="*60)
    print("--- HOÀN TẤT TẤT CẢ 8 PHƯƠNG ÁN (ABC, SCSO, PA1-PA6) V3 ---")
    print("="*60)
