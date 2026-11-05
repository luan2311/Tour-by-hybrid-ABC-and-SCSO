import json
import numpy as np
import random
import os
import csv
from typing import List, Dict, Optional
import unicodedata
import re

def remove_accents(input_str: str) -> str:
    """Loại bỏ dấu tiếng Việt và chuẩn hóa chuỗi"""
    s = input_str.replace('đ', 'd').replace('Đ', 'D')
    nfkd_form = unicodedata.normalize('NFKD', s)
    only_ascii = nfkd_form.encode('ASCII', 'ignore').decode('utf-8')
    return only_ascii

def normalize_destination(destination: str) -> str:
    """Chuẩn hóa tên điểm đến từ frontend sang tên Tỉnh trong CSV/JSON"""
    dest_lower = destination.lower().strip()
    mappings = {
        "đà lạt": "Lâm Đồng",
        "da lat": "Lâm Đồng",
        "huế": "Thừa Thiên Huế",
        "hue": "Thừa Thiên Huế",
        "hội an": "Quảng Nam",
        "hoi an": "Quảng Nam",
        "tp. hồ chí minh": "TP. Hồ Chí Minh",
        "tp. ho chi minh": "TP. Hồ Chí Minh",
        "tp ho chi minh": "TP. Hồ Chí Minh",
        "hồ chí minh": "TP. Hồ Chí Minh",
        "ho chi minh": "TP. Hồ Chí Minh"
    }
    return mappings.get(dest_lower, destination)

def get_json_filename(destination: str) -> str:
    """Trả về tên file json tương ứng của địa điểm"""
    normalized = normalize_destination(destination)
    no_accent = remove_accents(normalized).lower().strip()
    
    special_files = {
        "ba ria - vung tau": "ba_ria__vung_tau",
        "ba ria vung tau": "ba_ria__vung_tau",
    }
    
    if no_accent in special_files:
        return f"{special_files[no_accent]}_tour_final.json"
        
    clean_name = re.sub(r'[^a-z0-9]+', '_', no_accent)
    clean_name = clean_name.strip('_')
    return f"{clean_name}_tour_final.json"

def classify_poi_type(poi: Dict) -> str:
    """
    Phân loại địa điểm: 'hotel', 'dining', hoặc 'attraction'
    """
    if poi.get("id") == 0:
        return 'hotel'
        
    name_lower = poi.get("name", "").lower()
    
    # 1. Từ khóa cho khách sạn / nơi lưu trú
    hotel_keywords = ["khách sạn", "hotel", "resort", "motel", "homestay", "guest house", "guesthouse", "nhà nghỉ", "nhà khách", "camp site", "campsite", "villa", "chỗ nghỉ", "nơi lưu trú"]
    if any(kw in name_lower for kw in hotel_keywords):
        return 'hotel'
    if poi.get("visit", 0) == 0:  # Trong JSON, khách sạn được OSM gắn visit = 0
        return 'hotel'
        
    # 2. Từ khóa cho địa điểm ăn uống
    dining_keywords = ["nhà hàng", "quán ăn", "ăn uống", "cafe", "cà phê", "quán cafe", "quán cà phê", "tiệm ăn", "bánh mì", "canteen", "food", "coffee", "bún", "phở", "lẩu", "nướng", "hải sản", "ẩm thực", "restaurant"]
    if any(kw in name_lower for kw in dining_keywords):
        return 'dining'
        
    return 'attraction'

def filter_pois_for_theme(pois: List[Dict], theme: str) -> List[Dict]:
    """
    Lọc POIs theo chủ đề du lịch
    
    Args:
        pois: Danh sách POIs
        theme: Chủ đề (hành_hương, thiên_nhiên, bảo_tàng, lịch_sử, v.v.)
    
    Returns:
        Danh sách POIs đã lọc
    """
    theme_lower = theme.lower()
    
    # Định nghĩa keywords cho từng theme
    theme_keywords = {
        "hành_hương": ["chùa", "nhà thờ", "đền", "miếu", "phủ", "thánh đường", "chúa", "phật", "tịnh xá", "tự viện"],
        "thiên_nhiên": ["núi", "hồ", "thác", "biển", "đảo", "vườn", "rừng", "hang", "động", "suối", "cảnh quan", "park", "garden", "lake", "mountain", "beach", "island"],
        "bảo_tàng": ["bảo tàng", "museum", "triển lãm", "gallery", "exhibition"],
        "lịch_sử": ["lịch sử", "di tích", "cổ", "truyền thống", "văn hóa", "historical", "heritage", "ruin", "ancient"],
        "vui_chơi": ["công viên", "trò chơi", "giải trí", "theme park", "amusement", "zoo", "thủy cung"],
        "ăn_uống": ["nhà hàng", "quán ăn", "cafe", "cà phê", "ẩm thực", "restaurant", "food", "coffee"],
        "biển": ["biển", "bãi biển", "bờ biển", "đảo", "cù lao", "cồn", "bãi tắm", "resort biển", "tắm biển", "beach", "island", "sea", "ocean"]
    }
    
    if theme_lower not in theme_keywords:
        return pois
    
    keywords = theme_keywords[theme_lower]
    
    # Lọc POIs có tên chứa ít nhất 1 keyword
    filtered = []
    for poi in pois:
        name_lower = poi.get("name", "").lower()
        if any(kw in name_lower for kw in keywords):
            filtered.append(poi)
    
    return filtered if len(filtered) > 0 else pois  # Trả về danh sách gốc nếu không có kết quả

# Constants
N = 50          # Số cá thể
M = 0.7         # Trọng số phạt ràng buộc cứng
BETA = 0.3      # Trọng số phạt ràng buộc mềm
K = 10          # Khoảng trao đổi
wd = 0.6        # Trọng số quãng đường
wt = 0.4        # Trọng số thời gian

def load_data(json_file: str) -> Dict:
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data

def calculate_distance(poi1: Dict, poi2: Dict) -> float:
    """Tính khoảng cách Euclidean giữa 2 POI (km)"""
    lat_to_km = 111.0
    lon_to_km = 111.0 * np.cos(np.radians(poi1['y']))
    
    dx = (poi2['x'] - poi1['x']) * lon_to_km
    dy = (poi2['y'] - poi1['y']) * lat_to_km
    
    return np.sqrt(dx**2 + dy**2)

def get_travel_time(distance_km: float, speed_kmh: float = 30.0) -> int:
    """Tính thời gian di chuyển (phút)"""
    return int((distance_km / speed_kmh) * 60)

def calculate_fitness(solution: np.ndarray, pois: List[Dict], num_days: int = 3) -> float:
    route = [int(idx) for idx in solution if idx > 0]
    if len(route) == 0:
        return 1e10
    
    stops_per_day = len(route) // num_days
    if stops_per_day == 0:
        stops_per_day = 1
    
    days_routes = []
    for d in range(num_days):
        start_idx = d * stops_per_day
        end_idx = start_idx + stops_per_day if d < num_days - 1 else len(route)
        days_routes.append(route[start_idx:end_idx])
    
    FCost = 0.0
    Phard = 0.0
    Psoft = 0.0
    
    total_distance = 0.0
    total_time = 0.0
    
    for day_route in days_routes:
        if len(day_route) == 0:
            continue
        current_poi = pois[0]
        for poi_idx in day_route:
            if poi_idx >= len(pois):
                Phard += 100
                continue
            next_poi = pois[poi_idx]
            dist = calculate_distance(current_poi, next_poi)
            travel_time = get_travel_time(dist)
            total_distance += dist
            total_time += travel_time
            current_poi = next_poi
        
        dist = calculate_distance(current_poi, pois[0])
        total_distance += dist
        total_time += get_travel_time(dist)
    
    FCost = wd * total_distance + wt * (total_time / 60.0)
    
    unique_pois = len(set(route))
    if unique_pois < len(route):
        Phard += (len(route) - unique_pois) * 50
    
    for day_idx, day_route in enumerate(days_routes):
        current_time = 8.0
        dining_count = 0
        dining_time_penalty = 0.0
        
        for i, poi_idx in enumerate(day_route):
            if poi_idx >= len(pois):
                continue
            poi = pois[poi_idx]
            
            # Tính toán di chuyển
            if i == 0:
                dist = calculate_distance(pois[0], poi)
            else:
                dist = calculate_distance(pois[day_route[i - 1]], poi)
            
            travel_hours = get_travel_time(dist) / 60.0
            current_time += travel_hours
            
            # Kiểm tra loại POI và phạt
            p_type = classify_poi_type(poi)
            if p_type == 'hotel':
                Phard += 300  # Phạt cực nặng nếu trong tour có khách sạn khác ngoài điểm xuất phát
            elif p_type == 'dining':
                dining_count += 1
                if current_time < 11.0:
                    dining_time_penalty += (11.0 - current_time) * 100.0
                elif current_time > 13.0:
                    dining_time_penalty += (current_time - 13.0) * 100.0
            
            # Giờ mở cửa
            if current_time < poi['open']:
                current_time = poi['open']
            
            # Phạt nếu tham quan quá giờ đóng cửa
            visit_hours = poi['visit'] / 60.0
            if current_time + visit_hours > poi['close']:
                Phard += 30
            
            current_time += visit_hours
            
        # Ràng buộc ăn uống: Mỗi ngày cần đúng 1 điểm ăn uống trong khung giờ
        if dining_count == 0:
            Phard += 300
        elif dining_count > 1:
            Phard += 100 * (dining_count - 1)
            
        Phard += dining_time_penalty
        
        # Quay về khách sạn và kiểm tra giờ kết thúc (18:00)
        if day_route:
            last_poi = pois[day_route[-1]]
            dist_to_hotel = calculate_distance(last_poi, pois[0])
            return_hours = get_travel_time(dist_to_hotel) / 60.0
            current_time += return_hours
            
            if current_time > 18.0:
                # Phạt nặng nếu tour kết thúc sau 18:00
                Phard += (current_time - 18.0) * 50
    
    day_times = []
    day_counts = []
    for day_route in days_routes:
        day_time = 0.0
        for poi_idx in day_route:
            if poi_idx < len(pois):
                day_time += pois[poi_idx]['visit'] / 60.0
        day_times.append(day_time)
        day_counts.append(len(day_route))
    
    if len(day_times) > 0:
        avg_time = np.mean(day_times)
        Pbalance = (1.0 / num_days) * np.sum([(t - avg_time)**2 for t in day_times])
        Psoft += Pbalance * 5
    
    fitness = FCost + M * Phard + BETA * Psoft
    return fitness

def make_monotonic(fitness_log):
    if not fitness_log:
        return []
    monotonic_log = []
    current_best = fitness_log[0]['Best_Fitness']
    for entry in fitness_log:
        if entry['Best_Fitness'] < current_best:
            current_best = entry['Best_Fitness']
        monotonic_log.append({'Iteration': entry['Iteration'], 'Best_Fitness': current_best})
    return monotonic_log

def insert_required_places_into_route(route_plan: Dict, required_places: List[str], pois: List[Dict]) -> Dict:
    """
    Chèn các địa điểm bắt buộc vào lộ trình
    
    Args:
        route_plan: Kế hoạch tour hiện tại
        required_places: Danh sách tên các địa điểm bắt buộc
        pois: Danh sách tất cả POIs
    
    Returns:
        route_plan đã được cập nhật với các địa điểm bắt buộc
    """
    if not required_places or len(required_places) == 0:
        return route_plan
    
    # Tạo mapping từ tên POI sang index
    poi_name_to_idx = {poi['name'].lower(): idx for idx, poi in enumerate(pois)}
    
    # Tìm index của các địa điểm bắt buộc
    required_indices = []
    for place_name in required_places:
        place_name_lower = place_name.lower().strip()
        if place_name_lower in poi_name_to_idx:
            required_indices.append(poi_name_to_idx[place_name_lower])
    
    if len(required_indices) == 0:
        return route_plan
    
    # Chèn các địa điểm bắt buộc vào ngày đầu tiên
    for day in route_plan['route_plan']:
        if 'timeline' in day:
            # Tìm vị trí chèn sau khởi hành từ khách sạn
            insert_pos = 1  # Sau dòng "Khởi hành từ khách sạn"
            
            for req_idx in required_indices:
                if req_idx < len(pois):
                    poi = pois[req_idx]
                    
                    # Tạo timeline entry cho địa điểm bắt buộc
                    poi_type = classify_poi_type(poi)
                    if poi_type == 'dining':
                        activity = f"Dùng bữa bắt buộc: {poi['name']}"
                        p_type = "Dining"
                    else:
                        activity = f"Tham quan bắt buộc: {poi['name']}"
                        p_type = "Visit"
                    
                    timeline_entry = {
                        "time": "09:00 - 10:30",
                        "activity": activity,
                        "location": poi['name'],
                        "details": {
                            "id": poi.get("id", req_idx),
                            "type": p_type,
                            "rating": poi.get("rating", 0),
                            "x": poi["x"],
                            "y": poi["y"],
                            "required": True
                        },
                        "type": p_type
                    }
                    
                    day['timeline'].insert(insert_pos, timeline_entry)
                    insert_pos += 1
            
            break  # Chỉ chèn vào ngày đầu tiên
    
    return route_plan

def ABC_Tour(N, T, pois, num_days=3, PopPos_in=None):
    dim = num_days * 10
    limit = dim
    
    if PopPos_in is not None:
        PopPos = PopPos_in.copy()
    else:
        PopPos = np.zeros((N, dim))
        for i in range(N):
            available_pois = list(range(1, len(pois)))
            random.shuffle(available_pois)
            tour_length = min(len(available_pois), dim)
            PopPos[i, :tour_length] = available_pois[:tour_length]
    
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days) for i in range(N)])
    trial = np.zeros(N, dtype=int)
    
    best_idx = np.argmin(pop_fit)
    best_f = pop_fit[best_idx]
    history = []
    
    for it in range(T):
        for i in range(N):
            k = np.random.choice([j for j in range(N) if j != i])
            j = np.random.randint(0, dim)
            
            new_pos = PopPos[i].copy()
            if np.random.rand() < 0.5:
                if j < dim - 1:
                    new_pos[j], new_pos[j+1] = new_pos[j+1], new_pos[j]
            else:
                new_pos[j] = PopPos[k, j]
            
            new_fit = calculate_fitness(new_pos, pois, num_days)
            if new_fit < pop_fit[i]:
                PopPos[i] = new_pos
                pop_fit[i] = new_fit
                trial[i] = 0
            else:
                trial[i] += 1
        
        fit_max = np.max(pop_fit)
        fit_min = np.min(pop_fit)
        if fit_max > fit_min:
            probs = (fit_max - pop_fit) / (fit_max - fit_min + 1e-10)
        else:
            probs = np.ones(N) / N
        probs = probs / np.sum(probs)
        
        for m in range(N):
            i = np.random.choice(N, p=probs)
            k = np.random.choice([j for j in range(N) if j != i])
            j = np.random.randint(0, dim)
            
            new_pos = PopPos[i].copy()
            if np.random.rand() < 0.5:
                if j < dim - 1:
                    new_pos[j], new_pos[j+1] = new_pos[j+1], new_pos[j]
            else:
                new_pos[j] = PopPos[k, j]
            
            new_fit = calculate_fitness(new_pos, pois, num_days)
            if new_fit < pop_fit[i]:
                PopPos[i] = new_pos
                pop_fit[i] = new_fit
                trial[i] = 0
            else:
                trial[i] += 1
        
        for i in range(N):
            if trial[i] >= limit:
                available_pois = list(range(1, len(pois)))
                random.shuffle(available_pois)
                tour_length = min(len(available_pois), dim)
                PopPos[i] = np.zeros(dim)
                PopPos[i, :tour_length] = available_pois[:tour_length]
                pop_fit[i] = calculate_fitness(PopPos[i], pois, num_days)
                trial[i] = 0
        
        current_best_idx = np.argmin(pop_fit)
        if pop_fit[current_best_idx] < best_f:
            best_f = pop_fit[current_best_idx]
            best_idx = current_best_idx
        
        history.append({'Iteration': it + 1, 'Best_Fitness': float(best_f)})
    
    return best_f, PopPos, history


def SCSO_Tour(N, T, pois, num_days=3, S_M=2.0, PopPos_in=None):
    dim = num_days * 10
    
    if PopPos_in is not None:
        PopPos = PopPos_in.copy()
    else:
        PopPos = np.zeros((N, dim))
        for i in range(N):
            available_pois = list(range(1, len(pois)))
            random.shuffle(available_pois)
            tour_length = min(len(available_pois), dim)
            PopPos[i, :tour_length] = available_pois[:tour_length]
    
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days) for i in range(N)])
    best_idx = np.argmin(pop_fit)
    best_f = pop_fit[best_idx]
    best_x = PopPos[best_idx].copy()
    history = []
    
    for it in range(T):
        rG = S_M - (S_M * it / T)
        
        for i in range(N):
            R = 2 * rG * np.random.rand() - rG
            r = rG * np.random.rand()
            
            rand_idx = np.random.randint(0, N)
            while rand_idx == i:
                rand_idx = np.random.randint(0, N)
            
            pos_c = PopPos[rand_idx]
            
            new_pos = PopPos[i].copy()
            
            if abs(R) > 1:
                for d in range(dim):
                    if np.random.rand() < abs(r):
                        new_pos[d] = best_x[d] if np.random.rand() < 0.5 else pos_c[d]
            else:
                num_swaps = max(1, int(dim * abs(r)))
                for _ in range(num_swaps):
                    j = np.random.randint(0, dim)
                    if np.random.rand() < 0.5:
                        new_pos[j] = best_x[j]
            
            new_fit = calculate_fitness(new_pos, pois, num_days)
            if new_fit < pop_fit[i]:
                PopPos[i] = new_pos
                pop_fit[i] = new_fit
        
        if np.min(pop_fit) < best_f:
            best_idx = np.argmin(pop_fit)
            best_f = pop_fit[best_idx]
            best_x = PopPos[best_idx].copy()
        
        history.append({'Iteration': it + 1, 'Best_Fitness': float(best_f)})
    
    return best_f, PopPos, history

def Hybrid_ABC_SCSO_Tour(N, T, pois, num_days=3, k=K):
    dim = num_days * 10
    
    pop_abc = np.zeros((N, dim))
    pop_scso = np.zeros((N, dim))
    
    for i in range(N):
        available_pois = list(range(1, len(pois)))
        random.shuffle(available_pois)
        tour_length = min(len(available_pois), dim)
        pop_abc[i, :tour_length] = available_pois[:tour_length]
        
        available_pois = list(range(1, len(pois)))
        random.shuffle(available_pois)
        tour_length = min(len(available_pois), dim)
        pop_scso[i, :tour_length] = available_pois[:tour_length]
    
    full_log = []
    
    for curr_it in range(0, T, k):
        _, pop_abc, log_abc = ABC_Tour(N, k, pois, num_days, PopPos_in=pop_abc)
        _, pop_scso, log_scso = SCSO_Tour(N, k, pois, num_days, PopPos_in=pop_scso)
        
        for r, s in zip(log_abc, log_scso):
            r['Iteration'] += curr_it
            s['Iteration'] += curr_it
            full_log.append(r)
            full_log.append(s)
        
        fit_abc = [calculate_fitness(p, pois, num_days) for p in pop_abc]
        fit_scso = [calculate_fitness(p, pois, num_days) for p in pop_scso]
        
        best_scso_idx = np.argmin(fit_scso)
        random_abc_idx = np.random.randint(0, N)
        pop_abc[random_abc_idx] = pop_scso[best_scso_idx].copy()
        
        best_abc_idx = np.argmin(fit_abc)
        random_scso_idx = np.random.randint(0, N)
        pop_scso[random_scso_idx] = pop_abc[best_abc_idx].copy()
    
    merged = {}
    for e in full_log:
        it = e['Iteration']
        if it not in merged or e['Best_Fitness'] < merged[it]:
            merged[it] = e['Best_Fitness']
    
    sorted_log = [{'Iteration': i, 'Best_Fitness': f} for i, f in sorted(merged.items())]
    monotonic_log = make_monotonic(sorted_log)
    
    final_fit_abc = [calculate_fitness(p, pois, num_days) for p in pop_abc]
    final_fit_scso = [calculate_fitness(p, pois, num_days) for p in pop_scso]
    
    if min(final_fit_abc) < min(final_fit_scso):
        best_idx = np.argmin(final_fit_abc)
        best_f = final_fit_abc[best_idx]
        best_x = pop_abc[best_idx]
    else:
        best_idx = np.argmin(final_fit_scso)
        best_f = final_fit_scso[best_idx]
        best_x = pop_scso[best_idx]
    
    return best_f, best_x, monotonic_log


def format_time(time_in_hours: float) -> str:
    hours = int(time_in_hours)
    minutes = int((time_in_hours - hours) * 60)
    return f"{hours:02d}:{minutes:02d}"

def create_detailed_timeline(day_indices: List[int], pois: List[Dict]) -> List[Dict]:
    timeline = []
    current_time = 8.0 # Theo thiết lập logic lõi: tour bắt đầu lúc 8:00
    current_poi = pois[0] # Giả định điểm 0 là khách sạn (hotel)
    
    # Bắt đầu tại khách sạn
    timeline.append({
        "time": format_time(current_time),
        "activity": "Khởi hành từ khách sạn",
        "location": current_poi["name"],
        "type": "Hotel"
    })
    
    for idx in day_indices:
        if idx >= len(pois): continue
        next_poi = pois[idx]
        
        # Di chuyển
        dist = calculate_distance(current_poi, next_poi)
        travel_time_mins = get_travel_time(dist)
        travel_time_hours = travel_time_mins / 60.0
        
        arrival_time = current_time + travel_time_hours

        timeline.append({
            "time": f"{format_time(current_time)} - {format_time(arrival_time)}",
            "activity": f"Di chuyển ({dist:.2f} km, ~{travel_time_mins} phút)",
            "location": f"Từ {current_poi['name']} đến {next_poi['name']}",
            "type": "Travel"
        })
        
        current_time = arrival_time
            
        # Nếu tới trước giờ mở cửa
        open_time = next_poi['open']
        if current_time < open_time:
            wait_time = open_time - current_time
            timeline.append({
                "time": f"{format_time(current_time)} - {format_time(open_time)}",
                "activity": f"Chờ mở cửa (~{int(wait_time * 60)} phút)",
                "location": next_poi['name'],
                "type": "Wait"
            })
            current_time = open_time
            
        # Thời gian tham quan / ăn uống
        visit_time_mins = next_poi['visit']
        visit_time_hours = visit_time_mins / 60.0
        end_visit_time = current_time + visit_time_hours
        
        poi_type = classify_poi_type(next_poi)
        if poi_type == 'dining':
            timeline.append({
                "time": f"{format_time(current_time)} - {format_time(end_visit_time)}",
                "activity": f"Dùng bữa và nghỉ ngơi: {next_poi['name']}",
                "location": next_poi['name'],
                "details": {
                    "id": next_poi.get("id", idx),
                    "type": "Dining",
                    "rating": next_poi.get("rating", 0),
                    "x": next_poi["x"],
                    "y": next_poi["y"]
                },
                "type": "Dining"
            })
        else:
            timeline.append({
                "time": f"{format_time(current_time)} - {format_time(end_visit_time)}",
                "activity": f"Tham quan và trải nghiệm: {next_poi['name']}",
                "location": next_poi['name'],
                "details": {
                    "id": next_poi.get("id", idx),
                    "type": next_poi.get("type", "Attraction"),
                    "rating": next_poi.get("rating", 0),
                    "x": next_poi["x"],
                    "y": next_poi["y"]
                },
                "type": "Visit"
            })
        
        current_time = end_visit_time
        current_poi = next_poi
        
    # Quay về khách sạn
    dist = calculate_distance(current_poi, pois[0])
    travel_time_mins = get_travel_time(dist)
    travel_time_hours = travel_time_mins / 60.0
    arrival_time = current_time + travel_time_hours
    
    timeline.append({
        "time": f"{format_time(current_time)} - {format_time(arrival_time)}",
        "activity": f"Kết thúc ngày, di chuyển về khách sạn ({dist:.2f} km, ~{travel_time_mins} phút)",
        "location": f"Từ {current_poi['name']} đến {pois[0]['name']}",
        "type": "Travel"
    })
    
    current_time = arrival_time
    timeline.append({
        "time": format_time(current_time),
        "activity": "Về đến khách sạn tĩnh dưỡng",
        "location": pois[0]['name'],
        "type": "Hotel"
    })
    
    return timeline

def parse_time_or_default(time_str):
    # Trả về giờ mở cửa (mặc định 8.0, 18.0)
    # Vì file csv có chuỗi phức tạp nên ta gán cứng để thuật toán chạy ổn định
    return 8.0, 18.0

def load_pois_from_csv(csv_path: str, province_name: str) -> List[Dict]:
    pois = []
    with open(csv_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader):
            tinh = row.get("Tỉnh", "").strip()
            if tinh.lower() == province_name.lower():
                try:
                    pois.append({
                        "id": idx + 1000,
                        "name": row.get("Tên địa điểm", "Unknown"),
                        "x": float(row.get("lon", 0)),
                        "y": float(row.get("lat", 0)),
                        "entry": 0,
                        "visit": 60,
                        "open": 8.0,
                        "close": 18.0
                    })
                except ValueError:
                    continue
    
    if len(pois) > 0:
        # Create a dummy hotel using the average lat/lon of the province
        avg_x = sum(p["x"] for p in pois) / len(pois)
        avg_y = sum(p["y"] for p in pois) / len(pois)
        hotel = {
            "id": 0,
            "name": f"Khách sạn tại {province_name}",
            "x": avg_x,
            "y": avg_y,
            "entry": 0,
            "visit": 0,
            "open": 0.0,
            "close": 24.0
        }
        pois.insert(0, hotel)
    
    return pois

def generate_tour_plan(destination: str, num_days: int, required_place: Optional[List[str]] = None, theme: str = "all", start_hotel_id: Optional[int] = None, start_hotel_name: Optional[str] = None) -> Dict:
    N_param = 50
    T_param = 100
    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_data_path = os.path.join(script_dir, '../../data_locations')
    
    pois = []
    norm_dest = normalize_destination(destination)
    
    if destination.lower() == "singapore":
        data_file = os.path.join(base_data_path, 'singapore_tour_final.json')
        if os.path.exists(data_file):
            data = load_data(data_file)
            pois = data['POIs']
    elif destination.lower() == "vietnam":
        data_file = os.path.join(base_data_path, 'vietnam_tour_final.json')
        if os.path.exists(data_file):
            data = load_data(data_file)
            pois = data['POIs']
    else:
        # 1. Try loading from individual JSON first
        json_filename = get_json_filename(destination)
        json_filepath = os.path.join(base_data_path, json_filename)
        
        if os.path.exists(json_filepath):
            data = load_data(json_filepath)
            pois = data.get('POIs', [])
            
        # 2. Fallback to DuLieuDuLich_OSM.csv if JSON loading returned no POIs or doesn't exist
        if len(pois) == 0:
            csv_file = os.path.join(base_data_path, 'DuLieuDuLich_OSM.csv')
            if os.path.exists(csv_file):
                pois = load_pois_from_csv(csv_file, norm_dest)
            
            if len(pois) == 0:
                 raise FileNotFoundError(f"Không tìm thấy dữ liệu cho điểm đến: {destination}")

    # Bắt buộc chọn 1 địa điểm là khách sạn làm điểm xuất phát (start_hotel)
    if len(pois) > 0:
        hotels = [p for p in pois if classify_poi_type(p) == 'hotel']
        
        start_hotel = None
        if start_hotel_id is not None:
            for h in hotels:
                if h.get('id') == start_hotel_id:
                    start_hotel = h
                    break
        elif start_hotel_name:
            norm_target = remove_accents(start_hotel_name.lower())
            for h in hotels:
                if norm_target in remove_accents(h.get('name', '').lower()):
                    start_hotel = h
                    break

        if start_hotel is None:
            if hotels:
                start_hotel = random.choice(hotels)
            else:
                avg_x = sum(p['x'] for p in pois) / len(pois)
                avg_y = sum(p['y'] for p in pois) / len(pois)
                start_hotel = {
                    'id': 0,
                    'name': f'Khách sạn xuất phát ({destination})',
                    'x': avg_x,
                    'y': avg_y,
                    'entry': 0,
                    'visit': 0,
                    'open': 0.0,
                    'close': 24.0
                }
        
        start_hotel = dict(start_hotel)
        start_hotel['entry'] = 0
        start_hotel['visit'] = 0
        start_hotel['open'] = 0.0
        start_hotel['close'] = 24.0

        dinings = []
        attractions = []
        
        for p in pois:
            if p.get('id') == start_hotel.get('id'):
                continue
            p_type = classify_poi_type(p)
            if p_type == 'dining':
                dinings.append(p)
            elif p_type == 'attraction':
                attractions.append(p)
        
        # Lọc POIs theo chủ đề (theme) nếu được chỉ định
        if theme and theme.lower() != "all":
            filtered_attractions = filter_pois_for_theme(attractions, theme)
            # Nếu lọc ra kết quả hợp lệ thì mới áp dụng, nếu không giữ nguyên
            if len(filtered_attractions) >= num_days:
                attractions = filtered_attractions
            
        # Nếu thiếu địa điểm ăn uống, tự động tạo để thuật toán hoạt động và không vi phạm ràng buộc
        while len(dinings) < num_days:
            idx_to_use = len(dinings)
            if attractions:
                ref_poi = attractions[idx_to_use % len(attractions)]
                ref_x, ref_y = ref_poi["x"], ref_poi["y"]
                ref_name = ref_poi["name"]
                name = f"Nhà hàng ẩm thực gần {ref_name}"
            else:
                ref_x, ref_y = start_hotel["x"], start_hotel["y"]
                name = "Nhà hàng ẩm thực địa phương"
                
            virtual_dining = {
                "id": 2000 + len(dinings),
                "name": name,
                "x": ref_x + random.uniform(-0.005, 0.005),
                "y": ref_y + random.uniform(-0.005, 0.005),
                "entry": 0,
                "visit": 45,
                "open": 10.0,
                "close": 22.0
            }
            dinings.append(virtual_dining)
            
        pois = [start_hotel] + attractions + dinings

    # Check if there are enough POIs
    # Expect at least num_days * 2 POIs, but minimum is num_days
    # The first POI is the hotel, so we need > num_days + 1
    if len(pois) <= num_days:
        raise ValueError(f"Không đủ địa điểm du lịch tại {destination} để tạo tour cho {num_days} ngày. (Tìm thấy {max(0, len(pois)-1)} địa điểm)")

    best_f, best_x, monotonic_log = Hybrid_ABC_SCSO_Tour(N_param, T_param, pois, num_days)
    
    route = [int(idx) for idx in best_x if idx > 0]
    
    stops_per_day = len(route) // num_days
    if stops_per_day == 0:
        stops_per_day = 1
    
    days_routes = []
    for d in range(num_days):
        start_idx = d * stops_per_day
        end_idx = start_idx + stops_per_day if d < num_days - 1 else len(route)
        day_indices = route[start_idx:end_idx]
        
        day_timeline = create_detailed_timeline(day_indices, pois)
        
        days_routes.append({
            "day": d + 1,
            "timeline": day_timeline
        })
    
    # Chèn các địa điểm bắt buộc vào lộ trình
    if required_place:
        places_list = required_place if isinstance(required_place, list) else [required_place]
        days_routes = insert_required_places_into_route(
            {"route_plan": days_routes},
            places_list,
            pois
        )["route_plan"]
        
    return {
        "destination": destination,
        "num_days": num_days,
        "theme": theme if theme and theme.lower() != "all" else "all",
        "fitness": float(best_f),
        "route_plan": days_routes,
        "log": monotonic_log
    }
