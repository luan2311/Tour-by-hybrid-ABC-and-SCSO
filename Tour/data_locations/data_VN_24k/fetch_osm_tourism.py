#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import re
import json
import csv
import urllib.request
import urllib.parse
import argparse
import sys
import unicodedata

# Đảm bảo in ký tự Unicode (tiếng Việt) không bị lỗi trên Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

# Thư mục mặc định để lưu trữ dữ liệu
DEFAULT_OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

def remove_accents(input_str):
    """
    Loại bỏ dấu tiếng Việt để tạo tên file không dấu thân thiện.
    """
    if not input_str:
        return ""
    # Thay thế đ/Đ trước khi encode/decode
    normalized = input_str.replace('đ', 'd').replace('Đ', 'D')
    # Phân rã unicode và loại bỏ các dấu phụ
    nfkd_form = unicodedata.normalize('NFKD', normalized)
    return nfkd_form.encode('ASCII', 'ignore').decode('utf-8')

def parse_opening_hours(oh_str, is_hotel=False):
    """
    Trích xuất giờ mở cửa và đóng cửa dưới dạng số thực (ví dụ: 8.5 cho 08:30).
    Mặc định: 8.0 - 18.0 cho điểm du lịch thông thường, 0.0 - 24.0 cho khách sạn/nghỉ dưỡng.
    """
    if is_hotel:
        return 0.0, 24.0
    if not oh_str:
        return 8.0, 18.0
        
    oh_str = str(oh_str).lower().strip()
    if any(keyword in oh_str for keyword in ['24/7', '24 hours', 'open 24', 'hàng ngày', 'cả ngày']):
        return 0.0, 24.0
        
    # Thử tìm chuỗi dạng HH:MM - HH:MM
    match = re.search(r'(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})', oh_str)
    if match:
        h1, m1, h2, m2 = map(int, match.groups())
        open_time = round(h1 + m1 / 60.0, 2)
        close_time = round(h2 + m2 / 60.0, 2)
        
        # Ràng buộc giá trị hợp lệ
        if 0.0 <= open_time <= 24.0 and 0.0 <= close_time <= 24.0:
            return open_time, close_time
            
    return 8.0, 18.0

def classify_poi(tags):
    """
    Phân loại địa điểm dựa trên các thẻ của OSM để giả lập:
    - visit: thời gian tham quan trung bình (phút)
    - entry: giá vé vào cổng ước lượng (VND)
    - is_hotel: boolean xác định xem có phải là nơi lưu trú/resort không
    """
    tourism = tags.get('tourism', '')
    leisure = tags.get('leisure', '')
    amenity = tags.get('amenity', '')
    
    # Giá trị mặc định cho điểm tham quan chung chung
    visit = 60
    entry = 20000
    is_hotel = False
    
    # 1. Nhóm nghỉ dưỡng, khách sạn, homestay
    if tourism in ['hotel', 'resort', 'motel', 'guest_house', 'camp_site'] or leisure == 'resort':
        visit = 0
        entry = 0
        is_hotel = True
    # 2. Nhóm bảo tàng, di tích lịch sử, triển lãm
    elif tourism in ['museum', 'gallery', 'heritage'] or tags.get('historic') or tags.get('ruins'):
        visit = 60
        entry = 30000
    # 3. Nhóm khu vui chơi, công viên nước, sở thú, khu chủ đề lớn
    elif tourism in ['theme_park', 'zoo', 'aquarium', 'theme_park'] or leisure in ['theme_park', 'water_park']:
        visit = 180
        entry = 150000
    # 4. Nhóm điểm ngắm cảnh ngoài trời
    elif tourism == 'viewpoint' or tags.get('natural') == 'peak':
        visit = 30
        entry = 0
    # 5. Nhóm công viên, bãi biển, quảng trường công cộng
    elif leisure in ['park', 'garden', 'beach'] or amenity == 'place_of_worship':
        visit = 45
        entry = 0
    # 6. Nhóm nhà hàng, quán ăn, cafe
    elif amenity in ['restaurant', 'cafe', 'fast_food', 'food_court']:
        visit = 45
        entry = 0
    # 7. Các điểm thu hút du lịch khác
    elif tourism == 'attraction':
        visit = 45
        entry = 20000
        
    return visit, entry, is_hotel

def query_overpass(province):
    """
    Gửi truy vấn đến Overpass API để lấy thông tin du lịch từ OSM.
    Sử dụng thư viện urllib có sẵn trong Python (không cần cài thêm request).
    """
    print(f"Đang gọi Overpass API để tải dữ liệu du lịch cho: '{province}'...")
    
    # Từ điển ánh xạ tên tỉnh thành tiếng Việt sang mã ISO 3166-2 trên OSM để truy vấn nhanh và chính xác
    PROVINCE_TO_ISO = {
        "An Giang": "VN-44",
        "Bà Rịa - Vũng Tàu": "VN-43",
        "Bắc Giang": "VN-54",
        "Bắc Kạn": "VN-53",
        "Bạc Liêu": "VN-55",
        "Bắc Ninh": "VN-56",
        "Bến Tre": "VN-50",
        "Bình Định": "VN-31",
        "Bình Dương": "VN-57",
        "Bình Phước": "VN-58",
        "Bình Thuận": "VN-40",
        "Cà Mau": "VN-59",
        "Cần Thơ": "VN-CT",
        "Cao Bằng": "VN-04",
        "Đà Nẵng": "VN-DN",
        "Đắk Lắk": "VN-33",
        "Đắk Nông": "VN-72",
        "Điện Biên": "VN-71",
        "Đồng Nai": "VN-39",
        "Đồng Tháp": "VN-45",
        "Gia Lai": "VN-30",
        "Hà Giang": "VN-03",
        "Hà Nam": "VN-63",
        "Hà Nội": "VN-HN",
        "Hà Tĩnh": "VN-23",
        "Hải Dương": "VN-61",
        "Hải Phòng": "VN-HP",
        "Hậu Giang": "VN-73",
        "Hòa Bình": "VN-14",
        "Hưng Yên": "VN-66",
        "Khánh Hòa": "VN-34",
        "Kiên Giang": "VN-47",
        "Kon Tum": "VN-28",
        "Lai Châu": "VN-01",
        "Lâm Đồng": "VN-35",
        "Lạng Sơn": "VN-09",
        "Lào Cai": "VN-02",
        "Long An": "VN-41",
        "Nam Định": "VN-67",
        "Nghệ An": "VN-22",
        "Ninh Bình": "VN-18",
        "Ninh Thuận": "VN-36",
        "Phú Thọ": "VN-68",
        "Phú Yên": "VN-32",
        "Quảng Bình": "VN-24",
        "Quảng Nam": "VN-27",
        "Quảng Ngãi": "VN-29",
        "Quảng Ninh": "VN-13",
        "Quảng Trị": "VN-25",
        "Sóc Trăng": "VN-52",
        "Sơn La": "VN-05",
        "Tây Ninh": "VN-37",
        "Thái Bình": "VN-20",
        "Thái Nguyên": "VN-69",
        "Thanh Hóa": "VN-21",
        "Thừa Thiên Huế": "VN-26",
        "Tiền Giang": "VN-46",
        "TP. Hồ Chí Minh": "VN-SG",
        "Trà Vinh": "VN-51",
        "Tuyên Quang": "VN-07",
        "Vĩnh Long": "VN-49",
        "Vĩnh Phúc": "VN-70",
        "Yên Bái": "VN-06"
    }

    # Xác định khu vực tìm kiếm trong query
    if province.lower() in ['vietnam', 'việt nam']:
        area_filter = 'area["ISO3166-1"="VN"][admin_level=2]->.searchArea;'
    elif province in PROVINCE_TO_ISO:
        # Sử dụng mã ISO3166-2 để truy vấn trực tiếp vùng địa lý (nhanh và chính xác tuyệt đối)
        iso_code = PROVINCE_TO_ISO[province]
        area_filter = f'area["ISO3166-2"="{iso_code}"]->.searchArea;'
    else:
        # Tìm kiếm trong tỉnh/thành phố cụ thể tại Việt Nam bằng cách lọc tên (fallback)
        area_filter = f'area["ISO3166-1"="VN"][admin_level=2]->.vietnam;\n  area["name"~"{province}"](area.vietnam)->.searchArea;'
        
    overpass_query = f"""[out:json][timeout:120];
{area_filter}
(
  // Tìm kiếm các địa điểm có tag tourism
  nwr["tourism"~"attraction|theme_park|museum|viewpoint|zoo|aquarium|hotel|resort|guest_house|motel"](area.searchArea);
  // Tìm kiếm các điểm leisure như công viên, công viên nước
  nwr["leisure"~"park|water_park|theme_park"](area.searchArea);
);
out center;"""

    # Sử dụng phương thức POST để gửi query lớn hơn, kèm theo User-Agent định danh cụ thể để tránh bị Overpass chặn (406 Not Acceptable)
    headers = {
        'User-Agent': 'VietnamTourOptimizerStudy/1.0 (luan2311@gmail.com; scientific research project)',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    
    url = "https://overpass-api.de/api/interpreter"
    data = urllib.parse.urlencode({'data': overpass_query}).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers=headers)
    
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        print(f"Lỗi khi gửi yêu cầu đến Overpass API: {e}")
        return None

def process_and_save(osm_data, province, output_dir):
    if not osm_data or 'elements' not in osm_data:
        print("Không có dữ liệu hợp lệ trả về từ API.")
        return
        
    elements = osm_data['elements']
    print(f"Đã nhận {len(elements)} địa điểm thô từ OpenStreetMap.")
    
    pois_json = []
    pois_csv = []
    
    idx = 1
    for el in elements:
        tags = el.get('tags', {})
        
        # Tìm tên ưu tiên tiếng Việt -> tên mặc định -> tiếng Anh
        name = tags.get('name:vi', tags.get('name', tags.get('name:en', '')))
        if not name or name.strip() == "":
            continue
            
        # Lấy tọa độ (node có lat/lon, way/relation có center lat/lon nhờ truy vấn 'out center')
        lat = el.get('lat', el.get('center', {}).get('lat'))
        lon = el.get('lon', el.get('center', {}).get('lon'))
        
        if lat is None or lon is None:
            continue
            
        # Lập thông số visit, entry dựa trên thể loại
        visit, entry, is_hotel = classify_poi(tags)
        
        # Xử lý giờ mở cửa/đóng cửa
        oh_str = tags.get('opening_hours', '')
        open_time, close_time = parse_opening_hours(oh_str, is_hotel)
        
        # 1. Định dạng JSON
        pois_json.append({
            "id": idx,
            "name": name,
            "x": round(float(lon), 7),
            "y": round(float(lat), 7),
            "entry": entry,
            "visit": visit,
            "open": open_time,
            "close": close_time
        })
        
        # 2. Định dạng CSV
        # Tạo địa chỉ đầy đủ từ dữ liệu OSM
        addr_city = tags.get('addr:city', '')
        addr_district = tags.get('addr:district', '')
        addr_street = tags.get('addr:street', '')
        addr_housenumber = tags.get('addr:housenumber', '')
        
        full_address = f"{addr_housenumber} {addr_street}".strip()
        if addr_district:
            full_address += f", {addr_district}"
        if addr_city:
            full_address += f", {addr_city}"
        if not full_address:
            full_address = f"{name}, {province}"
            
        pois_csv.append({
            "Tên địa điểm": name,
            "Tỉnh": province,
            "Địa chỉ chi tiết": full_address,
            "lat": round(float(lat), 7),
            "lon": round(float(lon), 7),
            "opening_hours": oh_str if oh_str else "Mon-Sun 08:00-18:00"
        })
        
        idx += 1
        
    if not pois_json:
        print("Không có địa điểm hợp lệ nào được trích xuất.")
        return
        
    # Tạo khách sạn xuất phát giả lập ở trung tâm (centroid) của các POIs
    avg_lon = sum(p["x"] for p in pois_json) / len(pois_json)
    avg_lat = sum(p["y"] for p in pois_json) / len(pois_json)
    
    start_hotel = {
        "id": 0,
        "name": f"Khách sạn xuất phát ({province})",
        "x": round(avg_lon, 7),
        "y": round(avg_lat, 7),
        "entry": 0,
        "visit": 0,
        "open": 0.0,
        "close": 24.0
    }
    pois_json.insert(0, start_hotel)
    
    # Định dạng tên file dựa trên khu vực
    clean_prov_name = remove_accents(province.lower()).replace(' ', '_')
    clean_prov_name = re.sub(r'[^a-z0-9_]', '', clean_prov_name)
    
    # 1. Lưu file JSON
    json_filename = f"{clean_prov_name}_tour_final.json"
    json_path = os.path.join(output_dir, json_filename)
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump({"POIs": pois_json}, f, indent=2, ensure_ascii=False)
    print(f"==> Đã lưu file JSON tại: {json_path}")
    print(f"    (Tổng số POIs: {len(pois_json)} điểm, gồm cả Khách sạn ID 0)")
    
    # 2. Lưu file CSV
    csv_filename = "DuLieuDuLich_OSM.csv"
    csv_path = os.path.join(output_dir, csv_filename)
    
    file_exists = os.path.exists(csv_path)
    with open(csv_path, mode='a' if file_exists else 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["Tên địa điểm", "Tỉnh", "Địa chỉ chi tiết", "lat", "lon", "opening_hours"])
        if not file_exists:
            writer.writeheader()
        writer.writerows(pois_csv)
    print(f"==> Đã lưu/nối tiếp dữ liệu vào file CSV tại: {csv_path}")
    print(f"    (Đã ghi thêm: {len(pois_csv)} dòng dữ liệu mới)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Tự động thu thập dữ liệu điểm du lịch từ OSM qua Overpass API.")
    parser.add_argument(
        '--province', 
        type=str, 
        default='vietnam', 
        help='Tên tỉnh/thành phố cần lấy dữ liệu (Ví dụ: "Đà Nẵng", "Lâm Đồng", "Hải Phòng" hoặc "vietnam" để lấy toàn quốc)'
    )
    parser.add_argument(
        '--outdir', 
        type=str, 
        default=DEFAULT_OUTPUT_DIR, 
        help='Đường dẫn thư mục lưu file kết quả'
    )
    
    args = parser.parse_args()
    
    # Tạo thư mục đầu ra nếu chưa có
    os.makedirs(args.outdir, exist_ok=True)
    
    # Chạy quy trình
    osm_data = query_overpass(args.province)
    process_and_save(osm_data, args.province, args.outdir)
