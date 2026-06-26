# Báo cáo So sánh Hiệu năng Các Thuật toán Tối ưu (dim = 30)

Dữ liệu hội tụ được trích xuất từ thư mục: `C:\Users\LUAN\Downloads\NCKH\Sourch\data_csv_benchmark`
Các thuật toán so sánh bao gồm:
- **ORIGINAL_ABC** (Từ file `ORIGINAL_ABC_30D_final.csv`)
- **ORIGINAL_SCSO** (Từ file `ORIGINAL_SCSO_30D_final.csv`)
- **PA5_parallel_share** (Từ file `PA5_parallel_share_30D_final.csv`)

Cấu hình thực nghiệm: $N=50$ (số cá thể), $T=1000$ (số vòng lặp), $dim=30$ (số chiều).

---

## 1. Bảng So sánh Kết quả Tối ưu Cuối cùng (Vòng lặp 1000) - 30D

Bảng dưới đây thống kê **giá trị fitness tốt nhất đạt được tại vòng lặp thứ 1000** (giá trị tối ưu cuối cùng của lượt chạy) và thời gian thực thi (s) của thuật toán trên từng hàm mục tiêu trong không gian 30 chiều.

| Hàm mục tiêu | Thuật toán | Best Fitness (Iter 1000) | Thời gian thực thi (s) |
| :--- | :--- | :---: | :---: |
| **Schwefel 2.21** | ORIGINAL_ABC | $5.4830 \times 10^{3}$ | 15.388s |
| | ORIGINAL_SCSO | $1.2905 \times 10^{-14}$ | 6.427s |
| | **PA5_parallel_share** | **$1.0154 \times 10^{-16}$** | 24.006s |
| **Ackley** | ORIGINAL_ABC | $1.2764 \times 10^{-3}$ | 6.878s |
| | ORIGINAL_SCSO | $4.2783 \times 10^{-15}$ | 2.219s |
| | **PA5_parallel_share** | **$4.5536 \times 10^{-16}$** | 9.444s |
| **Generalized Power** | ORIGINAL_ABC | $2.3791 \times 10^{-5}$ | 8.889s |
| | ORIGINAL_SCSO | $6.2455 \times 10^{-15}$ | 3.277s |
| | **PA5_parallel_share** | **$2.2685 \times 10^{-15}$** | 13.643s |
| **Griewank** | ORIGINAL_ABC | $3.0033 \times 10^{-10}$ | 5.493s |
| | ORIGINAL_SCSO | $2.4563 \times 10^{-15}$ | 1.468s |
| | **PA5_parallel_share** | **$2.0015 \times 10^{-16}$** | 7.182s |
| **Schwefel 2.6** | ORIGINAL_ABC | $2.6264 \times 10^{-3}$ | 5.332s |
| | ORIGINAL_SCSO | $9.7941 \times 10^{-15}$ | 1.446s |
| | **PA5_parallel_share** | **$1.0971 \times 10^{-15}$** | 7.047s |
| **Rastrigin Modified** | ORIGINAL_ABC | $1.1900 \times 10^{-4}$ | 24.391s |
| | ORIGINAL_SCSO | $1.2096 \times 10^{-14}$ | 5.963s |
| | **PA5_parallel_share** | **$2.3035 \times 10^{-16}$** | 30.293s |

---

## 2. Bảng Thống kê Tiến trình Hội tụ (Mean & Std trên 1000 vòng lặp) - 30D

Bảng dưới đây thống kê **giá trị trung bình (Mean)** và **độ lệch chuẩn (Std)** của giá trị fitness tốt nhất được ghi nhận qua toàn bộ 1000 vòng lặp của tiến trình hội tụ trong không gian 30 chiều.

| Hàm mục tiêu | Thuật toán | Mean (Lịch sử) | Std (Lịch sử) | Thời gian thực thi (s) |
| :--- | :--- | :---: | :---: | :---: |
| **Schwefel 2.21** | ORIGINAL_ABC | $1.7805 \times 10^{4}$ | $1.4173 \times 10^{4}$ | 15.388s |
| | ORIGINAL_SCSO | $1.6270 \times 10^{-1}$ | $5.0458 \times 10^{0}$ | 6.427s |
| | **PA5_parallel_share** | **$2.9508 \times 10^{0}$** | **$9.3310 \times 10^{1}$** | 24.006s |
| **Ackley** | ORIGINAL_ABC | $4.6633 \times 10^{0}$ | $6.6442 \times 10^{0}$ | 6.878s |
| | ORIGINAL_SCSO | $1.5996 \times 10^{-2}$ | $4.3046 \times 10^{-1}$ | 2.219s |
| | **PA5_parallel_share** | **$5.7734 \times 10^{-3}$** | **$1.7948 \times 10^{-1}$** | 9.444s |
| **Generalized Power** | ORIGINAL_ABC | $9.4071 \times 10^{6}$ | $8.2411 \times 10^{7}$ | 8.889s |
| | ORIGINAL_SCSO | **$8.4811 \times 10^{-4}$** | **$2.6741 \times 10^{-2}$** | 3.277s |
| | **PA5_parallel_share** | $1.0737 \times 10^{6}$ | $3.3955 \times 10^{7}$ | 13.643s |
| **Griewank** | ORIGINAL_ABC | $3.7027 \times 10^{2}$ | $1.4926 \times 10^{3}$ | 5.493s |
| | ORIGINAL_SCSO | **$4.7067 \times 10^{0}$** | **$1.4881 \times 10^{2}$** | 1.468s |
| | **PA5_parallel_share** | $6.3401 \times 10^{0}$ | $2.0042 \times 10^{2}$ | 7.182s |
| **Schwefel 2.6** | ORIGINAL_ABC | $2.1622 \times 10^{1}$ | $7.2057 \times 10^{1}$ | 5.332s |
| | ORIGINAL_SCSO | $5.4121 \times 10^{-2}$ | $1.3565 \times 10^{0}$ | 1.446s |
| | **PA5_parallel_share** | **$3.8327 \times 10^{-4}$** | **$1.1815 \times 10^{-2}$** | 7.047s |
| **Rastrigin Modified** | ORIGINAL_ABC | $5.0359 \times 10^{1}$ | $1.2655 \times 10^{2}$ | 24.391s |
| | ORIGINAL_SCSO | $8.6800 \times 10^{-1}$ | $2.1935 \times 10^{1}$ | 5.963s |
| | **PA5_parallel_share** | **$3.6492 \times 10^{-1}$** | **$1.0490 \times 10^{1}$** | 30.293s |
