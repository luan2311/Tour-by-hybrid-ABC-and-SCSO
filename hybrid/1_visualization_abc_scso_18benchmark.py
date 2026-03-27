import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Danh sách hàm benchmark FINAL (khớp với combine_final.py)
benchmark_names = [
    "sphere",
    "schwefel_2_22",
    "schwefel_2_21",
    "max_absolute",
    "quartic_noise",
    "generalized_power",
    "weighted_sphere",
    "composite_quadratic",
    "quartic_noise_simple",
    "rastrigin",
    "rastrigin_modified",
    "ackley",
    "griewank",
    "schwefel_2_6_simple",
    "weierstrass",
    "michalewicz_modified",
    "multimodal",
    "branin"
]

# Tên file kết quả sinh ra từ combine_final.py
FILE_ABC = "data_csv_benchmark/ORIGINAL_ABC_final.csv"
FILE_SCSO = "data_csv_benchmark/ORIGINAL_SCSO_final.csv"
FILE_PA1 = "data_csv_benchmark/PA1_abc_scso_final.csv"
FILE_PA2 = "data_csv_benchmark/PA2_scso_abc_final.csv"
FILE_PA3 = "data_csv_benchmark/PA3_interleaved_abc_final.csv"
FILE_PA4 = "data_csv_benchmark/PA4_interleaved_scso_final.csv"
FILE_PA5 = "data_csv_benchmark/PA5_parallel_share_final.csv"
FILE_PA6 = "data_csv_benchmark/PA6_adaptive_rescue_final.csv"


def load_csv(path):
    try:
        return pd.read_csv(path)
    except FileNotFoundError:
        print(f"[WARN] Không tìm thấy file: {path}")
        return None


def safe_log10(series):
    return np.log10(series.where(series > 0))


def visualize():
    # Đọc toàn bộ file; nếu thiếu file thì bỏ qua đường tương ứng
    data_sources = [
        ("ABC", load_csv(FILE_ABC), "#1f77b4", "-"),
        ("SCSO", load_csv(FILE_SCSO), "#ff7f0e", "-"),
        ("PA1 ABC→SCSO", load_csv(FILE_PA1), "#2ca02c", "--"),
        ("PA2 SCSO→ABC", load_csv(FILE_PA2), "#d62728", "--"),
        ("PA3 Interleave ABC", load_csv(FILE_PA3), "#34085e", "-.") ,
        ("PA4 Interleave SCSO", load_csv(FILE_PA4), "#8c564b", "-.") ,
        ("PA5 Parallel Share", load_csv(FILE_PA5), "#26cfd5", "-"),
        ("PA6 Adaptive Rescue", load_csv(FILE_PA6), "#3d02e0", "-"),
    ]

    plt.figure(figsize=(24, 12))

    for i, func in enumerate(benchmark_names):
        ax = plt.subplot(3, 6, i + 1)
        for label, df, color, style in data_sources:
            if df is None:
                continue
            df_func = df[df["Function"] == func]
            if df_func.empty:
                continue
            ax.plot(
                df_func["Iteration"],
                safe_log10(df_func["Best_Fitness"]),
                label=label,
                color=color,
                linestyle=style,
                linewidth=1.5,
            )
        ax.set_title(func)
        ax.set_xlabel("Iteration")
        ax.set_ylabel("log10(Best Fitness)")
        ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.6)

    plt.tight_layout()
    plt.legend(loc="upper right", fontsize=8, framealpha=0.9)
    plt.savefig("images_benchmark/ABC_SCSO_all_methods_final.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    print("="*60)
    print("VISUALIZATION FINAL - Benchmark Functions FINAL")
    print("="*60)
    print("Các hàm đang được visualize:")
    for i, func in enumerate(benchmark_names, 1):
        print(f"  {i}. {func}")
    print("="*60)
    visualize()
