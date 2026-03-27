import numpy as np
import matplotlib.pyplot as plt  # Thêm thư viện matplotlib

def Khoitao_quan_the(pop_size, dim, lb, ub):
    return np.random.uniform(lb, ub, (pop_size, dim))

def Ham_fitness(x, y, z):
    return np.sum([x**2, y**2, z**2])

def eqs_1_to_3(iter_c, iter_max, S_M):
    rG = S_M - (S_M * iter_c / iter_max)
    R = 2 * rG * np.random.rand() - rG
    r = rG * np.random.rand()
    return rG, R, R

def eq_4(pos_b, pos_c, r):
    return r * (pos_b - np.random.rand() * pos_c)

def eq_5(pos_b, pos_c, r, theta):
    pos_rnd = np.abs(np.random.rand() * pos_b - pos_c)
    return pos_b - r * pos_rnd * np.cos(np.radians(theta))

def SCSO(pop_size, dim, lb, ub, max_iter, S_M=2.0):
    Quan_the = Khoitao_quan_the(pop_size, dim, lb, ub)
    fitness = np.array([Ham_fitness(ind[0], ind[1], ind[2]) for ind in Quan_the])
    
    best_idx = np.argmin(fitness)
    best_position = Quan_the[best_idx].copy()
    best_fitness_history = [fitness[best_idx]]  # Lưu lịch sử fitness tốt nhất
    
    for t in range(max_iter):
        for i in range(pop_size):
            agent = Quan_the[i]
            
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
            
            new_fitness = Ham_fitness(new_position[0], new_position[1], new_position[2])
            if new_fitness < fitness[i]:
                Quan_the[i] = new_position
                fitness[i] = new_fitness
                
                if new_fitness < fitness[best_idx]:
                    best_idx = i
                    best_position = new_position.copy()
        
        # Cập nhật lịch sử fitness tốt nhất
        best_fitness_history.append(fitness[best_idx])
    
    return best_position, fitness[best_idx], best_fitness_history

# Chạy thuật toán và lưu lịch sử fitness
best_solution, best_value, fitness_history = SCSO(pop_size=3, dim=3, lb=-10, ub=10, max_iter=20)

# In kết quả
print("f(x, y, z):", Ham_fitness(*best_solution))
print("Best solution:", best_solution)
print("Best fitness: {:.15f}".format(best_value)) 

# Vẽ biểu đồ lịch sử fitness
plt.plot(fitness_history, linewidth=2, color='red')
plt.title("Quá trình tối ưu hóa SCSO")
plt.xlabel("Số vòng lặp")
plt.ylabel("Giá trị fitness tốt nhất")
plt.grid()
plt.show()



