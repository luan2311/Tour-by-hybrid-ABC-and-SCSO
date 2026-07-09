import os
import pandas as pd
import matplotlib.pyplot as plt

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_dir = os.path.join(script_dir, 'data_converge_tour')
    
    if not os.path.exists(csv_dir):
        print(f"Thư mục chứa kết quả CSV không tồn tại: {csv_dir}")
        print("Hãy chạy 'tour_optimization_comparison.py' trước để tạo dữ liệu.")
        return

    # Danh sách các thuật toán và cấu hình biểu đồ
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
        'Hybrid_ABC_PSO': '-..',
        'Hybrid_SCSO_PSO': '-.',
        'Hybrid_ABC_GA': '--',
        'Hybrid_SCSO_GA': ':',
        'Hybrid_PSO_GA': '-.',
        'ABC': '--',
        'SCSO': ':',
        'PSO': '-.',
        'GA': (0, (3, 1, 1, 1)),
    }

    markers = {
        'Hybrid_ABC_SCSO': None,
        'Hybrid_ABC_PSO': None,
        'Hybrid_SCSO_PSO': None,
        'Hybrid_ABC_GA': None,
        'Hybrid_SCSO_GA': None,
        'Hybrid_PSO_GA': None,
        'ABC': None,
        'SCSO': None,
        'PSO': None,
        'GA': None,
    }

    print("Đang đọc dữ liệu từ các file CSV...")
    plt.figure(figsize=(12, 7))
    
    plotted_any = False
    for alg_name in colors.keys():
        file_path = os.path.join(csv_dir, f'{alg_name}_tour_result_Q1_TPHCM.csv')
        if os.path.exists(file_path):
            try:
                df = pd.read_csv(file_path)
                plt.plot(df['Iteration'], df['Best_Fitness'], 
                        label=alg_name, linewidth=2, 
                        color=colors[alg_name],
                        linestyle=linestyles[alg_name],
                        marker=markers.get(alg_name),
                        markevery=10)
                plotted_any = True
                print(f"   ✓ Đọc dữ liệu: {alg_name}_tour_result_Q1_TPHCM.csv")
            except Exception as e:
                print(f"   ✗ Lỗi khi đọc {file_path}: {e}")
        else:
            print(f"   ! Không tìm thấy: {alg_name}_tour_result_Q1_TPHCM.csv (bỏ qua)")

    if not plotted_any:
        print("Không vẽ được biểu đồ nào vì không tìm thấy file dữ liệu CSV hợp lệ.")
        return

    plt.xlabel('Iteration', fontsize=12, fontweight='bold')
    plt.ylabel('Best Fitness', fontsize=12, fontweight='bold')
    plt.title('So sánh hiệu năng với Tour 3 ngày Quận 1 TPHCM (276 POIs)\n',
             fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    # Lưu biểu đồ
    img_dir = os.path.join(script_dir, 'images_converge_tour')
    os.makedirs(img_dir, exist_ok=True)
    chart_file = os.path.join(img_dir, 'Vietnam_tour_comparison_chart_Q1_TPHCM.png')
    plt.savefig(chart_file, dpi=300, bbox_inches='tight')
    print(f"\nDa luu bieu do: {chart_file}")
    
    plt.show()

if __name__ == "__main__":
    main()
