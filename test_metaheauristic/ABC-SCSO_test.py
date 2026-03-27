import numpy as np
import matplotlib.pyplot as plt
import random

# ==================== 4 HÀM BENCHMARK ====================
def sphere(x):
    return np.sum(x**2)

def rastrigin(x):
    return 10 * len(x) + np.sum(x**2 - 10 * np.cos(2 * np.pi * x))

def ackley(x):
    x = np.array(x)
    n = len(x)
    return -20 * np.exp(-0.2 * np.sqrt(np.sum(x**2) / n)) - np.exp(np.sum(np.cos(2 * np.pi * x)) / n) + 20 + np.e

def schwefel(x):
    x = np.array(x)
    return 418.9829 * len(x) - np.sum(x * np.sin(np.sqrt(np.abs(x))))

# ==================== THUẬT TOÁN SCSO ====================
def Khoitao_quan_the(pop_size, dim, lb, ub):
    return np.random.uniform(lb, ub, (pop_size, dim))

def eqs_1_to_3(iter_c, iter_max, S_M):
    rG = S_M - (S_M * iter_c / iter_max)
    R = 2 * rG * np.random.rand() - rG
    r = rG * np.random.rand()
    return rG, R, r

def eq_4(pos_b, pos_c, r):
    return r * (pos_b - np.random.rand() * pos_c)

def eq_5(pos_b, pos_c, r, theta):
    pos_rnd = np.abs(np.random.rand() * pos_b - pos_c)
    return pos_b - r * pos_rnd * np.cos(np.radians(theta))

def SCSO_step(Quan_the, fitness, best_position, lb, ub, t, max_iter, fitness_func, S_M=2.0):
    pop_size, dim = Quan_the.shape
    best_idx = np.argmin(fitness)
    for i in range(pop_size):
        rG, R, r = eqs_1_to_3(t, max_iter, S_M)
        rand_idx = np.random.randint(pop_size)
        while rand_idx == i:
            rand_idx = np.random.randint(pop_size)
        pos_c = Quan_the[rand_idx]
        theta = np.random.uniform(0, 360)
        if abs(R) > 1:
            new_position = eq_4(best_position, pos_c, r)
        else:
            new_position = eq_5(best_position, pos_c, r, theta)
        new_position = np.clip(new_position, lb, ub)
        new_fitness = fitness_func(new_position)
        if new_fitness < fitness[i]:
            Quan_the[i] = new_position
            fitness[i] = new_fitness
            if new_fitness < fitness[best_idx]:
                best_idx = i
                best_position = new_position.copy()
    return Quan_the, fitness, best_position

def Run_SCSO(fitness_func, pop_size=5, dim=3, lb=-100, ub=100, max_iter=50):
    Quan_the = Khoitao_quan_the(pop_size, dim, lb, ub)
    fitness = np.array([fitness_func(ind) for ind in Quan_the])
    best_idx = np.argmin(fitness)
    best_position = Quan_the[best_idx].copy()
    history = [fitness[best_idx]]
    for t in range(max_iter):
        Quan_the, fitness, best_position = SCSO_step(Quan_the, fitness, best_position, lb, ub, t, max_iter, fitness_func)
        best_idx = np.argmin(fitness)
        history.append(fitness[best_idx])
    return best_position, fitness[best_idx], history

# ==================== THUẬT TOÁN ABC ====================
def fitness_chuan_hoa(fitness):
    return 1/(1+fitness) if fitness > 0 else 1+abs(fitness)

def employed_bee_phase(P, fit, fit_norm, trial, lb, ub, fitness_func):
    Np, dim = P.shape
    for i in range(Np):
        k = random.choice([j for j in range(Np) if j != i])
        j = random.randint(0, dim-1)
        phi = random.uniform(-1, 1)
        new_pos = P[i].copy()
        new_pos[j] = P[i][j] + phi * (P[i][j] - P[k][j])
        new_pos = np.clip(new_pos, lb, ub)
        new_fit = fitness_func(new_pos)
        new_fit_norm = fitness_chuan_hoa(new_fit)
        if new_fit_norm > fit_norm[i]:
            P[i] = new_pos
            fit[i] = new_fit
            fit_norm[i] = new_fit_norm
            trial[i] = 0
        else:
            trial[i] += 1
    return P, fit, fit_norm, trial

def onlooker_bee_phase(P, fit, fit_norm, trial, lb, ub, fitness_func):
    Np, dim = P.shape
    probs = fit_norm / np.sum(fit_norm)
    m, n = 0, 0
    while m < Np:
        r = random.uniform(0, 1)
        if r < probs[n]:
            k = random.choice([j for j in range(Np) if j != n])
            j = random.randint(0, dim-1)
            phi = random.uniform(-1, 1)
            new_pos = P[n].copy()
            new_pos[j] = P[n][j] + phi * (P[n][j] - P[k][j])
            new_pos = np.clip(new_pos, lb, ub)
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
        n = (n+1) % Np
    return P, fit, fit_norm, trial

def scout_bee_phase(P, fit, fit_norm, trial, lb, ub, limit, fitness_func):
    Np, dim = P.shape
    best_idx = np.argmin(fit)
    for i in range(Np):
        if trial[i] > limit:
            if i != best_idx:
                P[i] = lb + np.random.rand(dim) * (ub - lb)
                fit[i] = fitness_func(P[i])
                fit_norm[i] = fitness_chuan_hoa(fit[i])
            trial[i] = 0
    return P, fit, fit_norm, trial

def ABC_step(P, fit, fit_norm, trial, lb, ub, limit, fitness_func):
    P, fit, fit_norm, trial = employed_bee_phase(P, fit, fit_norm, trial, lb, ub, fitness_func)
    P, fit, fit_norm, trial = onlooker_bee_phase(P, fit, fit_norm, trial, lb, ub, fitness_func)
    P, fit, fit_norm, trial = scout_bee_phase(P, fit, fit_norm, trial, lb, ub, limit, fitness_func)
    return P, fit, fit_norm, trial

def Run_ABC(fitness_func, pop_size=5, dim=3, lb=-100, ub=100, max_iter=50, limit=9):
    P = Khoitao_quan_the(pop_size, dim, lb, ub)
    fit = np.array([fitness_func(x) for x in P])
    fit_norm = np.array([fitness_chuan_hoa(f) for f in fit])
    trial = np.zeros(pop_size, dtype=int)
    history = [np.min(fit)]
    for t in range(max_iter):
        P, fit, fit_norm, trial = ABC_step(P, fit, fit_norm, trial, lb, ub, limit, fitness_func)
        history.append(np.min(fit))
    best_idx = np.argmin(fit)
    return P[best_idx], fit[best_idx], history

# ==================== KẾT HỢP ====================
def Run_Hybrid_SCSO_ABC(fitness_func, pop_size=5, dim=3, lb=-100, ub=100, max_iter=50, limit=9):
    Quan_the = Khoitao_quan_the(pop_size, dim, lb, ub)
    fitness = np.array([fitness_func(ind) for ind in Quan_the])
    fit_norm = np.array([fitness_chuan_hoa(f) for f in fitness])
    trial = np.zeros(pop_size, dtype=int)
    best_idx = np.argmin(fitness)
    best_position = Quan_the[best_idx].copy()
    history = [fitness[best_idx]]
    for t in range(max_iter):
        Quan_the, fitness, best_position = SCSO_step(Quan_the, fitness, best_position, lb, ub, t, max_iter, fitness_func)
        Quan_the, fitness, fit_norm, trial = ABC_step(Quan_the, fitness, fit_norm, trial, lb, ub, limit, fitness_func)
        best_idx = np.argmin(fitness)
        history.append(fitness[best_idx])
    return Quan_the[best_idx], fitness[best_idx], history

def Run_Hybrid_ABC_SCSO(fitness_func, pop_size=5, dim=3, lb=-100, ub=100, max_iter=50, limit=9):
    Quan_the = Khoitao_quan_the(pop_size, dim, lb, ub)
    fitness = np.array([fitness_func(ind) for ind in Quan_the])
    fit_norm = np.array([fitness_chuan_hoa(f) for f in fitness])
    trial = np.zeros(pop_size, dtype=int)
    best_idx = np.argmin(fitness)
    best_position = Quan_the[best_idx].copy()
    history = [fitness[best_idx]]
    for t in range(max_iter):
        Quan_the, fitness, fit_norm, trial = ABC_step(Quan_the, fitness, fit_norm, trial, lb, ub, limit, fitness_func)
        Quan_the, fitness, best_position = SCSO_step(Quan_the, fitness, best_position, lb, ub, t, max_iter, fitness_func)
        best_idx = np.argmin(fitness)
        history.append(fitness[best_idx])
    return Quan_the[best_idx], fitness[best_idx], history

# ==================== MAIN ====================
if __name__ == "__main__":
    so_vong = int(input("Nhập số vòng lặp: "))

    benchmark_funcs = [
        ("Sphere", sphere),
        ("Rastrigin", rastrigin),
        ("Ackley", ackley),
        ("Schwefel", schwefel)
    ]

    plt.figure(figsize=(12, 8))
    for i, (name, func) in enumerate(benchmark_funcs, start=1):
        _, _, his_abc = Run_ABC(func, max_iter=so_vong)
        _, _, his_scso = Run_SCSO(func, max_iter=so_vong)
        _, _, his_abc_scso = Run_Hybrid_ABC_SCSO(func, max_iter=so_vong)
        _, _, his_scso_abc = Run_Hybrid_SCSO_ABC(func, max_iter=so_vong)

        plt.subplot(2, 2, i)
        plt.plot(his_abc, label="ABC", linewidth=2)
        plt.plot(his_scso, label="SCSO", linewidth=2)
        plt.plot(his_abc_scso, label="ABC → SCSO", linewidth=2)
        plt.plot(his_scso_abc, label="SCSO → ABC", linewidth=2)
        plt.title(f"{name} Function")
        plt.xlabel("Iteration")
        plt.ylabel("Best Fitness")
        plt.legend()
        plt.grid(True)

    plt.tight_layout()
    plt.show()
