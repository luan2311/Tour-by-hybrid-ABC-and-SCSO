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

if __name__ == "__main__":
    unittest.main()
