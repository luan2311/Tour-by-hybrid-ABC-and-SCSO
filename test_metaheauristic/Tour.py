import numpy as np
import random
import json

# ==================== THUẬT TOÁN ABC-SCSO ====================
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

# ==================== MÔ HÌNH HÓA TOUR DU LỊCH ====================

# Dữ liệu ảo: Các địa điểm ở Đà Lạt
locations = [
    "Bến xe Đà Lạt (Điểm khởi đầu)",  # Index 0: Start
    "Đồi Robin",
    "Hồ Tuyền Lâm và Thiền Viện Trúc Lâm",
    "Thác Datanla",
    "Biệt Điện Vua Bảo Đại",
    "Vườn Hoa Thành Phố Đà Lạt",
    "Thích Ca Phật Đài Vàng",
    "Nhà thờ Con Gà",
    "Thung Lũng Vàng",
    "Núi Lang Biang",
    "Chùa Thiên Vương Cổ Sát",
    "Bàn Xoay Kỳ Diệu",
    "Ga Xe Lửa",
    "Làng Biệt thự cổ của Pháp"
]

addresses = [
    "Bến xe Liên Tỉnh Đà Lạt, 1 Tô Hiến Thành, Phường 3, Đà Lạt",  # Start
    "Phường 3, Đà Lạt",
    "Phường 3, Đà Lạt",
    "Quốc lộ 20 Đèo Prenn, Phường 3, Đà Lạt",
    "1 Triệu Việt Vương, Phường 4, Đà Lạt",
    "2 Trần Quốc Toản, Phường 1, Đà Lạt",
    "39 Phù Đổng Thiên Vương, Phường 8, Đà Lạt",
    "15 Trần Phú, Phường 3, Đà Lạt",
    "Ankroet, Lát, Lạc Dương, Lâm Đồng",
    "Lạc Dương, Lâm Đồng",
    "385 Khe Sanh, Phường 10, Đà Lạt",
    "120 Tự Phước, Phường 11, Đà Lạt",
    "1 Quang Trung, Phường 10, Đà Lạt",
    "Trần Hưng Đạo, Phường 10, Đà Lạt"
]

entry_fees = [0, 80_000, 0, 50_000, 50_000, 50_000, 0, 0, 50_000, 30_000, 0, 0, 50_000, 0]  # VND

num_locations = len(locations) - 1  # Exclude start for permutation

# Ma trận khoảng cách ảo (symmetric, in km)
dist_matrix = np.random.uniform(1, 20, (len(locations), len(locations)))
dist_matrix = (dist_matrix + dist_matrix.T) / 2  # Make symmetric
np.fill_diagonal(dist_matrix, 0)

# Chi phí di chuyển: 10,000 VND/km
cost_per_km = 10_000

# Chi phí lưu trú và ăn uống (ảo)
accommodation = {"name": "Khách sạn Đà Lạt Palace", "address": "12 Trần Phú, Phường 3, Đà Lạt", "cost_per_night": 500_000}  # 2 đêm
meals = {"lunch_day1": {"place": "Nhà hàng Góc Phố", "cost": 100_000},
         "lunch_day2": {"place": "Nhà hàng Hoa Sữa", "cost": 100_000},
         "lunch_day3": {"place": "Nhà hàng Xuân An", "cost": 100_000}}

# Hàm fitness cho TSP: sử dụng random key representation
def tour_fitness(x):
    # x là vector [0,1] dim = num_locations
    order = np.argsort(x) + 1  # Indices from 1 to num_locations
    tour = [0] + list(order) + [0]  # Start and return to 0
    total_cost = 0
    for i in range(len(tour) - 1):
        from_loc = tour[i]
        to_loc = tour[i+1]
        dist = dist_matrix[from_loc, to_loc]
        total_cost += dist * cost_per_km
    # Add entry fees
    for loc in order:
        total_cost += entry_fees[loc]
    return total_cost

# Chạy hybrid để tìm tour tối ưu
def optimize_tour(pop_size=20, max_iter=100, limit=20):
    lb = 0
    ub = 1
    dim = num_locations
    best_pos, best_fit, _ = Run_Hybrid_ABC_SCSO(tour_fitness, pop_size=pop_size, dim=dim, lb=lb, ub=ub, max_iter=max_iter, limit=limit)
    order = np.argsort(best_pos) + 1
    tour = [0] + list(order)
    return tour, best_fit

# Phân chia tour thành 3 ngày (ảo, chia đều)
def split_tour(tour):
    points_per_day = len(tour) // 3
    day1 = tour[1:1+points_per_day]
    day2 = tour[1+points_per_day:1+2*points_per_day]
    day3 = tour[1+2*points_per_day:]
    return day1, day2, day3

# In tour
def print_tour(budget, tour, total_cost):
    if total_cost > budget:
        print("Tour vượt ngân sách. Giảm địa điểm hoặc tăng ngân sách.")
        return

    day1, day2, day3 = split_tour(tour)

    print("### Tour Du Lịch Đà Lạt 3 Ngày 2 Đêm Với Chi Phí Tối Ưu")
    print(f"- **Giá tour tổng: {total_cost:,} VND (bao gồm di chuyển ước tính và vé vào cửa; chưa tính ăn uống, lưu trú, hướng dẫn viên).")
    print(f"- **Chi phí lưu trú: 2 đêm tại {accommodation['name']} ({accommodation['address']}), {accommodation['cost_per_night'] * 2:,} VND.")
    print(f"- **Chi phí ăn uống gợi ý: Tổng {sum(m['cost'] for m in meals.values()):,} VND).")
    grand_total = total_cost + accommodation['cost_per_night'] * 2 + sum(m['cost'] for m in meals.values())
    print(f"- **Tổng chi phí ước tính: {grand_total:,} VND.")
    if grand_total > budget:
        print("  - Lưu ý: Tổng chi phí vượt ngân sách. Vui lòng điều chỉnh kế hoạch.")

    print("\n#### Ngày 1: Khởi Hành Và Khám Phá Thiên Nhiên Tây Nguyên")
    time = 8.5  # 8:30
    lunch_printed = False
    for loc in day1:
        hours = int(time)
        minutes = int((time - hours) * 60)
        print(f"{hours:02d}:{minutes:02d}. {locations[loc]} ({addresses[loc]}) - Giá vé: {entry_fees[loc]:,} VND")
        if not lunch_printed and time >= 12:
            print(f"12:00. Ăn trưa tại {meals['lunch_day1']['place']}, chi phí: {meals['lunch_day1']['cost']:,} VND.")
            lunch_printed = True
        time += random.uniform(0.5, 1.0)
    if not lunch_printed:
        print(f"12:00. Ăn trưa tại {meals['lunch_day1']['place']}, chi phí: {meals['lunch_day1']['cost']:,} VND.")
    print("16:30. Kết thúc tham quan, xe đưa về khách sạn nghỉ ngơi tự túc.")
    print(f"Buổi tối: Nghỉ tại {accommodation['name']}, chi phí đêm 1: {accommodation['cost_per_night']:,} VND.")

    print("\n#### Ngày 2: Khám Phá Di Tích Và Tâm Linh")
    time = 8.5
    lunch_printed = False
    for loc in day2:
        hours = int(time)
        minutes = int((time - hours) * 60)
        print(f"{hours:02d}:{minutes:02d}. {locations[loc]} ({addresses[loc]}) - Giá vé: {entry_fees[loc]:,} VND")
        if not lunch_printed and time >= 12:
            print(f"12:00. Ăn trưa tại {meals['lunch_day2']['place']}, chi phí: {meals['lunch_day2']['cost']:,} VND.")
            lunch_printed = True
        time += random.uniform(0.5, 1.0)
    if not lunch_printed:
        print(f"12:00. Ăn trưa tại {meals['lunch_day2']['place']}, chi phí: {meals['lunch_day2']['cost']:,} VND.")
    print("16:30. Kết thúc tham quan, xe đưa về khách sạn nghỉ ngơi tự túc.")
    print(f"Buổi tối: Nghỉ tại {accommodation['name']}, chi phí đêm 2: {accommodation['cost_per_night']:,} VND.")

    print("\n#### Ngày 3: Kết Thúc Với Thiên Nhiên Hùng Vĩ Và Chia Tay")
    time = 8.5
    lunch_printed = False
    for loc in day3:
        hours = int(time)
        minutes = int((time - hours) * 60)
        print(f"{hours:02d}:{minutes:02d}. {locations[loc]} ({addresses[loc]}) - Giá vé: {entry_fees[loc]:,} VND")
        if not lunch_printed and time >= 12:
            print(f"12:00. Ăn trưa tại {meals['lunch_day3']['place']}, chi phí: {meals['lunch_day3']['cost']:,} VND.")
            lunch_printed = True
        time += random.uniform(0.5, 1.0)
    if not lunch_printed:
        print(f"12:00. Ăn trưa tại {meals['lunch_day3']['place']}, chi phí: {meals['lunch_day3']['cost']:,} VND.")
    print("15:30. Hướng dẫn viên đưa quý khách về bến xe hoặc sân bay, kết thúc chương trình.")

    print("\n**Giá tour bao gồm**")
    print("- Xe du lịch khứ hồi từ TP.HCM (phục vụ suốt hành trình).")
    print("- Hướng dẫn viên năng động, nhiệt tình.")
    print("- Phòng nghỉ 2 đêm tiêu chuẩn 2 người/phòng (phụ thu phòng đơn 250,000 VND/khách).")
    print("- Vé vào cổng các điểm tham quan.")

    print("\n**Giá tour không bao gồm**")
    print("- Các bữa ăn, chi phí xe jeep, cáp treo, máng trượt và các chi phí cá nhân khác.")

def adjust_cost_for_budget(budget, tour, total_cost):
    # Tính grand_total
    grand_total = total_cost + accommodation['cost_per_night'] * 2 + sum(m['cost'] for m in meals.values())
    if grand_total <= budget:
        return total_cost, 3, 2, sum(m['cost'] for m in meals.values())
    
    # Giảm 1 ngày nếu vượt
    reduced_tour = tour[:-len(tour)//3]  # Bỏ ngày 3
    reduced_cost = total_cost * 2/3  # Ước tính giảm 1/3
    grand_reduced = reduced_cost + accommodation['cost_per_night'] + sum(m['cost'] for m in list(meals.values())[:2])
    if grand_reduced <= budget:
        return reduced_cost, 2, 1, sum(m['cost'] for m in list(meals.values())[:2])
    
    # Giảm thêm, chỉ 1 ngày
    reduced_tour = tour[:len(tour)//3]
    reduced_cost = total_cost * 1/3  # Ước tính giảm 2/3
    grand_reduced = reduced_cost + 0 + list(meals.values())[0]['cost']
    if grand_reduced <= budget:
        return reduced_cost, 1, 0, list(meals.values())[0]['cost']
    
    print("Ngân sách quá thấp, không thể tổ chức tour.")
    return None, None, None, None

# Main
if __name__ == "__main__":
    budget = int(input("Nhập chi phí (VND): "))
    tour, total_cost = optimize_tour()
    adjusted_cost, num_days, num_nights, meals_cost = adjust_cost_for_budget(budget, tour, total_cost)
    if adjusted_cost is None:
        pass  # Đã in thông báo
    else:
        print_tour(budget, tour[:len(tour)//(3-num_days+1)], adjusted_cost)
