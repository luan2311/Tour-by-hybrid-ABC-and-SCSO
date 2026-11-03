import os
import re
import sys
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Đảm bảo in tiếng Việt trên console Windows không bị lỗi encoding
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# =============================================================================
# CẤU HÌNH ĐƯỜNG DẪN & THAM SỐ
# =============================================================================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "data_csv_benchmark")
IMAGE_DIR = os.path.join(BASE_DIR, "images_benchmark")
os.makedirs(IMAGE_DIR, exist_ok=True)

# Bạn có thể chỉ định cố định số chiều (vd: DIM = 30 hoặc DIM = 50)
# Nếu để DIM = None, script sẽ tự động quét và hiển thị tất cả các dim có sẵn trong data_csv_benchmark
DIM = None
DEFAULT_DIM = 30

# Danh sách hàm benchmark FINAL
benchmark_names = [
    "schwefel_2_21",
    "ackley",
    "generalized_power",
    "griewank",
    "schwefel_2_6_simple",
    "rastrigin_modified",
]


def load_csv(path):
    if os.path.exists(path):
        return pd.read_csv(path)
    # Hỗ trợ tìm kiếm file nếu tên không có chữ 'D' (vd: _30_final.csv thay vì _30D_final.csv)
    alt = path.replace("D_final.csv", "_final.csv")
    if os.path.exists(alt):
        return pd.read_csv(alt)
    alt2 = path.replace("_final.csv", "D_final.csv")
    if os.path.exists(alt2):
        return pd.read_csv(alt2)
    return None


def safe_log10(series):
    return np.log10(series.where(series > 0))


def find_available_dimensions():
    """Tự động tìm các số chiều (dim) đã có file CSV trong thư mục data_csv_benchmark"""
    if not os.path.exists(DATA_DIR):
        return []
    dims = set()
    for fname in os.listdir(DATA_DIR):
        m = re.search(r"_(\d+)D?_final\.csv$", fname, re.IGNORECASE)
        if m:
            dims.add(int(m.group(1)))
    return sorted(list(dims))


def visualize(dim):
    data_sources = [
        ("ABC", load_csv(os.path.join(DATA_DIR, f"ORIGINAL_ABC_{dim}D_final.csv")), "#1f77b4", "-."),
        ("SCSO", load_csv(os.path.join(DATA_DIR, f"ORIGINAL_SCSO_{dim}D_final.csv")), "#ff7f0e", "--"),
        # ("PA1 ABC→SCSO", load_csv(os.path.join(DATA_DIR, f"PA1_abc_scso_{dim}D_final.csv")), "#2ca02c", "-"),
        # ("PA2 SCSO→ABC", load_csv(os.path.join(DATA_DIR, f"PA2_scso_abc_{dim}D_final.csv")), "#d62728", "--"),
        # ("PA3 Interleave ABC", load_csv(os.path.join(DATA_DIR, f"PA3_interleaved_abc_{dim}D_final.csv")), "#4adf99", "-"),
        # ("PA4 Interleave SCSO", load_csv(os.path.join(DATA_DIR, f"PA4_interleaved_scso_{dim}D_final.csv")), "#8c564b", "-"),
        ("BSCO", load_csv(os.path.join(DATA_DIR, f"PA5_parallel_share_{dim}D_final.csv")), "#6c26d5", "-"),
        # ("PA6 Adaptive Rescue", load_csv(os.path.join(DATA_DIR, f"PA6_adaptive_rescue_{dim}D_final.csv")), "#cf17c3", ":"),
        # ("PA7 Dual-Phase", load_csv(os.path.join(DATA_DIR, f"PA7_adaptive_dual_phase_{dim}D_final.csv")), "#17becf", "-"),
        # ("PA8 Final Polish", load_csv(os.path.join(DATA_DIR, f"PA8_scso_abc_final_polish_{dim}D_final.csv")), "#00FF00", "-"),
    ]

    has_data = any(df is not None for _, df, _, _ in data_sources)
    if not has_data:
        print(f"[WARN] Không tìm thấy dữ liệu cho dim = {dim} tại {DATA_DIR}")
        return None

    fig = plt.figure(figsize=(18, 10))
    if hasattr(fig.canvas, "manager") and hasattr(fig.canvas.manager, "set_window_title"):
        fig.canvas.manager.set_window_title(f"Benchmark Final - Dim {dim}")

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
        ax.set_title(f"{func} (Dim={dim})")
        ax.set_xlabel("Iteration")
        ax.set_ylabel("log10(Best Fitness)")
        ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.6)
        ax.legend(loc="best", fontsize=7, framealpha=0.9)

    plt.tight_layout()
    img_name = f"ABC_SCSO_all_methods_{dim}D_final.png"
    img_path = os.path.join(IMAGE_DIR, img_name)
    plt.savefig(img_path, dpi=150)
    print(f"✓ Đã lưu ảnh vào: {img_path}")
    return fig


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Hiển thị và lưu biểu đồ benchmark")
    parser.add_argument("pos_dim", nargs="?", type=int, help="Số chiều (dim) dạng tham số trực tiếp")
    parser.add_argument("--dim", "-d", type=int, default=None, help="Số chiều (dim) cần visualize")
    args, _ = parser.parse_known_args()

    target_dims = []
    if args.dim is not None:
        target_dims = [args.dim]
    elif args.pos_dim is not None:
        target_dims = [args.pos_dim]
    elif DIM is not None:
        target_dims = [DIM]
    else:
        detected = find_available_dimensions()
        target_dims = detected if detected else [DEFAULT_DIM]

    print("=" * 60)
    print("VISUALIZATION FINAL - Benchmark Functions FINAL")
    print(f"Các số chiều (dimensions) được chọn: {target_dims}")
    print("Các hàm benchmark:")
    for i, func in enumerate(benchmark_names, 1):
        print(f"  {i}. {func}")
    print("=" * 60)

    figs = []
    for d in target_dims:
        print(f"\n--- Đang dựng biểu đồ cho Dim = {d} ---")
        fig = visualize(d)
        if fig is not None:
            figs.append(fig)

    if figs:
        print("\nHiển thị biểu đồ...")
        plt.show()
    else:
        print("\n[THÔNG BÁO] Không có dữ liệu để hiển thị biểu đồ.")
