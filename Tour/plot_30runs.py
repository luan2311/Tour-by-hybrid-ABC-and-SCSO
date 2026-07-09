import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_file = os.path.join(script_dir, 'data_converge_tour', 'tour_30runs_results_VN24K.csv')
    
    if not os.path.exists(csv_file):
        print(f"File kết quả CSV không tồn tại: {csv_file}")
        print("Hãy chạy 'tour_optimization_30runs.py' trước để tạo dữ liệu.")
        return

    print(f"Đọc dữ liệu từ {csv_file}...")
    try:
        df = pd.read_csv(csv_file)
    except Exception as e:
        print(f"Lỗi khi đọc file CSV: {e}")
        return

    algorithm_names = list(df.columns)
    all_results = {alg: df[alg].tolist() for alg in algorithm_names}

    print("\n📊 Đang vẽ biểu đồ boxplot...")
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))
    
    # --- Boxplot ---
    box_data = [all_results[alg] for alg in algorithm_names]
    colors_list = [
        '#FF6B6B', # Hybrid_ABC_SCSO
        '#d35400', # Hybrid_ABC_PSO
        '#8e44ad', # Hybrid_SCSO_PSO
        '#2980b9', # Hybrid_ABC_GA
        '#c0392b', # Hybrid_SCSO_GA
        '#16a085', # Hybrid_PSO_GA
        '#5F27CD', # ABC
        '#10AC84', # SCSO
        '#4ECDC4', # PSO
        '#FFA07A'  # GA
    ]
    
    bp = axes[0].boxplot(box_data, labels=algorithm_names, patch_artist=True,
                         medianprops=dict(color='black', linewidth=2))
    for patch, color in zip(bp['boxes'], colors_list[:len(algorithm_names)]):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    
    axes[0].set_ylabel('Best Fitness', fontsize=12, fontweight='bold')
    axes[0].set_title(f'Boxplot: Phân phối Best Fitness',
                      fontsize=13, fontweight='bold')
    axes[0].grid(True, alpha=0.3, axis='y')
    axes[0].tick_params(axis='x', rotation=30)
    
    # --- Bar chart Mean ± Std ---
    means = [np.mean(all_results[alg]) for alg in algorithm_names]
    stds = [np.std(all_results[alg], ddof=0) for alg in algorithm_names]
    
    x_pos = np.arange(len(algorithm_names))
    bars = axes[1].bar(x_pos, means, yerr=stds, capsize=5,
                       color=colors_list[:len(algorithm_names)], alpha=0.8, edgecolor='black')
    axes[1].set_xticks(x_pos)
    axes[1].set_xticklabels(algorithm_names, rotation=30, ha='right')
    axes[1].set_ylabel('Best Fitness (Mean ± Std)', fontsize=12, fontweight='bold')
    axes[1].set_title(f'Mean ± Std',
                      fontsize=13, fontweight='bold')
    axes[1].grid(True, alpha=0.3, axis='y')
    
    # Ghi giá trị lên mỗi cột
    for bar, m, s in zip(bars, means, stds):
        axes[1].text(bar.get_x() + bar.get_width()/2., bar.get_height() + s + 0.5,
                     f'{m:.2f}\n±{s:.2f}', ha='center', va='bottom', fontsize=9,
                     fontweight='bold')
    
    plt.tight_layout()
    
    img_dir = os.path.join(script_dir, 'images_converge_tour')
    os.makedirs(img_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    chart_file = os.path.join(img_dir, f'tour_30runs_boxplot_{timestamp}.png')
    plt.savefig(chart_file, dpi=300, bbox_inches='tight')
    print(f"✓ Đã lưu biểu đồ: {chart_file}")
    
    plt.show()

if __name__ == "__main__":
    main()
