"""
fe_evaluator.py
===============
Module điều khiển ngân sách đánh giá (FE - Function Evaluations) tập trung,
quản lý hạt giống ngẫu nhiên (30 runs độc lập) và lưu trữ dữ liệu thô (raw logs).

Quy chuẩn nghiên cứu Metaheuristics cho Scopus / Quốc tế.
"""

import json
import os
import sys
import time
from typing import Callable, List, Dict, Any, Optional, Tuple
import numpy as np

# Đảm bảo console UTF-8 trên Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


class BudgetExceededException(Exception):
    """Ngoại lệ phát sinh khi thuật toán vượt quá ngân sách FE cho phép."""
    pass


class CentralizedEvaluator:
    """
    Bộ điều khiển đánh giá tập trung (Centralized Evaluator).
    Đảm bảo:
    1. Đếm chính xác từng lần gọi hàm mục tiêu f(x).
    2. Ngắt ngay lập tức khi đạt hoặc vượt ngưỡng max_fe.
    3. Ghi lại lịch sử hội tụ (convergence curve) theo từng mốc FE cố định.
    4. Tránh tình trạng thuật toán lai gian lận ngân sách qua local search.
    """

    def __init__(
        self,
        objective_func: Callable[[np.ndarray], float],
        max_fe: int,
        problem_type: str = "min",
        log_interval: Optional[int] = None,
        algorithm_name: str = "Algorithm",
        problem_name: str = "Problem",
        seed: Optional[int] = None
    ):
        """
        Khởi tạo bộ đánh giá.
        :param objective_func: Hàm mục tiêu f(x).
        :param max_fe: Ngân sách tối đa (FE_max).
        :param problem_type: 'min' (cực tiểu hóa) hoặc 'max' (cực đại hóa).
        :param log_interval: Khoảng cách FE giữa các lần ghi log hội tụ (mặc định max_fe // 100).
        :param algorithm_name: Tên thuật toán.
        :param problem_name: Tên bài toán / hàm benchmark / instance.
        :param seed: Hạt giống ngẫu nhiên của lần chạy này.
        """
        self.objective_func = objective_func
        self.max_fe = int(max_fe)
        self.problem_type = problem_type.lower()
        self.algorithm_name = algorithm_name
        self.problem_name = problem_name
        self.seed = seed

        self.log_interval = log_interval if log_interval else max(1, self.max_fe // 100)
        
        self.current_fe: int = 0
        self.best_fitness: float = float("inf") if self.problem_type == "min" else float("-inf")
        self.best_solution: Optional[np.ndarray] = None
        
        # Danh sách lưu lịch sử: [(fe, best_so_far_fitness), ...]
        self.convergence_history: List[Dict[str, Any]] = []
        self._last_logged_fe: int = 0
        self.start_time: float = time.time()
        self.end_time: Optional[float] = None

    def evaluate(self, x: np.ndarray) -> float:
        """
        Đánh giá 1 nghiệm x.
        Cộng đúng 1 FE. Nếu hết ngân sách, raise BudgetExceededException.
        """
        if self.current_fe >= self.max_fe:
            raise BudgetExceededException(
                f"Đã đạt giới hạn ngân sách FE tối đa: {self.max_fe} FE."
            )

        # Tính toán giá trị hàm mục tiêu
        val = float(self.objective_func(x))
        self.current_fe += 1

        # Cập nhật nghiệm tốt nhất tìm được cho đến nay (Best-so-far)
        is_improved = False
        if self.problem_type == "min":
            if val < self.best_fitness:
                self.best_fitness = val
                self.best_solution = np.copy(x)
                is_improved = True
        else:
            if val > self.best_fitness:
                self.best_fitness = val
                self.best_solution = np.copy(x)
                is_improved = True

        # Ghi log hội tụ định kỳ hoặc khi có bước tiến
        if (self.current_fe - self._last_logged_fe >= self.log_interval) or (self.current_fe == self.max_fe):
            self.convergence_history.append({
                "fe": self.current_fe,
                "best_fitness": self.best_fitness
            })
            self._last_logged_fe = self.current_fe

        return val

    def evaluate_population(self, population: List[np.ndarray]) -> List[float]:
        """
        Đánh giá một tập hợp cá thể (quần thể hoặc tập lân cận).
        Dừng ngay khi hết ngân sách.
        """
        fitnesses = []
        for ind in population:
            if self.current_fe >= self.max_fe:
                break
            fitnesses.append(self.evaluate(ind))
        return fitnesses

    def remaining_fe(self) -> int:
        """Số FE còn lại."""
        return max(0, self.max_fe - self.current_fe)

    def is_exhausted(self) -> bool:
        """Kiểm tra xem ngân sách FE đã cạn chưa."""
        return self.current_fe >= self.max_fe

    def finish_run(self):
        """Kết thúc lần chạy và chốt thời gian."""
        if self.end_time is None:
            self.end_time = time.time()
        # Đảm bảo điểm FE cuối cùng luôn được ghi nhận
        if not self.convergence_history or self.convergence_history[-1]["fe"] != self.current_fe:
            self.convergence_history.append({
                "fe": self.current_fe,
                "best_fitness": self.best_fitness
            })

    def get_summary(self) -> Dict[str, Any]:
        """Lấy tóm tắt kết quả chạy."""
        self.finish_run()
        elapsed = (self.end_time - self.start_time) if self.end_time else 0.0
        return {
            "algorithm": self.algorithm_name,
            "problem": self.problem_name,
            "seed": self.seed,
            "max_fe": self.max_fe,
            "actual_fe": self.current_fe,
            "best_fitness": self.best_fitness,
            "best_solution": self.best_solution.tolist() if self.best_solution is not None else None,
            "elapsed_seconds": elapsed,
            "convergence_points_count": len(self.convergence_history)
        }

    def save_raw_log(self, output_dir: str = "results/raw_runs") -> str:
        """
        Lưu dữ liệu thô của lần chạy vào file JSON.
        Đúng theo chỉ đạo của Thầy: "Giữ lại tất cả kết quả chạy, đừng chỉ xuất kết quả cuối cùng".
        """
        self.finish_run()
        target_dir = os.path.join(output_dir, self.algorithm_name, self.problem_name)
        os.makedirs(target_dir, exist_ok=True)
        filename = f"run_seed_{self.seed if self.seed is not None else 'default'}.json"
        filepath = os.path.join(target_dir, filename)

        data = {
            "metadata": {
                "algorithm": self.algorithm_name,
                "problem": self.problem_name,
                "seed": self.seed,
                "max_fe": self.max_fe,
                "actual_fe": self.current_fe,
                "problem_type": self.problem_type,
                "elapsed_seconds": (self.end_time - self.start_time) if self.end_time else 0.0,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
            },
            "final_result": {
                "best_fitness": self.best_fitness,
                "best_solution": self.best_solution.tolist() if self.best_solution is not None else None
            },
            "convergence_history": self.convergence_history
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return filepath


class ExperimentManager:
    """
    Quản lý thực nghiệm 30 runs độc lập với danh sách Seed chuẩn hóa.
    Đảm bảo nguyên tắc vàng:
    1 proposed vs k-1 baselines, N=30 runs, cùng ngân sách FE, cùng tập seed, cùng máy.
    """

    # Danh sách 30 hạt giống ngẫu nhiên chuẩn hóa (Deterministic Seeds)
    STANDARD_30_SEEDS = [
        42, 101, 2024, 777, 888, 1234, 5678, 9999, 1111, 3333,
        1412, 1995, 2000, 2005, 2010, 2015, 2020, 2025, 3141, 2718,
        4321, 8765, 9876, 5432, 6543, 7654, 8741, 9512, 3579, 1593
    ]

    @staticmethod
    def get_seeds(n_runs: int = 30) -> List[int]:
        """Lấy danh sách n_runs hạt giống chuẩn."""
        if n_runs <= len(ExperimentManager.STANDARD_30_SEEDS):
            return ExperimentManager.STANDARD_30_SEEDS[:n_runs]
        np.random.seed(42)
        return list(np.random.randint(1000, 999999, size=n_runs))

    @staticmethod
    def run_30_times(
        algorithm_callable: Callable[[CentralizedEvaluator, int], Any],
        objective_func: Callable[[np.ndarray], float],
        max_fe: int,
        algorithm_name: str,
        problem_name: str,
        problem_type: str = "min",
        output_dir: str = "results/raw_runs"
    ) -> List[Dict[str, Any]]:
        """
        Thực hiện chạy 30 lần độc lập cho một thuật toán trên một bài toán.
        :param algorithm_callable: Hàm nhận (evaluator, seed) và thực thi thuật toán.
        """
        seeds = ExperimentManager.get_seeds(30)
        results = []

        print(f"\n[BẮT ĐẦU 30 RUNS] Thuật toán: {algorithm_name} | Bài toán: {problem_name} | FE_max: {max_fe}")

        for run_idx, seed in enumerate(seeds, start=1):
            # Thiết lập seed toàn cục để tái tạo hoàn toàn
            np.random.seed(seed)
            evaluator = CentralizedEvaluator(
                objective_func=objective_func,
                max_fe=max_fe,
                problem_type=problem_type,
                algorithm_name=algorithm_name,
                problem_name=problem_name,
                seed=seed
            )

            try:
                algorithm_callable(evaluator, seed)
            except BudgetExceededException:
                pass  # Thuật toán chạm trần FE một cách tự nhiên và an toàn

            summary = evaluator.get_summary()
            evaluator.save_raw_log(output_dir)
            results.append(summary)

            print(f"  > Run {run_idx:02d}/30 (Seed: {seed:5d}) | Best Fitness: {summary['best_fitness']:.6e} | FE: {summary['actual_fe']}/{max_fe}")

        return results
