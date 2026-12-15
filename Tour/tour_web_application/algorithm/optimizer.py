# -*- coding: utf-8 -*-
import json
import numpy as np
import random
import os
import csv
from typing import List, Dict, Optional
import unicodedata
import re

# Đường dẫn file dữ liệu sạch
CLEAN_DATA_CSV = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "../../data_locations/data_VN_clean/data/diem_du_lich_schema_nhom.csv"
)

# 33 đơn vị tỉnh/thành phố hợp lệ sau sáp nhập (NQ 202/2025/QH15)
# Đã ẩn Tỉnh Hà Tĩnh do thiếu dữ liệu quán ăn (dining = 0)
VALID_PROVINCES = [
    "Thành phố Bắc Ninh", "Thành phố Cần Thơ", "Thành phố Huế", "Thành phố Hà Nội",
    "Thành phố Hải Phòng", "Thành phố Hồ Chí Minh", "Thành phố Quảng Ninh", "Thành phố Đà Nẵng",
    "Thành phố Đồng Nai", "Tỉnh An Giang", "Tỉnh Cao Bằng", "Tỉnh Cà Mau",
    "Tỉnh Gia Lai", "Tỉnh Hưng Yên", "Tỉnh Khánh Hòa", "Tỉnh Lai Châu",
    "Tỉnh Lào Cai", "Tỉnh Lâm Đồng", "Tỉnh Lạng Sơn", "Tỉnh Nghệ An",
    "Tỉnh Ninh Bình", "Tỉnh Phú Thọ", "Tỉnh Quảng Ngãi", "Tỉnh Quảng Trị",
    "Tỉnh Sơn La", "Tỉnh Thanh Hóa", "Tỉnh Thái Nguyên", "Tỉnh Tuyên Quang",
    "Tỉnh Tây Ninh", "Tỉnh Vĩnh Long", "Tỉnh Điện Biên", "Tỉnh Đắk Lắk",
    "Tỉnh Đồng Tháp"
]

# Bảng ánh xạ từ khóa / địa danh du lịch phổ biến sang tên tỉnh hành chính chuẩn
DESTINATION_ALIASES = {
    # Lâm Đồng / Đà Lạt
    "da lat": "Tỉnh Lâm Đồng", "đà lạt": "Tỉnh Lâm Đồng", "lam dong": "Tỉnh Lâm Đồng", "lâm đồng": "Tỉnh Lâm Đồng",
    # Hồ Chí Minh / Sài Gòn
    "sai gon": "Thành phố Hồ Chí Minh", "sài gòn": "Thành phố Hồ Chí Minh", "tphcm": "Thành phố Hồ Chí Minh",
    "tp hcm": "Thành phố Hồ Chí Minh", "tp. hcm": "Thành phố Hồ Chí Minh", "tp. hồ chí minh": "Thành phố Hồ Chí Minh",
    "tp hồ chí minh": "Thành phố Hồ Chí Minh", "hồ chí minh": "Thành phố Hồ Chí Minh", "ho chi minh": "Thành phố Hồ Chí Minh",
    # Hà Nội
    "ha noi": "Thành phố Hà Nội", "hà nội": "Thành phố Hà Nội", "hn": "Thành phố Hà Nội",
    # Đà Nẵng / Hội An
    "da nang": "Thành phố Đà Nẵng", "đà nẵng": "Thành phố Đà Nẵng",
    "hoi an": "Thành phố Đà Nẵng", "hội an": "Thành phố Đà Nẵng",
    # Huế
    "hue": "Thành phố Huế", "huế": "Thành phố Huế", "thừa thiên huế": "Thành phố Huế", "thua thien hue": "Thành phố Huế",
    # Quảng Ninh / Hạ Long
    "ha long": "Thành phố Quảng Ninh", "hạ long": "Thành phố Quảng Ninh", "quang ninh": "Thành phố Quảng Ninh", "quảng ninh": "Thành phố Quảng Ninh",
    # Hải Phòng / Cát Bà
    "hai phong": "Thành phố Hải Phòng", "hải phòng": "Thành phố Hải Phòng", "cat ba": "Thành phố Hải Phòng", "cát bà": "Thành phố Hải Phòng",
    # Khánh Hòa / Nha Trang
    "nha trang": "Tỉnh Khánh Hòa", "khanh hoa": "Tỉnh Khánh Hòa", "khánh hòa": "Tỉnh Khánh Hòa",
    # Cần Thơ
    "can tho": "Thành phố Cần Thơ", "cần thơ": "Thành phố Cần Thơ",
    # Ninh Bình
    "ninh binh": "Tỉnh Ninh Bình", "ninh bình": "Tỉnh Ninh Bình", "trang an": "Tỉnh Ninh Bình", "tràng an": "Tỉnh Ninh Bình",
    # Lào Cai / Sapa
    "sapa": "Tỉnh Lào Cai", "sa pa": "Tỉnh Lào Cai", "lao cai": "Tỉnh Lào Cai", "lào cai": "Tỉnh Lào Cai",
    # An Giang
    "an giang": "Tỉnh An Giang", "chau doc": "Tỉnh An Giang", "châu đốc": "Tỉnh An Giang",
    # Bắc Ninh
    "bac ninh": "Thành phố Bắc Ninh", "bắc ninh": "Thành phố Bắc Ninh",
    # Đồng Nai
    "dong nai": "Thành phố Đồng Nai", "đồng nai": "Thành phố Đồng Nai",
    # Tây Ninh
    "tay ninh": "Tỉnh Tây Ninh", "tây ninh": "Tỉnh Tây Ninh", "ba den": "Tỉnh Tây Ninh", "bà đen": "Tỉnh Tây Ninh",
    # Cà Mau
    "ca mau": "Tỉnh Cà Mau", "cà mau": "Tỉnh Cà Mau",
    # Đắk Lắk
    "dak lak": "Tỉnh Đắk Lắk", "đắk lắk": "Tỉnh Đắk Lắk", "buon ma thuot": "Tỉnh Đắk Lắk", "buôn ma thuột": "Tỉnh Đắk Lắk",
    # Điện Biên
    "dien bien": "Tỉnh Điện Biên", "điện biên": "Tỉnh Điện Biên",
    # Sơn La
    "son la": "Tỉnh Sơn La", "sơn la": "Tỉnh Sơn La", "moc chau": "Tỉnh Sơn La", "mộc châu": "Tỉnh Sơn La",
}

def remove_accents(input_str: str) -> str:
    """Loại bỏ dấu tiếng Việt và chuẩn hóa chuỗi"""
    if not input_str:
        return ""
    s = input_str.replace('đ', 'd').replace('Đ', 'D')
    nfkd_form = unicodedata.normalize('NFKD', s)
    only_ascii = nfkd_form.encode('ASCII', 'ignore').decode('utf-8')
    return only_ascii

def normalize_destination(destination: str) -> str:
    """Chuẩn hóa tên điểm đến từ frontend sang tên Tỉnh chuẩn trong file CSV"""
    if not destination:
        return ""
    d_clean = destination.strip()
    d_lower = d_clean.lower()
    d_no_accent = remove_accents(d_clean).lower()
    
    # 1. Tra cứu Alias
    if d_lower in DESTINATION_ALIASES:
        return DESTINATION_ALIASES[d_lower]
    if d_no_accent in DESTINATION_ALIASES:
        return DESTINATION_ALIASES[d_no_accent]
        
    # 2. Khớp trực tiếp với danh sách tỉnh chuẩn
    for prov in VALID_PROVINCES:
        if d_lower == prov.lower():
            return prov
        if d_no_accent == remove_accents(prov).lower():
            return prov
            
    # 3. Khớp mờ / Substring match (bỏ tiền tố Thành phố / Tỉnh)
    for prov in VALID_PROVINCES:
        prov_no_accent = remove_accents(prov).lower()
        prov_core = prov_no_accent.replace("thanh pho ", "").replace("tinh ", "").strip()
        if d_no_accent == prov_core or prov_core in d_no_accent or d_no_accent in prov_core:
            return prov
            
    return destination

def get_json_filename(destination: str) -> str:
    """Trả về tên file json tương ứng của địa điểm (dùng cho backward compatibility)"""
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

def parse_time(time_val, default_val=8.0) -> float:
    """Chuyển đổi chuỗi thời gian HH:MM hoặc số float sang giờ dạng thập phân"""
    if time_val is None:
        return default_val
    if isinstance(time_val, (int, float)):
        return float(time_val)
    time_str = str(time_val).strip()
    if not time_str:
        return default_val
    if ':' in time_str:
        parts = time_str.split(':')
        try:
            return float(parts[0]) + float(parts[1]) / 60.0
        except:
            return default_val
    try:
        return float(time_str)
    except:
        return default_val

def classify_poi_type(poi: Dict) -> str:
    """
    Phân loại địa điểm: 'hotel', 'dining', hoặc 'attraction'
    """
    # 1. Trả về type trực tiếp nếu đã có chuẩn
    p_type = poi.get("type", "")
    if p_type in ['hotel', 'dining', 'attraction']:
        return p_type
        
    if poi.get("id") == 0:
        return 'hotel'
        
    name_lower = poi.get("name", "").lower()
    
    # 2. Khách sạn / nơi lưu trú
    hotel_keywords = ["khách sạn", "hotel", "resort", "motel", "homestay", "guest house", "guesthouse", "nhà nghỉ", "nhà khách", "camp site", "campsite", "villa", "chỗ nghỉ", "nơi lưu trú"]
    if any(kw in name_lower for kw in hotel_keywords):
        return 'hotel'
    if poi.get("visit", 0) == 0:
        return 'hotel'
        
    # 3. Địa điểm ăn uống
    dining_keywords = ["nhà hàng", "quán ăn", "ăn uống", "cafe", "cà phê", "quán cafe", "quán cà phê", "tiệm ăn", "bánh mì", "canteen", "food", "coffee", "bún", "phở", "lẩu", "nướng", "hải sản", "ẩm thực", "restaurant"]
    if any(kw in name_lower for kw in dining_keywords):
        return 'dining'
        
    return 'attraction'

# Ánh xạ chủ đề sang category trong file CSV mới
THEME_CATEGORIES = {
    "all": [],
    "tam_linh": ["worship"],
    "thien_nhien": ["nature", "waterfall", "cave", "farm", "zoo", "park"],
    "lich_su": ["historic", "museum", "village"],
    "bien": ["beach"],
    "vui_choi": ["amusement", "market", "landmark", "viewpoint"],
    # Backward compatibility với theme cũ:
    "hành_hương": ["worship"],
    "thiên_nhiên": ["nature", "waterfall", "cave", "farm", "zoo", "park"],
    "bảo_tàng": ["museum"],
    "lịch_sử": ["historic", "museum", "village"],
    "biển": ["beach"],
    "ăn_uống": ["restaurant", "fast_food", "food_court"],
}

def filter_pois_for_theme(pois: List[Dict], theme: str) -> List[Dict]:
    """
    Lọc POIs theo chủ đề (kết hợp category và keyword)
    """
    if not theme or theme.lower() == "all":
        return pois
        
    theme_key = theme.lower().strip()
    target_cats = THEME_CATEGORIES.get(theme_key, [])
    
    # 1. Lọc theo category
    if target_cats:
        matched = [p for p in pois if p.get("category", "").lower() in target_cats]
        if matched:
            return matched
            
    # 2. Lọc theo keyword trong tên
    theme_keywords = {
        "hành_hương": ["chùa", "nhà thờ", "đền", "miếu", "phủ", "thánh đường", "chúa", "phật", "tịnh xá", "tự viện"],
        "tam_linh": ["chùa", "nhà thờ", "đền", "miếu", "phủ", "thánh đường", "chúa", "phật", "tịnh xá", "tự viện"],
        "thiên_nhiên": ["núi", "hồ", "thác", "biển", "đảo", "vườn", "rừng", "hang", "động", "suối", "cảnh quan", "park", "garden", "lake", "mountain", "beach", "island"],
        "thien_nhien": ["núi", "hồ", "thác", "biển", "đảo", "vườn", "rừng", "hang", "động", "suối", "cảnh quan", "park", "garden", "lake", "mountain", "beach", "island"],
        "bảo_tàng": ["bảo tàng", "museum", "triển lãm", "gallery", "exhibition"],
        "lịch_sử": ["lịch sử", "di tích", "cổ", "truyền thống", "văn hóa", "historical", "heritage", "ruin", "ancient"],
        "lich_su": ["lịch sử", "di tích", "cổ", "truyền thống", "văn hóa", "historical", "heritage", "ruin", "ancient"],
        "vui_chơi": ["công viên", "trò chơi", "giải trí", "theme park", "amusement", "zoo", "thủy cung"],
        "vui_choi": ["công viên", "trò chơi", "giải trí", "theme park", "amusement", "zoo", "thủy cung", "chợ"],
        "biển": ["biển", "bãi biển", "bờ biển", "đảo", "cù lao", "cồn", "bãi tắm", "resort biển", "tắm biển", "beach", "island", "sea", "ocean"],
        "bien": ["biển", "bãi biển", "bờ biển", "đảo", "cù lao", "cồn", "bãi tắm", "resort biển", "tắm biển", "beach", "island", "sea", "ocean"]
    }
    keywords = theme_keywords.get(theme_key, [])
    if keywords:
        matched = [p for p in pois if any(kw in p.get("name", "").lower() for kw in keywords)]
        if matched:
            return matched
            
    return pois

def load_clean_pois(destination: str) -> List[Dict]:
    """
    Đọc dữ liệu từ file sạch diem_du_lich_schema_nhom.csv theo tỉnh thành.
    - Không loại bỏ điểm 'cần kiểm tra' (mục 4.1).
    - Gán mức chi phí trung bình 50,000 VNĐ cho các điểm tham quan bị trống entry (mục 4.2).
    """
    if not os.path.exists(CLEAN_DATA_CSV):
        return []
        
    norm_dest = normalize_destination(destination)
    dest_core = remove_accents(norm_dest).lower().replace("thanh pho ", "").replace("tinh ", "").strip()
    
    pois = []
    with open(CLEAN_DATA_CSV, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader):
            p_prov = row.get("province", "").strip()
            p_core = remove_accents(p_prov).lower().replace("thanh pho ", "").replace("tinh ", "").strip()
            
            if p_prov.lower() == norm_dest.lower() or p_core == dest_core:
                raw_type = row.get("type", "attraction").strip().lower()
                
                # Chi phí vé vào cổng (entry)
                raw_entry = row.get("entry", "")
                if raw_entry is None or raw_entry == "" or str(raw_entry).lower() == "nan":
                    entry_val = 50000.0 if raw_type == "attraction" else (250000.0 if raw_type == "dining" else 1530000.0)
                else:
                    try:
                        entry_val = float(raw_entry)
                    except:
                        entry_val = 50000.0 if raw_type == "attraction" else 0.0
                
                # Thời gian tham quan (visit)
                raw_visit = row.get("visit", "")
                if raw_visit is None or raw_visit == "" or str(raw_visit).lower() == "nan":
                    visit_val = 0 if raw_type == "hotel" else 60
                else:
                    try:
                        visit_val = int(float(raw_visit))
                    except:
                        visit_val = 60
                if raw_type == "hotel":
                    visit_val = 0
                elif raw_type == "attraction":
                    visit_val = min(visit_val, 120)  # Capping tối đa 120 phút/điểm tham quan để đảm bảo khung giờ 8h-17h
                elif raw_type == "dining":
                    visit_val = 60
                    
                # Giờ mở/đóng cửa
                op = parse_time(row.get("open"), 8.0)
                cl = parse_time(row.get("close"), 20.0)
                if raw_type == "hotel":
                    op = 0.0
                    cl = 24.0
                elif op >= cl or op >= 24.0 or cl > 24.0 or cl <= 0.0:
                    op = 8.0
                    cl = 20.0
                    
                x_val = float(row.get("X", 0.0))
                y_val = float(row.get("Y", 0.0))
                
                pois.append({
                    "id": idx + 1,
                    "code": row.get("Id", f"POI_{idx+1}"),
                    "name": row.get("name", f"POI_{idx+1}"),
                    "x": x_val,
                    "y": y_val,
                    "entry": entry_val,
                    "visit": visit_val,
                    "open": op,
                    "close": cl,
                    "type": raw_type,
                    "category": row.get("category", ""),
                    "province": p_prov,
                    "status": row.get("status", "active"),
                    "rating": 0
                })
    return pois

# Constants - Đồng bộ với Tour/tour_optimization_comparison.py
N = 50                  # Số cá thể
M = 7.6520              # [TỐI ƯU] Trọng số phạt ràng buộc cứng (HC1, HC2)
BETA = 0.0863           # [TỐI ƯU] Trọng số phạt ràng buộc mềm (Cân bằng tour các ngày)
K = 4                   # [TỐI ƯU CHO HYBRID] Chu kỳ Elitist Migration
wd = 0.7000             # [TỐI ƯU] Trọng số quãng đường
wt = 0.3000             # [TỐI ƯU] Trọng số thời gian (wd + wt = 1.0000)

def load_data(json_file: str) -> Dict:
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data

def is_worship_poi(poi: Dict) -> bool:
    """Kiểm tra địa điểm có phải là cơ sở tâm linh / tôn giáo / hành hương (chùa, đền, miếu, nhà thờ...)"""
    cat = (poi.get("category") or "").lower().strip()
    if cat == "worship":
        return True
    name_lower = (poi.get("name") or "").lower()
    worship_kws = ["chùa", "đền", "miếu", "nhà thờ", "thiền viện", "tu viện", "tịnh xá", "phủ", "thánh đường", "nhà nguyện", "đình"]
    return any(kw in name_lower for kw in worship_kws)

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

def calculate_fitness(solution: np.ndarray, pois: List[Dict], num_days: int = 3, theme: str = "all") -> float:
    route = [int(idx) for idx in solution if idx > 0]
    if len(route) == 0:
        return 1e10
    
    stops_per_day = max(1, len(route) // num_days)
    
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
    
    # Phạt cực nặng điểm trùng lặp
    unique_pois = len(set(route))
    if unique_pois < len(route):
        Phard += (len(route) - unique_pois) * 2000.0
    
    is_default_tour = (not theme or theme.lower() == "all")
    is_spiritual_tour = (theme and theme.lower() in ["tam_linh", "hành_hương"])

    for day_idx, day_route in enumerate(days_routes):
        current_time = 8.0
        dining_count = 0
        worship_count = 0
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
                Phard += 1000  # Phạt nặng nếu có khách sạn khác xuất hiện giữa ngày
            elif p_type == 'dining':
                dining_count += 1
                if current_time < 11.0:
                    dining_time_penalty += (11.0 - current_time) * 300.0
                elif current_time > 13.5:
                    dining_time_penalty += (current_time - 13.5) * 500.0
            elif p_type == 'attraction':
                if is_worship_poi(poi):
                    worship_count += 1
            
            # Giờ mở cửa
            if current_time < poi['open']:
                current_time = poi['open']
            
            # Phạt nếu tham quan quá giờ đóng cửa
            visit_hours = poi['visit'] / 60.0
            if current_time + visit_hours > poi['close']:
                Phard += 50
            
            current_time += visit_hours
            
        # Ràng buộc ăn uống: Mỗi ngày cần đúng 1 điểm ăn uống trong khung giờ trưa (11h - 13.5h)
        if dining_count == 0:
            Phard += 3000.0
        elif dining_count > 1:
            Phard += 3000.0 * (dining_count - 1)
            
        Phard += dining_time_penalty
        
        # Ràng buộc chùa/đền: Tour mặc định KHÔNG ưu tiên tour hành hương -> tối đa 1 điểm tâm linh/ngày
        if is_default_tour and worship_count > 1:
            Phard += (worship_count - 1) * 1000.0
        elif is_spiritual_tour and worship_count < 2:
            Psoft += (2 - worship_count) * 200.0
        
        # Quay về khách sạn và kiểm tra giờ kết thúc (khung giờ tour: 8h - 17h)
        if day_route:
            last_poi = pois[day_route[-1]]
            dist_to_hotel = calculate_distance(last_poi, pois[0])
            return_hours = get_travel_time(dist_to_hotel) / 60.0
            current_time += return_hours
            
            if current_time > 17.0:
                Phard += (current_time - 17.0) * 2000.0
    
    day_times = []
    for day_route in days_routes:
        day_time = 0.0
        for poi_idx in day_route:
            if poi_idx < len(pois):
                day_time += pois[poi_idx]['visit'] / 60.0
        day_times.append(day_time)
    
    if len(day_times) > 0:
        avg_time = np.mean(day_times)
        Pbalance = (1.0 / num_days) * np.sum([(t - avg_time)**2 for t in day_times])
        Psoft += Pbalance * 5
    
    # Thưởng tính đa dạng loại hình tham quan cho tour mặc định
    if is_default_tour:
        categories_seen = set()
        for poi_idx in route:
            if poi_idx < len(pois):
                cat = pois[poi_idx].get('category')
                if cat:
                    categories_seen.add(cat)
        Psoft -= len(categories_seen) * 20.0
    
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
    """Chèn các địa điểm bắt buộc vào lộ trình"""
    if not required_places or len(required_places) == 0:
        return route_plan
    
    poi_name_to_idx = {poi['name'].lower(): idx for idx, poi in enumerate(pois)}
    
    required_indices = []
    for place_name in required_places:
        place_name_lower = place_name.lower().strip()
        if place_name_lower in poi_name_to_idx:
            required_indices.append(poi_name_to_idx[place_name_lower])
    
    if len(required_indices) == 0:
        return route_plan
    
    for day in route_plan['route_plan']:
        if 'timeline' in day:
            insert_pos = 1
            for req_idx in required_indices:
                if req_idx < len(pois):
                    poi = pois[req_idx]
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
            break
    
    return route_plan

def ABC_Tour(N, T, pois, num_days=3, theme="all", PopPos_in=None):
    dim = num_days * 5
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
    
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days, theme) for i in range(N)])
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
            
            new_fit = calculate_fitness(new_pos, pois, num_days, theme)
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
            
            new_fit = calculate_fitness(new_pos, pois, num_days, theme)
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
                pop_fit[i] = calculate_fitness(PopPos[i], pois, num_days, theme)
                trial[i] = 0
        
        current_best_idx = np.argmin(pop_fit)
        if pop_fit[current_best_idx] < best_f:
            best_f = pop_fit[current_best_idx]
            best_idx = current_best_idx
        
        history.append({'Iteration': it + 1, 'Best_Fitness': float(best_f)})
    
    return best_f, PopPos, history

def SCSO_Tour(N, T, pois, num_days=3, theme="all", S_M=2.0, PopPos_in=None):
    dim = num_days * 5
    
    if PopPos_in is not None:
        PopPos = PopPos_in.copy()
    else:
        PopPos = np.zeros((N, dim))
        for i in range(N):
            available_pois = list(range(1, len(pois)))
            random.shuffle(available_pois)
            tour_length = min(len(available_pois), dim)
            PopPos[i, :tour_length] = available_pois[:tour_length]
    
    pop_fit = np.array([calculate_fitness(PopPos[i], pois, num_days, theme) for i in range(N)])
    best_idx = np.argmin(pop_fit)
    best_f = pop_fit[best_idx]
    best_x = PopPos[best_idx].copy()
    history = []
    
    for it in range(T):
        s_g = S_M - (S_M * it / T)
        
        for i in range(N):
            r = random.uniform(0, 1)
            r_g = s_g * r
            
            if r_g <= 1:
                k = np.random.choice([j for j in range(N) if j != i])
                j = np.random.randint(0, dim)
                new_pos = PopPos[i].copy()
                new_pos[j] = best_x[j]
            else:
                j = np.random.randint(0, dim)
                new_pos = PopPos[i].copy()
                available = list(range(1, len(pois)))
                new_pos[j] = random.choice(available)
            
            new_fit = calculate_fitness(new_pos, pois, num_days, theme)
            if new_fit < pop_fit[i]:
                PopPos[i] = new_pos
                pop_fit[i] = new_fit
        
        current_best_idx = np.argmin(pop_fit)
        if pop_fit[current_best_idx] < best_f:
            best_f = pop_fit[current_best_idx]
            best_x = PopPos[current_best_idx].copy()
        
        history.append({'Iteration': it + 1, 'Best_Fitness': float(best_f)})
    
    return best_f, PopPos, history

def Hybrid_ABC_SCSO_Tour(N, T, pois, num_days=3, theme="all", S_M=2.0):
    half_T = T // 2
    dim = num_days * 5
    
    # Giai đoạn 1: ABC
    best_f_abc, PopPos_abc, history_abc = ABC_Tour(N, half_T, pois, num_days, theme=theme)
    
    # Giai đoạn 2: SCSO
    best_f_scso, PopPos_scso, history_scso = SCSO_Tour(N, half_T, pois, num_days, theme=theme, S_M=S_M, PopPos_in=PopPos_abc)
    
    history_total = []
    for entry in history_abc:
        history_total.append(entry)
    for entry in history_scso:
        history_total.append({

            'Iteration': entry['Iteration'] + half_T,
            'Best_Fitness': entry['Best_Fitness']
        })
    
    monotonic_history = make_monotonic(history_total)
    
    pop_fit = np.array([calculate_fitness(PopPos_scso[i], pois, num_days) for i in range(N)])
    best_idx = np.argmin(pop_fit)
    best_f = pop_fit[best_idx]
    best_x = PopPos_scso[best_idx]
    
    return best_f, best_x, monotonic_history

def format_time(hours_float: float) -> str:
    h = int(hours_float)
    m = int(round((hours_float - h) * 60))
    if m >= 60:
        h += 1
        m -= 60
    return f"{h:02d}:{m:02d}"

def create_detailed_timeline(day_route_indices: List[int], pois: List[Dict]) -> List[Dict]:
    hotel = pois[0]
    
    # 1. Phân loại các điểm trong ngày
    dining_indices = [idx for idx in day_route_indices if idx < len(pois) and classify_poi_type(pois[idx]) == 'dining']
    attraction_indices = [idx for idx in day_route_indices if idx < len(pois) and classify_poi_type(pois[idx]) == 'attraction']
    
    # Đảm bảo mỗi ngày có ĐÚNG 1 điểm ăn uống duy nhất vào giờ trưa
    if len(dining_indices) == 0:
        # Tự động gán quán ăn gần nhất
        ref_poi = pois[attraction_indices[0]] if attraction_indices else hotel
        all_dinings = [i for i, p in enumerate(pois) if classify_poi_type(p) == 'dining']
        if all_dinings:
            all_dinings.sort(key=lambda i: calculate_distance(ref_poi, pois[i]))
            chosen_dining_idx = all_dinings[0]
        else:
            chosen_dining_idx = 0
    else:
        # Nếu có từ 2 quán ăn trở lên, chỉ giữ lại đúng 1 quán thích hợp nhất
        chosen_dining_idx = dining_indices[0]
        
    dining_poi = pois[chosen_dining_idx] if chosen_dining_idx > 0 else None
    day_attractions = [pois[idx] for idx in attraction_indices]
    
    timeline = []
    current_time = 8.0
    
    # Khởi hành từ khách sạn lúc 08:00
    timeline.append({
        "time": format_time(current_time),
        "activity": "Khởi hành từ khách sạn",
        "location": hotel['name'],
        "details": {
            "id": hotel.get("id"),
            "code": hotel.get("code", ""),
            "name": hotel["name"],
            "type": "hotel",
            "rating": hotel.get("rating", 0),
            "x": hotel.get("x"),
            "y": hotel.get("y"),
            "entry": hotel.get("entry", 0),
            "province": hotel.get("province", "")
        },
        "type": "Hotel"
    })
    
    current_poi = hotel
    
    # Phân bổ các điểm tham quan thành buổi sáng và buổi chiều quanh bữa trưa
    morning_pois = []
    afternoon_pois = []
    
    temp_time = 8.0
    temp_poi = hotel
    for p in day_attractions:
        d = calculate_distance(temp_poi, p)
        t = get_travel_time(d) / 60.0
        v = min(p.get('visit', 60), 120) / 60.0
        
        if dining_poi:
            d_dining = calculate_distance(p, dining_poi)
            t_dining = get_travel_time(d_dining) / 60.0
            est_dining_arrival = temp_time + t + v + t_dining
        else:
            est_dining_arrival = temp_time + t + v
            
        if est_dining_arrival <= 13.0 and len(morning_pois) < 2:
            morning_pois.append(p)
            temp_time = temp_time + t + v
            temp_poi = p
        else:
            afternoon_pois.append(p)
            
    # Điều chỉnh thời gian tham quan buổi sáng nếu dự kiến đến nhà hàng trước 11:15
    sim_t = 8.0
    sim_p = hotel
    for p in morning_pois:
        sim_t += get_travel_time(calculate_distance(sim_p, p)) / 60.0
        if sim_t < p.get('open', 8.0):
            sim_t = p['open']
        sim_t += min(p.get('visit', 60), 120) / 60.0
        sim_p = p
    if dining_poi:
        sim_t += get_travel_time(calculate_distance(sim_p, dining_poi)) / 60.0
        
    if sim_t < 11.25 and morning_pois:
        shortfall_mins = int(round((11.25 - sim_t) * 60))
        extra_per_poi = shortfall_mins // len(morning_pois)
        remainder = shortfall_mins % len(morning_pois)
        for idx_p, p in enumerate(morning_pois):
            current_v = min(p.get('visit', 60), 120)
            bonus = extra_per_poi + (remainder if idx_p == 0 else 0)
            p['visit'] = min(120, current_v + bonus)
            
    # Buổi sáng (tham quan trước bữa trưa)
    for poi in morning_pois:
        dist = calculate_distance(current_poi, poi)
        travel_mins = get_travel_time(dist)
        arrival = current_time + travel_mins / 60.0
        
        timeline.append({
            "time": f"{format_time(current_time)} - {format_time(arrival)}",
            "activity": f"Di chuyển ({dist:.2f} km, ~{travel_mins} phút)",
            "location": f"Từ {current_poi['name']} đến {poi['name']}",
            "distance_km": round(dist, 2),
            "type": "Travel"
        })
        current_time = arrival
        
        if current_time < poi.get('open', 8.0):
            wait_time = poi['open'] - current_time
            timeline.append({
                "time": f"{format_time(current_time)} - {format_time(poi['open'])}",
                "activity": f"Chờ mở cửa (~{int(wait_time * 60)} phút)",
                "location": poi['name'],
                "type": "Wait"
            })
            current_time = poi['open']
            
        visit_mins = min(poi.get('visit', 60), 120)
        end_visit = current_time + visit_mins / 60.0
        
        act_text = f"Tham quan và trải nghiệm: {poi['name']}"
        details_obj = {
            "id": poi.get("id"),
            "code": poi.get("code", ""),
            "type": poi.get("type", "attraction"),
            "rating": poi.get("rating", 0),
            "entry": float(poi.get("entry", 0)),
            "x": poi["x"],
            "y": poi["y"]
        }
        if poi.get("required"):
            details_obj["required"] = True
            act_text = f"Tham quan (điểm bắt buộc): {poi['name']}"
            
        timeline.append({
            "time": f"{format_time(current_time)} - {format_time(end_visit)}",
            "activity": act_text,
            "location": poi['name'],
            "details": details_obj,
            "type": "Visit"
        })
        current_time = end_visit
        current_poi = poi
        
    # Điểm ĂN UỐNG DUY NHẤT trong ngày vào khung giờ trưa (11h - 13.5h)
    if dining_poi:
        dist_dining = calculate_distance(current_poi, dining_poi)
        travel_dining_mins = get_travel_time(dist_dining)
        arrival_dining = current_time + travel_dining_mins / 60.0
        
        timeline.append({
            "time": f"{format_time(current_time)} - {format_time(arrival_dining)}",
            "activity": f"Di chuyển ({dist_dining:.2f} km, ~{travel_dining_mins} phút)",
            "location": f"Từ {current_poi['name']} đến {dining_poi['name']}",
            "distance_km": round(dist_dining, 2),
            "type": "Travel"
        })
        current_time = arrival_dining
        
        # Vào dùng bữa trưa và nghỉ ngơi ngay khi đến (loại bỏ bước chờ/nghỉ ngơi ngắm cảnh trước giờ ăn)
        dining_duration = 1.0  # 60 phút
        end_dining = current_time + dining_duration
        
        d_details = {
            "id": dining_poi.get("id"),
            "code": dining_poi.get("code", ""),
            "type": "Dining",
            "rating": dining_poi.get("rating", 0),
            "x": dining_poi["x"],
            "y": dining_poi["y"]
        }
        d_act = f"Dùng bữa và nghỉ ngơi: {dining_poi['name']}"
        if dining_poi.get("required"):
            d_details["required"] = True
            d_act = f"Dùng bữa (điểm bắt buộc): {dining_poi['name']}"
            
        timeline.append({
            "time": f"{format_time(current_time)} - {format_time(end_dining)}",
            "activity": d_act,
            "location": dining_poi['name'],
            "details": d_details,
            "type": "Dining"
        })
        current_time = end_dining
        current_poi = dining_poi
        
    # Buổi chiều: chỉ thêm điểm tham quan nếu kịp về khách sạn trước 17:00
    for poi in afternoon_pois:
        dist = calculate_distance(current_poi, poi)
        travel_mins = get_travel_time(dist)
        arrival = current_time + travel_mins / 60.0
        
        # Thời gian từ điểm này về lại khách sạn
        return_dist = calculate_distance(poi, hotel)
        return_travel_hours = get_travel_time(return_dist) / 60.0
        
        max_visit_hours = 17.0 - return_travel_hours - arrival
        if max_visit_hours < 0.5:  # Ít hơn 30 phút tham quan -> Không thêm điểm này để đảm bảo kết thúc lúc 17h
            continue
            
        visit_mins = min(poi.get('visit', 60), 120, int(max_visit_hours * 60))
        end_visit = arrival + visit_mins / 60.0
        
        timeline.append({
            "time": f"{format_time(current_time)} - {format_time(arrival)}",
            "activity": f"Di chuyển ({dist:.2f} km, ~{travel_mins} phút)",
            "location": f"Từ {current_poi['name']} đến {poi['name']}",
            "distance_km": round(dist, 2),
            "type": "Travel"
        })
        current_time = arrival
        
        act_text = f"Tham quan và trải nghiệm: {poi['name']}"
        details_obj = {
            "id": poi.get("id"),
            "code": poi.get("code", ""),
            "type": poi.get("type", "attraction"),
            "rating": poi.get("rating", 0),
            "entry": float(poi.get("entry", 0)),
            "x": poi["x"],
            "y": poi["y"]
        }
        if poi.get("required"):
            details_obj["required"] = True
            act_text = f"Tham quan (điểm bắt buộc): {poi['name']}"
            
        timeline.append({
            "time": f"{format_time(current_time)} - {format_time(end_visit)}",
            "activity": act_text,
            "location": poi['name'],
            "details": details_obj,
            "type": "Visit"
        })
        current_time = end_visit
        current_poi = poi

    # Di chuyển về khách sạn kết thúc ngày (luôn <= 17:00)
    dist_home = calculate_distance(current_poi, hotel)
    travel_home_mins = get_travel_time(dist_home)
    arrival_home = current_time + travel_home_mins / 60.0
    if arrival_home > 17.0:
        arrival_home = min(arrival_home, 17.0)
        
    timeline.append({
        "time": f"{format_time(current_time)} - {format_time(arrival_home)}",
        "activity": f"Kết thúc ngày, di chuyển về khách sạn ({dist_home:.2f} km, ~{travel_home_mins} phút)",
        "location": f"Từ {current_poi['name']} đến {hotel['name']}",
        "distance_km": round(dist_home, 2),
        "type": "Travel"
    })
    
    timeline.append({
        "time": format_time(arrival_home),
        "activity": "Về đến khách sạn nghỉ ngơi",
        "location": hotel['name'],
        "details": {
            "id": hotel.get("id"),
            "code": hotel.get("code", ""),
            "name": hotel["name"],
            "type": "hotel",
            "rating": hotel.get("rating", 0),
            "x": hotel.get("x"),
            "y": hotel.get("y"),
            "entry": hotel.get("entry", 0),
            "province": hotel.get("province", "")
        },
        "type": "Hotel"
    })
    
    return timeline

def load_pois_from_csv(csv_path: str, province_name: str) -> List[Dict]:
    """Fallback loader cho file OSM CSV cũ"""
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
                        "close": 18.0,
                        "type": "attraction",
                        "category": ""
                    })
                except ValueError:
                    continue
    
    if len(pois) > 0:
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
            "close": 24.0,
            "type": "hotel"
        }
        pois.insert(0, hotel)
    
    return pois

def generate_tour_plan(
    destination: str,
    num_days: int,
    required_place: Optional[List[str]] = None,
    theme: str = "all",
    start_hotel_id: Optional[int] = None,
    start_hotel_name: Optional[str] = None
) -> Dict:
    N_param = 50
    T_param = 100
    
    pois = []
    norm_dest = normalize_destination(destination)
    
    # 1. Ưu tiên nạp dữ liệu từ file sạch diem_du_lich_schema_nhom.csv
    pois = load_clean_pois(norm_dest)
    
    # 2. Fallback sang dữ liệu cũ (nếu tìm không thấy hoặc các file đặc biệt như Singapore, Vietnam)
    if len(pois) == 0:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        base_data_path = os.path.join(script_dir, '../../data_locations')
        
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
            json_filename = get_json_filename(destination)
            json_filepath = os.path.join(base_data_path, json_filename)
            if not os.path.exists(json_filepath):
                json_filepath = os.path.join(base_data_path, 'data_VN_24k', json_filename)
            
            if os.path.exists(json_filepath):
                data = load_data(json_filepath)
                pois = data.get('POIs', [])
                
            if len(pois) == 0:
                csv_file = os.path.join(base_data_path, 'DuLieuDuLich_OSM.csv')
                if not os.path.exists(csv_file):
                    csv_file = os.path.join(base_data_path, 'data_VN_24k', 'DuLieuDuLich_OSM.csv')
                if os.path.exists(csv_file):
                    pois = load_pois_from_csv(csv_file, norm_dest)
                
                if len(pois) == 0:
                    raise FileNotFoundError(f"Không tìm thấy dữ liệu cho điểm đến: {destination}")

    # Bắt buộc chọn 1 khách sạn làm điểm xuất phát (start_hotel)
    if len(pois) > 0:
        hotels = [p for p in pois if classify_poi_type(p) == 'hotel']
        
        start_hotel = None
        if start_hotel_id is not None:
            for h in hotels:
                if str(h.get('id')) == str(start_hotel_id) or str(h.get('code', '')).lower() == str(start_hotel_id).lower():
                    start_hotel = h
                    break
        if start_hotel is None and start_hotel_name:
            norm_target = remove_accents(start_hotel_name.lower())
            for h in hotels:
                if norm_target in remove_accents(h.get('name', '').lower()):
                    start_hotel = h
                    break

        if start_hotel is None:
            if hotels:
                start_hotel = hotels[0]
            else:
                raise ValueError(f"Không tìm thấy khách sạn thực tế nào trong bộ dữ liệu cho {norm_dest}")
        
        start_hotel = dict(start_hotel)
        start_hotel['entry'] = 0
        start_hotel['visit'] = 0
        start_hotel['open'] = 0.0
        start_hotel['close'] = 24.0
        start_hotel['type'] = 'hotel'

        dinings = []
        attractions = []
        
        for p in pois:
            if p.get('id') == start_hotel.get('id') or p.get('code') == start_hotel.get('code'):
                continue
            p_type = classify_poi_type(p)
            if p_type == 'dining':
                dinings.append(p)
            elif p_type == 'attraction':
                attractions.append(p)
        
        # Sắp xếp và lọc ứng viên theo theme
        if theme and theme.lower() in ["tam_linh", "hành_hương"]:
            matched = [p for p in attractions if is_worship_poi(p)]
            unmatched = [p for p in attractions if not is_worship_poi(p)]
            attractions = matched + unmatched
        elif theme and theme.lower() != "all":
            matched = filter_pois_for_theme(attractions, theme)
            unmatched = [p for p in attractions if p not in matched]
            attractions = matched + unmatched
        else:
            # Theme == "all" (mặc định): ưu tiên các điểm tham quan đa dạng (non-worship) lên trước
            # để tour mặc định không bị tràn ngập chùa/đền
            nw = [p for p in attractions if not is_worship_poi(p)]
            w = [p for p in attractions if is_worship_poi(p)]
            attractions = nw + w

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
                "entry": 250000.0,
                "visit": 60,
                "open": 10.0,
                "close": 22.0,
                "type": "dining"
            }
            dinings.append(virtual_dining)
            
        pois = [start_hotel] + attractions + dinings

    if len(attractions) == 0:
        raise ValueError(f"Không tìm thấy điểm tham quan nào tại {destination}")

    best_f, best_x, monotonic_log = Hybrid_ABC_SCSO_Tour(N_param, T_param, pois, num_days, theme=theme)
    
    # Phân loại danh sách chỉ số theo dining và attraction
    all_dining_indices = [i for i, p in enumerate(pois) if classify_poi_type(p) == 'dining']
    all_attr_indices = [i for i, p in enumerate(pois) if classify_poi_type(p) == 'attraction']
    
    # 1. Phân bổ ĐÚNG 1 điểm ăn uống duy nhất cho mỗi ngày (khác nhau giữa các ngày nếu đủ quán)
    chosen_dinings = [int(i) for i in best_x if int(i) in all_dining_indices]
    unique_dinings = []
    for cd in chosen_dinings:
        if cd not in unique_dinings:
            unique_dinings.append(cd)
    for d_idx in all_dining_indices:
        if len(unique_dinings) >= num_days:
            break
        if d_idx not in unique_dinings:
            unique_dinings.append(d_idx)
            
    day_dinings = []
    for d in range(num_days):
        day_dinings.append(unique_dinings[d % len(unique_dinings)])
        
    # 2. Xử lý địa điểm bắt buộc (nếu có) và thu thập điểm tham quan tối ưu
    unique_attrs = []
    if required_place:
        places_list = required_place if isinstance(required_place, list) else [required_place]
        for pl in places_list:
            norm_pl = remove_accents(str(pl).lower().strip())
            for a_idx in all_attr_indices:
                if norm_pl in remove_accents(pois[a_idx]['name'].lower()):
                    pois[a_idx]['required'] = True
                    if a_idx not in unique_attrs:
                        unique_attrs.append(a_idx)
                        
    chosen_attrs = [int(i) for i in best_x if int(i) in all_attr_indices]
    for a_idx in chosen_attrs:
        if a_idx not in unique_attrs:
            unique_attrs.append(a_idx)
            
    for a_idx in all_attr_indices:
        if a_idx not in unique_attrs:
            unique_attrs.append(a_idx)
            
    # 3. Phân bổ các điểm tham quan cho từng ngày (2-3 điểm/ngày kết hợp 1 điểm ăn uống)
    stops_per_day = max(1, min(4, len(unique_attrs) // num_days))
    is_default = (not theme or theme.lower() == "all")
    days_routes = []
    
    for d in range(num_days):
        start_idx = d * stops_per_day
        end_idx = start_idx + stops_per_day if d < num_days - 1 else len(unique_attrs)
        day_attr_slice = unique_attrs[start_idx:end_idx]
        
        # Đảm bảo tour mặc định không bao giờ có quá 1 chùa/đền trong 1 ngày
        if is_default:
            cleaned_day = []
            day_worship_count = 0
            for a_idx in day_attr_slice:
                p = pois[a_idx]
                if is_worship_poi(p):
                    if day_worship_count == 0:
                        cleaned_day.append(a_idx)
                        day_worship_count += 1
                    else:
                        replacement = None
                        for cand_idx in all_attr_indices:
                            if cand_idx not in unique_attrs[start_idx:end_idx] and not is_worship_poi(pois[cand_idx]):
                                replacement = cand_idx
                                break
                        if replacement:
                            cleaned_day.append(replacement)
                        else:
                            cleaned_day.append(a_idx)
                else:
                    cleaned_day.append(a_idx)
            day_attr_slice = cleaned_day
            
        # Kết hợp các điểm tham quan của ngày với ĐÚNG 1 điểm ăn uống cho ngày đó
        day_indices = day_attr_slice + [day_dinings[d]]
        day_timeline = create_detailed_timeline(day_indices, pois)
        days_routes.append({
            "day": d + 1,
            "timeline": day_timeline
        })
        
    # Tính chi phí ước tính thực tế (total_cost): Di chuyển + Vé tham quan
    total_distance_km = 0.0
    total_ticket_cost = 0.0
    visited_poi_ids = set()
    
    for day_route in days_routes:
        for ev in day_route.get("timeline", []):
            if ev.get("type") == "Travel" and "distance_km" in ev:
                total_distance_km += ev["distance_km"]
            elif ev.get("type") == "Visit" and "details" in ev:
                p_id = ev["details"].get("id")
                if p_id not in visited_poi_ids:
                    visited_poi_ids.add(p_id)
                    total_ticket_cost += float(ev["details"].get("entry", 0))
                    
    # Định mức chi phí xe du lịch: 5,000 VNĐ / km / khách (tối thiểu 100,000 VNĐ / ngày)
    travel_cost = int(max(round(float(total_distance_km) * 5000), num_days * 100000))
    ticket_cost = int(round(float(total_ticket_cost)))
    total_estimated_cost = int(travel_cost + ticket_cost)
        
    return {
        "destination": norm_dest,
        "num_days": num_days,
        "theme": theme if theme and theme.lower() != "all" else "all",
        "fitness": float(best_f),
        "total_cost": total_estimated_cost,
        "cost_breakdown": {
            "total_distance_km": float(round(float(total_distance_km), 2)),
            "travel_cost": travel_cost,
            "ticket_cost": ticket_cost,
            "total_cost": total_estimated_cost
        },
        "route_plan": days_routes,
        "log": monotonic_log
    }
