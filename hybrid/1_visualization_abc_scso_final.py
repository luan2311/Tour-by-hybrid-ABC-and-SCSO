import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Danh sách hàm benchmark FINAL
benchmark_names = [
    "schwefel_2_21",
    "ackley",
    "generalized_power",
    "griewank",
    "schwefel_2_6_simple",
    "rastrigin_modified",
]

# Tên file kết quả sinh ra từ combine_final.py
FILE_ABC = "./data_csv_benchmark/ORIGINAL_ABC_30D_final.csv"
FILE_SCSO = "./data_csv_benchmark/ORIGINAL_SCSO_30D_final.csv"
# FILE_PA1 = "./data_csv_benchmark/PA1_abc_scso_final.csv"
# FILE_PA2 = "./data_csv_benchmark/PA2_scso_abc_final.csv"
# FILE_PA3 = "./data_csv_benchmark/PA3_interleaved_abc_final.csv"
# FILE_PA4 = "./data_csv_benchmark/PA4_interleaved_scso_final.csv"
FILE_PA5 = "./data_csv_benchmark/PA5_parallel_share_30D_final.csv"
# FILE_PA6 = "./data_csv_benchmark/PA6_adaptive_rescue_final.csv"
# FILE_PA7 = "./data_csv_benchmark/PA7_adaptive_dual_phase_final.csv"
# FILE_PA8 = "./data_csv_benchmark/PA8_scso_abc_final_polish_final.csv"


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
        ("ABC", load_csv(FILE_ABC), "#1f77b4", "-."),
        ("SCSO", load_csv(FILE_SCSO), "#ff7f0e", "--"),
        # ("PA1 ABC→SCSO", load_csv(FILE_PA1), "#2ca02c", "-"),
        # ("PA2 SCSO→ABC", load_csv(FILE_PA2), "#d62728", "--"),
        # ("PA3 Interleave ABC", load_csv(FILE_PA3), "#4adf99", "-") ,
        # ("PA4 Interleave SCSO", load_csv(FILE_PA4), "#8c564b", "-") ,
        ("ABC-SCSO", load_csv(FILE_PA5), "#6c26d5", "-"),
        # ("PA6 Adaptive Rescue", load_csv(FILE_PA6), "#cf17c3", ":"),
        # ("PA7 Dual-Phase", load_csv(FILE_PA7), "#17becf", "-"),
        # ("PA8 Final Polish", load_csv(FILE_PA8), "#00FF00", "-"),
    ]

    plt.figure(figsize=(18, 10))

    for i, func in enumerate(benchmark_names):
        ax = plt.subplot(2, 3, i + 1)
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
        ax.legend(loc="best", fontsize=7, framealpha=0.9)

    plt.tight_layout()
    plt.savefig("ABC_SCSO_all_methods_final.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    print("VISUALIZATION FINAL - Benchmark Functions FINAL")
    print("Các hàm đang được visualize:")
    for i, func in enumerate(benchmark_names, 1):
        print(f"  {i}. {func}")
    visualize()
