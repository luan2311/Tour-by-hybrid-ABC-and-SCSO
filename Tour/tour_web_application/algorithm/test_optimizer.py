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
