import unittest
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from optimizer import remove_accents, normalize_destination, get_json_filename, classify_poi_type, generate_tour_plan

class TestOptimizerHelpers(unittest.TestCase):
    def test_remove_accents(self):
        self.assertEqual(remove_accents("Đà Lạt"), "Da Lat")
        self.assertEqual(remove_accents("Thừa Thiên Huế"), "Thua Thien Hue")
        self.assertEqual(remove_accents("TP. Hồ Chí Minh"), "TP. Ho Chi Minh")

    def test_normalize_destination(self):
        self.assertEqual(normalize_destination("Đà Lạt"), "Tỉnh Lâm Đồng")
        self.assertEqual(normalize_destination("da lat"), "Tỉnh Lâm Đồng")
        self.assertEqual(normalize_destination("Huế"), "Thành phố Huế")
        self.assertEqual(normalize_destination("Hội An"), "Thành phố Đà Nẵng")
        self.assertEqual(normalize_destination("An Giang"), "Tỉnh An Giang")
        self.assertEqual(normalize_destination("Sài Gòn"), "Thành phố Hồ Chí Minh")
        self.assertEqual(normalize_destination("Thành phố Hồ Chí Minh"), "Thành phố Hồ Chí Minh")

    def test_app_get_provinces(self):
        import app as fastapi_app
        import asyncio
        
        res = asyncio.run(fastapi_app.get_provinces())
        
        self.assertTrue(res["success"])
        self.assertEqual(len(res["data"]), 33, "Phải có đúng 33 tỉnh hợp lệ sau khi ẩn Hà Tĩnh")
        provinces = [p["name"] for p in res["data"]]
        self.assertIn("Thành phố Hồ Chí Minh", provinces)
        self.assertIn("Thành phố Đà Nẵng", provinces)
        self.assertIn("Tỉnh Lâm Đồng", provinces)
        self.assertNotIn("Tỉnh Hà Tĩnh", provinces, "Hà Tĩnh phải bị ẩn do thiếu quán ăn")

    def test_classify_poi_type(self):
        # Test explicit type from clean CSV
        self.assertEqual(classify_poi_type({"type": "hotel"}), "hotel")
        self.assertEqual(classify_poi_type({"type": "dining"}), "dining")
        self.assertEqual(classify_poi_type({"type": "attraction"}), "attraction")

        # Test fallback keyword classification
        self.assertEqual(classify_poi_type({"id": 0, "name": "Start Hotel", "visit": 0}), "hotel")
        self.assertEqual(classify_poi_type({"id": 12, "name": "Khách Sạn ABC", "visit": 0}), "hotel")
        self.assertEqual(classify_poi_type({"id": 13, "name": "Homestay Da Lat", "visit": 45}), "hotel")
        self.assertEqual(classify_poi_type({"id": 14, "name": "Nhà hàng Ngon", "visit": 45}), "dining")
        self.assertEqual(classify_poi_type({"id": 15, "name": "Cà phê Sáng", "visit": 45}), "dining")
        self.assertEqual(classify_poi_type({"id": 16, "name": "Vịnh Hạ Long", "visit": 60}), "attraction")

    def test_generate_tour_plan_loading(self):
        # Test loading from clean CSV
        res_hcm = generate_tour_plan("Thành phố Hồ Chí Minh", 1)
        self.assertIsNotNone(res_hcm)
        self.assertEqual(res_hcm["destination"], "Thành phố Hồ Chí Minh")
        
        # Test loading with alias (Đà Lạt -> Tỉnh Lâm Đồng)
        res_alias = generate_tour_plan("Đà Lạt", 1)
        self.assertIsNotNone(res_alias)
        self.assertEqual(res_alias["destination"], "Tỉnh Lâm Đồng")

    def test_generate_tour_plan_constraints(self):
        # Generate a 2-day tour for Đà Nẵng
        res = generate_tour_plan("Thành phố Đà Nẵng", 2)
        self.assertIsNotNone(res)
        
        route_plan = res["route_plan"]
        self.assertEqual(len(route_plan), 2)
        
        for day_info in route_plan:
            timeline = day_info["timeline"]
            hotel_count = 0
            dining_count = 0
            
            for i, activity in enumerate(timeline):
                if activity["type"] == "Hotel":
                    hotel_count += 1
                    self.assertTrue(i == 0 or i == len(timeline) - 1, "Hotel chỉ được ở đầu hoặc cuối ngày")
                
                if activity["type"] == "Dining":
                    dining_count += 1
                    time_range = activity["time"].split(" - ")
                    start_time_str = time_range[0]
                    sh, sm = map(int, start_time_str.split(":"))
                    start_time_float = sh + sm / 60.0
                    self.assertTrue(11.0 <= start_time_float <= 13.5, f"Dining time {start_time_str} is outside 11h-13.5h window")

                # Đã loại bỏ hoàn toàn mục Nghỉ ngơi trước giờ ăn
                self.assertFalse(activity["type"] == "Wait" and "trước giờ ăn" in activity["activity"],
                                 "Không được xuất hiện mục Nghỉ ngơi trước giờ ăn")
                    
            self.assertEqual(dining_count, 1, "Mỗi ngày phải có đúng 1 lần ăn trưa")

    def test_few_attractions_province(self):
        # Tỉnh Sơn La chỉ có 4 điểm tham quan, kiểm tra tạo tour 3 ngày thành công mà không bị crash
        res = generate_tour_plan("Tỉnh Sơn La", 3)
        self.assertIsNotNone(res)
        self.assertEqual(len(res["route_plan"]), 3)
        self.assertEqual(res["destination"], "Tỉnh Sơn La")

    def test_nghe_an_tour_constraints(self):
        # Kiểm tra tour Nghệ An 3 ngày 2 đêm:
        # - Khung giờ mỗi ngày chỉ từ 08:00 đến tối đa 17:00
        # - Mỗi ngày có ĐÚNG 1 điểm ăn uống trong khung giờ trưa (11:00 - 13:30)
        # - Không bao giờ vượt quá 17:00 hay vượt quá 24 giờ
        # - Không có ngày nào có 2 hoặc 3 quán ăn liên tiếp
        res = generate_tour_plan("Tỉnh Nghệ An", 3)
        self.assertIsNotNone(res)
        self.assertEqual(res["destination"], "Tỉnh Nghệ An")
        self.assertEqual(len(res["route_plan"]), 3)

        for day_info in res["route_plan"]:
            timeline = day_info["timeline"]
            hotel_count = 0
            dining_count = 0

            # Điểm bắt đầu phải là khách sạn lúc 08:00
            self.assertEqual(timeline[0]["type"], "Hotel")
            self.assertEqual(timeline[0]["time"], "08:00")

            # Điểm kết thúc phải là khách sạn và kết thúc trước hoặc đúng 17:00
            last_item = timeline[-1]
            self.assertEqual(last_item["type"], "Hotel")
            eh, em = map(int, last_item["time"].split(":"))
            end_time_float = eh + em / 60.0
            self.assertTrue(end_time_float <= 17.0, f"Giờ kết thúc ngày {last_item['time']} vượt quá 17:00")

            for i, activity in enumerate(timeline):
                if activity["type"] == "Hotel":
                    hotel_count += 1
                    self.assertTrue(i == 0 or i == len(timeline) - 1, "Hotel chỉ được ở đầu hoặc cuối ngày")
                
                if activity["type"] == "Dining":
                    dining_count += 1
                    time_range = activity["time"].split(" - ")
                    start_time_str = time_range[0]
                    sh, sm = map(int, start_time_str.split(":"))
                    start_time_float = sh + sm / 60.0
                    self.assertTrue(11.0 <= start_time_float <= 13.5, f"Dining time {start_time_str} is outside 11h-13.5h window")

                # Đã loại bỏ hoàn toàn mục Nghỉ ngơi trước giờ ăn
                self.assertFalse(activity["type"] == "Wait" and "trước giờ ăn" in activity["activity"],
                                 "Không được xuất hiện mục Nghỉ ngơi trước giờ ăn")
                    
            self.assertEqual(dining_count, 1, f"Ngày {day_info['day']} phải có đúng 1 điểm ăn uống, thực tế có {dining_count}")

if __name__ == "__main__":
    unittest.main()
