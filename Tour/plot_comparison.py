import os
import sys
import pandas as pd
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding='utf-8')

def plot_dataset(suffix='Q1_TPHCM', title='Tour 3 ngày Quận 1, TP.HCM (275 POIs)', out_name='Vietnam_tour_comparison_chart_Q1_TPHCM.png'):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_dir = os.path.join(script_dir, 'data_converge_tour')
    
    if not os.path.exists(csv_dir):
        print(f"Thư mục chứa kết quả CSV không tồn tại: {csv_dir}")
        return

    colors = {
        'Hybrid_ABC_SCSO': '#FF6B6B',
        'Hybrid_ABC_PSO': '#d35400',
        'Hybrid_SCSO_PSO': '#8e44ad',
        'Hybrid_ABC_GA': "#021827",
        'Hybrid_SCSO_GA': '#c0392b',
        'Hybrid_PSO_GA': '#16a085',
        'ABC': '#5F27CD',
        'SCSO': "#1095AC",
        'PSO': "#C4B7F8",
        'GA': '#FFA07A',
    }
    
    linestyles = {
        'Hybrid_ABC_SCSO': '-',
        'Hybrid_ABC_PSO': (0, (3, 1, 1, 1)),
        'Hybrid_SCSO_PSO': '-.',
        'Hybrid_ABC_GA': '--',
        'Hybrid_SCSO_GA': ':',
        'Hybrid_PSO_GA': '-.',
        'ABC': '--',
        'SCSO': ':',
        'PSO': '-.',
        'GA': (0, (3, 1, 1, 1)),
    }

    # Tên hiển thị trên biểu đồ (key vẫn dùng để đọc file CSV)
    display_names = {
        'Hybrid_ABC_SCSO': 'BSCO',
    }

    print(f"\nĐang đọc dữ liệu từ các file CSV ({suffix})...")
    plt.figure(figsize=(12, 7))
    
    plotted_any = False
    for alg_name in colors.keys():
        file_path = os.path.join(csv_dir, f'{alg_name}_tour_result_{suffix}.csv')
        if os.path.exists(file_path):
            try:
                df = pd.read_csv(file_path)
                plt.plot(df['Iteration'], df['Best_Fitness'], 
                        label=display_names.get(alg_name, alg_name), linewidth=2,
                        color=colors[alg_name],
                        linestyle=linestyles[alg_name],
                        markevery=10)
                plotted_any = True
                print(f"   ✓ Đọc dữ liệu: {alg_name}_tour_result_{suffix}.csv")
            except Exception as e:
                print(f"   ✗ Lỗi khi đọc {file_path}: {e}")
        else:
            print(f"   ! Không tìm thấy: {alg_name}_tour_result_{suffix}.csv (bỏ qua)")

    if not plotted_any:
        print(f"Không vẽ được biểu đồ nào cho {suffix}.")
        return

    plt.xlabel('Iteration', fontsize=12, fontweight='bold')
    plt.ylabel('Best Fitness', fontsize=12, fontweight='bold')
    plt.title(f'So sánh hiệu năng các thuật toán - {title}\n', fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    img_dir = os.path.join(script_dir, 'images_converge_tour')
    os.makedirs(img_dir, exist_ok=True)
    chart_file = os.path.join(img_dir, out_name)
    plt.savefig(chart_file, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Đã lưu biểu đồ: {chart_file}")

def main():
    target_tag = None
    if len(sys.argv) > 1 and not sys.argv[1].startswith('-'):
        target_tag = sys.argv[1]
        
    if target_tag:
        title = f'Tour 3 ngày ({target_tag})'
        out_name = f'Vietnam_tour_comparison_chart_{target_tag}.png'
        if target_tag in ['vietnam_tour_final', 'Q1_TPHCM']:
            title = 'Tour 3 ngày Việt Nam (vietnam_tour_final.json - 275 POIs)'
            out_name = f'Vietnam_tour_comparison_chart_{target_tag}.png'
        plot_dataset(target_tag, title, out_name)
    else:
        # Mặc định vẽ cho vietnam_tour_final và Q1_TPHCM
        # plot_dataset('vietnam_tour_final', 'Tour 3 ngày Việt Nam (vietnam_tour_final.json - 275 POIs)', 'Vietnam_tour_comparison_chart_vietnam_tour_final.png')
        # plot_dataset('Q1_TPHCM', 'Tour 3 ngày Quận 1, TP.HCM (275 POIs)', 'Vietnam_tour_comparison_chart_Q1_TPHCM.png')
        plot_dataset('all_tourist_attractions', 'Tour 3 ngày Toàn quốc (1755 POIs)', 'Vietnam_tour_comparison_chart_all_tourist_attractions.png')

if __name__ == "__main__":
    main()
