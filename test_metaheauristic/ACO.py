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
N = 50          # Số kiến (ants)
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
# 3. THUẬT TOÁN ACO (ANT COLONY OPTIMIZATION)
# =============================================================================

def ACO(N, T, lb, ub, dim, fobj, PopPos_in=None, alpha=1.0, beta=2.0, rho=0.5, q=100):
    """
    Ant Colony Optimization for Continuous Domains (ACOR)
    
    Parameters:
        N: Số lượng kiến
        T: Số vòng lặp
        lb: Cận dưới
        ub: Cận trên
        dim: Số chiều
        fobj: Hàm mục tiêu
        PopPos_in: Quần thể khởi tạo (nếu có)
        alpha: Trọng số của pheromone
        beta: Trọng số của heuristic information
        rho: Tỷ lệ bay hơi pheromone (evaporation rate)
        q: Hằng số pheromone
    
    Returns:
        best_f: Giá trị fitness tốt nhất
        PopPos: Quần thể cuối cùng (archive)
        history: Lịch sử fitness theo từng iteration
    """
    # Khởi tạo archive (solution archive) - Lưu trữ k giải pháp tốt nhất
    k = min(N, 50)  # Kích thước archive
    
    if PopPos_in is not None:
        # Sử dụng quần thể khởi tạo
        archive = PopPos_in[:k].copy()
    else:
        archive = np.random.uniform(lb, ub, (k, dim))
    
    # Đánh giá fitness của archive
    archive_fitness = np.array([fobj(sol) for sol in archive])
    
    # Sắp xếp archive theo fitness
    sorted_indices = np.argsort(archive_fitness)
    archive = archive[sorted_indices]
    archive_fitness = archive_fitness[sorted_indices]
    
    # Khởi tạo best solution
    best_f = archive_fitness[0]
    best_x = archive[0].copy()
    
    # Tính trọng số cho mỗi solution trong archive
    q_val = 0.01  # Locality parameter
    
    history = []
    
    for it in range(T):
        # --- 1. Tính trọng số cho từng giải pháp trong archive ---
        weights = np.zeros(k)
        for i in range(k):
            weights[i] = (1.0 / (q_val * k * np.sqrt(2 * np.pi))) * np.exp(-((i) ** 2) / (2 * q_val ** 2 * k ** 2))
        
        weights = weights / np.sum(weights)  # Chuẩn hóa
        
        # --- 2. Tạo giải pháp mới bởi các kiến ---
        new_solutions = np.zeros((N, dim))
        
        for ant in range(N):
            # Chọn một giải pháp từ archive dựa trên xác suất (roulette wheel selection)
            selected_idx = np.random.choice(k, p=weights)
            selected_solution = archive[selected_idx]
            
            # Tính standard deviation cho mỗi chiều
            sigma = np.zeros(dim)
            for d in range(dim):
                sum_diff = 0
                for i in range(k):
                    sum_diff += np.abs(archive[i, d] - archive[selected_idx, d])
                sigma[d] = rho * (sum_diff / (k - 1)) if k > 1 else 0.1 * (ub[d] - lb[d])
                
                # Tránh sigma quá nhỏ
                if sigma[d] < 1e-10:
                    sigma[d] = 0.1 * (ub[d] - lb[d])
            
            # Tạo giải pháp mới bằng cách thêm nhiễu Gaussian
            new_solutions[ant] = selected_solution + np.random.randn(dim) * sigma
            new_solutions[ant] = SpaceBound(new_solutions[ant], ub, lb)
        
        # --- 3. Đánh giá fitness của giải pháp mới ---
        new_fitness = np.array([fobj(sol) for sol in new_solutions])
        
        # --- 4. Cập nhật archive ---
        # Kết hợp archive cũ và giải pháp mới
        combined_solutions = np.vstack([archive, new_solutions])
        combined_fitness = np.concatenate([archive_fitness, new_fitness])
        
        # Sắp xếp và chọn k giải pháp tốt nhất
        sorted_indices = np.argsort(combined_fitness)
        archive = combined_solutions[sorted_indices[:k]]
        archive_fitness = combined_fitness[sorted_indices[:k]]
        
        # --- 5. Cập nhật best solution ---
        if archive_fitness[0] < best_f:
            best_f = archive_fitness[0]
            best_x = archive[0].copy()
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    # Tạo PopPos từ archive cho consistency với các thuật toán khác
    PopPos = np.zeros((N, dim))
    PopPos[:k] = archive
    # Điền phần còn lại bằng các giải pháp ngẫu nhiên gần best solution
    for i in range(k, N):
        PopPos[i] = best_x + np.random.randn(dim) * 0.1 * (ub - lb)
        PopPos[i] = SpaceBound(PopPos[i], ub, lb)
    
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
    print(f"✓ Đã lưu {pa_name}.csv")


if __name__ == "__main__":
    print("="*60)
    print("BẮT ĐẦU THỰC NGHIỆM ANT COLONY OPTIMIZATION")
    print("Các hàm benchmark được chọn:")
    print("  1. Schwefel 2.21")
    print("  2. Ackley")
    print("  3. Generalized Power")
    print("  4. Griewank")
    print("  5. Schwefel 2.6 Simple")
    print("  6. Rastrigin Modified")
    print("="*60)
    
    run_experiment("ACO", lambda i, l, u, f: make_monotonic(ACO(N, T, l, u, dim, f, Init_Pops[0].copy())[2]))
    
    print("\n" + "="*60)
    print("--- HOÀN TẤT THUẬT TOÁN ACO ---")
    print("="*60)
