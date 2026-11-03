import os
import sys
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Đảm bảo import được module trong cùng thư mục dù chạy từ bất kỳ đâu
_current_dir = os.path.dirname(os.path.abspath(__file__))
if _current_dir not in sys.path:
    sys.path.insert(0, _current_dir)

from benchmark_func import (
    sphere, schwefel_2_22, schwefel_2_21, max_absolute, quartic_noise, 
    generalized_power, weighted_sphere, composite_quadratic, quartic_noise_simple, 
    rastrigin, rastrigin_modified, ackley, griewank, schwefel_2_6_simple, 
    weierstrass, michalewicz_modified, multimodal, branin
)

# Đảm bảo in tiếng Việt trên console Windows không bị lỗi encoding
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# =============================================================================
# 1. CẤU HÌNH VÀ THIẾT LẬP CƠ BẢN
# =============================================================================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "data_csv_benchmark")
IMAGE_DIR = os.path.join(BASE_DIR, "images_benchmark")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(IMAGE_DIR, exist_ok=True)

N = 50          # Số cá thể
T = 1000        # Số vòng lặp
dim = 100       # Số chiều


# CÁC HÀM BENCHMARK
benchmark_names = [
    "schwefel_2_21",
    "ackley",
    "generalized_power",
    "griewank",
    "schwefel_2_6_simple",
    "rastrigin_modified",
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
def init_populations(dim_val=None):
    global dim, Init_Pops
    if dim_val is not None:
        dim = dim_val
    lb_gen, ub_gen = set_bounds(7, dim)  # Dùng composite_quadratic (index 7) để init bounds
    PopPos_init_root = np.random.rand(N, dim) * (ub_gen - lb_gen) + lb_gen
    Init_Pops = [PopPos_init_root.copy() for _ in range(10)]
    return Init_Pops

Init_Pops = init_populations(dim)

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
        limit = dim
    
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
# 4. HELPER FUNCTIONS CHO PA7 - ADAPTIVE DUAL-PHASE HYBRID
# =============================================================================

def calculate_diversity(pop_fit):
    """Đo độ đa dạng của quần thể"""
    if len(pop_fit) == 0:
        return 0.0
    mean_fit = np.mean(pop_fit)
    if abs(mean_fit) < 1e-10:
        return np.std(pop_fit)
    return np.std(pop_fit) / abs(mean_fit)

def get_phase(iteration, total_iterations):
    """Xác định phase hiện tại - SCSO dominant strategy"""
    ratio = iteration / total_iterations
    if ratio < 0.6:  # Extend SCSO exploration phase
        return 1  # Pure SCSO Exploration
    elif ratio < 0.95:  # SCSO continues with adaptive ABC boost
        return 2  # SCSO-dominant Adaptive
    else:
        return 3  # Final intensive search

def scso_exploration_update(PopPos, pop_fit, best_x, lb, ub, fobj, sensitivity=2.0):
    """SCSO update với focus vào exploration"""
    N, dim = PopPos.shape
    rG = sensitivity  # High sensitivity for exploration
    
    for i in range(N):
        R = 2 * rG * np.random.rand() - rG
        r = rG * np.random.rand()
        rand_idx = np.random.randint(0, N)
        pos_c = PopPos[rand_idx]
        theta = np.random.uniform(0, 360)
        
        if abs(R) > 1:
            new_pos = r * (best_x - np.random.rand() * pos_c)
        else:
            pos_rnd = np.abs(np.random.rand() * best_x - pos_c)
            new_pos = best_x - r * pos_rnd * np.cos(np.radians(theta))
        
        new_pos = SpaceBound(new_pos, ub, lb)
        new_fit = fobj(new_pos)
        
        if new_fit < pop_fit[i]:
            PopPos[i, :], pop_fit[i] = new_pos, new_fit
    
    return PopPos, pop_fit

def abc_local_search_update(PopPos, pop_fit, trial, lb, ub, dim, fobj):
    """ABC Employed + Onlooker cho local search - Enhanced multi-dimension"""
    N = len(pop_fit)
    
    # Employed Bee - Update multiple dimensions for stronger local search
    for i in range(N):
        k = np.random.choice([j for j in range(N) if j != i])
        # Update 3-5 random dimensions instead of just 1
        num_dims = np.random.randint(3, min(6, dim+1))
        dims_to_update = np.random.choice(dim, num_dims, replace=False)
        
        new_pos = PopPos[i, :].copy()
        for j in dims_to_update:
            phi = np.random.uniform(-1.5, 1.5)  # Wider range for stronger perturbation
            new_pos[j] = PopPos[i, j] + phi * (PopPos[i, j] - PopPos[k, j])
        
        new_pos = SpaceBound(new_pos, ub, lb)
        new_fit = fobj(new_pos)
        
        if new_fit < pop_fit[i]:
            PopPos[i, :], pop_fit[i] = new_pos, new_fit
            trial[i] = 0
        else:
            trial[i] += 1
    
    return PopPos, pop_fit, trial

def abc_full_update(PopPos, pop_fit, trial, lb, ub, dim, fobj, best_idx, limit=50):
    """ABC Full với Scout mechanism"""
    PopPos, pop_fit, trial = abc_local_search_update(PopPos, pop_fit, trial, lb, ub, dim, fobj)
    
    # Scout Bee
    for i in range(len(pop_fit)):
        if trial[i] > limit and i != best_idx:
            PopPos[i, :] = lb + np.random.rand(dim) * (ub - lb)
            pop_fit[i] = fobj(PopPos[i, :])
            trial[i] = 0
    
    return PopPos, pop_fit, trial

# =============================================================================
# 5. LOGIC CÁC PHƯƠNG ÁN LAI (PA1 - PA7) VỚI MONOTONIC LOGGING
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

def logic_pa8_scso_abc_final_polish(idx, lb, ub, fobj):
    """
    PA8: SCSO with Selective ABC Final Intensification
    
    Chiến lược "SCSO-First, ABC-Assist":
    - 0-95% iterations: Pure SCSO (để SCSO tự do breakthrough)
    - 95-100% iterations: ABC local intensification around best solutions
    - Emergency: ABC Scout chỉ khi stuck cực kỳ lâu (>50 iters)
    
    Lý do:
    - SCSO có breakthrough đột ngột ở iteration muộn (800-900/1000)
    - Các PA khác làm gián đoạn momentum này
    - ABC chỉ nên polish ở cuối, không nên can thiệp sớm
    """
    # Parameters
    FINAL_POLISH_START = int(0.95 * T)  # ABC chỉ hoạt động ở 5% cuối
    EMERGENCY_PATIENCE = 50  # Chỉ rescue khi stuck CỰC kỳ lâu
    
    # Initialize
    PopPos = Init_Pops[9].copy()
    pop_fit = np.array([fobj(p) for p in PopPos])
    best_idx = np.argmin(pop_fit)
    best_f, best_x = pop_fit[best_idx], PopPos[best_idx, :].copy()
    
    stagnation_count = 0
    history = []
    
    for it in range(T):
        # ===== PHASE 1: Pure SCSO (0-95% iterations) =====
        if it < FINAL_POLISH_START:
            # Standard SCSO update
            scso_sensitivity = 2.0
            rG = scso_sensitivity - (scso_sensitivity * it / T)
            
            for i in range(N):
                r = rG * np.random.rand()
                theta = np.random.uniform(0, 360)
                rand_idx = np.random.randint(0, N)
                pos_c = PopPos[rand_idx]
                
                R = 2 * rG * np.random.rand() - rG
                
                if abs(R) > 1:  # Exploration
                    new_pos = r * (best_x - np.random.rand() * pos_c)
                else:  # Exploitation
                    pos_rnd = np.abs(np.random.rand() * best_x - pos_c)
                    new_pos = best_x - r * pos_rnd * np.cos(np.radians(theta))
                
                new_pos = SpaceBound(new_pos, ub, lb)
                new_fit = fobj(new_pos)
                
                if new_fit < pop_fit[i]:
                    PopPos[i, :], pop_fit[i] = new_pos, new_fit
        
        # ===== PHASE 2: ABC Final Polish (95-100% iterations) =====
        else:
            # Intensive local search around best solutions using ABC
            # Focus on top 50% individuals
            sorted_indices = np.argsort(pop_fit)
            top_half = sorted_indices[:N//2]
            
            for i in top_half:
                # ABC Employed Bee - Multi-dimension update
                k = np.random.choice([j for j in range(N) if j != i])
                
                # Update 3-5 dimensions for stronger local search
                num_dims = min(np.random.randint(3, 6), dim)
                dims_to_update = np.random.choice(dim, num_dims, replace=False)
                
                new_pos = PopPos[i, :].copy()
                for d in dims_to_update:
                    phi = np.random.uniform(-2.0, 2.0)  # Wider range
                    new_pos[d] = PopPos[i, d] + phi * (PopPos[i, d] - PopPos[k, d])
                
                new_pos = SpaceBound(new_pos, ub, lb)
                new_fit = fobj(new_pos)
                
                if new_fit < pop_fit[i]:
                    PopPos[i, :], pop_fit[i] = new_pos, new_fit
            
            # Also try perturbation around global best
            for i in sorted_indices[N//2:]:
                # Guided by best solution with small perturbation
                noise = np.random.randn(dim) * (ub - lb) * 0.01
                new_pos = best_x + noise
                new_pos = SpaceBound(new_pos, ub, lb)
                new_fit = fobj(new_pos)
                
                if new_fit < pop_fit[i]:
                    PopPos[i, :], pop_fit[i] = new_pos, new_fit
        
        # ===== UPDATE BEST =====
        current_best = np.min(pop_fit)
        if current_best < best_f - 1e-12:
            best_idx = np.argmin(pop_fit)
            best_f, best_x = current_best, PopPos[best_idx, :].copy()
            stagnation_count = 0
        else:
            stagnation_count += 1
        
        # ===== EMERGENCY RESCUE (Very rare, only for extreme stagnation) =====
        if stagnation_count > EMERGENCY_PATIENCE:
            # ABC Scout on worst 15% only
            worst_indices = np.argsort(pop_fit)[-N//7:]
            
            for wi in worst_indices:
                if wi != best_idx:  # Never touch best
                    # Random restart in search space
                    PopPos[wi] = lb + np.random.rand(dim) * (ub - lb)
                    pop_fit[wi] = fobj(PopPos[wi])
            
            stagnation_count = 0
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    return make_monotonic(history)

def logic_pa7_adaptive_dual_phase(idx, lb, ub, fobj):
    """
    PA7: SCSO-Dominant Hybrid with Strategic ABC Boost
    - Ưu tiên SCSO làm engine chính
    - Chỉ inject ABC khi stagnation hoặc diversity cực thấp
    - ABC có vai trò "catalyst" thay vì "co-pilot"
    """
    # Parameters - Tối ưu cho SCSO dominant
    DIVERSITY_THRESHOLD = 0.05  # Giảm threshold - chỉ dùng ABC khi gần hội tụ hoàn toàn
    PATIENCE = 20  # Giảm patience để rescue nhanh hơn
    ABC_INJECTION_RATIO = 0.3  # Chỉ apply ABC cho 30% quần thể mỗi lần
    
    # Initialize
    PopPos = Init_Pops[9].copy()
    pop_fit = np.array([fobj(p) for p in PopPos])
    best_idx = np.argmin(pop_fit)
    best_f, best_x = pop_fit[best_idx], PopPos[best_idx, :].copy()
    
    stagnation_count = 0
    trial = np.zeros(N, dtype=int)
    history = []
    consecutive_no_improve = 0  # Track consecutive iterations without improvement
    
    for it in range(T):
        phase = get_phase(it, T)
        diversity = calculate_diversity(pop_fit)
        
        # === PHASE LOGIC - SCSO DOMINANT ===
        if phase == 1:
            # Pure SCSO Exploration với maximum sensitivity
            PopPos, pop_fit = scso_exploration_update(PopPos, pop_fit, best_x, lb, ub, fobj, sensitivity=2.5)
        
        elif phase == 2:
            # SCSO continues as main engine
            # Dynamically adjust sensitivity based on diversity
            current_sensitivity = 2.0 if diversity > 0.1 else 1.5
            PopPos, pop_fit = scso_exploration_update(PopPos, pop_fit, best_x, lb, ub, fobj, sensitivity=current_sensitivity)
            
            # Strategic ABC injection ONLY when stuck AND low diversity
            if consecutive_no_improve > 15 and diversity < DIVERSITY_THRESHOLD:
                # Apply ABC to worst performers only
                num_abc = int(N * ABC_INJECTION_RATIO)
                worst_indices = np.argsort(pop_fit)[-num_abc:]
                
                for wi in worst_indices:
                    # ABC local perturbation
                    k = np.random.choice([j for j in range(N) if j != wi])
                    num_dims = np.random.randint(2, min(5, dim+1))
                    dims_to_update = np.random.choice(dim, num_dims, replace=False)
                    
                    new_pos = PopPos[wi, :].copy()
                    for d in dims_to_update:
                        phi = np.random.uniform(-1.5, 1.5)
                        new_pos[d] = PopPos[wi, d] + phi * (PopPos[wi, d] - PopPos[k, d])
                    
                    new_pos = SpaceBound(new_pos, ub, lb)
                    new_fit = fobj(new_pos)
                    
                    if new_fit < pop_fit[wi]:
                        PopPos[wi, :], pop_fit[wi] = new_pos, new_fit
                
                consecutive_no_improve = 0  # Reset after ABC injection
        
        else:  # phase == 3 - Final intensive phase
            # SCSO với reduced sensitivity cho fine-tuning
            PopPos, pop_fit = scso_exploration_update(PopPos, pop_fit, best_x, lb, ub, fobj, sensitivity=1.0)
            
            # Occasional ABC boost for stuck individuals
            if it % 10 == 0:
                stuck_indices = np.where(trial > 30)[0]
                for si in stuck_indices:
                    if si != best_idx:  # Don't touch best solution
                        PopPos[si, :] = best_x + np.random.randn(dim) * (ub - lb) * 0.05
                        PopPos[si, :] = SpaceBound(PopPos[si, :], ub, lb)
                        pop_fit[si] = fobj(PopPos[si, :])
                        trial[si] = 0
        
        # === UPDATE BEST & TRACKING ===
        current_best = np.min(pop_fit)
        if current_best < best_f - 1e-10:  # Improvement threshold
            best_idx = np.argmin(pop_fit)
            best_f, best_x = current_best, PopPos[best_idx, :].copy()
            stagnation_count = 0
            consecutive_no_improve = 0
        else:
            stagnation_count += 1
            consecutive_no_improve += 1
        
        # Update trial counter for all individuals
        for i in range(N):
            if pop_fit[i] > best_f:
                trial[i] += 1
        
        # === AGGRESSIVE RESCUE MECHANISM ===
        if stagnation_count > PATIENCE:
            # Strong SCSO-based disturbance
            worst_ratio = 0.25 if stagnation_count > PATIENCE * 1.5 else 0.15
            worst_indices = np.argsort(pop_fit)[-int(N * worst_ratio):]
            
            for wi in worst_indices:
                # SCSO extreme exploration jump
                rG = 3.0  # Very high sensitivity
                R = 2 * rG * np.random.rand() - rG
                rand_vector = np.random.uniform(lb, ub, dim)
                
                if abs(R) > 1:
                    PopPos[wi] = R * (best_x - np.random.rand() * rand_vector)
                else:
                    PopPos[wi] = best_x + np.random.uniform(-1, 1, dim) * (ub - lb) * 0.2
                
                PopPos[wi] = SpaceBound(PopPos[wi], ub, lb)
                pop_fit[wi] = fobj(PopPos[wi])
                trial[wi] = 0
            
            stagnation_count = 0
            consecutive_no_improve = 0
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    return make_monotonic(history)

# =============================================================================

BENCHMARK_INDICES = [2, 11, 5, 6, 13, 10]

# =============================================================================
# 6. THỰC THI VÀ LƯU TRỮ
# =============================================================================
def run_experiment(pa_name, pa_logic_func):
    all_results = []
    for idx_position, idx in enumerate(BENCHMARK_INDICES):
        lb, ub = set_bounds(idx, dim)
        fobj = lambda x: benchmark_functions(x, idx)
        print(f"Đang chạy {pa_name} - {benchmark_names[idx_position]} (dim={dim})...")
        
        log = pa_logic_func(idx, lb, ub, fobj)
        df = pd.DataFrame(log)
        df['Function'] = benchmark_names[idx_position]
        all_results.append(df)
    
    csv_filename = f"{pa_name}_{dim}D_final.csv"
    csv_path = os.path.join(DATA_DIR, csv_filename)
    pd.concat(all_results).to_csv(csv_path, index=False)
    print(f"✓ Đã lưu {csv_path}")

def save_visualization(target_dim):
    """Vẽ và lưu biểu đồ hội tụ cho số chiều target_dim vào thư mục images_benchmark"""
    def load_csv(path):
        if os.path.exists(path):
            return pd.read_csv(path)
        alt = path.replace("D_final.csv", "_final.csv")
        if os.path.exists(alt):
            return pd.read_csv(alt)
        return None

    data_sources = [
        ("ABC", load_csv(os.path.join(DATA_DIR, f"ORIGINAL_ABC_{target_dim}D_final.csv")), "#1f77b4", "-."),
        ("SCSO", load_csv(os.path.join(DATA_DIR, f"ORIGINAL_SCSO_{target_dim}D_final.csv")), "#ff7f0e", "--"),
        # ("PA1 ABC→SCSO", load_csv(os.path.join(DATA_DIR, f"PA1_abc_scso_{target_dim}D_final.csv")), "#2ca02c", "-"),
        # ("PA2 SCSO→ABC", load_csv(os.path.join(DATA_DIR, f"PA2_scso_abc_{target_dim}D_final.csv")), "#d62728", "--"),
        # ("PA3 Interleave ABC", load_csv(os.path.join(DATA_DIR, f"PA3_interleaved_abc_{target_dim}D_final.csv")), "#4adf99", "-"),
        # ("PA4 Interleave SCSO", load_csv(os.path.join(DATA_DIR, f"PA4_interleaved_scso_{target_dim}D_final.csv")), "#8c564b", "-"),
        ("BSCO", load_csv(os.path.join(DATA_DIR, f"PA5_parallel_share_{target_dim}D_final.csv")), "#6c26d5", "-"),
        # ("PA6 Adaptive Rescue", load_csv(os.path.join(DATA_DIR, f"PA6_adaptive_rescue_{target_dim}D_final.csv")), "#cf17c3", ":"),
        # ("PA7 Dual-Phase", load_csv(os.path.join(DATA_DIR, f"PA7_adaptive_dual_phase_{target_dim}D_final.csv")), "#17becf", "-"),
        # ("PA8 Final Polish", load_csv(os.path.join(DATA_DIR, f"PA8_scso_abc_final_polish_{target_dim}D_final.csv")), "#00FF00", "-"),
    ]

    has_data = any(df is not None for _, df, _, _ in data_sources)
    if not has_data:
        print(f"[WARN] Không tìm thấy dữ liệu để lưu ảnh cho dim = {target_dim}")
        return

    plt.figure(figsize=(18, 10))
    for i, func in enumerate(benchmark_names):
        ax = plt.subplot(2, 3, i + 1)
        for label, df, color, style in data_sources:
            if df is None:
                continue
            df_func = df[df["Function"] == func]
            if df_func.empty:
                continue
            ax.plot(
                df_func["Iteration"],
                np.log10(df_func["Best_Fitness"].where(df_func["Best_Fitness"] > 0)),
                label=label,
                color=color,
                linestyle=style,
                linewidth=1.5,
            )
        ax.set_title(f"{func} (Dim={target_dim})")
        ax.set_xlabel("Iteration")
        ax.set_ylabel("log10(Best Fitness)")
        ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.6)
        ax.legend(loc="best", fontsize=7, framealpha=0.9)

    plt.tight_layout()
    img_name = f"ABC_SCSO_all_methods_{target_dim}D_final.png"
    img_path = os.path.join(IMAGE_DIR, img_name)
    plt.savefig(img_path, dpi=150)
    plt.close()
    print(f"✓ Đã lưu biểu đồ vào: {img_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chạy thực nghiệm Combine ABC-SCSO Final")
    parser.add_argument("pos_dim", nargs="?", type=int, help="Số chiều (dim)")
    parser.add_argument("--dim", "-d", type=int, default=None, help="Số chiều (dim)")
    args, _ = parser.parse_known_args()

    selected_dim = args.dim if args.dim is not None else (args.pos_dim if args.pos_dim is not None else dim)
    if selected_dim != dim:
        init_populations(selected_dim)

    print("="*60)
    print(f"BẮT ĐẦU THỰC NGHIỆM COMBINE ABC-SCSO FINAL (DIM = {dim})")
    print("Các hàm benchmark FINAL được chọn:")
    print("  1. Schwefel 2.21")
    print("  2. Ackley")
    print("  3. Generalized Power")
    print("  4. Michalewicz Modified")
    print("  5. Schwefel 2.6 Simple")
    print("  6. Rastrigin Modified")
    print("="*60)
    
    run_experiment("ORIGINAL_ABC", lambda i, l, u, f: make_monotonic(ABC(N, T, l, u, dim, f, Init_Pops[0].copy())[2]))
    run_experiment("ORIGINAL_SCSO", lambda i, l, u, f: make_monotonic(SCSO(N, T, l, u, dim, f, Init_Pops[1].copy())[2]))
    # run_experiment("PA1_abc_scso", logic_pa1)
    # run_experiment("PA2_scso_abc", logic_pa2)
    # run_experiment("PA3_interleaved_abc", lambda i, l, u, f: logic_interleaved(i, l, u, f, Init_Pops[4], True))
    # run_experiment("PA4_interleaved_scso", lambda i, l, u, f: logic_interleaved(i, l, u, f, Init_Pops[5], False))
    run_experiment("PA5_parallel_share", logic_pa5)
    # run_experiment("PA6_adaptive_rescue", logic_pa6_adaptive)
    # run_experiment("PA7_adaptive_dual_phase", logic_pa7_adaptive_dual_phase)
    # run_experiment("PA8_scso_abc_final_polish", logic_pa8_scso_abc_final_polish)
    
    print("\n" + "="*60)
    print(f"--- HOÀN TẤT THỰC NGHIỆM CHO DIM = {dim} ---")
    print("="*60)

    # Tự động xuất biểu đồ vào images_benchmark
    print(f"\nĐang tạo và lưu biểu đồ so sánh vào {IMAGE_DIR}...")
    save_visualization(dim)
