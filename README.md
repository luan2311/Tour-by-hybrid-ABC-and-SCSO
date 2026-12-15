# Hệ thống lập kế hoạch tour du lịch bằng Hybrid ABC-SCSO

Dự án nghiên cứu **Hybrid ABC-SCSO**, thuật toán tối ưu lai kết hợp **Artificial Bee Colony (ABC)** và **Sand Cat Swarm Optimization (SCSO)**. Dự án đánh giá thuật toán trên các hàm tối ưu liên tục, điều chỉnh các toán tử cho bài toán lập lịch trình du lịch nhiều ngày và triển khai bản minh họa trên web. Tài liệu dữ liệu gọi thuật toán lập tour là **Bee-guided Sand Cat Optimization (BSCO)**.

## Thuật toán Hybrid ABC-SCSO

ABC tạo và chọn nghiệm lân cận qua ba pha ong thợ, ong quan sát và ong trinh sát. SCSO chuyển giữa khám phá và khai thác thông qua tham số độ nhạy giảm dần theo số vòng lặp. Dự án kết hợp hai cơ chế theo ba cách tùy vào bài toán và mục đích sử dụng.

| Triển khai | Cách kết hợp ABC và SCSO | Mã nguồn |
| --- | --- | --- |
| Benchmark liên tục | Phương án **PA5** duy trì hai quần thể. Mỗi 10 vòng, hai quần thể chia sẻ cá thể tốt nhất. Script chính so sánh PA5 với ABC và SCSO. | [combine_ABC_SCSO_final.py](hybrid/combine_ABC_SCSO_final.py) |
| Thực nghiệm lập tour | Hai quần thể cập nhật các chuỗi điểm tham quan bằng phép đổi chỗ, đổi chỗ có hướng dẫn và đảo đoạn 2-opt. Mỗi 4 vòng, thuật toán thử cải thiện nghiệm tốt nhất bằng 2-opt rồi đưa nghiệm đó vào cả hai quần thể. | [tour_optimization_comparison.py](Tour/tour_optimization_comparison.py) |
| Ứng dụng web | ABC chạy ở nửa đầu ngân sách vòng lặp. SCSO tiếp tục tìm kiếm trên quần thể do ABC chuyển sang. Ứng dụng dùng nghiệm thu được để xây dựng lịch trình từng ngày. | [optimizer.py](Tour/tour_web_application/algorithm/optimizer.py) |

### Mô hình lập tour trong thực nghiệm

Mỗi nghiệm là một dãy chỉ số địa điểm được chia theo ngày. Địa điểm đầu tiên trong dữ liệu đóng vai trò điểm xuất phát và quay về của mỗi ngày. Script thực nghiệm mặc định lập tour 3 ngày, tối đa 5 điểm tham quan mỗi ngày.

`Fitness = FCost + M(t) × Phard + β × Psoft`. Giá trị fitness càng thấp thì nghiệm càng phù hợp với hàm mục tiêu.

- **FCost** kết hợp quãng đường và thời gian di chuyển, kể cả thời gian chờ khi đến trước giờ mở cửa. Script ước tính quãng đường từ tọa độ và quy đổi thời gian di chuyển theo vận tốc mặc định 30 km/h.
- **Phard** phạt các trường hợp trùng điểm hoặc kết thúc lượt tham quan sau giờ đóng cửa. Hệ số phạt `M(t)` tăng theo tiến độ tìm kiếm khi thuật toán truyền thông tin vòng lặp vào hàm đánh giá.
- **Psoft** phạt chênh lệch tổng thời lượng tham quan giữa các ngày.

## Cấu trúc dự án

| Đường dẫn | Nội dung |
| --- | --- |
| [hybrid/](hybrid/) | Hàm benchmark, các phương án lai và script vẽ biểu đồ. |
| [data_csv_benchmark/](data_csv_benchmark/) và [images_benchmark/](images_benchmark/) | Lịch sử fitness và biểu đồ hội tụ trên các hàm benchmark. |
| [Tour/](Tour/) | Thực nghiệm lập tour, so sánh nhiều lần chạy và điều chỉnh tham số. |
| [Tour/data_locations/](Tour/data_locations/) | Các bộ dữ liệu địa điểm tại Việt Nam và Singapore. |
| [Tour/data_converge_tour/](Tour/data_converge_tour/) và [Tour/images_converge_tour/](Tour/images_converge_tour/) | CSV fitness, thời gian thực thi, biểu đồ hội tụ và biểu đồ hộp. |
| [Tour/tour_web_application/](Tour/tour_web_application/) | Giao diện React/Vite, dịch vụ FastAPI chạy thuật toán và backend Express. |
| [test_metaheauristic/](test_metaheauristic/) | Các bản triển khai và script thử nghiệm ABC, SCSO, GA, PSO và ACO. |

Ứng dụng web ưu tiên bộ dữ liệu Việt Nam chuẩn hóa gồm **1.755 địa điểm** với 733 điểm tham quan, 682 điểm ăn uống và 340 cơ sở lưu trú. Dữ liệu lưu tọa độ, loại địa điểm, thời lượng tham quan, giờ hoạt động và chi phí dự kiến. [Dữ liệu CSV](Tour/data_locations/data_VN_clean/data/diem_du_lich_schema_nhom.csv) · [Mô tả các cột](Tour/data_locations/data_VN_clean/docs/mo_ta_cot.md)

## Chạy thực nghiệm

Các lệnh dưới đây dùng PowerShell và chạy từ thư mục gốc của kho mã nguồn. Môi trường kiểm tra dùng Python 3.13.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy pandas matplotlib
```

### Benchmark liên tục

```powershell
.\.venv\Scripts\python.exe hybrid/combine_ABC_SCSO_final.py --dim 10
```

Script chạy ABC, SCSO và PA5 trên 6 hàm, với 50 cá thể mỗi quần thể và 1.000 vòng lặp. Tham số `--dim` chọn số chiều. Script xuất CSV với các cột `Iteration`, `Best_Fitness`, `Function` và tạo biểu đồ hội tụ. Có sẵn [biểu đồ benchmark 30 chiều](images_benchmark/ABC_SCSO_all_methods_30D_final.png) và [script đánh giá 18 hàm](hybrid/combine_ABC_SCSO_18benchmark.py).

Khi đọc kết quả từ script `final`, chuỗi `griewank` trong cột `Function` hiện gắn với chỉ số 6, tương ứng với hàm `weighted_sphere` trong danh sách thực thi. [Mã benchmark](hybrid/combine_ABC_SCSO_final.py)

### So sánh thuật toán lập tour

```powershell
.\.venv\Scripts\python.exe Tour/tour_optimization_comparison.py Tour/data_locations/vietnam_tour_final.json demo_hcm
.\.venv\Scripts\python.exe Tour/tour_optimization_30runs.py Tour/data_locations/vietnam_tour_final.json demo_hcm 30
.\.venv\Scripts\python.exe Tour/plot_comparison.py demo_hcm
.\.venv\Scripts\python.exe Tour/plot_30runs.py demo_hcm
```

Script đầu ghi đường hội tụ của 10 phương pháp, gồm ABC, SCSO, PSO, GA và 6 phương án lai. Script thứ hai ghi fitness cuối và thời gian thực thi của từng phương pháp qua 30 lần chạy, dùng dãy seed bắt đầu từ 42 và tăng 100 mỗi lần. Đổi đối số cuối thành `1` để chạy thử một lần. Dùng cùng nhãn `demo_hcm` cho các lệnh vẽ để đọc đúng CSV. Các script có thể ghi đè đầu ra nếu dùng lại cùng nhãn hoặc số chiều.

### Kết quả đã lưu

Trên bộ `vietnam_tour_final.json`, Hybrid ABC-SCSO có **fitness trung bình 21,43** qua 30 lần chạy. Đây là giá trị thấp nhất trong 10 phương pháp của bộ kết quả này. Thời gian thực thi trung bình được ghi lại là 2,15 giây mỗi lần chạy. [CSV fitness](Tour/data_converge_tour/tour_30runs_results_vietnam_tour_final.csv) · [CSV thời gian](Tour/data_converge_tour/tour_30runs_execution_times_vietnam_tour_final.csv) · [Biểu đồ hộp](Tour/images_converge_tour/tour_30runs_boxplot_vietnam_tour_final.png)

#### Tour 3 ngày trên bộ dữ liệu toàn quốc

Hai biểu đồ dưới đây so sánh 10 phương pháp trên bộ `all_tourist_attractions` gồm 1.755 địa điểm. Nhãn **BSCO** trong hình là **Hybrid ABC-SCSO**.

![Đường hội tụ của 10 thuật toán trong 100 vòng lặp trên bộ dữ liệu toàn quốc](Tour/images_converge_tour/Vietnam_tour_comparison_chart_all_tourist_attractions.png)

*Hình 1. Fitness tốt nhất theo vòng lặp.* Trong lần chạy minh họa, đường liền màu đỏ của Hybrid ABC-SCSO giảm từ **16.071,58** ở vòng 1 xuống **751,47** ở vòng 100, mức thấp nhất tại vòng cuối. SCSO đứng tiếp theo tại vòng 100 với **3.571,36**. Các đoạn nằm ngang cho biết fitness tốt nhất chưa được cải thiện trong những vòng tương ứng. [CSV của Hybrid ABC-SCSO](Tour/data_converge_tour/Hybrid_ABC_SCSO_tour_result_all_tourist_attractions.csv) · [CSV của SCSO](Tour/data_converge_tour/SCSO_tour_result_all_tourist_attractions.csv)

![Phân bố fitness cuối, trung bình và độ lệch chuẩn của 10 thuật toán qua 30 lần chạy](Tour/images_converge_tour/tour_30runs_boxplot_all_tourist_attractions.png)

*Hình 2. Phân bố fitness cuối qua 30 lần chạy độc lập.* Biểu đồ hộp bên trái cho thấy trung vị, khoảng tứ phân vị và các điểm ngoại lệ. Biểu đồ cột bên phải trình bày trung bình và độ lệch chuẩn. Hybrid ABC-SCSO có **trung bình thấp nhất, 2.837,3**, với độ lệch chuẩn **2.237,1** và trung vị **2.409,8**. SCSO có trung bình thấp thứ hai với **7.273,1**. [CSV kết quả 30 lần chạy](Tour/data_converge_tour/tour_30runs_results_all_tourist_attractions.csv)

## Chạy ứng dụng web

Giao diện cho phép chọn điểm đến, số ngày, khách sạn, chủ đề và các địa điểm muốn ghé. FastAPI nhận yêu cầu tạo tour tại `POST /api/bsco-tours/generate` và trả về điểm fitness, lịch trình từng ngày cùng chi phí ước tính.

Cần Node.js 20.19 trở lên trong nhánh 20, hoặc Node.js 22.12 trở lên. Trong terminal thứ nhất, chạy FastAPI từ thư mục gốc.

```powershell
.\.venv\Scripts\python.exe -m pip install -r Tour/tour_web_application/algorithm/requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --app-dir Tour/tour_web_application/algorithm --host 127.0.0.1 --port 8000
```

Trong terminal thứ hai, cài các gói Node.js và chạy giao diện.

```powershell
Set-Location Tour/tour_web_application
npm.cmd ci
npm.cmd run dev --workspace=frontend -- --port 3000
```

- [Giao diện tạo tour](http://localhost:3000/ai-tour)
- [Tài liệu API FastAPI](http://localhost:8000/docs)

Giao diện hiện gọi trực tiếp FastAPI ở cổng 8000. Backend Express có lệnh khởi động riêng `npm.cmd run start:backend` tại thư mục `Tour/tour_web_application`, phục vụ các tuyến API quản lý tour, xác thực và đặt tour. [Cấu hình API của giao diện](Tour/tour_web_application/frontend/src/services/api.js) · [Máy chủ Express](Tour/tour_web_application/backend/server.js)
