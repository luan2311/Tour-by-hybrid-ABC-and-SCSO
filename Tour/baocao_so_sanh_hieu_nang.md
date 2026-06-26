# Báo cáo So sánh Hiệu năng Các Thuật toán Tối ưu Tour

Dữ liệu được trích xuất từ thư mục: `C:\Users\LUAN\Downloads\NCKH\Sourch\Tour\data_converge _tour`

## 1. Bảng So sánh Tiến trình Hội tụ (Convergence Process)

Bảng dưới đây thống kê các chỉ số hội tụ của cả 6 thuật toán được lưu trong các file `*_tour_result.csv`.
*(Các thuật toán được sắp xếp theo **Best Fitness** tăng dần - tốt nhất đứng trước)*

| Hạng | Thuật toán | Fitness Ban đầu (Iter 1) | Fitness Iter 10 | Fitness Iter 50 | Fitness Cuối (Iter 100) | Tỷ lệ Cải thiện (%) | Vòng lặp Đạt Tối ưu | Vòng lặp Đạt 95% Cải thiện |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **Hybrid_ABC_SCSO** | 229.0407 | 111.2492 | 33.2083 | 20.2810 | 91.15% | 97 | 61 |
| 2 | **ABC** | 247.0580 | 149.0607 | 62.5162 | 28.0351 | 88.65% | 95 | 68 |
| 3 | **ACO** | 101.7781 | 90.1043 | 89.7955 | 89.7955 | 11.77% | 19 | 8 |
| 4 | **GA** | 210.6202 | 150.4999 | 94.8632 | 94.3232 | 55.22% | 70 | 39 |
| 5 | **PSO** | 294.5405 | 198.1481 | 121.1705 | 109.6867 | 62.76% | 100 | 62 |
| 6 | **SCSO** | 252.9759 | 127.1161 | 122.6880 | 122.6880 | 51.50% | 15 | 10 |

### Nhận xét về Tiến trình Hội tụ:
- **Thuật toán tốt nhất**: **Hybrid_ABC_SCSO** đạt giá trị fitness tốt nhất là `20.2810` với tỷ lệ cải thiện lên tới `91.15%`.
- **Tốc độ hội tụ**: 
  - **Hybrid_ABC_SCSO**: Đạt kết quả tối ưu của nó tại vòng lặp thứ `97` (và đạt 95% mức độ tối ưu từ vòng lặp thứ `61`).
  - **ABC**: Đạt kết quả tối ưu của nó tại vòng lặp thứ `95` (và đạt 95% mức độ tối ưu từ vòng lặp thứ `68`).
  - **ACO**: Đạt kết quả tối ưu của nó tại vòng lặp thứ `19` (và đạt 95% mức độ tối ưu từ vòng lặp thứ `8`).
  - **GA**: Đạt kết quả tối ưu của nó tại vòng lặp thứ `70` (và đạt 95% mức độ tối ưu từ vòng lặp thứ `39`).
  - **PSO**: Đạt kết quả tối ưu của nó tại vòng lặp thứ `100` (và đạt 95% mức độ tối ưu từ vòng lặp thứ `62`).
  - **SCSO**: Đạt kết quả tối ưu của nó tại vòng lặp thứ `15` (và đạt 95% mức độ tối ưu từ vòng lặp thứ `10`).

---

## 2. Bảng Phân tích Hiệu năng Chi tiết & Ràng buộc (Detailed & Constraint Analysis)

Bảng dưới đây thống kê các chỉ số chi tiết về thời gian thực thi, chi phí quãng đường & thời gian (`FCost`), phạt ràng buộc cứng (`PHard`), phạt ràng buộc mềm (`PSoft`) và các vi phạm ràng buộc được lưu trong `tour_analysis_detailed_results.csv`.

| Thuật toán | Best Fitness | Thời gian thực thi (s) | Chi phí Di chuyển (FCost) | Phạt Ràng buộc Cứng (PHard) | Phạt Ràng buộc Mềm (PSoft) | Tổng Vi phạm | POI trùng lặp | Vi phạm Giờ mở cửa | POI không hợp lệ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Hybrid_ABC_SCSO** | 24.0757 | 3.286s | 23.1799 | 0.00 | 2.9861 | 0 | 0 | 0 | 0 |
| **PSO** | 34.6401 | 0.955s | 34.3693 | 0.00 | 0.9028 | 0 | 0 | 0 | 0 |
| **GA** | 93.0706 | 0.914s | 50.1747 | 60.00 | 2.9861 | 2 | 0 | 2 | 0 |

### Nhận xét từ Phân tích Chi tiết:
- **Thuật toán tối ưu nhất**: **Hybrid_ABC_SCSO** có fitness tốt nhất (`24.0757`), hoàn toàn không vi phạm ràng buộc (`PHard = 0.0`, `Tổng vi phạm = 0`).
- **Thời gian thực thi**: 
  - **Hybrid_ABC_SCSO**: Tốn `3.286 giây`. Đây là thời gian thực thi lâu nhất do cơ chế kết hợp đa thuật toán và không gian tìm kiếm mở rộng, nhưng mang lại kết quả chất lượng vượt trội nhất.
  - **PSO**: Thực thi nhanh (`0.955 giây`), tìm được giải pháp khả thi tốt hơn GA.
  - **GA**: Thời gian thực thi nhanh nhất (`0.914 giây`) nhưng chất lượng giải pháp thu được kém nhất và không khả thi do gặp lỗi ràng buộc.
- **Ràng buộc & Phạt**: 
  - **Hybrid_ABC_SCSO** đạt được phương án khả thi hoàn toàn hợp lệ (không vi phạm ràng buộc, `PHard = 0.0`).
  - **PSO** đạt được phương án khả thi hoàn toàn hợp lệ (không vi phạm ràng buộc, `PHard = 0.0`).
  - **GA** gặp `2` vi phạm ràng buộc (cụ thể: `2` vi phạm về giờ mở/đóng cửa), dẫn đến điểm phạt cứng rất cao (`PHard = 60.00`).
