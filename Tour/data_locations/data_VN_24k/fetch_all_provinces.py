# -*- coding: utf-8 -*-
import time
import os
import sys

# Import các hàm tiện ích từ fetch_osm_tourism
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from Tour.data_locations.data_VN_24k.fetch_osm_tourism import query_overpass, process_and_save

PROVINCES = [
    "An Giang", "Bà Rịa - Vũng Tàu", "Bắc Giang", "Bắc Kạn", "Bạc Liêu", "Bắc Ninh", "Bến Tre", 
    "Bình Định", "Bình Dương", "Bình Phước", "Bình Thuận", "Cà Mau", "Cần Thơ", "Cao Bằng", 
    "Đà Nẵng", "Đắk Lắk", "Đắk Nông", "Điện Biên", "Đồng Nai", "Đồng Tháp", "Gia Lai", 
    "Hà Giang", "Hà Nam", "Hà Nội", "Hà Tĩnh", "Hải Dương", "Hải Phòng", "Hậu Giang", 
    "Hòa Bình", "Hưng Yên", "Khánh Hòa", "Kiên Giang", "Kon Tum", "Lai Châu", "Lâm Đồng", 
    "Lạng Sơn", "Lào Cai", "Long An", "Nam Định", "Nghệ An", "Ninh Bình", "Ninh Thuận", 
    "Phú Thọ", "Phú Yên", "Quảng Bình", "Quảng Nam", "Quảng Ngãi", "Quảng Ninh", "Quảng Trị", 
    "Sóc Trăng", "Sơn La", "Tây Ninh", "Thái Bình", "Thái Nguyên", "Thanh Hóa", "Thừa Thiên Huế", 
    "Tiền Giang", "TP. Hồ Chí Minh", "Trà Vinh", "Tuyên Quang", "Vĩnh Long", "Vĩnh Phúc", "Yên Bái"
]

def run_all_fetching(provinces_list=None, sleep_time=3.0):
    if provinces_list is None:
        provinces_list = PROVINCES
        
    output_dir = os.path.dirname(os.path.abspath(__file__))
    success = []
    failures = []
    
    print(f"Bắt đầu thu thập dữ liệu cho {len(provinces_list)} tỉnh thành Việt Nam...")
    
    for i, province in enumerate(provinces_list, 1):
        print(f"\n[{i}/{len(provinces_list)}] Đang xử lý: {province}")
        retries = 3
        data = None
        
        while retries > 0:
            data = query_overpass(province)
            if data is not None:
                break
            retries -= 1
            if retries > 0:
                print(f"Gặp lỗi/Timeout. Đang thử lại sau 5 giây... (Còn {retries} lần thử)")
                time.sleep(5.0)
                
        if data:
            process_and_save(data, province, output_dir)
            success.append(province)
        else:
            print(f"!!! Không thể lấy dữ liệu cho tỉnh: {province} sau 3 lần thử.")
            failures.append(province)
            
        # Nghỉ để tránh spam Overpass API (Rate limit)
        time.sleep(sleep_time)
        
    print("\n=======================================")
    print("HOÀN THÀNH QUÁ TRÌNH THU THẬP")
    print(f"Thành công: {len(success)}/{len(provinces_list)}")
    print(f"Thất bại: {len(failures)}/{len(provinces_list)}")
    if failures:
        print(f"Danh sách thất bại: {', '.join(failures)}")
    print("=======================================")

if __name__ == "__main__":
    run_all_fetching()
