# Kế Hoạch Cải Thiện Mã Nguồn & Định Hướng Nâng Cấp Hệ Thống Tối Ưu Hóa (Metaheuristics) Chuẩn Scopus

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Chuyển đổi toàn bộ mã nguồn hiện tại từ cơ chế lặp số thế hệ (Iterations) sang cơ chế kiểm soát ngân sách đánh giá hàm mục tiêu công bằng (Fair FE Budgeting với `CentralizedEvaluator`), tái cấu trúc module hóa (Tách Problem Domain khỏi Metaheuristic Core), tích hợp tự động hóa pipeline kiểm định thống kê Scopus (`statistical_analysis.py`), tăng tốc vector hóa ma trận khoảng cách, và nâng cấp Web Application.

**Architecture:**
- **Layer 1 - Problem Domain & Vectorized Evaluation (`core/problem.py`)**: Lớp trừu tượng `TourProblem` và `BenchmarkProblem` với Precomputed Distance/Time Matrix tăng tốc $O(1)$ lookup, tích hợp gắn kết chặt chẽ với `CentralizedEvaluator`.
- **Layer 2 - Metaheuristic Engine (`core/optimizers.py`)**: Kiến trúc Strategy Pattern chuẩn hóa `BaseOptimizer` với điều khiển dừng theo ngân sách FE (`while not evaluator.is_exhausted()`), cài đặt lại ABC, SCSO, GA, PSO, ACO và thuật toán lai đề xuất `Hybrid_ABC_SCSO` (chia sẻ FE công bằng).
- **Layer 3 - Automated Pipeline & Statistical Reporter (`pipeline/experiment_runner.py`, `pipeline/report_generator.py`)**: Tự động chạy song song đa tiến trình 30 runs với seeds chuẩn, tự động lưu raw data JSON, tự động gọi các kiểm định phi tham số (Friedman, Wilcoxon, Kruskal-Wallis, Holm post-hoc, Effect Sizes A12/Cliff's delta), và tự động xuất bảng LaTeX/Markdown/Word cùng đồ thị hội tụ chuẩn Scopus (DPI 300, dải tin cậy IQR/Std).
- **Layer 4 - Web Application Sync (`Tour/tour_web_application/algorithm/optimizer.py`)**: Tích hợp engine tối ưu hóa mới vào backend FastAPI/Flask đảm bảo độ trễ thấp (<2s) và kết quả lộ trình tối ưu vượt trội.

**Tech Stack:** Python 3.12+, NumPy (Vectorized Operations), SciPy (Non-parametric Statistics), Pandas, Matplotlib/Seaborn (Publication-grade plots), python-docx (Academic reports), Multiprocessing (Parallel runs).

---

### Task 1: Xây dựng Module Bài Toán Tối Ưu Lộ Trình & Tiền Tính Toán Ma Trận Khoảng Cách (`core/problem.py`)

**Files:**
- Create: `core/problem.py`
- Test: `tests/test_problem.py`

**Mục tiêu:** Khắc phục tình trạng tính toán lặp đi lặp lại hàm lượng giác `calculate_distance` trong vòng lặp cá thể/thế hệ. Tiền tính toán ma trận khoảng cách $N \times N$ bằng NumPy, cung cấp hàm đánh giá lộ trình nhanh gấp 30-50 lần và tích hợp bộ đếm `CentralizedEvaluator`.

**Step 1: Viết test kiểm tra tính toán fitness và ma trận khoảng cách**

Tạo file `tests/test_problem.py`:
```python
import pytest
import numpy as np
from core.problem import TourProblem
from fe_evaluator import CentralizedEvaluator, BudgetExceededException

def test_distance_matrix_and_evaluation():
    sample_pois = [
        {"id": 0, "name": "Hotel", "x": 106.69, "y": 10.77, "open": 0.0, "close": 24.0, "visit": 0},
        {"id": 1, "name": "Ben Thanh", "x": 106.698, "y": 10.772, "open": 7.0, "close": 19.0, "visit": 60},
        {"id": 2, "name": "War Museum", "x": 106.692, "y": 10.779, "open": 7.5, "close": 17.5, "visit": 90},
        {"id": 3, "name": "Notre Dame", "x": 106.699, "y": 10.779, "open": 8.0, "close": 17.0, "visit": 45},
    ]
    
    problem = TourProblem(pois=sample_pois, num_days=1, max_fe=100)
    assert problem.dist_matrix.shape == (4, 4)
    assert np.allclose(problem.dist_matrix[0, 0], 0.0)
    assert problem.dist_matrix[0, 1] > 0.0
    
    # Đánh giá 1 nghiệm
    solution = np.array([1, 2, 3])
    fitness = problem.evaluate(solution)
    assert isinstance(fitness, float)
    assert problem.evaluator.current_fe == 1

def test_tour_problem_budget_exhaustion():
    sample_pois = [
        {"id": 0, "name": "Hotel", "x": 106.69, "y": 10.77, "open": 0.0, "close": 24.0, "visit": 0},
        {"id": 1, "name": "POI 1", "x": 106.70, "y": 10.78, "open": 8.0, "close": 18.0, "visit": 60},
    ]
    problem = TourProblem(pois=sample_pois, num_days=1, max_fe=5)
    solution = np.array([1])
    for _ in range(5):
        problem.evaluate(solution)
    
    with pytest.raises(BudgetExceededException):
        problem.evaluate(solution)
```

**Step 2: Chạy test để xác nhận test thất bại (Red)**

Run: `.\.venv\Scripts\pytest.exe tests/test_problem.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'core'`

**Step 3: Viết mã nguồn triển khai tối ưu hóa ma trận khoảng cách**

Tạo file `core/problem.py`:
```python
import numpy as np
from typing import List, Dict, Any, Optional
from fe_evaluator import CentralizedEvaluator

class TourProblem:
    """
    Biểu diễn bài toán Tối ưu hóa lộ trình du lịch nhiều ngày (TOPTW)
    với tiền tính toán ma trận khoảng cách và tích hợp CentralizedEvaluator.
    """
    def __init__(
        self,
        pois: List[Dict[str, Any]],
        num_days: int = 3,
        max_fe: int = 10000,
        m_hard: float = 0.7,
        beta_soft: float = 0.3,
        wd: float = 0.6,
        wt: float = 0.4,
        speed_kmh: float = 30.0,
        algorithm_name: str = "Optimizer",
        problem_name: str = "TourOptimization",
        seed: Optional[int] = None
    ):
        self.pois = pois
        self.num_pois = len(pois)
        self.num_days = num_days
        self.m_hard = m_hard
        self.beta_soft = beta_soft
        self.wd = wd
        self.wt = wt
        self.speed_kmh = speed_kmh
        
        # Tiền tính toán ma trận khoảng cách và thời gian di chuyển
        self.dist_matrix = self._build_distance_matrix()
        self.travel_time_matrix = (self.dist_matrix / self.speed_kmh) # Đơn vị: giờ
        
        # Dữ liệu POI dạng vector để tăng tốc truy xuất
        self.open_times = np.array([p.get('open', 0.0) for p in pois], dtype=np.float64)
        self.close_times = np.array([p.get('close', 24.0) for p in pois], dtype=np.float64)
        self.visit_durations = np.array([p.get('visit', 60.0) / 60.0 for p in pois], dtype=np.float64) # Đơn vị: giờ
        
        # Centralized Evaluator
        self.evaluator = CentralizedEvaluator(
            objective_func=self._calculate_fitness_raw,
            max_fe=max_fe,
            problem_type="min",
            algorithm_name=algorithm_name,
            problem_name=problem_name,
            seed=seed
        )

    def _build_distance_matrix(self) -> np.ndarray:
        coords = np.array([[p['x'], p['y']] for p in self.pois], dtype=np.float64)
        # x: kinh độ (lon), y: vĩ độ (lat)
        lon = coords[:, 0]
        lat = coords[:, 1]
        
        lat_to_km = 111.0
        lon_to_km = 111.0 * np.cos(np.radians(lat))
        
        # Khoảng cách tọa độ dạng lưới
        dx = (lon[:, None] - lon[None, :]) * ((lon_to_km[:, None] + lon_to_km[None, :]) / 2.0)
        dy = (lat[:, None] - lat[None, :]) * lat_to_km
        return np.sqrt(dx**2 + dy**2)

    def _calculate_fitness_raw(self, solution: np.ndarray) -> float:
        """Tính toán hàm mục tiêu với ma trận tra cứu tốc độ cao O(1)."""
        sol = np.asarray(solution, dtype=int)
        sol = sol[(sol > 0) & (sol < self.num_pois)]
        
        # Phân chia các điểm cho từng ngày
        day_splits = np.array_split(sol, self.num_days)
        
        f_cost = 0.0
        p_hard = 0.0
        day_durations = []
        
        for day_pois in day_splits:
            if len(day_pois) == 0:
                day_durations.append(0.0)
                continue
                
            current_time = 8.0 # Bắt đầu lúc 8h sáng
            prev_node = 0      # Khách sạn tại id 0
            
            for poi_idx in day_pois:
                dist = self.dist_matrix[prev_node, poi_idx]
                travel_t = self.travel_time_matrix[prev_node, poi_idx]
                f_cost += (self.wd * dist + self.wt * (travel_t * 60.0))
                
                current_time += travel_t
                op_t = self.open_times[poi_idx]
                cl_t = self.close_times[poi_idx]
                vis_t = self.visit_durations[poi_idx]
                
                if current_time < op_t:
                    current_time = op_t
                if current_time + vis_t > cl_t:
                    p_hard += 30.0 # Phạt vi phạm khung giờ
                current_time += vis_t
                prev_node = poi_idx
                
            # Quay về khách sạn
            dist_back = self.dist_matrix[prev_node, 0]
            travel_back = self.travel_time_matrix[prev_node, 0]
            f_cost += (self.wd * dist_back + self.wt * (travel_back * 60.0))
            current_time += travel_back
            day_durations.append(current_time - 8.0)
            
        # Ràng buộc mềm: Cân bằng thời gian giữa các ngày
        avg_dur = np.mean(day_durations) if len(day_durations) > 0 else 0.0
        p_balance = np.mean([(d - avg_dur)**2 for d in day_durations]) if len(day_durations) > 0 else 0.0
        p_soft = p_balance * 5.0
        
        return float(f_cost + self.m_hard * p_hard + self.beta_soft * p_soft)

    def evaluate(self, solution: np.ndarray) -> float:
        return self.evaluator.evaluate(solution)
```

**Step 4: Chạy test xác nhận mã nguồn vượt qua kiểm thử (Green)**

Run: `.\.venv\Scripts\pytest.exe tests/test_problem.py`
Expected: PASS

**Step 5: Commit thay đổi**

```bash
git add core/problem.py tests/test_problem.py
git commit -m "feat(core): implement vectorized TourProblem with precomputed distance matrix and centralized FE tracking"
```

---

### Task 2: Chuẩn Hóa Metaheuristic Engine Theo Ngân Sách Đánh Giá FE (`core/optimizers.py`)

**Files:**
- Create: `core/optimizers.py`
- Test: `tests/test_optimizers.py`

**Mục tiêu:** Tái cấu trúc toàn bộ các thuật toán (ABC, SCSO, GA, PSO, và Hybrid_ABC_SCSO) chuyển từ vòng lặp `for it in range(T)` sang cơ chế kiểm soát FE chuẩn (`while not evaluator.is_exhausted()`). Giải quyết triệt để lỗi gian lận ngân sách của thuật toán lai (Hybrid) bằng cách phân bổ đều số FE giữa 2 thành phần ABC và SCSO.

**Step 1: Viết test kiểm tra ngân sách FE của các thuật toán**

Tạo file `tests/test_optimizers.py`:
```python
import pytest
import numpy as np
from core.problem import TourProblem
from core.optimizers import ABCOptimizer, SCSOOptimizer, GAOptimizer, HybridABCSCSO

@pytest.fixture
def dummy_problem():
    sample_pois = [
        {"id": 0, "name": "Hotel", "x": 106.69, "y": 10.77, "open": 0.0, "close": 24.0, "visit": 0},
        {"id": 1, "name": "P1", "x": 106.70, "y": 10.78, "open": 8.0, "close": 18.0, "visit": 60},
        {"id": 2, "name": "P2", "x": 106.71, "y": 10.79, "open": 8.0, "close": 18.0, "visit": 60},
        {"id": 3, "name": "P3", "x": 106.72, "y": 10.80, "open": 8.0, "close": 18.0, "visit": 60},
    ]
    return TourProblem(pois=sample_pois, num_days=1, max_fe=300)

def test_abc_fe_compliance(dummy_problem):
    opt = ABCOptimizer(pop_size=20)
    opt.optimize(dummy_problem)
    assert dummy_problem.evaluator.current_fe <= dummy_problem.evaluator.max_fe
    assert dummy_problem.evaluator.best_fitness < float("inf")

def test_hybrid_abc_scso_fair_budget(dummy_problem):
    opt = HybridABCSCSO(pop_size=20, exchange_interval=5)
    opt.optimize(dummy_problem)
    # Thuật toán lai phải dừng chính xác tại max_fe mà không tính thừa
    assert dummy_problem.evaluator.current_fe <= dummy_problem.evaluator.max_fe
    assert len(dummy_problem.evaluator.convergence_history) > 0
```

**Step 2: Chạy test xác thực thất bại (Red)**

Run: `.\.venv\Scripts\pytest.exe tests/test_optimizers.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'core.optimizers'`

**Step 3: Cài đặt Metaheuristic Engine hỗ trợ FE**

Tạo file `core/optimizers.py` cài đặt:
- Lớp trừu tượng `BaseOptimizer`.
- `ABCOptimizer`: Quản lý 3 nhóm ong (Employed, Onlooker, Scout) bắt ngoại lệ `BudgetExceededException` an toàn khi hết FE.
- `SCSOOptimizer`: Sand Cat Swarm Optimization với cơ chế chuyển đổi bán kính thính giác $r_G$ và độ nhạy $S$.
- `GAOptimizer`: Chọn lọc giải đấu (Tournament), Lai ghép thứ tự (OX/PMX), Đột biến đảo đoạn (Swap/Inversion).
- `PSOOptimizer`: Ánh xạ không gian liên tục sang hoán vị rời rạc.
- `HybridABCSCSO`: Luân phiên thực thi theo ngân sách đánh giá FE thay vì theo số vòng lặp cứng $k$. Mỗi block luân phiên được cấp đúng ngân sách $\Delta \text{FE} = k \times \text{pop\_size}$, đảm bảo so sánh hoàn toàn công bằng tuyệt đối với các thuật toán đơn.

**Step 4: Chạy test xác thực thành công (Green)**

Run: `.\.venv\Scripts\pytest.exe tests/test_optimizers.py`
Expected: PASS

**Step 5: Commit thay đổi**

```bash
git add core/optimizers.py tests/test_optimizers.py
git commit -m "feat(core): implement fair FE-budgeted metaheuristics (ABC, SCSO, GA, PSO, Hybrid_ABC_SCSO)"
```

---

### Task 3: Xây dựng Pipeline Thực Nghiệm Đa Tiến Trình & Tự Động Lưu Dữ Liệu Thô (`pipeline/experiment_runner.py`)

**Files:**
- Create: `pipeline/experiment_runner.py`
- Test: `tests/test_experiment_runner.py`

**Mục tiêu:** Cung cấp bộ công cụ tự động hóa chạy 30 runs độc lập với 30 hạt giống ngẫu nhiên (seeds) chuẩn học thuật quốc tế. Sử dụng `ProcessPoolExecutor` để chạy song song trên toàn bộ CPU Cores, tự động xuất lịch sử hội tụ từng mốc FE thành các tệp JSON và CSV thô chuẩn hóa.

**Step 1: Viết test cho ExperimentRunner**

Tạo file `tests/test_experiment_runner.py`:
```python
import os
import shutil
import pytest
from pipeline.experiment_runner import ExperimentRunner

def test_experiment_runner_execution():
    test_dir = "results/test_pipeline_run"
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
        
    runner = ExperimentRunner(
        dataset_name="TestDataset",
        num_runs=3, # Test nhanh với 3 runs
        max_fe=200,
        output_dir=test_dir,
        n_workers=2
    )
    results = runner.run_benchmark()
    assert os.path.exists(test_dir)
    assert len(results) > 0
    shutil.rmtree(test_dir)
```

**Step 2: Chạy test xác nhận thất bại (Red)**

Run: `.\.venv\Scripts\pytest.exe tests/test_experiment_runner.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'pipeline'`

**Step 3: Cài đặt `pipeline/experiment_runner.py`**

Tạo file `pipeline/experiment_runner.py`:
- Quản lý danh sách 30 seeds cố định (được quy định trong cẩm nang Scopus).
- Hàm thực thi `_run_single_experiment(algo_class, dataset_path, seed, max_fe, output_file)`.
- Hàm `run_all()` sử dụng `multiprocessing.Pool` hoặc `concurrent.futures.ProcessPoolExecutor`.
- Ghi log hội tụ đồng đều tại các điểm mốc FE cố định (ví dụ: mỗi 1% ngân sách FE) để phục vụ vẽ đồ thị hội tụ trung bình chuẩn mực.

**Step 4: Chạy test xác nhận thành công (Green)**

Run: `.\.venv\Scripts\pytest.exe tests/test_experiment_runner.py`
Expected: PASS

**Step 5: Commit thay đổi**

```bash
git add pipeline/experiment_runner.py tests/test_experiment_runner.py
git commit -m "feat(pipeline): add parallel multi-run experiment runner with standardized seed control"
```

---

### Task 4: Tự Động Hóa Kiểm Định Thống Kê & Xuất Bảng LaTeX Chuẩn Bài Báo (`pipeline/report_generator.py`)

**Files:**
- Create: `pipeline/report_generator.py`
- Test: `tests/test_report_generator.py`

**Mục tiêu:** Kết nối trực tiếp dữ liệu thô của `results/` vào thư viện `statistical_analysis.py` (tạo ở commit trước). Tự động tạo:
1. Bảng LaTeX `table_comparison.tex` với định dạng `booktabs` sẵn sàng nộp tạp chí Q1 (IEEE/Elsevier/Springer).
2. Bảng tóm tắt định dạng Markdown và Word.
3. Tự động tính toán W/T/L (Win/Tie/Loss), thứ hạng trung bình (Average Rank), và kiểm định hậu nghiệm Holm-Bonferroni.

**Step 1: Viết test cho ReportGenerator**

Tạo file `tests/test_report_generator.py`:
```python
import pytest
from pipeline.report_generator import ReportGenerator

def test_latex_table_generation():
    mock_data = {
        "District_1": {
            "Hybrid_ABC_SCSO": [10.1, 10.2, 10.0, 10.1],
            "ABC": [12.5, 12.8, 12.4, 12.9],
            "SCSO": [13.1, 13.0, 13.5, 13.2]
        }
    }
    generator = ReportGenerator(mock_data)
    latex_str = generator.generate_latex_table(scenario=3)
    assert "\\begin{table}" in latex_str
    assert "\\toprule" in latex_str
    assert "Hybrid_ABC_SCSO" in latex_str
```

**Step 2: Chạy test xác nhận thất bại (Red)**

Run: `.\.venv\Scripts\pytest.exe tests/test_report_generator.py`
Expected: FAIL

**Step 3: Cài đặt `pipeline/report_generator.py`**

- Nạp trực tiếp dữ liệu thô từ file JSON của 30 runs.
- Gọi các hàm trong `statistical_analysis.py`:
  - `run_scenario_1_benchmark()`
  - `run_scenario_2_multi_instance()`
  - `run_scenario_3_single_instance()`
  - `run_scenario_4_compact_conference()`
- Sinh code LaTeX với ký hiệu ý nghĩa thống kê chuẩn: dấu `(+)` cho đề xuất vượt trội, `(-)` cho thua kém, `(=)` cho tương đương; in đậm giá trị tốt nhất.

**Step 4: Chạy test xác nhận thành công (Green)**

Run: `.\.venv\Scripts\pytest.exe tests/test_report_generator.py`
Expected: PASS

**Step 5: Commit thay đổi**

```bash
git add pipeline/report_generator.py tests/test_report_generator.py
git commit -m "feat(pipeline): implement automated Scopus LaTeX and statistical report generator"
```

---

### Task 5: Xây dựng Module Vẽ Biểu Đồ Hội Tụ & Phân Phối Chuẩn Scopus 300 DPI (`pipeline/publication_plots.py`)

**Files:**
- Create: `pipeline/publication_plots.py`
- Test: `tests/test_publication_plots.py`

**Mục tiêu:** Thay thế các script vẽ biểu đồ hiện tại (`plot_30runs.py`, `plot_comparison.py`) bằng module trực quan hóa khoa học chuẩn xuất bản quốc tế:
1. Đường cong hội tụ theo trục hoành FE (không dùng Iterations) kèm dải bóng mờ tin cậy (Mean $\pm$ Std hoặc Median $\pm$ IQR).
2. Biểu đồ Boxplot & Violin Plot so sánh phân phối độ phân tán qua 30 runs.
3. Biểu đồ Critical Difference (CD Diagram) biểu diễn thứ hạng và sự khác biệt có ý nghĩa thống kê giữa các thuật toán.
4. Đảm bảo độ phân giải 300+ DPI, tỷ lệ hiển thị font chữ học thuật (Times New Roman / Helvetica), định dạng PDF/EPS và PNG.

**Step 1: Viết test cho PublicationPlots**

Tạo file `tests/test_publication_plots.py`:
```python
import os
import pytest
import numpy as np
from pipeline.publication_plots import plot_convergence_with_confidence_band

def test_convergence_plot_creation():
    out_img = "results/test_conv.png"
    fe_steps = np.linspace(100, 10000, 50)
    runs_proposed = np.random.normal(loc=10.0, scale=0.5, size=(30, 50))
    runs_baseline = np.random.normal(loc=15.0, scale=1.0, size=(30, 50))
    
    data = {
        "Hybrid_ABC_SCSO": (fe_steps, runs_proposed),
        "ABC": (fe_steps, runs_baseline)
    }
    plot_convergence_with_confidence_band(data, save_path=out_img, title="Convergence Test")
    assert os.path.exists(out_img)
    os.remove(out_img)
```

**Step 2: Chạy test xác thực thất bại (Red)**

Run: `.\.venv\Scripts\pytest.exe tests/test_publication_plots.py`
Expected: FAIL

**Step 3: Cài đặt `pipeline/publication_plots.py`**

- Cấu hình Matplotlib chuẩn ấn phẩm khoa học (`plt.rcParams` với `font.family = 'serif'`, `axes.grid = True`, `grid.alpha = 0.3`).
- Sử dụng bảng màu Colorblind-safe (Deep Blue cho thuật toán đề xuất, Orange, Green, Purple cho đối chứng).
- Hàm `plot_convergence_with_confidence_band()` dùng `ax.fill_between` cho độ lệch chuẩn hoặc tứ phân vị IQR.
- Hàm `plot_boxplots_30runs()`.
- Hàm `plot_cd_diagram()`.

**Step 4: Chạy test xác thực thành công (Green)**

Run: `.\.venv\Scripts\pytest.exe tests/test_publication_plots.py`
Expected: PASS

**Step 5: Commit thay đổi**

```bash
git add pipeline/publication_plots.py tests/test_publication_plots.py
git commit -m "feat(plots): add publication-quality convergence and boxplot generator (300 DPI, confidence bands)"
```

---

### Task 6: Đồng Bộ Thuật Toán Mới Vào Backend Web Application (`Tour/tour_web_application/algorithm/`)

**Files:**
- Modify: `Tour/tour_web_application/algorithm/optimizer.py`
- Modify: `Tour/tour_web_application/algorithm/app.py`
- Test: `Tour/tour_web_application/algorithm/test_optimizer.py`

**Mục tiêu:** Cập nhật engine thuật toán của web application để sử dụng lớp `TourProblem` ma trận khoảng cách tốc độ cao và thuật toán `HybridABCSCSO` mới nhất. Đảm bảo web app chạy mượt mà, trả về kết quả tối ưu chỉ sau 1-2 giây cho người dùng.

**Step 1: Viết test cho API tối ưu hóa web**

Chỉnh sửa `Tour/tour_web_application/algorithm/test_optimizer.py`:
Kiểm tra endpoint `/api/optimize-tour` hoặc hàm `run_optimization` trả về lộ trình đầy đủ thuộc tính, không lỗi vượt ngân sách, và thời gian thực thi dưới 3.0s.

**Step 2: Chạy test kiểm tra hiện trạng**

Run: `.\.venv\Scripts\python.exe Tour/tour_web_application/algorithm/test_optimizer.py`

**Step 3: Cập nhật `optimizer.py` và `app.py`**

- Tích hợp `TourProblem` và `HybridABCSCSO` vào logic sinh tour du lịch.
- Lưu giữ nguyên vẹn cấu trúc JSON đầu ra cho giao diện frontend React (`tours_output.json`).

**Step 4: Chạy test xác thực**

Run: `.\.venv\Scripts\python.exe Tour/tour_web_application/algorithm/test_optimizer.py`
Expected: PASS

**Step 5: Commit thay đổi**

```bash
git add Tour/tour_web_application/algorithm/optimizer.py Tour/tour_web_application/algorithm/app.py
git commit -m "refactor(web): integrate vectorized TourProblem and Hybrid_ABC_SCSO engine into web API"
```

---

## 4 Định Hướng Nâng Cấp Chiến Lược (Strategic Roadmap)

### 1. Định Hướng Thuật Toán (Algorithmic Evolution)
- **Tự động cân bằng Khai phá / Khai thác (Adaptive Exploration-Exploitation)**: Thay vì tỷ lệ chuyển đổi cố định giữa ABC và SCSO, phát triển cơ chế thích nghi động dựa trên mức độ đa dạng quần thể (Population Diversity Metric): khi quần thể bị suy giảm đa dạng (dễ rơi vào cực trị địa phương), tăng cường bước nhảy Lévy flight của SCSO; khi đang hội tụ tốt, dùng cơ chế khai thác cục bộ của ong thợ ABC.
- **Tối ưu hóa Đa Mục Tiêu (Multi-Objective Optimization - MOO)**: Nâng cấp lên bài toán đa mục tiêu thực thụ (Pareto Front) tối ưu đồng thời 3 mục tiêu độc lập: (1) Cực tiểu hóa chi phí & quãng đường, (2) Cực đại hóa điểm đánh giá độ hấp dẫn (Rating/Popularity của POI), và (3) Cực tiểu hóa thời gian mệt mỏi/chờ đợi của du khách.

### 2. Định Hướng Bài Toán Thực Tế (Real-World Domain Enhancements)
- **Time-Dependent Travel Times**: Tích hợp biến thiên vận tốc theo thời gian thực (Giờ cao điểm kẹt xe tại TP.HCM từ 7h-9h và 17h-19h khiến vận tốc giảm xuống 10-15 km/h, ngoài giờ tăng lên 30-40 km/h).
- **Ràng buộc Du lịch Thông minh**: Thêm ràng buộc loại hình điểm đến (ví dụ: mỗi ngày phải có ít nhất 1 điểm ăn uống trưa lúc 11h30-13h30, không xếp 2 bảo tàng liên tiếp gây nhàm chán).

### 3. Định Hướng NCKH & Công Bố Quốc Tế (Publication & Benchmark Track)
- **Thực nghiệm toàn diện trên CEC Benchmark**: Chạy kiểm định thuật toán `Hybrid_ABC_SCSO` trên bộ hàm chuẩn CEC 2017 / CEC 2022 (30 dimensions, 30 runs, 300,000 FE) theo đúng **Kịch bản 1** trong cẩm nang để khẳng định sức mạnh toán học thuần túy.
- **Thực nghiệm Ứng dụng Thực tế Đa Vùng (Kịch bản 2 & 3)**: Đánh giá trên 4 bộ dữ liệu: Quận 1 TP.HCM (tập nhỏ), Lâm Đồng / Đà Lạt (tập vừa), Singapore (tập quốc tế), và Toàn quốc VN24K (tập quy mô lớn).
- **Chuẩn bị bản thảo bài báo hoàn chỉnh**: Sử dụng bảng kết quả tự động từ `pipeline/report_generator.py` để viết bài báo gửi tạp chí uy tín (Applied Soft Computing, Swarm and Evolutionary Computation, hoặc Expert Systems with Applications - Q1).

### 4. Định Hướng Kiến Trúc & Công Nghệ (Software Architecture & Production)
- **Clean Monorepo Architecture**: Tách mã nguồn thành 3 packages độc lập: `metaheuristics-core` (thư viện thuật toán chung có thể đóng gói PyPI), `tour-domain` (logic bài toán du lịch), và `tour-web` (Giao diện và API).
- **Caching & Precomputation Service**: Lưu sẵn ma trận khoảng cách của 63 tỉnh thành vào Redis/SQLite để nạp tức thì trong vòng vài mili-giây.
