import unittest
from unittest.mock import patch, MagicMock
import os
import sys

# Thêm thư mục hiện tại vào sys.path để import
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class TestFetchAllProvinces(unittest.TestCase):
    def test_province_list_length(self):
        from Tour.data_locations.data_VN_24k.fetch_all_provinces import PROVINCES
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
        from Tour.data_locations.data_VN_24k.fetch_all_provinces import run_all_fetching
        mock_query.return_value = {"elements": []}
        
        # Chạy kiểm thử trên subset gồm 2 tỉnh thành để đảm bảo vòng lặp chạy đúng
        run_all_fetching(provinces_list=["Hà Nội", "Đà Nẵng"], sleep_time=0.1)
        
        self.assertEqual(mock_query.call_count, 2)
        self.assertEqual(mock_save.call_count, 2)
        self.assertEqual(mock_sleep.call_count, 2)

    @patch('fetch_all_provinces.query_overpass')
    @patch('time.sleep')
    def test_retry_on_failure(self, mock_sleep, mock_query):
        from Tour.data_locations.data_VN_24k.fetch_all_provinces import run_all_fetching
        # Lần 1 trả về None (Lỗi), Lần 2 trả về rỗng (Thành công)
        mock_query.side_effect = [None, {"elements": []}]
        
        run_all_fetching(provinces_list=["Lâm Đồng"], sleep_time=0.1)
        
        # query_overpass phải được gọi 2 lần cho 1 tỉnh vì có cơ chế retry
        self.assertEqual(mock_query.call_count, 2)

if __name__ == '__main__':
    unittest.main()
