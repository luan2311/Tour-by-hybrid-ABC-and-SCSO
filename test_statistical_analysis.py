"""
test_statistical_analysis.py
============================
Kiểm thử bộ công cụ thống kê statistical_analysis.py cho 4 kịch bản.
"""

import sys
import numpy as np
from statistical_analysis import (
    compute_descriptive_stats,
    holm_bonferroni_correction,
    calculate_vargha_delaney_a12,
    calculate_cliffs_delta,
    analyze_multiple_problems,
    analyze_single_instance,
    generate_compact_conference_table
)

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

def test_descriptive_and_effects():
    print("Testing descriptive stats and effect sizes...")
    np.random.seed(42)
    s1 = list(np.random.normal(10, 1, 30))
    s2 = list(np.random.normal(15, 1, 30))

    stats1 = compute_descriptive_stats(s1)
    assert 9.0 < stats1["mean"] < 11.0
    assert stats1["iqr"] > 0

    a12, mag_a12 = calculate_vargha_delaney_a12(s1, s2, problem_type="min")
    cliff, mag_cliff = calculate_cliffs_delta(s1, s2, problem_type="min")
    assert a12 > 0.9, f"Expected high A12 for better algorithm, got {a12}"
    assert cliff > 0.8, f"Expected high Cliff delta, got {cliff}"
    print(f"PASS: A12 = {a12:.4f} ({mag_a12}), Cliff's d = {cliff:.4f} ({mag_cliff})")

def test_single_instance_scenario():
    print("\nTesting Scenario 3: Single instance (Kruskal-Wallis -> Mann-Whitney -> Holm)...")
    np.random.seed(42)
    runs = {
        "Proposed_ABC_SCSO": list(np.random.normal(5.0, 0.5, 30)),
        "ABC": list(np.random.normal(8.0, 0.8, 30)),
        "SCSO": list(np.random.normal(7.5, 0.7, 30)),
        "GA": list(np.random.normal(12.0, 1.2, 30))
    }

    res = analyze_single_instance(
        runs_dict=runs,
        proposed_name="Proposed_ABC_SCSO",
        baseline_names=["ABC", "SCSO", "GA"],
        problem_type="min"
    )

    assert res["kruskal_wallis"]["significant"] == True
    print(f"Kruskal-Wallis: H = {res['kruskal_wallis']['H_statistic']:.2f}, p = {res['kruskal_wallis']['p_value']:.2e}")
    for pw in res["pairwise_mann_whitney_holm"]:
        print(f"  Proposed vs {pw['Baseline']}: p_raw = {pw['raw_p']:.2e}, p_adj = {pw['adjusted_p']:.2e}, A12 = {pw['A12']:.2f} ({pw['Verdict']})")
    print("PASS: Scenario 3 completed successfully!")

def test_multiple_problems_and_compact_table():
    print("\nTesting Scenario 1, 2, 4: Multiple problems (Friedman -> Wilcoxon -> Holm -> Compact Table)...")
    np.random.seed(42)
    data = {}
    for i in range(1, 6):
        prob_name = f"F{i}"
        data[prob_name] = {
            "Proposed": list(np.random.normal(10 * i, 1, 30)),
            "Baseline_A": list(np.random.normal(15 * i, 2, 30)),
            "Baseline_B": list(np.random.normal(18 * i, 2.5, 30))
        }

    analysis = analyze_multiple_problems(
        data_dict=data,
        proposed_name="Proposed",
        baseline_names=["Baseline_A", "Baseline_B"],
        problem_type="min"
    )

    print("Average Ranks:", analysis["average_ranks"])
    print("Friedman p-value:", analysis["friedman_test"]["p_value"])

    compact_tbl = generate_compact_conference_table(
        data_dict=data,
        proposed_name="Proposed",
        baseline_names=["Baseline_A", "Baseline_B"],
        problem_type="min"
    )
    print("\nGenerated Compact Conference Table:\n")
    print(compact_tbl)
    print("\nPASS: Scenario 1, 2, 4 completed successfully!")

if __name__ == "__main__":
    test_descriptive_and_effects()
    test_single_instance_scenario()
    test_multiple_problems_and_compact_table()
    print("\nALL STATISTICAL TESTS PASSED!")
