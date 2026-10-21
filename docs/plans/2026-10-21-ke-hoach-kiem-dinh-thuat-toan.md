# Kế Hoạch Kiểm Định Thực Nghiệm Thuật Toán Tối Ưu Hóa (Metaheuristics) Chuẩn Quốc Tế / Scopus

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Xây dựng cẩm nang hướng dẫn chuẩn hóa đánh giá FE (Function Evaluations), thiết kế thí nghiệm theo 4 kịch bản chuẩn Scopus/Hội nghị quốc tế, và cung cấp bộ công cụ Python tự động hóa kiểm định thống kê phi tham số (Friedman, Wilcoxon, Kruskal-Wallis, Mann-Whitney, Holm, Effect Size) cùng tệp báo cáo Word (.docx).

**Architecture:** 
- Module 1 (`fe_evaluator.py`): Centralized Singleton Evaluation Controller quản lý bộ đếm FE dùng chung, bắt sự kiện cạn ngân sách, điều khiển hạt giống ngẫu nhiên (30 runs), và ghi nhận dữ liệu hội tụ chi tiết.
- Module 2 (`statistical_analysis.py`): Thư viện kiểm định thống kê phi tham số tự động hóa cho 4 kịch bản thực nghiệm (Benchmark, Multi-instance, Single-instance, Compact Conference), xuất bảng kết quả dạng Markdown/LaTeX/Word.
- Script tạo Word (`generate_word_document.py`): Tạo tài liệu Microsoft Word (.docx) chuyên nghiệp, chuẩn mực học thuật, định dạng màu sắc hiện đại, bảng biểu chuẩn và hộp ghi chú (Callout boxes).

**Tech Stack:** Python 3.12, python-docx, scipy, numpy, pandas.

---

### Task 1: Xây dựng Module Bộ đếm FE và Quản lý Thực nghiệm (`fe_evaluator.py`)

**Files:**
- Create: `fe_evaluator.py`
- Test: `test_fe_evaluator.py`

**Step 1: Viết test cho `fe_evaluator.py`**
- Kiểm tra tính toán FE chính xác, không tính thừa/thiếu.
- Kiểm tra cơ chế ngắt khi chạm ngưỡng ngân sách (`BudgetExceededException`).
- Kiểm tra tính năng ghi log hội tụ (`best_so_far`).

**Step 2: Viết mã nguồn `fe_evaluator.py`**
- Định nghĩa `Evaluator`, `BudgetExceededException`, `RunLogger`, `ExperimentManager`.

**Step 3: Chạy test xác thực**
- Chạy bằng `.\.venv\Scripts\python.exe test_fe_evaluator.py`.

---

### Task 2: Xây dựng Module Kiểm Định Thống Kê Phi Tham Số (`statistical_analysis.py`)

**Files:**
- Create: `statistical_analysis.py`
- Test: `test_statistical_analysis.py`

**Step 1: Viết test cho `statistical_analysis.py`**
- Kiểm tra Kịch bản 1 & 2: Friedman test + Wilcoxon signed-rank + Holm correction + Effect Size + W/T/L.
- Kiểm tra Kịch bản 3: Kruskal-Wallis + Mann-Whitney U + Holm correction + Vargha-Delaney $A_{12}$ / Cliff's $\delta$.
- Kiểm tra Kịch bản 4: Bảng tóm tắt tinh gọn cho hội thảo quốc tế.

**Step 2: Viết mã nguồn `statistical_analysis.py`**
- Cài đặt đầy đủ các hàm thống kê, công thức tính $A_{12}$, Cliff's $\delta$, thuật toán Holm-Bonferroni step-down.

**Step 3: Chạy test xác thực**
- Chạy bằng `.\.venv\Scripts\python.exe test_statistical_analysis.py`.

---

### Task 3: Viết Script Sinh File Word Hoàn Chỉnh (`generate_word_document.py`)

**Files:**
- Create: `generate_word_document.py`
- Output: `Huong_Dan_Kiem_Dinh_Thuat_Toan_Chuan_Scopus.docx`

**Step 1: Thiết kế giao diện và định dạng chuẩn trong `python-docx`**
- Margin 2.54cm, Palette màu Deep Navy (`#1B365D`) và Teal (`#008080`).
- Tiêu đề, đề mục Heading 1, 2, 3 phân cấp rõ ràng.
- Các bảng biểu chuẩn học thuật (Table header tô màu, zebra striping, căn lề số liệu).
- Callout box với viền trái màu sắc cho Lưu ý (Warning/Note/Important).
- Khung mã nguồn font Consolas.

**Step 2: Biên soạn nội dung toàn diện 6 chương**
- Chương 1: Bản chất FE & Quy tắc đếm công bằng (GA vs GA+HC).
- Chương 2: Thiết kế thực nghiệm (30 runs, seed, raw data retention).
- Chương 3: Chi tiết 4 kịch bản kiểm định thống kê từ 4 ảnh của thầy.
- Chương 4: Cơ sở toán học, công thức & hướng dẫn diễn giải.
- Chương 5: Hướng dẫn sử dụng bộ code Python.
- Chương 6: Checklist 10 điểm vàng trước khi nộp bài Scopus.

**Step 3: Chạy script tạo file Word và kiểm tra file xuất**
- Chạy `.\.venv\Scripts\python.exe generate_word_document.py`.
- Xác nhận file `Huong_Dan_Kiem_Dinh_Thuat_Toan_Chuan_Scopus.docx` được tạo thành công với dung lượng đầy đủ.

---

### Task 4: Tạo Artifact Báo Cáo Tóm Tắt & Phản Hồi Cho Người Dùng

**Files:**
- Create artifact: `C:\Users\LUAN\.gemini\antigravity\brain\dc671c97-0ae9-4182-962a-68f87dcf9195\huong_dan_kiem_dinh_thuat_toan.md`

**Step 1: Tổng hợp tài liệu markdown chuẩn với biểu đồ Mermaid, bảng tra cứu và hướng dẫn**
**Step 2: Trình bày câu trả lời chi tiết, làm nổi bật các điểm mấu chốt thầy căn dặn và đường dẫn tới file Word đã tạo.**
