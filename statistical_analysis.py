"""
statistical_analysis.py
=======================
Thư viện kiểm định thống kê phi tham số (Non-parametric Statistical Tests)
chuẩn Scopus / Quốc tế dành cho Metaheuristics và Tối ưu hóa.

Hỗ trợ đầy đủ 4 KỊCH BẢN THỰC NGHIỆM:
- Kịch bản 1: Benchmark functions (Friedman -> Wilcoxon -> Holm -> Effect Size + W/T/L)
- Kịch bản 2: Application trên nhiều instances (Friedman -> Wilcoxon -> Holm -> Effect Size)
- Kịch bản 3: Application trên 1 single instance (Kruskal-Wallis -> Mann-Whitney -> Holm -> A12/Cliff's delta)
- Kịch bản 4: Mẫu báo cáo tinh gọn cho hội thảo quốc tế giới hạn số trang (Compact Conference Table)
"""

import sys
import numpy as np
import scipy.stats as stats
import pandas as pd
from typing import Dict, List, Tuple, Any, Optional

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def compute_descriptive_stats(data: List[float]) -> Dict[str, float]:
    """
    Tính toán các chỉ số thống kê mô tả:
    Mean, Standard Deviation (Std), Median, và Interquartile Range (IQR = Q3 - Q1).
    """
    arr = np.array(data, dtype=float)
    q75, q25 = np.percentile(arr, [75, 25])
    return {
        "mean": float(np.mean(arr)),
        "std": float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0,
        "median": float(np.median(arr)),
        "iqr": float(q75 - q25),
        "min": float(np.min(arr)),
        "max": float(np.max(arr))
    }


def holm_bonferroni_correction(p_values: List[float], alpha: float = 0.05) -> List[Dict[str, Any]]:
    """
    Hiệu chỉnh Holm-Bonferroni (Step-down procedure) kiểm soát tỷ lệ lỗi loại 1 (FWER).
    :param p_values: Danh sách p-value thô từ các kiểm định từng cặp.
    :param alpha: Mức ý nghĩa ban đầu (thường là 0.05).
    :return: Danh sách kết quả chi tiết từng giả thuyết gồm rank, raw_p, adj_p, alpha_target, reject_null.
    """
    m = len(p_values)
    # Sắp xếp theo p-value tăng dần, giữ lại chỉ số gốc
    indexed_p = sorted(enumerate(p_values), key=lambda x: x[1])
    
    results = [None] * m
    running_max_p_adj = 0.0

    for rank, (original_idx, raw_p) in enumerate(indexed_p, start=1):
        target_alpha = alpha / (m - rank + 1)
        raw_adjusted_p = min(1.0, raw_p * (m - rank + 1))
        
        # Đảm bảo tính đơn điệu (monotonicity): p_adj không được nhỏ hơn p_adj của bước trước
        adjusted_p = max(running_max_p_adj, raw_adjusted_p)
        running_max_p_adj = adjusted_p

        reject = adjusted_p < alpha

        results[original_idx] = {
            "rank": rank,
            "raw_p": raw_p,
            "adjusted_p": adjusted_p,
            "target_alpha": target_alpha,
            "reject_null": reject
        }

    return results


def calculate_vargha_delaney_a12(sample1: List[float], sample2: List[float], problem_type: str = "min") -> Tuple[float, str]:
    """
    Đo lường kích thước hiệu ứng phi tham số Vargha-Delaney A12 (non-parametric effect size).
    Xác suất để một nghiệm chọn ngẫu nhiên từ sample1 tốt hơn một nghiệm từ sample2.
    
    Đối với bài toán Cực tiểu hóa (min):
    - A12 > 0.5: sample1 có giá trị nhỏ hơn (tốt hơn).
    - A12 = 0.5: tương đương nhau.
    - A12 < 0.5: sample1 có giá trị lớn hơn (kém hơn).
    """
    n1 = len(sample1)
    n2 = len(sample2)
    x = np.array(sample1, dtype=float)
    y = np.array(sample2, dtype=float)

    # Ma trận so sánh toàn bộ n1 x n2 cặp
    if problem_type.lower() == "min":
        # x tốt hơn y khi x < y (bài toán cực tiểu hóa)
        better = np.sum(x[:, None] < y[None, :])
        equal = np.sum(x[:, None] == y[None, :])
    else:
        # x tốt hơn y khi x > y (bài toán cực đại hóa)
        better = np.sum(x[:, None] > y[None, :])
        equal = np.sum(x[:, None] == y[None, :])

    a12 = float((better + 0.5 * equal) / (n1 * n2))

    # Diễn giải mức độ tác động theo thang đo chuẩn Vargha-Delaney
    dev = abs(a12 - 0.5)
    if dev < 0.06:
        magnitude = "Negligible"
    elif dev < 0.14:
        magnitude = "Small"
    elif dev < 0.21:
        magnitude = "Medium"
    else:
        magnitude = "Large"

    return float(a12), magnitude


def calculate_cliffs_delta(sample1: List[float], sample2: List[float], problem_type: str = "min") -> Tuple[float, str]:
    """
    Đo lường độ lớn hiệu ứng Cliff's Delta (d).
    Quan hệ: d = 2 * A12 - 1.
    Thang đo ngưỡng:
    - |d| < 0.147: Negligible
    - 0.147 <= |d| < 0.330: Small
    - 0.330 <= |d| < 0.474: Medium
    - |d| >= 0.474: Large
    """
    a12, _ = calculate_vargha_delaney_a12(sample1, sample2, problem_type)
    delta = 2.0 * a12 - 1.0

    abs_d = abs(delta)
    if abs_d < 0.147:
        magnitude = "Negligible"
    elif abs_d < 0.330:
        magnitude = "Small"
    elif abs_d < 0.474:
        magnitude = "Medium"
    else:
        magnitude = "Large"

    return float(delta), magnitude


def compute_average_ranks(matrix: pd.DataFrame, ascending: bool = True) -> pd.Series:
    """
    Tính hạng trung bình (Average Rank) của các thuật toán qua tất cả bài toán / instances.
    :param matrix: DataFrame có index là bài toán, columns là thuật toán.
    :param ascending: True nếu cực tiểu hóa (giá trị nhỏ hơn thì xếp hạng 1).
    """
    # Xếp hạng trên từng dòng (từng bài toán)
    ranks = matrix.rank(axis=1, ascending=ascending)
    return ranks.mean(axis=0).sort_values()


# =========================================================================
# KỊCH BẢN 1 & 2: Benchmark Functions hoặc Nhiều Instances Ứng Dụng
# =========================================================================

def analyze_multiple_problems(
    data_dict: Dict[str, Dict[str, List[float]]],
    proposed_name: str,
    baseline_names: List[str],
    problem_type: str = "min",
    alpha: float = 0.05
) -> Dict[str, Any]:
    """
    Phân tích thống kê toàn diện theo Ảnh 1 & Ảnh 2:
    - 30 runs độc lập, cùng FE
    - Mean, Std, Median trên từng bài toán
    - Friedman test qua tất cả các bài toán / instances
    - Wilcoxon signed-rank test (Proposed vs từng baseline)
    - Holm-Bonferroni correction
    - Effect size (A12 / Cliff's delta)
    - Tổng hợp Win / Tie / Loss (W/T/L)
    
    :param data_dict: {problem_name: {algorithm_name: [30 fitness values]}}
    """
    problems = list(data_dict.keys())
    all_algos = [proposed_name] + baseline_names

    # 1. Thống kê mô tả từng bài toán
    desc_table = []
    median_matrix = {algo: [] for algo in all_algos}
    mean_matrix = {algo: [] for algo in all_algos}

    for prob in problems:
        row_dict = {"Problem": prob}
        for algo in all_algos:
            vals = data_dict[prob][algo]
            stats_vals = compute_descriptive_stats(vals)
            row_dict[f"{algo}_Mean"] = stats_vals["mean"]
            row_dict[f"{algo}_Std"] = stats_vals["std"]
            row_dict[f"{algo}_Median"] = stats_vals["median"]
            median_matrix[algo].append(stats_vals["median"])
            mean_matrix[algo].append(stats_vals["mean"])
        desc_table.append(row_dict)

    df_desc = pd.DataFrame(desc_table)
    df_medians = pd.DataFrame(median_matrix, index=problems)

    # 2. Xếp hạng trung bình (Average Rank)
    avg_ranks = compute_average_ranks(df_medians, ascending=(problem_type == "min"))

    # 3. Friedman Test tổng thể
    # Cần ma trận kết quả (số bài toán >= 5, số thuật toán >= 3)
    algo_arrays = [df_medians[algo].values for algo in all_algos]
    try:
        friedman_stat, friedman_p = stats.friedmanchisquare(*algo_arrays)
    except Exception as e:
        friedman_stat, friedman_p = float("nan"), float("nan")

    # 4. Wilcoxon Signed-Rank Test (Proposed vs từng Baseline)
    pairwise_results = []
    raw_p_values = []
    
    for base in baseline_names:
        prop_vals = df_medians[proposed_name].values
        base_vals = df_medians[base].values
        
        diff = prop_vals - base_vals
        # Bỏ qua nếu hoàn toàn bằng nhau
        if np.all(diff == 0):
            w_stat, p_val = 0.0, 1.0
        else:
            try:
                # Wilcoxon signed-rank test trên các khối bài toán
                w_res = stats.wilcoxon(prop_vals, base_vals, zero_method="pratt")
                w_stat, p_val = float(w_res.statistic), float(w_res.pvalue)
            except Exception:
                w_stat, p_val = float("nan"), 1.0
        
        raw_p_values.append(p_val)
        pairwise_results.append({
            "Baseline": base,
            "W_statistic": w_stat,
            "raw_p": p_val
        })

    # 5. Holm Correction
    holm_res = holm_bonferroni_correction(raw_p_values, alpha=alpha)
    for i, res in enumerate(pairwise_results):
        res.update(holm_res[i])

    # 6. Tính toán Effect Size & Win/Tie/Loss
    wtl_summary = {}
    for i, base in enumerate(baseline_names):
        wins, ties, losses = 0, 0, 0
        a12_list = []
        cliff_list = []

        for prob in problems:
            s_prop = data_dict[prob][proposed_name]
            s_base = data_dict[prob][base]
            
            # Kiểm định cặp độc lập trên từng instance để xét W/T/L
            u_stat, p_inst = stats.mannwhitneyu(s_prop, s_base, alternative="two-sided")
            a12_val, _ = calculate_vargha_delaney_a12(s_prop, s_base, problem_type)
            cliff_val, _ = calculate_cliffs_delta(s_prop, s_base, problem_type)
            a12_list.append(a12_val)
            cliff_list.append(cliff_val)

            # Phán quyết Win / Tie / Loss
            if p_inst < alpha:
                if (problem_type == "min" and a12_val > 0.5) or (problem_type == "max" and a12_val > 0.5):
                    wins += 1
                else:
                    losses += 1
            else:
                ties += 1

        pairwise_results[i]["Win"] = wins
        pairwise_results[i]["Tie"] = ties
        pairwise_results[i]["Loss"] = losses
        pairwise_results[i]["W_T_L"] = f"{wins}/{ties}/{losses}"
        pairwise_results[i]["Mean_A12"] = float(np.mean(a12_list))
        pairwise_results[i]["Mean_Cliffs_Delta"] = float(np.mean(cliff_list))

    return {
        "descriptive_table": df_desc,
        "median_matrix": df_medians,
        "average_ranks": avg_ranks.to_dict(),
        "friedman_test": {
            "statistic": float(friedman_stat),
            "p_value": float(friedman_p),
            "significant": bool(friedman_p < alpha) if not np.isnan(friedman_p) else False
        },
        "pairwise_wilcoxon_holm": pairwise_results
    }


# =========================================================================
# KỊCH BẢN 3: Ứng dụng thực tế trên DUY NHẤT 1 Instance (Single Instance)
# =========================================================================

def analyze_single_instance(
    runs_dict: Dict[str, List[float]],
    proposed_name: str,
    baseline_names: List[str],
    problem_type: str = "min",
    alpha: float = 0.05
) -> Dict[str, Any]:
    """
    Phân tích thống kê theo Ảnh 3:
    Khi chỉ có 1 instance bài toán duy nhất:
    - 30 independent runs
    - Mean + Std + Median + IQR
    - Kruskal-Wallis test (so sánh tổng thể k nhóm độc lập)
    - Mann-Whitney U test (Proposed vs từng baseline)
    - Holm correction
    - Effect size: Vargha-Delaney A12 và Cliff's delta
    """
    all_algos = [proposed_name] + baseline_names
    
    # 1. Thống kê mô tả (Mean, Std, Median, IQR)
    desc_results = {}
    samples = []
    for algo in all_algos:
        data = runs_dict[algo]
        desc_results[algo] = compute_descriptive_stats(data)
        samples.append(data)

    # 2. Kruskal-Wallis Test (Omnibus non-parametric test)
    kw_stat, kw_p = stats.kruskal(*samples)

    # 3. Mann-Whitney U Test (Proposed vs từng baseline)
    prop_sample = runs_dict[proposed_name]
    pairwise = []
    raw_p_values = []

    for base in baseline_names:
        base_sample = runs_dict[base]
        # Mann-Whitney U test hai phía
        u_res = stats.mannwhitneyu(prop_sample, base_sample, alternative="two-sided")
        u_stat, p_val = float(u_res.statistic), float(u_res.pvalue)
        raw_p_values.append(p_val)

        a12, a12_mag = calculate_vargha_delaney_a12(prop_sample, base_sample, problem_type)
        cliff, cliff_mag = calculate_cliffs_delta(prop_sample, base_sample, problem_type)

        pairwise.append({
            "Baseline": base,
            "U_statistic": u_stat,
            "raw_p": p_val,
            "A12": a12,
            "A12_magnitude": a12_mag,
            "Cliffs_delta": cliff,
            "Cliffs_magnitude": cliff_mag
        })

    # 4. Holm Correction
    holm_res = holm_bonferroni_correction(raw_p_values, alpha=alpha)
    for i, res in enumerate(pairwise):
        res.update(holm_res[i])
        # Xác định trạng thái kết luận
        if res["reject_null"]:
            if (problem_type == "min" and res["A12"] > 0.5) or (problem_type == "max" and res["A12"] > 0.5):
                res["Verdict"] = "Proposed Significantly Superior (+)"
            else:
                res["Verdict"] = "Proposed Significantly Inferior (-)"
        else:
            res["Verdict"] = "Statistically Equivalent (=)"

    return {
        "descriptive_stats": desc_results,
        "kruskal_wallis": {
            "H_statistic": float(kw_stat),
            "p_value": float(kw_p),
            "significant": bool(kw_p < alpha)
        },
        "pairwise_mann_whitney_holm": pairwise
    }


# =========================================================================
# KỊCH BẢN 4: Mẫu Báo Cáo Tinh Gọn Cho Hội Thảo (Compact Table Generator)
# =========================================================================

def generate_compact_conference_table(
    data_dict: Dict[str, Dict[str, List[float]]],
    proposed_name: str,
    baseline_names: List[str],
    problem_type: str = "min",
    alpha: float = 0.05
) -> str:
    """
    Sinh bảng chuẩn cô đọng (Compact Design) theo Ảnh 4 cho bài báo hội thảo:
    - 30 runs, cùng FE
    - Cột: Problem / Instance | Mean ± Std cho từng thuật toán (kèm ký hiệu +/-/=)
    - Dòng cuối: Average Rank (Friedman)
    - Dòng cuối: Friedman p-value
    - Dòng cuối: Win / Tie / Loss (W/T/L)
    """
    analysis = analyze_multiple_problems(
        data_dict=data_dict,
        proposed_name=proposed_name,
        baseline_names=baseline_names,
        problem_type=problem_type,
        alpha=alpha
    )

    problems = list(data_dict.keys())
    all_algos = [proposed_name] + baseline_names
    avg_ranks = analysis["average_ranks"]
    pw_results = {r["Baseline"]: r for r in analysis["pairwise_wilcoxon_holm"]}

    # Xây dựng bảng Markdown
    headers = ["Problem / Instance", f"**{proposed_name} (Proposed)**"] + [f"{b}" for b in baseline_names]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |"
    ]

    for prob in problems:
        row = [prob]
        s_prop = data_dict[prob][proposed_name]
        p_mean = np.mean(s_prop)
        p_std = np.std(s_prop, ddof=1)
        row.append(f"{p_mean:.2e} ± {p_std:.2e}")

        for base in baseline_names:
            s_base = data_dict[prob][base]
            b_mean = np.mean(s_base)
            b_std = np.std(s_base, ddof=1)
            
            # Ký hiệu so sánh cặp trên từng instance
            _, p_mw = stats.mannwhitneyu(s_prop, s_base, alternative="two-sided")
            a12, _ = calculate_vargha_delaney_a12(s_prop, s_base, problem_type)
            
            if p_mw < alpha:
                sign = "(+)" if a12 > 0.5 else "(-)"
            else:
                sign = "(=)"

            row.append(f"{b_mean:.2e} ± {b_std:.2e} {sign}")

        lines.append("| " + " | ".join(row) + " |")

    # Thêm đường ngăn cách summary
    lines.append("| " + " | ".join(["==="] * len(headers)) + " |")

    # Hàng Average Rank
    rank_row = ["**Average Rank**"]
    for algo in all_algos:
        rank_row.append(f"**{avg_ranks[algo]:.2f}**")
    lines.append("| " + " | ".join(rank_row) + " |")

    # Hàng Friedman Test
    f_stat = analysis["friedman_test"]["statistic"]
    f_p = analysis["friedman_test"]["p_value"]
    lines.append(f"| **Friedman Test** | \\multicolumn{{{len(all_algos)}}}{{c}}{{Chi-square = {f_stat:.2f}, p-value = {f_p:.2e}}} |" if False else f"| **Friedman Test** | Statistic: {f_stat:.2f} (p = {f_p:.2e}) | " + " | ".join(["-"] * len(baseline_names)) + " |")

    # Hàng Win / Tie / Loss (W/T/L)
    wtl_row = ["**W / T / L (vs Proposed)**", "-"]
    for base in baseline_names:
        wtl_row.append(f"**{pw_results[base]['W_T_L']}**")
    lines.append("| " + " | ".join(wtl_row) + " |")

    return "\n".join(lines)
