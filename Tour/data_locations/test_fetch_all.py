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
