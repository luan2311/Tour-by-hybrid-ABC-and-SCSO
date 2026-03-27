import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Danh sách hàm benchmark (khớp với combine_ABC_SCSO.py)
benchmark_names = [
    "sphere",
    "schwefel_2_22",
    "schwefel_2_21",
    "quartic_noise",
    "quartic_noise_simple",
    "ackley",
]

# Tên file kết quả sinh ra từ combine_ABC_SCSO.py
FILE_ABC = "ORIGINAL_ABC.csv"
FILE_SCSO = "ORIGINAL_SCSO.csv"
FILE_PA1 = "PA1_abc_scso.csv"
FILE_PA2 = "PA2_scso_abc.csv"
FILE_PA3 = "PA3_interleaved_abc.csv"
FILE_PA4 = "PA4_interleaved_scso.csv"
FILE_PA5 = "PA5_parallel_share.csv"
FILE_PA6 = "PA6_adaptive_rescue.csv"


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
        ("PA3 Interleave ABC", load_csv(FILE_PA3), "#9467bd", "-.") ,
        ("PA4 Interleave SCSO", load_csv(FILE_PA4), "#8c564b", "-.") ,
        ("PA5 Parallel Share", load_csv(FILE_PA5), "#e377c2", ":"),
        ("PA6 Adaptive Rescue", load_csv(FILE_PA6), "#bcbd22", "-."),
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

    plt.tight_layout()
    plt.legend(loc="upper right", fontsize=8, framealpha=0.9)
    plt.savefig("ABC_SCSO_all_methods.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    visualize()
