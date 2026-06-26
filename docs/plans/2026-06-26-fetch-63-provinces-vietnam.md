# Fetch 63 Provinces Vietnam Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Automate the collection of tourism and hospitality POIs for all 63 provinces in Vietnam from OpenStreetMap Overpass API, handling rate limits, and generating individual JSON files and a consolidated CSV file.

**Architecture:** A coordinator Python script will import functions from the existing `fetch_osm_tourism.py`, iterate through a hardcoded list of the 63 provinces of Vietnam, invoke the fetch/save pipeline with built-in retry logic, and sleep between requests to respect Overpass API rate limits. A unit test will verify the province list completeness and mock API requests.

**Tech Stack:** Python 3 (urllib, json, csv, time, unittest)

---

### Task 1: Create Unit Test for Province Fetcher Coordinator

**Files:**
- Create: `Tour/data_locations/test_fetch_all.py`
- Create (Placeholder): `Tour/data_locations/fetch_all_provinces.py`

**Step 1: Write the failing test**
Create a test file that defines the list of 63 provinces, mocks the overpass query, and verifies that the coordinator runs successfully.

```python
import unittest
from unittest.mock import patch, MagicMock
import os
import sys

# Thêm thư mục hiện tại vào sys.path để import
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class TestFetchAllProvinces(unittest.TestCase):
    def test_province_list_length(self):
        from fetch_all_provinces import PROVINCES
        self.assertEqual(len(PROVINCES), 63)
        # Kiểm tra một số tỉnh thành tiêu biểu
        self.assertIn("Hà Nội", PROVINCES)
        self.assertIn("TP. Hồ Chí Minh", PROVINCES)
        self.assertIn("Đà Nẵng", PROVINCES)
        self.assertIn("Lâm Đồng", PROVINCES)

    @patch('fetch_all_provinces.query_overpass')
    @patch('fetch_all_provinces.process_and_save')
    @patch('time.sleep')
    def test_coordinator_runs(self, mock_sleep, mock_save, mock_query):
        from fetch_all_provinces import run_all_fetching
        mock_query.return_value = {"elements": []}
        
        # Chạy kiểm thử trên subset gồm 2 tỉnh thành để đảm bảo vòng lặp chạy đúng
        run_all_fetching(provinces_list=["Hà Nội", "Đà Nẵng"], sleep_time=0.1)
        
        self.assertEqual(mock_query.call_count, 2)
        self.assertEqual(mock_save.call_count, 2)
        self.assertEqual(mock_sleep.call_count, 2)

if __name__ == '__main__':
    unittest.main()
```

**Step 2: Run test to verify it fails**

Run: `.venv\Scripts\python.exe -m unittest Tour/data_locations/test_fetch_all.py`
Expected: `ModuleNotFoundError: No module named 'fetch_all_provinces'`

**Step 3: Write minimal implementation**
Create a placeholder file `Tour/data_locations/fetch_all_provinces.py`:

```python
PROVINCES = []
def run_all_fetching(provinces_list=None, sleep_time=2.0):
    pass
```

**Step 4: Run test to verify it passes**

Run: `.venv\Scripts\python.exe -m unittest Tour/data_locations/test_fetch_all.py`
Expected: `FAIL: test_province_list_length` (Do PROVINCES chưa đủ 63 tỉnh thành)

**Step 5: Commit**

```bash
git add Tour/data_locations/test_fetch_all.py Tour/data_locations/fetch_all_provinces.py
git commit -m "test: add unit test for fetch_all coordinator"
```

---

### Task 2: Implement 63 Provinces Coordinator Script

**Files:**
- Modify: `Tour/data_locations/test_fetch_all.py`
- Modify: `Tour/data_locations/fetch_all_provinces.py`

**Step 1: Write the failing test**
Cập nhật `Tour/data_locations/test_fetch_all.py` để kiểm tra logic tự động thử lại khi API lỗi/timeout (nếu `query_overpass` trả về `None`, thử lại tối đa 3 lần).

```python
    # Thêm hàm kiểm thử này vào class TestFetchAllProvinces
    @patch('fetch_all_provinces.query_overpass')
    @patch('time.sleep')
    def test_retry_on_failure(self, mock_sleep, mock_query):
        from fetch_all_provinces import run_all_fetching
        # Lần 1 trả về None (Lỗi), Lần 2 trả về rỗng (Thành công)
        mock_query.side_effect = [None, {"elements": []}]
        
        run_all_fetching(provinces_list=["Lâm Đồng"], sleep_time=0.1)
        
        # query_overpass phải được gọi 2 lần cho 1 tỉnh vì có cơ chế retry
        self.assertEqual(mock_query.call_count, 2)
```

**Step 2: Run test to verify it fails**

Run: `.venv\Scripts\python.exe -m unittest Tour/data_locations/test_fetch_all.py`
Expected: `FAIL: test_retry_on_failure` (Do chưa có cơ chế retry)

**Step 3: Write minimal implementation**
Cập nhật đầy đủ danh sách 63 tỉnh thành và logic coordinator trong `Tour/data_locations/fetch_all_provinces.py`:

```python
import time
import os
import sys

# Import các hàm tiện ích từ fetch_osm_tourism
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from fetch_osm_tourism import query_overpass, process_and_save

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
```

**Step 4: Run test to verify it passes**

Run: `.venv\Scripts\python.exe -m unittest Tour/data_locations/test_fetch_all.py`
Expected: `OK` (Tất cả test đều pass)

**Step 5: Commit**

```bash
git add Tour/data_locations/fetch_all_provinces.py Tour/data_locations/test_fetch_all.py
git commit -m "feat: implement 63 provinces coordinator with retry and rate limit handling"
```
