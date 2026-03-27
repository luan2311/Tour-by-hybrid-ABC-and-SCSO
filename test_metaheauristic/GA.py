import numpy as np
import pandas as pd
import random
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
dim = 30       # Số chiều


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
# 3. THUẬT TOÁN GA (GENETIC ALGORITHM)
# =============================================================================



def GA(N, T, lb, ub, dim, fobj, PopPos_in=None, mutation_rate=0.1, crossover_rate=0.9, 
       tournament_size=3, elitism_rate=0.1):
    """
    Genetic Algorithm (Thuật toán di truyền)
    
    Parameters:
        N: Kích thước quần thể
        T: Số vòng lặp (thế hệ)
        lb: Cận dưới
        ub: Cận trên
        dim: Số chiều
        fobj: Hàm mục tiêu
        PopPos_in: Quần thể khởi tạo (nếu có)
        mutation_rate: Tỷ lệ đột biến
        crossover_rate: Tỷ lệ lai ghép
        tournament_size: Kích thước giải đấu
        elitism_rate: Tỷ lệ elite được giữ lại
    
    Returns:
        best_f: Giá trị fitness tốt nhất
        PopPos: Quần thể cuối cùng
        history: Lịch sử fitness theo từng iteration
    """
    # Khởi tạo quần thể
    PopPos = PopPos_in.copy() if PopPos_in is not None else np.random.uniform(lb, ub, (N, dim))
    pop_fit = np.array([fobj(p) for p in PopPos])
    
    # Tìm cá thể tốt nhất
    best_idx = np.argmin(pop_fit)
    best_f, best_x = pop_fit[best_idx], PopPos[best_idx, :].copy()
    history = []
    
    elite_size = int(N * elitism_rate)
    
    for it in range(T):
        # --- 1. Selection + Crossover + Mutation ---
        next_population = []
        
        # Elitism: Giữ lại các cá thể tốt nhất
        if elite_size > 0:
            sorted_indices = np.argsort(pop_fit)
            for i in range(elite_size):
                next_population.append(PopPos[sorted_indices[i]].copy())
        
        # Tạo thế hệ mới
        while len(next_population) < N:
            # Tournament Selection
            parent1 = tournament_selection(PopPos, pop_fit, tournament_size)
            parent2 = tournament_selection(PopPos, pop_fit, tournament_size)
            
            # Crossover
            child1, child2 = single_point_crossover(parent1, parent2, crossover_rate)
            
            # Mutation
            child1 = mutate(child1, mutation_rate, lb, ub)
            child2 = mutate(child2, mutation_rate, lb, ub)
            
            next_population.append(child1)
            if len(next_population) < N:
                next_population.append(child2)
        
        # Cập nhật quần thể
        PopPos = np.array(next_population[:N])
        pop_fit = np.array([fobj(p) for p in PopPos])
        
        # --- 2. Update Best Solution ---
        if np.min(pop_fit) < best_f:
            best_idx = np.argmin(pop_fit)
            best_f, best_x = pop_fit[best_idx], PopPos[best_idx, :].copy()
        
        history.append({'Iteration': it + 1, 'Best_Fitness': best_f})
    
    return best_f, PopPos, history


def tournament_selection(population, fitness_values, tournament_size=3):
    """Chọn một cá thể bố/mẹ bằng phương pháp giải đấu (Tournament Selection)"""
    selected_indices = random.sample(range(len(population)), tournament_size)
    selected_fitness = [fitness_values[i] for i in selected_indices]
    best_idx = selected_indices[np.argmin(selected_fitness)]
    return population[best_idx].copy()


def single_point_crossover(parent1, parent2, crossover_rate=0.9):
    """Lai ghép một điểm (Single-Point Crossover) giữa hai bố mẹ"""
    if random.random() < crossover_rate:
        crossover_point = random.randint(1, len(parent1) - 1)
        child1 = np.concatenate([parent1[:crossover_point], parent2[crossover_point:]])
        child2 = np.concatenate([parent2[:crossover_point], parent1[crossover_point:]])
    else:
        child1, child2 = parent1.copy(), parent2.copy()
    return child1, child2


def mutate(individual, mutation_rate, lb, ub):
    """Đột biến cá thể (Mutation)"""
    for i in range(len(individual)):
        if random.random() < mutation_rate:
            individual[i] = np.random.uniform(lb[i], ub[i])
    return SpaceBound(individual, ub, lb)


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
    print("BẮT ĐẦU THỰC NGHIỆM GENETIC ALGORITHM")
    print("Các hàm benchmark được chọn:")
    print("  1. Schwefel 2.21")
    print("  2. Ackley")
    print("  3. Generalized Power")
    print("  4. Griewank")
    print("  5. Schwefel 2.6 Simple")
    print("  6. Rastrigin Modified")
    print("="*60)
    
    run_experiment("GA", lambda i, l, u, f: make_monotonic(GA(N, T, l, u, dim, f, Init_Pops[0].copy())[2]))
    
    print("\n" + "="*60)
    print("--- HOÀN TẤT THUẬT TOÁN GA ---")
    print("="*60)

