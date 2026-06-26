# Báo cáo So sánh Hiệu năng Các Thuật toán Tối ưu (dim = 100)

Dữ liệu hội tụ được trích xuất từ thư mục: `C:\Users\LUAN\Downloads\NCKH\Sourch\data_csv_benchmark`
Các thuật toán so sánh bao gồm:
- **ORIGINAL_ABC** (Từ file `ORIGINAL_ABC_final.csv`)
- **ORIGINAL_SCSO** (Từ file `ORIGINAL_SCSO_final.csv`)
- **PA5_parallel_share** (Từ file `PA5_parallel_share_final.csv`)

Cấu hình thực nghiệm: $N=50$ (số cá thể), $T=1000$ (số vòng lặp), $dim=100$ (số chiều).

---

## 1. Bảng So sánh Kết quả Tối ưu Cuối cùng (Vòng lặp 1000)

Bảng dưới đây thống kê **giá trị fitness tốt nhất đạt được tại vòng lặp thứ 1000** (giá trị tối ưu cuối cùng của lượt chạy) và thời gian thực thi (s) của thuật toán trên từng hàm mục tiêu.

| Hàm mục tiêu | Thuật toán | Best Fitness (Iter 1000) | Thời gian thực thi (s) |
| :--- | :--- | :---: | :---: |
| **Schwefel 2.21** | ORIGINAL_ABC | $1.5552 \times 10^{5}$ | 40.729s |
| | ORIGINAL_SCSO | $8.4176 \times 10^{-15}$ | 18.054s |
| | **PA5_parallel_share** | **$1.9655 \times 10^{-15}$** | 64.041s |
| **Ackley** | ORIGINAL_ABC | $1.7407 \times 10^{1}$ | 7.719s |
| | ORIGINAL_SCSO | $1.1703 \times 10^{-14}$ | 1.996s |
| | **PA5_parallel_share** | **$4.0763 \times 10^{-15}$** | 8.680s |
| **Generalized Power** | ORIGINAL_ABC | $6.2523 \times 10^{-3}$ | 18.786s |
| | ORIGINAL_SCSO | $3.4709 \times 10^{-15}$ | 8.197s |
| | **PA5_parallel_share** | **$1.7169 \times 10^{-15}$** | 30.158s |
| **Griewank** | ORIGINAL_ABC | $1.0825 \times 10^{-4}$ | 7.834s |
| | ORIGINAL_SCSO | $7.4610 \times 10^{-15}$ | 2.947s |
| | **PA5_parallel_share** | **$1.1138 \times 10^{-16}$** | 11.605s |
| **Schwefel 2.6** | ORIGINAL_ABC | $3.1034 \times 10^{1}$ | 5.541s |
| | ORIGINAL_SCSO | $1.3943 \times 10^{-14}$ | 1.554s |
| | **PA5_parallel_share** | **$1.0719 \times 10^{-16}$** | 7.034s |
| **Rastrigin Modified** | ORIGINAL_ABC | $6.4260 \times 10^{1}$ | 76.668s |
| | ORIGINAL_SCSO | $1.3191 \times 10^{-15}$ | 16.602s |
| | **PA5_parallel_share** | **$2.8250 \times 10^{-16}$** | 83.737s |

---

## 2. Bảng Thống kê Tiến trình Hội tụ (Mean & Std trên 1000 vòng lặp)

Bảng dưới đây thống kê **giá trị trung bình (Mean)** và **độ lệch chuẩn (Std)** của giá trị fitness tốt nhất được ghi nhận qua toàn bộ 1000 vòng lặp của tiến trình hội tụ (đọc trực tiếp từ lịch sử hội tụ trong các file CSV).

| Hàm mục tiêu | Thuật toán | Mean (Lịch sử) | Std (Lịch sử) | Thời gian thực thi (s) |
| :--- | :--- | :---: | :---: | :---: |
| **Schwefel 2.21** | ORIGINAL_ABC | $2.5171 \times 10^{5}$ | $1.0919 \times 10^{5}$ | 40.729s |
| | ORIGINAL_SCSO | $5.1729 \times 10^{1}$ | $1.6306 \times 10^{3}$ | 18.054s |
| | **PA5_parallel_share** | **$6.6492 \times 10^{-1}$** | **$1.7802 \times 10^{1}$** | 64.041s |
| **Ackley** | ORIGINAL_ABC | $1.9599 \times 10^{1}$ | $6.9817 \times 10^{-1}$ | 7.719s |
| | ORIGINAL_SCSO | $1.5472 \times 10^{-2}$ | $4.7575 \times 10^{-1}$ | 1.996s |
| | **PA5_parallel_share** | **$1.7732 \times 10^{-2}$** | **$5.3052 \times 10^{-1}$** | 8.680s |
| **Generalized Power** | ORIGINAL_ABC | $1.9983 \times 10^{28}$ | $1.7274 \times 10^{29}$ | 18.786s |
| | ORIGINAL_SCSO | $1.8018 \times 10^{27}$ | $5.6978 \times 10^{28}$ | 8.197s |
| | **PA5_parallel_share** | **$1.4495 \times 10^{26}$** | **$4.5836 \times 10^{27}$** | 30.158s |
| **Griewank** | ORIGINAL_ABC | $1.8570 \times 10^{4}$ | $3.0702 \times 10^{4}$ | 7.834s |
| | ORIGINAL_SCSO | **$8.6635 \times 10^{-1}$** | **$2.7362 \times 10^{1}$** | 2.947s |
| | **PA5_parallel_share** | $5.2328 \times 10^{1}$ | $1.6519 \times 10^{3}$ | 11.605s |
| **Schwefel 2.6** | ORIGINAL_ABC | $4.1585 \times 10^{2}$ | $5.8111 \times 10^{2}$ | 5.541s |
| | ORIGINAL_SCSO | **$9.6988 \times 10^{-2}$** | **$3.0065 \times 10^{0}$** | 1.554s |
| | **PA5_parallel_share** | $3.2311 \times 10^{-1}$ | $1.0180 \times 10^{1}$ | 7.034s |
| **Rastrigin Modified** | ORIGINAL_ABC | $6.7076 \times 10^{2}$ | $6.4722 \times 10^{2}$ | 76.668s |
| | ORIGINAL_SCSO | **$1.7117 \times 10^{0}$** | **$4.0286 \times 10^{1}$** | 16.602s |
| | **PA5_parallel_share** | $2.0142 \times 10^{0}$ | $4.7243 \times 10^{1}$ | 83.737s |
