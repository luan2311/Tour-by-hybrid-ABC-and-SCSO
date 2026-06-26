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

    def test_app_get_provinces(self):
        import sys
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        import app as fastapi_app
        import asyncio
        
        loop = asyncio.get_event_loop()
        res = loop.run_until_complete(fastapi_app.get_provinces())
        
        self.assertTrue(res["success"])
        provinces = [p["name"] for p in res["data"]]
        self.assertIn("Hồ Chí Minh", [p.replace("TP. ", "") for p in provinces])

    def test_classify_poi_type(self):
        from optimizer import classify_poi_type
        # Test hotel classification
        self.assertEqual(classify_poi_type({"id": 0, "name": "Start Hotel", "visit": 0}), "hotel")
        self.assertEqual(classify_poi_type({"id": 12, "name": "Khách Sạn ABC", "visit": 0}), "hotel")
        self.assertEqual(classify_poi_type({"id": 13, "name": "Homestay Da Lat", "visit": 45}), "hotel")
        
        # Test dining classification
        self.assertEqual(classify_poi_type({"id": 14, "name": "Nhà hàng Ngon", "visit": 45}), "dining")
        self.assertEqual(classify_poi_type({"id": 15, "name": "Cà phê Sáng", "visit": 45}), "dining")
        
        # Test attraction classification
        self.assertEqual(classify_poi_type({"id": 16, "name": "Vịnh Hạ Long", "visit": 60}), "attraction")

    def test_generate_tour_plan_constraints(self):
        from optimizer import generate_tour_plan, classify_poi_type
        # Generate a 2-day tour for Đà Nẵng
        res = generate_tour_plan("Đà Nẵng", 2)
        self.assertIsNotNone(res)
        
        # Verify route plan exists
        route_plan = res["route_plan"]
        self.assertEqual(len(route_plan), 2)
        
        for day_info in route_plan:
            timeline = day_info["timeline"]
            
            # Check hotel constraint (start and end only)
            hotel_count = 0
            dining_count = 0
            
            for i, activity in enumerate(timeline):
                # If it's a hotel activity, make sure it is at start or end
                if activity["type"] == "Hotel":
                    hotel_count += 1
                    self.assertTrue(i == 0 or i == len(timeline) - 1, "Hotel activity should only be at the start or end of the day")
                
                # Check for dining activity
                if activity["type"] == "Dining":
                    dining_count += 1
                    # Verify dining time is within 11h - 13h
                    # Format: "11:30 - 12:15"
                    time_range = activity["time"].split(" - ")
                    start_time_str = time_range[0]
                    sh, sm = map(int, start_time_str.split(":"))
                    start_time_float = sh + sm / 60.0
                    self.assertTrue(11.0 <= start_time_float <= 13.0, f"Dining time {start_time_str} is outside 11h-13h window")
                    
            self.assertEqual(dining_count, 1, "Each day must have exactly 1 dining activity")

if __name__ == "__main__":
    unittest.main()
