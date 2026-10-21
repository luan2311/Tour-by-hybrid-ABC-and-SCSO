"""
test_fe_evaluator.py
====================
Kiểm tra hoạt động của CentralizedEvaluator và ExperimentManager.
"""

import os
import sys
import shutil
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
from fe_evaluator import CentralizedEvaluator, BudgetExceededException, ExperimentManager

def sphere_function(x):
    return float(np.sum((x - 2.0) ** 2))

def dummy_ga(evaluator: CentralizedEvaluator, seed: int):
    """Mô phỏng GA thuần: N=10, 20 thế hệ, mỗi thế hệ đánh giá 10 con."""
    dim = 2
    # Khởi tạo: đánh giá 10 cá thể
    pop = [np.random.uniform(-5, 5, dim) for _ in range(10)]
    for ind in pop:
        evaluator.evaluate(ind)

    # 20 thế hệ
    for gen in range(20):
        # Mỗi thế hệ sinh 10 con và đánh giá
        for _ in range(10):
            child = pop[0] + np.random.normal(0, 0.1, dim)
            evaluator.evaluate(child)

def dummy_ga_hc(evaluator: CentralizedEvaluator, seed: int):
    """Mô phỏng GA + Hill Climbing: cùng ngân sách 210 FE."""
    dim = 2
    # Khởi tạo 10 cá thể
    pop = [np.random.uniform(-5, 5, dim) for _ in range(10)]
    for ind in pop:
        evaluator.evaluate(ind)

    # 16 thế hệ GA
    for gen in range(16):
        # 10 con/thế hệ
        for _ in range(10):
            child = pop[0] + np.random.normal(0, 0.1, dim)
            evaluator.evaluate(child)

        # Cứ sau 2 thế hệ gọi HC 1 lần: 5 láng giềng
        if (gen + 1) % 2 == 0:
            for _ in range(5):
                neighbor = pop[0] + np.random.normal(0, 0.05, dim)
                evaluator.evaluate(neighbor)

def test_single_run():
    print("Testing single run of GA (Target 210 FE)...")
    evaluator = CentralizedEvaluator(
        objective_func=sphere_function,
        max_fe=210,
        problem_type="min",
        algorithm_name="Pure_GA",
        problem_name="Sphere"
    )
    dummy_ga(evaluator, 42)
    summary = evaluator.get_summary()
    assert summary["actual_fe"] == 210, f"Expected 210 FE, got {summary['actual_fe']}"
    print(f"PASS: GA used exactly {summary['actual_fe']} FE.")

def test_budget_exceeded():
    print("Testing budget overrun protection...")
    evaluator = CentralizedEvaluator(
        objective_func=sphere_function,
        max_fe=15,
        problem_type="min"
    )
    try:
        dummy_ga(evaluator, 42)
        assert False, "Should have raised BudgetExceededException"
    except BudgetExceededException:
        print("PASS: Successfully caught BudgetExceededException.")

def test_experiment_manager_logging():
    test_out = "results/test_raw_runs"
    if os.path.exists(test_out):
        shutil.rmtree(test_out)

    print("Testing ExperimentManager 3 runs...")
    res = ExperimentManager.run_30_times(
        algorithm_callable=dummy_ga,
        objective_func=sphere_function,
        max_fe=210,
        algorithm_name="TestGA",
        problem_name="Sphere_Test",
        output_dir=test_out
    )
    assert len(res) == 30, f"Expected 30 runs, got {len(res)}"
    
    # Kiểm tra file log đã được ghi
    saved_files = os.listdir(os.path.join(test_out, "TestGA", "Sphere_Test"))
    assert len(saved_files) == 30, f"Expected 30 saved json files, got {len(saved_files)}"
    print(f"PASS: 30 JSON log files successfully saved in {test_out}!")
    
    shutil.rmtree(test_out)

if __name__ == "__main__":
    test_single_run()
    test_budget_exceeded()
    test_experiment_manager_logging()
    print("\nALL EVALUATOR TESTS PASSED!")
