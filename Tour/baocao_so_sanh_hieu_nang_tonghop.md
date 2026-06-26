# Báo cáo Tổng hợp So sánh Hiệu năng Các Thuật toán

## Bảng So sánh Tiến trình Hội tụ và Thời gian chạy

*(Các thuật toán được sắp xếp theo **Best Fitness** tăng dần - tốt nhất đứng đầu)*

| Hạng | Thuật toán | Fitness Ban đầu (Iter 1) | Fitness Iter 50 | Fitness Cuối (Iter 100) | Best Fitness | Thời gian chạy (s) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | **Hybrid_ABC_SCSO** | 229.0407 | 33.2083 | 20.2810 | 20.2810 | 3.2858s |
| 2 | **ABC** | 247.0580 | 62.5162 | 28.0351 | 28.0351 | 3.8070s |
| 3 | **ACO** | 101.7781 | 89.7955 | 89.7955 | 89.7955 | 72.0112s |
| 4 | **GA** | 210.6202 | 94.8632 | 94.3232 | 94.3232 | 0.9137s |
| 5 | **PSO** | 294.5405 | 121.1705 | 109.6867 | 109.6867 | 0.9552s |
| 6 | **SCSO** | 252.9759 | 122.6880 | 122.6880 | 122.6880 | 1.9072s |

> **Ghi chú về Thời gian chạy (s):**
> - Thời gian của **Hybrid_ABC_SCSO**, **PSO**, và **GA** được lấy trực tiếp từ file `tour_analysis_detailed_results.csv` đã lưu sẵn trong thư mục.
> - Thời gian của **ABC**, **ACO**, và **SCSO** được đo thông qua một lượt chạy thực nghiệm benchmark độc lập trên hệ thống với cấu hình tương đương ($N=50$, $T=100$).
