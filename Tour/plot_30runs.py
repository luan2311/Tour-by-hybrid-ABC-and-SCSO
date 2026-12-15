import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')

def plot_30runs(tag: str = 'all_tourist_attractions'):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_dir = os.path.join(script_dir, 'data_converge_tour')
    csv_file = os.path.join(csv_dir, f'tour_30runs_results_{tag}.csv')
    
    if not os.path.exists(csv_file):
        print(f"File kết quả CSV không tồn tại: {csv_file}")
        print("Hãy chạy 'tour_optimization_30runs.py' trước để tạo dữ liệu.")
        return False

    print(f"Đọc dữ liệu từ {csv_file}...")
    try:
        df = pd.read_csv(csv_file)
    except Exception as e:
        print(f"Lỗi khi đọc file CSV: {e}")
        return False

    algorithm_names = list(df.columns)
    all_results = {alg: df[alg].dropna().tolist() for alg in algorithm_names}
    num_runs = len(next(iter(all_results.values())))
    print(f"Đã đọc dữ liệu {num_runs} lần chạy cho {len(algorithm_names)} thuật toán.")

    # Tên hiển thị trên biểu đồ (tên cột CSV giữ nguyên)
    display_names = {
        'Hybrid_ABC_SCSO': 'BSCO',
    }
    display_labels = [display_names.get(alg, alg) for alg in algorithm_names]

    print("\n📊 Đang vẽ biểu đồ thống kê 30 lần chạy (Boxplot & Mean ± Std)...")
    fig, axes = plt.subplots(1, 2, figsize=(18, 7.5))
    
    colors_list = [
        '#E74C3C', # Hybrid_ABC_SCSO (Đỏ nổi bật)
        '#E67E22', # Hybrid_ABC_PSO
        '#8E44AD', # Hybrid_SCSO_PSO
        '#2980B9', # Hybrid_ABC_GA
        '#C0392B', # Hybrid_SCSO_GA
        '#16A085', # Hybrid_PSO_GA
        '#9B59B6', # ABC
        '#27AE60', # SCSO
        '#1ABC9C', # PSO
        '#F39C12'  # GA
    ]
    
    # --- 1. Boxplot (Phân bố xác suất & ngoại lai) ---
    box_data = [all_results[alg] for alg in algorithm_names]
    
    bp = axes[0].boxplot(box_data, tick_labels=display_labels, patch_artist=True,
                         medianprops=dict(color='black', linewidth=2.2),
                         flierprops=dict(marker='o', markersize=5, markerfacecolor='gray', alpha=0.6))
    for patch, color in zip(bp['boxes'], colors_list[:len(algorithm_names)]):
        patch.set_facecolor(color)
        patch.set_alpha(0.75)
    
    axes[0].set_ylabel('Best Fitness (Hàm mục tiêu)', fontsize=12, fontweight='bold')
    axes[0].set_title(f'Phân bố Best Fitness qua {num_runs} lần chạy ({tag})',
                      fontsize=13, fontweight='bold')
    axes[0].grid(True, alpha=0.3, axis='y', linestyle='--')
    axes[0].tick_params(axis='x', rotation=35)
    
    # --- 2. Bar chart Mean ± Std ---
    means = [np.mean(all_results[alg]) for alg in algorithm_names]
    stds = [np.std(all_results[alg], ddof=0) for alg in algorithm_names]
    
    x_pos = np.arange(len(algorithm_names))
    bars = axes[1].bar(x_pos, means, yerr=stds, capsize=4,
                       color=colors_list[:len(algorithm_names)], alpha=0.85, edgecolor='black', linewidth=0.8)
    axes[1].set_xticks(x_pos)
    axes[1].set_xticklabels(display_labels, rotation=35, ha='right', fontsize=9.5)
    axes[1].set_ylabel('Best Fitness (Mean ± Std)', fontsize=12, fontweight='bold')
    axes[1].set_title(f'So sánh Giá trị Trung bình & Độ lệch chuẩn (Mean ± Std)',
                      fontsize=13, fontweight='bold')
    axes[1].grid(True, alpha=0.3, axis='y', linestyle='--')
    
    # Ghi giá trị số liệu trên mỗi cột
    for bar, m, s in zip(bars, means, stds):
        y_text = bar.get_height() + (s if not np.isnan(s) else 0)
        axes[1].text(bar.get_x() + bar.get_width() / 2.0, y_text + 0.02 * max(means),
                     f'{m:.1f}\n±{s:.1f}', ha='center', va='bottom', fontsize=8.5, fontweight='bold')
    
    # Điều chỉnh y limit để không bị chạm mép trên
    axes[1].set_ylim(0, max([m + s for m, s in zip(means, stds)]) * 1.15)
    
    plt.tight_layout()
    
    img_dir = os.path.join(script_dir, 'images_converge_tour')
    os.makedirs(img_dir, exist_ok=True)
    chart_file = os.path.join(img_dir, f'tour_30runs_boxplot_{tag}.png')
    plt.savefig(chart_file, dpi=300, bbox_inches='tight')
    print(f"✓ Đã lưu biểu đồ thành công: {chart_file}")
    if tag == 'vietnam_tour_final':
        chart_q1 = os.path.join(img_dir, 'tour_30runs_boxplot_Q1_TPHCM.png')
        plt.savefig(chart_q1, dpi=300, bbox_inches='tight')
        print(f"✓ Đã đồng bộ lưu biểu đồ: {chart_q1}")
    plt.close()
    
    return True

if __name__ == '__main__':
    tag = 'all_tourist_attractions'
    if len(sys.argv) > 1:
        tag = sys.argv[1]
    plot_30runs(tag)
