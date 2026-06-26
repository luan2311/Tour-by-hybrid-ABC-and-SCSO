# Switch Data Source to DuLieuDuLich_OSM.csv and JSON Files Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Configure the tour web application to use the new OSM dataset (`DuLieuDuLich_OSM.csv`) and support loading destination POI data directly from individual JSON files (e.g., when selecting "Khánh Hòa", loading `khanh_hoa_tour_final.json` to calculate the tour plan much faster), with mapping/normalization helper functions for cities and provinces.

**Architecture:** We will implement name normalization and accent removal in the optimizer to map user inputs like "Đà Lạt" to "Lâm Đồng" and then map that to the correct JSON/CSV records. The system will look for a matching JSON file first, and fall back to the main `DuLieuDuLich_OSM.csv` file if the JSON file is not found.

**Tech Stack:** Python 3, FastAPI, standard libraries (`unittest`, `unicodedata`, `re`, `json`, `csv`).

---

### Task 1: Name Normalization and JSON File Mapping Helpers

**Files:**
- Modify: `Tour/tour_web_application/algorithm/optimizer.py`
- Create: `Tour/tour_web_application/algorithm/test_optimizer.py`

**Step 1: Write the failing test**
Create the file `Tour/tour_web_application/algorithm/test_optimizer.py` with unit tests checking accent removal and destination normalization.

```python
import unittest
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from optimizer import remove_accents, normalize_destination, get_json_filename

class TestOptimizerHelpers(unittest.TestCase):
    def test_remove_accents(self):
        self.assertEqual(remove_accents("Đà Lạt"), "Da Lat")
        self.assertEqual(remove_accents("Thừa Thiên Huế"), "Thua Thien Hue")
        self.assertEqual(remove_accents("TP. Hồ Chí Minh"), "TP. Ho Chi Minh")

    def test_normalize_destination(self):
        self.assertEqual(normalize_destination("Đà Lạt"), "Lâm Đồng")
        self.assertEqual(normalize_destination("Huế"), "Thừa Thiên Huế")
        self.assertEqual(normalize_destination("Hội An"), "Quảng Nam")
        self.assertEqual(normalize_destination("An Giang"), "An Giang")

    def test_get_json_filename(self):
        self.assertEqual(get_json_filename("Đà Lạt"), "lam_dong_tour_final.json")
        self.assertEqual(get_json_filename("Huế"), "thua_thien_hue_tour_final.json")
        self.assertEqual(get_json_filename("Bà Rịa - Vũng Tàu"), "ba_ria__vung_tau_tour_final.json")
        self.assertEqual(get_json_filename("TP. Hồ Chí Minh"), "tp_ho_chi_minh_tour_final.json")

if __name__ == "__main__":
    unittest.main()
```

**Step 2: Run test to verify it fails**
Run: `python -m unittest Tour/tour_web_application/algorithm/test_optimizer.py`
Expected: Fail with `ImportError` or `AttributeError` for helper functions.

**Step 3: Write minimal implementation**
Modify `Tour/tour_web_application/algorithm/optimizer.py` to add `remove_accents`, `normalize_destination`, and `get_json_filename` at the top level:

```python
import unicodedata
import re

def remove_accents(input_str: str) -> str:
    nfkd_form = unicodedata.normalize('NFKD', input_str)
    only_ascii = nfkd_form.encode('ASCII', 'ignore').decode('utf-8')
    replacements = {
        'đ': 'd',
        'Đ': 'D'
    }
    for char, replacement in replacements.items():
        only_ascii = only_ascii.replace(char, replacement)
    return only_ascii

def normalize_destination(destination: str) -> str:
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
```

**Step 4: Run test to verify it passes**
Run: `python -m unittest Tour/tour_web_application/algorithm/test_optimizer.py`
Expected: PASS

**Step 5: Commit**
```bash
git add Tour/tour_web_application/algorithm/optimizer.py Tour/tour_web_application/algorithm/test_optimizer.py
git commit -m "feat: Add normalization and file name mapping helper functions"
```

---

### Task 2: Update Tour Planner to Use JSON Files & Fallback to `DuLieuDuLich_OSM.csv`

**Files:**
- Modify: `Tour/tour_web_application/algorithm/optimizer.py:552-588`
- Modify: `Tour/tour_web_application/algorithm/test_optimizer.py`

**Step 1: Write the failing test**
Append the integration test to `Tour/tour_web_application/algorithm/test_optimizer.py`:

```python
    def test_generate_tour_plan_loading(self):
        from optimizer import generate_tour_plan
        # Test loading from JSON file
        res_json = generate_tour_plan("TP. Hồ Chí Minh", 1)
        self.assertIsNotNone(res_json)
        self.assertEqual(res_json["destination"], "TP. Hồ Chí Minh")
        
        # Test loading with fallback / normalization
        res_csv = generate_tour_plan("Đà Lạt", 1)
        self.assertIsNotNone(res_csv)
        self.assertEqual(res_csv["destination"], "Đà Lạt")
```

**Step 2: Run test to verify it fails**
Run: `python -m unittest Tour/tour_web_application/algorithm/test_optimizer.py`
Expected: FAIL since "TP. Hồ Chí Minh" cannot find the JSON file and the CSV is still hardcoded to `DuLieuDuLich.csv`.

**Step 3: Write minimal implementation**
Modify `generate_tour_plan` in `Tour/tour_web_application/algorithm/optimizer.py` to:
1. Normalize the destination name.
2. Resolve its JSON filename using `get_json_filename`.
3. Load from JSON if it exists, otherwise fall back to `DuLieuDuLich_OSM.csv`.

```python
def generate_tour_plan(destination: str, num_days: int) -> Dict:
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
```

**Step 4: Run test to verify it passes**
Run: `python -m unittest Tour/tour_web_application/algorithm/test_optimizer.py`
Expected: PASS

**Step 5: Commit**
```bash
git add Tour/tour_web_application/algorithm/optimizer.py Tour/tour_web_application/algorithm/test_optimizer.py
git commit -m "feat: update generate_tour_plan to use JSON files and fall back to DuLieuDuLich_OSM.csv"
```

---

### Task 3: Update FastAPI App and Province Caching

**Files:**
- Modify: `Tour/tour_web_application/algorithm/app.py`
- Modify: `Tour/tour_web_application/algorithm/test_optimizer.py`

**Step 1: Write the failing test**
Append the app integration test to `Tour/tour_web_application/algorithm/test_optimizer.py` checking the list of provinces from the new CSV:

```python
    def test_app_get_provinces(self):
        # We can import get_provinces directly from app
        import sys
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        import app as fastapi_app
        import asyncio
        
        # Call the async function
        loop = asyncio.get_event_loop()
        res = loop.run_until_complete(fastapi_app.get_provinces())
        
        self.assertTrue(res["success"])
        provinces = [p["name"] for p in res["data"]]
        self.assertIn("Hồ Chí Minh", [p.replace("TP. ", "") for p in provinces])
```

**Step 2: Run test to verify it fails**
Run: `python -m unittest Tour/tour_web_application/algorithm/test_optimizer.py`
Expected: FAIL or load old file results.

**Step 3: Write minimal implementation**
Modify `Tour/tour_web_application/algorithm/app.py`:
1. Change `LOCATIONS_CSV = os.path.join(os.path.dirname(__file__), "..", "data_locations", "DuLieuDuLich.csv")` to `DuLieuDuLich_OSM.csv`.
2. Add province list caching to speed up the `/api/tours/provinces` endpoint.

```python
# --- Data File Paths ---
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
TOURS_FILE = os.path.join(DATA_DIR, "tours_output.json")
LOCATIONS_CSV = os.path.join(os.path.dirname(__file__), "..", "data_locations", "DuLieuDuLich_OSM.csv")

# ...

_cached_provinces = None

@app.get("/api/tours/provinces")
async def get_provinces():
    global _cached_provinces
    if _cached_provinces is not None:
        return {"success": True, "data": _cached_provinces}
    try:
        provinces = {}
        if os.path.exists(LOCATIONS_CSV):
            with open(LOCATIONS_CSV, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    tinh = row.get("Tỉnh", "").strip()
                    if tinh:
                        provinces[tinh] = provinces.get(tinh, 0) + 1
        
        result = [{"name": k, "count": v} for k, v in provinces.items()]
        result.sort(key=lambda x: x["name"])
        _cached_provinces = result
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

**Step 4: Run test to verify it passes**
Run: `python -m unittest Tour/tour_web_application/algorithm/test_optimizer.py`
Expected: PASS

**Step 5: Commit**
```bash
git add Tour/tour_web_application/algorithm/app.py
git commit -m "feat: change CSV file to DuLieuDuLich_OSM.csv and cache provinces list"
```
