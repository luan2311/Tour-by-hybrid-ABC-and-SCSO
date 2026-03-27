import numpy as np
import math
import random
from matplotlib import pyplot as plt


def fitness_func(x):
    return np.sum(x**2)

def khoi_tao_tham_so(so_vong_lap):
    tham_so = {
        'max_iter': so_vong_lap,  # Số vòng lặp tối đa
        'pop_size': 3,            # Số lượng cá thể trong quần thể
        'dim': 3,                 # Số chiều không gian (3D)
        'lb': [-10, -10, -10],    # Giới hạn dưới các chiều
        'ub': [10, 10, 10],       # Giới hạn trên các chiều
        'limit': 9                # Giới hạn số lần không cải thiện
    }
    return tham_so

def khoi_tao_quan_the_ABC(tham_so):
    """Tạo quần thể ban đầu theo Artificial Bee Colony (ABC)"""
    pop_size = tham_so['pop_size']
    dim = tham_so['dim']
    lb = np.array(tham_so['lb'])
    ub = np.array(tham_so['ub'])
    
    quan_the = []
    for _ in range(pop_size):
        ca_the = []
        for d in range(dim):
            # Khởi tạo theo công thức ABC
            x = lb[d] + random.random() * (ub[d] - lb[d])
            ca_the.append(x)
        quan_the.append(ca_the)
    
    quan_the = np.array(quan_the)
    
    # Khởi tạo trial = 0 cho từng cá thể
    trial = np.zeros(pop_size, dtype=int)
    
    return quan_the, trial


# tham_so = {
#         'pop_size': 3,            # Số lượng cá thể trong quần thể
#         'dim': 3,                 # Số chiều không gian (3D)
#         'lb': [-10, -10, -10],    # Giới hạn dưới các chiều
#         'ub': [10, 10, 10],       # Giới hạn trên các chiều
#         'limit': 9                # Giới hạn số lần không cải thiện
#     }
# quan_the, trial = khoi_tao_quan_the_ABC(tham_so)
# print("Quần thể:\n", quan_the)
# print("Trial:\n", trial)

def fitness_chuan_hoa(fitness):
    if fitness > 0:
        return 1 / (1 + fitness)
    else:
        return 1 + abs(fitness)

def employed_bee_phase(P, fit, fit_norm, trial, lb, ub):
    Np, dim = P.shape
    for i in range(Np):
        # chọn 1 cộng sự khác i
        k = random.choice([j for j in range(Np) if j != i])
        j = random.randint(0, dim-1)
        phi = random.uniform(-1, 1)

        # tạo nguồn mới
        new_pos = P[i].copy()
        new_pos[j] = P[i][j] + phi * (P[i][j] - P[k][j])

        # kiểm tra bound
        new_pos = np.clip(new_pos, lb, ub)

        # tính toán
        new_fit = fitness_func(new_pos)
        new_fit_norm = fitness_chuan_hoa(new_fit)

        # so sánh
        if new_fit_norm > fit_norm[i]:
            P[i] = new_pos
            fit[i] = new_fit
            fit_norm[i] = new_fit_norm
            trial[i] = 0
        else:
            trial[i] += 1
    return P, fit, fit_norm, trial

def onlooker_bee_phase(P, fit, fit_norm, trial, lb, ub):
    Np, dim = P.shape
    probs = fit_norm / np.sum(fit_norm)

    m, n = 0, 1  # m: số lượng ong quan sát, n: thứ tự nguồn
    while m < Np:
        r = random.uniform(0, 0.9)
        if r < probs[n]:
            k = random.choice([j for j in range(Np) if j != n])
            j = random.randint(0, dim-1)
            phi = random.uniform(-1, 1)

            new_pos = P[n].copy()
            new_pos[j] = P[n][j] + phi * (P[n][j] - P[k][j])

            # kiểm tra bound
            new_pos = np.clip(new_pos, lb, ub)

            # tính toán
            new_fit = fitness_func(new_pos)
            new_fit_norm = fitness_chuan_hoa(new_fit)

            if new_fit_norm > fit_norm[n]:
                P[n] = new_pos
                fit[n] = new_fit
                fit_norm[n] = new_fit_norm
                trial[n] = 0
            else:
                trial[n] += 1

            m += 1

        n += 1
        if n >= Np:
            n = 0
    return P, fit, fit_norm, trial

def scout_bee_phase(P, fit, fit_norm, trial, lb, ub, limit):
    Np, dim = P.shape
    best_idx = np.argmin(fit)   # chỉ số best hiện tại

    for i in range(Np):
        if trial[i] > limit:
            if i == best_idx:
                # ong tốt nhất → không reset, chỉ reset trial
                trial[i] = 0
            else:
                # ong thường → reset random
                P[i] = lb + np.random.rand(dim) * (ub - lb)
                fit[i] = fitness_func(P[i])
                fit_norm[i] = fitness_chuan_hoa(fit[i])
                trial[i] = 0

    return P, fit, fit_norm, trial



def ABC_demo(so_vong_lap):

    # Lấy tham số
    tham_so = khoi_tao_tham_so(so_vong_lap)
    Np = tham_so['pop_size']
    dim = tham_so['dim']
    lb, ub = np.array(tham_so['lb']), np.array(tham_so['ub'])
    max_iter = tham_so['max_iter']
    limit = tham_so['limit']

    # khởi tạo quần thể
    P = lb + np.random.rand(Np, dim) * (ub - lb)
    fit = np.array([fitness_func(x) for x in P])
    fit_norm = np.array([fitness_chuan_hoa(f) for f in fit])
    trial = np.zeros(Np, dtype=int)

    # lịch sử hội tụ
    lich_su = []

    for it in range(max_iter):
        P, fit, fit_norm, trial = employed_bee_phase(P, fit, fit_norm, trial, lb, ub)
        P, fit, fit_norm, trial = onlooker_bee_phase(P, fit, fit_norm, trial, lb, ub)
        P, fit, fit_norm, trial = scout_bee_phase(P, fit, fit_norm, trial, lb, ub, limit)

        best_fit = np.min(fit)
        lich_su.append(best_fit)
        print(f"Iter {it+1}: best fitness = {best_fit:.15f}")

    best_idx = np.argmin(fit)
    return P[best_idx], fit[best_idx], lich_su

if __name__ == "__main__":
    
    so_vong_lap = int(input("Nhập số vòng lặp: "))
    # Chạy thuật toán ABC
    best_pos, best_fit, lich_su = ABC_demo(so_vong_lap)

    print("\nKết quả tối ưu: ")
    print("Best position:", [f"{x:.10f}" for x in best_pos])
    print("Best fitness: {:.15f}".format(best_fit)) 

    # Vẽ đồ thị hội tụ
    plt.plot(range(1, so_vong_lap+1), lich_su, linewidth=2, color='red')
    plt.xlabel("Số vòng lặp (Iteration)")
    plt.ylabel("Giá trị tốt nhất (Best Fitness)")
    plt.title("Quá trình hội tụ của ABC (Sphere function)")
    plt.grid(True)
    plt.show()
