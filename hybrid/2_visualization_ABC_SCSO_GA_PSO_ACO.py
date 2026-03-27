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

# Tên file kết quả sinh ra từ các thuật toán
FILE_ABC = "ORIGINAL_ABC_final.csv"
FILE_SCSO = "ORIGINAL_SCSO_final.csv"
FILE_PA5 = "PA5_parallel_share_final.csv"
FILE_GA = "GA_final.csv"
FILE_PSO = "PSO_final.csv"
FILE_ACO = "ACO_final.csv"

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
        ("SCSO", load_csv(FILE_SCSO), "#ff7f0e", "--"),
        ("ABC-SCSO", load_csv(FILE_PA5), "#6c26d5", "-"),
        ("GA", load_csv(FILE_GA), "#ff00ff", "-"),
        ("PSO", load_csv(FILE_PSO), "#2ca02c", "-"),
        ("ACO", load_csv(FILE_ACO), "#d62728", "-"),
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
    plt.savefig("ABC_SCSO_GA_PSO_ACO_comparison_final.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    print("VISUALIZATION FINAL - Benchmark Functions FINAL")
    print("Các hàm đang được visualize:")
    for i, func in enumerate(benchmark_names, 1):
        print(f"  {i}. {func}")
    visualize()
