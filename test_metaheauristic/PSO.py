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
N = 50          # Số hạt (particles)
T = 1000        # Số vòng lặp
dim = 30        # Số chiều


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
lb_gen, ub_gen = set_bounds(7, dim)  # Dùng composite_quadratic (index 7) để init bounds
PopPos_init_root = np.random.rand(N, dim) * (ub_gen - lb_gen) + lb_gen

# Mỗi PA và thuật toán gốc sẽ dùng một bản copy riêng để đảm bảo khách quan
Init_Pops = [PopPos_init_root.copy() for _ in range(10)]

# =============================================================================
# 3. THUẬT TOÁN PSO (PARTICLE SWARM OPTIMIZATION)
# =============================================================================


def PSO(N, T, lb, ub, dim, fobj, PopPos_in=None, w=0.7298, c1=1.49618, c2=1.49618):
    """
    Particle Swarm Optimization (Thuật toán tối ưu bầy đàn)
    
    Parameters:
        N: Số lượng hạt
        T: Số vòng lặp
        lb: Cận dưới
        ub: Cận trên
        dim: Số chiều
        fobj: Hàm mục tiêu
        PopPos_in: Quần thể khởi tạo (nếu có)
        w: Trọng số quán tính (inertia weight)
        c1: Hệ số nhận thức (cognitive parameter)
        c2: Hệ số xã hội (social parameter)
    
    Returns:
        best_f: Giá trị fitness tốt nhất
        PopPos: Quần thể cuối cùng
        history: Lịch sử fitness theo từng iteration
    """
    # Khởi tạo quần thể hạt
    PopPos = PopPos_in.copy() if PopPos_in is not None else np.random.uniform(lb, ub, (N, dim))
    
    # Khởi tạo vận tốc
    v_max = np.abs(ub - lb)
    velocities = np.random.uniform(-v_max, v_max, (N, dim))
    v_min = -v_max
    
    # Đánh giá fitness ban đầu
    pop_fit = np.array([fobj(p) for p in PopPos])
    
    # Khởi tạo personal best (pbest)
    pbest_positions = PopPos.copy()
    pbest_fitness = pop_fit.copy()
    
    # Khởi tạo global best (gbest)
    best_idx = np.argmin(pbest_fitness)
    best_f = pbest_fitness[best_idx]
    best_x = pbest_positions[best_idx].copy()
    
    history = []
    
    for it in range(T):
        # --- 1. Update Velocity and Position ---
        for i in range(N):
            # Tạo các số ngẫu nhiên
            r1 = np.random.rand(dim)
            r2 = np.random.rand(dim)
            
            # Cập nhật vận tốc theo công thức PSO
            # v = w*v + c1*r1*(pbest - x) + c2*r2*(gbest - x)
            velocities[i] = (w * velocities[i] + 
                           c1 * r1 * (pbest_positions[i] - PopPos[i]) + 
                           c2 * r2 * (best_x - PopPos[i]))
            
            # Giới hạn vận tốc
            velocities[i] = np.clip(velocities[i], v_min, v_max)
            
            # Cập nhật vị trí
            PopPos[i] = PopPos[i] + velocities[i]
            PopPos[i] = SpaceBound(PopPos[i], ub, lb)
        
        # --- 2. Evaluate Fitness ---
        pop_fit = np.array([fobj(p) for p in PopPos])
        
        # --- 3. Update Personal Best ---
        for i in range(N):
            if pop_fit[i] < pbest_fitness[i]:
                pbest_fitness[i] = pop_fit[i]
                pbest_positions[i] = PopPos[i].copy()
        
        # --- 4. Update Global Best ---
        current_best_idx = np.argmin(pbest_fitness)
        if pbest_fitness[current_best_idx] < best_f:
            best_f = pbest_fitness[current_best_idx]
            best_x = pbest_positions[current_best_idx].copy()
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    return best_f, PopPos, history


# =============================================================================
# 4. BENCHMARK INDICES
# =============================================================================
BENCHMARK_INDICES = [2, 11, 5, 12, 13, 10]


# =============================================================================
# 5. THỰC THI VÀ LƯU TRỮ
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
    
    pd.concat(all_results).to_csv(f'{pa_name}_final.csv', index=False)
    print(f"✓ Đã lưu {pa_name}_final.csv")


if __name__ == "__main__":
    print("="*60)
    print("BẮT ĐẦU THỰC NGHIỆM PARTICLE SWARM OPTIMIZATION")
    print("Các hàm benchmark được chọn:")
    print("  1. Schwefel 2.21")
    print("  2. Ackley")
    print("  3. Generalized Power")
    print("  4. Griewank")
    print("  5. Schwefel 2.6 Simple")
    print("  6. Rastrigin Modified")
    print("="*60)
    
    run_experiment("PSO", lambda i, l, u, f: make_monotonic(PSO(N, T, l, u, dim, f, Init_Pops[0].copy())[2]))
    
    print("\n" + "="*60)
    print("--- HOÀN TẤT THUẬT TOÁN PSO ---")
    print("="*60)
