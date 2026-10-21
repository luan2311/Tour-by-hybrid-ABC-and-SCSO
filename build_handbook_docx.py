"""
build_handbook_docx.py
======================
Script tạo tài liệu Microsoft Word (.docx) toàn diện chuẩn mực học thuật:
"CẨM NANG TOÀN DIỆN: PHƯƠNG PHÁP NGHIÊN CỨU, LỰA CHỌN THUẬT TOÁN (STEP 0),
5 TIÊU CHÍ PHẢN BIỆN REVIEWER VÀ QUY TRÌNH THỰC NGHIỆM - KIỂM ĐỊNH THỐNG KÊ CHUẨN SCOPUS / QUỐC TẾ"

Bao gồm:
- 5 câu hỏi sống còn của Reviewer (Significance, Novelty, Methodology, Verifiability, Presentation)
- Toàn bộ Sổ tay STEP 0: Đánh giá và lựa chọn thuật toán lai (A-B & A-L), 3 tầng tiêu chí, 8 cổng quyết định, 3 bài diễn văn giải trình hội đồng
- Bản chất và quy tắc đếm FE công bằng (GA vs GA+HC)
- Thiết kế thực nghiệm N=30 runs, cùng seed, chính sách lưu raw logs
- 4 Kịch bản kiểm định thống kê theo 4 ảnh của Thầy
- Bộ công thức toán học và hướng dẫn sử dụng mã nguồn Python
"""

import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Bảng màu chuẩn mực (Academic Modern Palette)
COLOR_NAVY = RGBColor(0x1B, 0x36, 0x5D)      # Tiêu đề chính / Header bảng
HEX_NAVY = "1B365D"
COLOR_TEAL = RGBColor(0x00, 0x80, 0x80)      # Heading 2 / Nhấn mạnh
HEX_TEAL = "008080"
COLOR_CHARCOAL = RGBColor(0x22, 0x22, 0x22)  # Nội dung chính
HEX_CHARCOAL = "222222"
COLOR_SLATE = RGBColor(0x4A, 0x60, 0x7A)     # Subtitle / Ghi chú phụ
HEX_SLATE = "4A607A"
COLOR_ORANGE = RGBColor(0xD3, 0x54, 0x00)    # Warning / Lưu ý của thầy
HEX_ORANGE = "D35400"
HEX_LIGHT_ORANGE = "FEF9E7"
HEX_LIGHT_BLUE = "EBF5FB"
HEX_LIGHT_GRAY = "F8F9FA"
HEX_BORDER_GRAY = "D0D7DE"


def set_cell_shading(cell, color_hex: str):
    """Tô màu nền cho ô trong bảng."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=120, bottom=120, left=180, right=180):
    """Đặt lề trong (padding) cho ô (đơn vị: twips, 20 twips = 1 pt)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def set_cell_border_left_only(cell, color_hex="1B365D", size_eighth_pt=36):
    """Thiết lập viền dày bên trái (dùng cho Callout box)."""
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="none"/>'
        f'<w:left w:val="single" w:sz="{size_eighth_pt}" w:space="0" w:color="{color_hex}"/>'
        f'<w:bottom w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)


def set_table_borders(table, color_hex="D0D7DE"):
    """Thiết lập viền chuẩn tinh tế cho bảng."""
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:left w:val="none"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{color_hex}"/>'
        f'<w:right w:val="none"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color_hex}"/>'
        f'<w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_callout_box(doc, title: str, text: str, box_type: str = "warning"):
    """Thêm một hộp lưu ý nổi bật với viền màu bên trái."""
    border_color = HEX_ORANGE if box_type == "warning" else (HEX_NAVY if box_type == "important" else HEX_TEAL)
    bg_color = HEX_LIGHT_ORANGE if box_type == "warning" else (HEX_LIGHT_BLUE if box_type == "important" else HEX_LIGHT_GRAY)
    
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, bg_color)
    set_cell_border_left_only(cell, border_color, size_eighth_pt=36)
    set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    
    icon = "⚠️" if box_type == "warning" else ("📌" if box_type == "important" else "💡")
    r_title = p.add_run(f"{icon} {title}\n")
    r_title.bold = True
    r_title.font.name = "Segoe UI"
    r_title.font.size = Pt(10.5)
    r_title.font.color.rgb = RGBColor(0xD3, 0x54, 0x00) if box_type == "warning" else COLOR_NAVY
    
    r_text = p.add_run(text)
    r_text.font.name = "Segoe UI"
    r_text.font.size = Pt(9.5)
    r_text.font.color.rgb = COLOR_CHARCOAL
    
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def add_code_block(doc, code_str: str):
    """Thêm một khối mã nguồn định dạng chuẩn."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, "F4F6F8")
    set_cell_border_left_only(cell, "4A607A", size_eighth_pt=24)
    set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.1
    
    r = p.add_run(code_str)
    r.font.name = "Consolas"
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x1B, 0x2A, 0x47)
    
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def format_heading(doc, text: str, level: int):
    """Tạo đề mục với phong cách thống nhất."""
    h = doc.add_heading(level=level)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = "Segoe UI"
    r.bold = True
    
    if level == 1:
        h.paragraph_format.space_before = Pt(18)
        h.paragraph_format.space_after = Pt(6)
        r.font.size = Pt(14)
        r.font.color.rgb = COLOR_NAVY
    elif level == 2:
        h.paragraph_format.space_before = Pt(13)
        h.paragraph_format.space_after = Pt(4)
        r.font.size = Pt(12)
        r.font.color.rgb = COLOR_TEAL
    elif level == 3:
        h.paragraph_format.space_before = Pt(9)
        h.paragraph_format.space_after = Pt(3)
        r.font.size = Pt(10.5)
        r.font.color.rgb = COLOR_NAVY
    return h


def add_styled_paragraph(doc, text: str, bold_prefix: str = None, space_after: int = 4):
    """Thêm một đoạn văn với font Segoe UI chuẩn mực."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Segoe UI"
        r_pre.font.size = Pt(10)
        r_pre.bold = True
        r_pre.font.color.rgb = COLOR_CHARCOAL
        
    r_body = p.add_run(text)
    r_body.font.name = "Segoe UI"
    r_body.font.size = Pt(10)
    r_body.font.color.rgb = COLOR_CHARCOAL
    return p


def create_styled_table(doc, headers: list, data: list, col_widths: list = None):
    """Tạo bảng chuẩn học thuật với header màu navy, zebra striping và padding chuẩn."""
    rows = len(data) + 1
    cols = len(headers)
    tbl = doc.add_table(rows=rows, cols=cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)

    # Header
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        set_cell_shading(cell, HEX_NAVY)
        set_cell_margins(cell, 120, 120, 140, 140)
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Segoe UI"
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data
    for i, row in enumerate(data, start=1):
        bg = HEX_LIGHT_GRAY if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            set_cell_shading(cell, bg)
            set_cell_margins(cell, 80, 80, 120, 120)
            p = cell.paragraphs[0]
            r = p.add_run(str(val))
            r.font.name = "Segoe UI"
            r.font.size = Pt(9)
            r.font.color.rgb = COLOR_CHARCOAL
            if j == 0:
                r.bold = True

    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return tbl


def build_full_document(output_path: str):
    doc = docx.Document()
    
    # 1. Cấu hình lề trang tiêu chuẩn A4 (1 inch = 2.54 cm)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        
        # Header / Footer
        header = section.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("QUY CHUẨN PHƯƠNG PHÁP NGHIÊN CỨU & KIỂM ĐỊNH THỐNG KÊ (SCOPUS / QUỐC TẾ)")
        hrun.font.name = "Segoe UI"
        hrun.font.size = Pt(8.5)
        hrun.font.color.rgb = COLOR_SLATE

    # ==========================================
    # TIÊU ĐỀ TÀI LIỆU (TITLE BLOCK)
    # ==========================================
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(8)
    p_title.paragraph_format.space_after = Pt(4)
    r_inst = p_title.add_run("TRƯỜNG ĐẠI HỌC CÔNG THƯƠNG TP. HỒ CHÍ MINH (HUIT)\nKHOA CÔNG NGHỆ THÔNG TIN — NHÓM NGHIÊN CỨU TỐI ƯU HÓA\n\n")
    r_inst.font.name = "Segoe UI"
    r_inst.font.size = Pt(10.5)
    r_inst.bold = True
    r_inst.font.color.rgb = COLOR_SLATE

    r_main_title = p_title.add_run("CẨM NANG TOÀN DIỆN: PHƯƠNG PHÁP NGHIÊN CỨU, LỰA CHỌN THUẬT TOÁN (STEP 0), 5 TIÊU CHÍ REVIEWER VÀ QUY TRÌNH KIỂM ĐỊNH THỰC NGHIỆM CHUẨN SCOPUS\n")
    r_main_title.font.name = "Segoe UI"
    r_main_title.font.size = Pt(16.5)
    r_main_title.bold = True
    r_main_title.font.color.rgb = COLOR_NAVY

    r_sub = p_title.add_run("Hướng dẫn phương pháp luận nghiên cứu khoa học chuẩn mực cho bài báo Scopus Q1/Q2 và Hội nghị Quốc tế\n")
    r_sub.font.name = "Segoe UI"
    r_sub.font.size = Pt(11)
    r_sub.italic = True
    r_sub.font.color.rgb = COLOR_TEAL

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_after = Pt(14)
    r_meta = p_meta.add_run("Tài liệu dùng cho: Nghiên cứu sinh, Học viên Cao học, Sinh viên NCKH và Nhóm tác giả viết bài báo\nNguyên tắc cốt lõi: GIỮ một phương pháp vì BẰNG CHỨNG, không vì tên thuật toán mới hay phép ẩn dụ hấp dẫn!")
    r_meta.font.name = "Segoe UI"
    r_meta.font.size = Pt(9.5)
    r_meta.font.color.rgb = RGBColor(0x7F, 0x8C, 0x8D)

    # Đường kẻ phân cách
    p_div = doc.add_paragraph()
    p_div.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_div.paragraph_format.space_after = Pt(10)
    r_div = p_div.add_run("―" * 45)
    r_div.font.color.rgb = RGBColor(0xBD, 0xC3, 0xC7)

    # ==========================================
    # LỜI DẶN ĐẦU TIÊN TỪ THẦY HƯỚNG DẪN
    # ==========================================
    add_callout_box(
        doc,
        title="LỜI DẶN SỐNG CÒN TỪ THẦY HƯỚNG DẪN",
        text="1. Về lựa chọn thuật toán (STEP 0): Trước khi lao vào code, phải đánh giá trước xem các thuật toán có hợp lý và bổ trợ nhau không. Sau này Hội đồng hoặc Reviewer hỏi 'Tại sao chọn A và B chứ không chọn tổ hợp khác?', mình phải quăng bằng chứng thực nghiệm và cơ chế ra để chứng minh!\n"
             "2. Về 5 câu hỏi Reviewer: Khi viết bài báo, phải luôn tự đặt mình vào vị trí của Reviewer khó tính để tự chất vấn và trả lời 5 câu hỏi: Significance, Novelty, Methodology, Verifiability, Presentation.\n"
             "3. Về đánh giá thực nghiệm: 1 thuật toán của mình, (k - 1) thuật toán khác. Mỗi thuật toán chạy N = 30 lần độc lập. Cùng ngân sách tính toán (Same FE) và cùng tập hạt giống (Same Seeds). Chạy trên cùng một máy tính.\n"
             "4. Về lưu dữ liệu: Giữ lại toàn bộ kết quả chạy chi tiết (raw logs JSON/CSV). Đừng bao giờ cho máy chạy rồi chỉ in kết quả cuối cùng ra console, tới khi Reviewer bắt khôi phục hoặc vẽ lại đồ thị thì không thể làm được!",
        box_type="warning"
    )

    # =========================================================================
    # PHẦN 1: 5 CÂU HỎI SỐNG CÒN CỦA PEER-REVIEWER KHI THẨM ĐỊNH BÀI BÁO
    # =========================================================================
    format_heading(doc, "PHẦN 1: NĂM (05) CÂU HỎI SỐNG CÒN MÀ REVIEWER SẼ ĐẶT RA KHI XEM XÉT BÀI BÁO", level=1)
    
    add_styled_paragraph(
        doc,
        "Khi gửi bài báo đến các tạp chí thuộc danh mục Scopus/Web of Science (IEEE Transactions, Elsevier, Springer) hoặc các hội nghị quốc tế uy tín (GECCO, CEC, IEEE SMC), các phản biện khoa học (Reviewers) sẽ soi xét bản thảo thông qua 5 câu hỏi cốt tử sau. Nhóm tác giả bắt buộc phải tự chất vấn và chuẩn bị sẵn câu trả lời đầy đủ bằng chứng ngay trong bài báo:"
    )

    # Câu hỏi 1: Significance
    format_heading(doc, "Câu Hỏi 1: Significance – Nghiên Cứu Này Có Quan Trọng Không?", level=2)
    add_styled_paragraph(
        doc,
        "Ý nghĩa khoa học và thực tiễn: Bài toán bạn đang giải quyết có thực sự cấp thiết không, hay chỉ là một bài toán nhân tạo tầm thường? Nếu thuật toán của bạn tối ưu hơn được 2% hay 5%, điều đó có mang lại giá trị kinh tế, giảm thiểu chi phí vận hành hay cải thiện độ ổn định hệ thống trong thực tế không?",
        bold_prefix="Bản chất câu hỏi: "
    )
    add_styled_paragraph(
        doc,
        "• Trong phần Mở đầu (Introduction), chỉ rõ bài toán thực tế (ví dụ: Lập lịch Tour du lịch giúp giảm chi phí di chuyển, tăng trải nghiệm du khách, tối ưu hóa thời gian đón trả).\n"
        "• Không nói chung chung 'bài toán tối ưu rất quan trọng'. Hãy đưa ra con số cụ thể về thiệt hại nếu giải pháp không tối ưu (thời gian lãng phí, chi phí nhiên liệu, độ phức tạp NP-hard).\n"
        "• Khẳng định rõ ràng giá trị thặng dư mà nghiên cứu mang lại cho cộng đồng học thuật và ứng dụng thực tế.",
        bold_prefix="Cách trả lời và tự vệ trong bài báo: "
    )

    # Câu hỏi 2: Novelty
    format_heading(doc, "Câu Hỏi 2: Novelty – Nghiên Cứu Này Có Mới Không?", level=2)
    add_styled_paragraph(
        doc,
        "Tính mới mẻ thực chất: Đóng góp mới của bạn nằm ở đâu? Có phải chỉ đơn giản là ghép cơ học hai thuật toán có sẵn (A và B) rồi đặt một cái tên lai hấp dẫn, hay có sự sáng tạo đột phá về mặt cấu trúc toán tử, cơ chế trao đổi thông tin, chính sách phân bổ ngân sách tìm kiếm thích ứng?",
        bold_prefix="Bản chất câu hỏi: "
    )
    add_styled_paragraph(
        doc,
        "• Không nhận 'đặt tên một thuật toán lai mới' làm đóng góp khoa học chính. Reviewer Scopus rất ghét 'phép ẩn dụ mới' (novelty giả tạo).\n"
        "• Phải chứng minh tính mới nằm ở: (1) Toán tử lai thích ứng; (2) Cơ chế cân bằng khám phá (exploration) và khai thác (exploitation) dựa trên động thái quần thể; (3) Cách xử lý ràng buộc chuyên biệt cho bài toán.\n"
        "• Thực hiện thí nghiệm bóc tách thành phần (Ablation Study) để chứng minh mỗi cải tiến mới đều đóng góp giá trị đo đếm được.",
        bold_prefix="Cách trả lời và tự vệ trong bài báo: "
    )

    # Câu hỏi 3: Methodology
    format_heading(doc, "Câu Hỏi 3: Methodology – Nghiên Cứu Được Thực Hiện Đúng Không?", level=2)
    add_styled_paragraph(
        doc,
        "Phương pháp luận và tính đúng đắn khoa học: Thiết kế thí nghiệm có công bằng không? Có dùng cùng ngân sách FE không, hay thuật toán đề xuất chạy nhiều thế hệ và nhiều phép đánh giá hơn? Kiểm định thống kê có đúng không, hay dùng t-test/ANOVA trên dữ liệu phi chuẩn?",
        bold_prefix="Bản chất câu hỏi: "
    )
    add_styled_paragraph(
        doc,
        "• Tuân thủ tuyệt đối quy tắc chuẩn hóa Function Evaluations (FE), đếm đầy đủ mọi lần gọi hàm mục tiêu (khởi tạo, sinh con, local search, repair).\n"
        "• Sử dụng đúng bộ kiểm định phi tham số theo 4 kịch bản của Thầy: Friedman + Wilcoxon signed-rank + Holm cho nhiều bài toán/instances; Kruskal-Wallis + Mann-Whitney U + Holm cho 1 instance duy nhất.\n"
        "• Báo cáo đầy đủ kích thước hiệu ứng (Effect Size: Vargha-Delaney A12, Cliff's delta) để chứng minh mức độ vượt trội thực tế.",
        bold_prefix="Cách trả lời và tự vệ trong bài báo: "
    )

    # Câu hỏi 4: Verifiability
    format_heading(doc, "Câu Hỏi 4: Verifiability – Người Khác Có Thể Xác Minh và Tái Lập Không?", level=2)
    add_styled_paragraph(
        doc,
        "Tính tái lập (Reproducibility): Nếu một nhà nghiên cứu độc lập tải bài báo về, họ có thể cài đặt lại và đạt được kết quả giống như bạn công bố không? Mã nguồn, siêu tham số, tập hạt giống (seed) và bộ dữ liệu có được công khai minh bạch không?",
        bold_prefix="Bản chất câu hỏi: "
    )
    add_styled_paragraph(
        doc,
        "• Công bố danh sách 30 hạt giống ngẫu nhiên (Seeds) cố định dùng trong thực nghiệm.\n"
        "• Cung cấp bảng siêu tham số (Hyperparameters) chi tiết của tất cả các thuật toán so sánh, kèm phương pháp tinh chỉnh (Tuning protocol).\n"
        "• Lưu trữ toàn bộ dữ liệu thô (raw logs JSON/CSV) và chia sẻ link kho lưu trữ mã nguồn mở (GitHub / Zenodo với mã định danh DOI).",
        bold_prefix="Cách trả lời và tự vệ trong bài báo: "
    )

    # Câu hỏi 5: Presentation
    format_heading(doc, "Câu Hỏi 5: Presentation – Nghiên Cứu Được Trình Bày Tốt và Thuyết Phục Không?", level=2)
    add_styled_paragraph(
        doc,
        "Hình thức và chất lượng truyền tải: Bài viết có rõ ràng, mạch lạc, đúng văn phong học thuật không? Biểu đồ có sắc nét, bảng biểu có dễ đọc, các ký hiệu toán học có nhất quán từ đầu đến cuối không?",
        bold_prefix="Bản chất câu hỏi: "
    )
    add_styled_paragraph(
        doc,
        "• Đảm bảo thuật ngữ toán học thống nhất: x là nghiệm, f(x) là fitness, FE là số lần đánh giá hàm.\n"
        "• Biểu đồ hội tụ vector chất lượng cao (PDF/EPS/SVG), có dải phân tán độ lệch chuẩn (Std shading) hoặc Median IQR.\n"
        "• Bảng kết quả định dạng tinh gọn theo chuẩn hội thảo quốc tế (Compact Design), tích hợp đầy đủ Mean ± Std, Average Rank, p-value và ký hiệu W/T/L.",
        bold_prefix="Cách trả lời và tự vệ trong bài báo: "
    )

    # Bảng tổng kết 5 câu hỏi reviewer
    tbl_q_data = [
        ("Câu 1: Significance", "Bài toán có thực sự quan trọng và giải quyết được vấn đề thực tiễn?", "Introduction & Problem Formulation", "Nêu rõ bối cảnh ứng dụng, chi phí thiệt hại, và động lực nghiên cứu cụ thể."),
        ("Câu 2: Novelty", "Đóng góp mới nằm ở đâu, có cơ chế bổ trợ thật hay chỉ là ẩn dụ mới?", "Related Work & Proposed Method", "Phân tích cơ chế toán tử, chứng minh tính bổ trợ và làm thí nghiệm Ablation."),
        ("Câu 3: Methodology", "Phương pháp thực nghiệm có công bằng, chuẩn xác và đúng thống kê?", "Experimental Design & Results", "Chuẩn hóa cùng FE, chạy 30 seeds, dùng đúng kịch bản thống kê phi tham số."),
        ("Câu 4: Verifiability", "Nghiên cứu có thể tái lập độc lập được không?", "Experimental Setup & Data Availability", "Công khai hạt giống, lưu trữ raw logs JSON, chia sẻ link GitHub/Zenodo."),
        ("Câu 5: Presentation", "Hình thức bài báo, bảng biểu và văn phong có chuyên nghiệp?", "Toàn bộ bài viết & Figures/Tables", "Dùng bảng tích hợp Compact Table, đồ thị vector, văn phong khách quan.")
    ]
    create_styled_table(
        doc,
        headers=["Tiêu chí Reviewer", "Câu hỏi cốt lõi", "Vị trí trong bài báo", "Hành động chuẩn bị"],
        data=tbl_q_data
    )

    # =========================================================================
    # PHẦN 2: SỔ TAY STEP 0 — ĐÁNH GIÁ VÀ LỰA CHỌN PHƯƠNG PHÁP LAI
    # =========================================================================
    format_heading(doc, "PHẦN 2: SỔ TAY PHƯƠNG PHÁP NGHIÊN CỨU — STEP 0: ĐÁNH GIÁ VÀ LỰA CHỌN PHƯƠNG PHÁP LAI", level=1)
    
    add_styled_paragraph(
        doc,
        "Áp dụng cho: Phương án lai A–B (hai metaheuristics, ví dụ ABC + SCSO) hoặc phương án lai A–L (metaheuristic + local search, ví dụ ABC + Hill Climbing / 2-Opt). Quy trình ra quyết định dựa trên lý thuyết cơ chế tìm kiếm, thực nghiệm công bằng, tính bổ trợ và bằng chứng thống kê vững chắc."
    )

    add_callout_box(
        doc,
        title="CÂU HỎI TRUY VẤN CỦA HỘI ĐỒNG BẢO VỆ",
        text="'Tại sao các em chọn đúng hai thuật toán A–B này, hoặc vì sao chọn thuật toán A kết hợp với local search L, chứ không chọn một tổ hợp khác (ví dụ GA+PSO, ACO+Tabu)?'\n\n"
             "Tài liệu này yêu cầu nhóm nghiên cứu trả lời bằng BA TẦNG BẰNG CHỨNG:\n"
             "1. Tầng I: Sự phù hợp cơ chế với đặc điểm bài toán.\n"
             "2. Tầng II: Hiệu quả đóng góp riêng và tính bổ trợ giữa hai thành phần.\n"
             "3. Tầng III: Giá trị gia tăng thực sự sau khi tính công bằng ngân sách và chi phí.",
        box_type="warning"
    )

    format_heading(doc, "2.1. Ba tầng tiêu chí lựa chọn phương pháp", level=2)
    tbl_tiers_data = [
        ("Tầng I – Hợp lý", "Hai thành phần có cơ chế đủ rõ, hợp bài toán và ít trùng vai trò không?", "Update rule, độ phù hợp biểu diễn nghiệm, literature matrix, 3 giả thuyết H1-H3."),
        ("Tầng II – Có lợi", "Phương pháp lai có thực sự cải thiện so với từng thành phần độc lập và baseline mạnh không?", "Đồ thị hội tụ cùng FE, chất lượng nghiệm, chi phí thời gian, thí nghiệm ablation."),
        ("Tầng III – Đáng dùng", "Lợi ích có bền vững, tái lập và đủ lớn so với độ phức tạp thuật toán gia tăng không?", "Kiểm định trên tập xác nhận ngoài (held-out test), effect size A12/Cliff, độ ổn định qua seeds.")
    ]
    create_styled_table(doc, ["Tầng tiêu chí", "Câu hỏi kiểm chứng", "Bằng chứng bắt buộc"], tbl_tiers_data)

    format_heading(doc, "2.2. Sơ tuyển phương án và Sáu (06) câu hỏi sàng lọc", level=2)
    add_styled_paragraph(
        doc,
        "Trước khi bắt tay vào lập trình, nhóm phải tra cứu tài liệu công bố gốc của A, B/L, ít nhất 5–10 nghiên cứu gần với bài toán đang giải và các kết hợp tương tự đã công bố. Tuyệt đối không được khẳng định 'chưa ai lai cặp này' chỉ dựa trên một lượt tìm kiếm sơ sài trên Google."
    )
    add_styled_paragraph(
        doc,
        "☐ Câu hỏi 1: A và B/L có cấu trúc đầu vào, đầu ra và điều kiện ràng buộc tương thích hoặc có cách ghép minh bạch không?\n"
        "☐ Câu hỏi 2: Vai trò của từng thành phần có khác nhau ở mức hành vi tìm kiếm (Search Behavior), chứ không chỉ khác phép ẩn dụ (Metaphor)?\n"
        "☐ Câu hỏi 3: Có thể gọi riêng độc lập A và riêng B/L để làm ablation, đo mức đóng góp (contribution) và ngân sách không?\n"
        "☐ Câu hỏi 4: Có thể cài đặt đáng tin cậy dựa trên công thức/pseudocode gốc hoặc mã nguồn kiểm chứng được không?\n"
        "☐ Câu hỏi 5: Chi phí ghép thuật toán có tương xứng với tài nguyên, và có baseline đơn giản cạnh tranh không?\n"
        "☐ Câu hỏi 6: Bài toán và kịch bản thử nghiệm có đủ độ khó để thấy khác biệt, nhưng vẫn đo được chất lượng nghiệm chính xác không?",
        bold_prefix="Sáu câu hỏi sơ tuyển bắt buộc (Tick chọn): "
    )
    add_styled_paragraph(
        doc,
        "Nếu không mô tả được vai trò riêng của A và B/L, hoặc không thể triển khai độc lập để đối chứng, hãy TẠM DỪNG NGAY. Một cặp thuật toán có thể nghe rất hợp lý trên lý thuyết nhưng vẫn sẽ bị loại sau giai đoạn thử nghiệm pilot nếu không chứng minh được tính bổ trợ!",
        bold_prefix="Cổng sơ tuyển: "
    )

    format_heading(doc, "2.3. Ba (03) Giả thuyết bắt buộc phải viết trước khi chạy thực nghiệm", level=2)
    add_styled_paragraph(
        doc,
        "Mục tiêu là đưa ra giả thuyết có thể kiểm chứng được trước khi nhìn thấy số liệu. Không được mô tả sáo rỗng 'A giỏi exploration, B giỏi exploitation' nếu không có chỉ số đo lường cụ thể:"
    )
    add_styled_paragraph(
        doc,
        "1. Giả thuyết H1 (Component fit): Thuật toán A và B/L đều hoạt động hợp lý, không thất bại do lỗi biểu diễn nghiệm hay mã nguồn.\n"
        "2. Giả thuyết H2 (Incremental value): Phương pháp phối hợp cải thiện ít nhất một chỉ số chất lượng quan trọng so với thành phần tốt nhất, sau khi đã giữ công bằng ngân sách tính toán (Same FE).\n"
        "3. Giả thuyết H3 (Mechanistic complementarity): Phân tích log thực nghiệm chứng minh mỗi thành phần thực sự đóng góp ở ít nhất một loại instance hoặc một giai đoạn/điều kiện tìm kiếm, và tác dụng đó không phải do được cấp thêm ngân sách tính toán."
    )
    add_styled_paragraph(
        doc,
        "Nếu thành phần B hoặc Local Search L hiếm khi tạo ra cải thiện hữu ích, hoặc toàn bộ lợi ích đến từ hàm sửa nghiệm (repair) / tăng ngân sách FE, thì KHÔNG ĐỦ CƠ SỞ để khẳng định hai thành phần 'bổ trợ nhau'.",
        bold_prefix="Điều kiện bác bỏ giả thuyết: "
    )

    format_heading(doc, "2.4. Giao thức thực nghiệm riêng cho LAI HAI METAHEURISTIC (A–B)", level=2)
    add_styled_paragraph(
        doc,
        "Bộ đối chứng tối thiểu bắt buộc phải triển khai cho phương án lai A–B:"
    )
    tbl_ab_ctrl = [
        ("A độc lập", "A chạy độc lập với 100% ngân sách FE.", "Kiểm chứng A có đủ mạnh và cài đặt đúng không?"),
        ("B độc lập", "B chạy độc lập với 100% ngân sách FE.", "Kiểm chứng B có thực sự hữu ích độc lập không?"),
        ("AB-F (Fixed Hybrid)", "Thuật toán lai đề xuất với lịch trình phối hợp cố định.", "Kiểm chứng phương án lai có cải thiện chất lượng nghiệm không?"),
        ("AB-R (Random Hybrid)", "Trộn ngẫu nhiên các toán tử A/B nhưng cùng tỷ lệ hành động/FE.", "Kiểm chứng lợi ích đến từ sự phối hợp thiết kế hay chỉ do trộn ngẫu nhiên?"),
        ("AB-Abl (Ablation)", "Thuật toán lai bỏ pha/toán tử A (hoặc B), tái phân bổ ngân sách.", "Kiểm chứng mỗi thành phần có đóng góp độc lập hay không?"),
        ("SOTA Baseline", "Baseline kinh điển mạnh và/hoặc SOTA phù hợp bài toán.", "Đánh giá chất lượng thuật toán ngoài phạm vi nội bộ cặp A-B.")
    ]
    create_styled_table(doc, ["Mã cấu hình", "Thiết lập đối chứng", "Câu hỏi giải đáp"], tbl_ab_ctrl)

    add_styled_paragraph(
        doc,
        "Công thức đo lợi ích của Hybrid (Gain_AB): Với hàm mục tiêu cực tiểu hóa, gọi J_A, J_B, J_AB là trung vị (Median) trên cùng tập instance và cùng ngân sách FE:\n"
        "    Gain_AB (%) = 100 × [min(J_A, J_B) - J_AB] / max(|min(J_A, J_B)|, τ)\n"
        "với τ > 0 là hằng số chống chia cho 0. Nếu mẫu số gần 0, ưu tiên tính chênh lệch tuyệt đối."
    )

    format_heading(doc, "2.5. Giao thức thực nghiệm riêng cho METAHEURISTIC + LOCAL SEARCH (A–L)", level=2)
    add_styled_paragraph(
        doc,
        "Khi chọn kết hợp với Local Search L, nhóm bắt buộc phải mô tả tường minh 6 thuộc tính: (1) Neighborhood / loại move (swap, insert, 2-opt); (2) Điều kiện kích hoạt L (mỗi k bước, khi trì trệ); (3) Lựa chọn điểm bắt đầu (best-only, top-k); (4) Chiến lược duyệt (first improvement, best improvement); (5) Quy tắc chấp nhận; (6) Ngân sách tối đa cho mỗi lượt gọi L."
    )
    tbl_al_ctrl = [
        ("A độc lập", "Metaheuristic A độc lập chạy 100% FE.", "A có đủ năng lực khám phá không?"),
        ("L-MS", "Multi-start Local Search chạy độc lập cùng ngân sách.", "Local Search mạnh đến đâu nếu đứng một mình?"),
        ("A + L", "Thuật toán lai A-L với chính sách gọi L đề xuất.", "L cải thiện chất lượng nghiệm của A bao nhiêu?"),
        ("A + R", "A kết hợp với biến đổi ngẫu nhiên (Random Perturbation) cùng FE.", "Local Search L có tốt hơn việc chỉ thêm tìm kiếm ngẫu nhiên không?"),
        ("A + L-lite", "A + L nhưng giảm số bước hoặc tần suất gọi L.", "Lợi ích của L có ngưỡng bão hòa hay không?"),
        ("SOTA Baseline", "Thuật toán chuyên ngành hoặc local search đơn giản cạnh tranh.", "Xác định giá trị thực của phương pháp so với các giải pháp khác.")
    ]
    create_styled_table(doc, ["Mã cấu hình", "Thiết lập đối chứng", "Câu hỏi kiểm chứng"], tbl_al_ctrl)

    format_heading(doc, "2.6. Tám (08) Cổng quyết định (Gates G0 – G7) và Bốn Quyết định vận hành", level=2)
    tbl_gates = [
        ("G0. Nguồn & logic", "Bài báo/mã nguồn gốc xác thực; quy tắc cập nhật rõ ràng, có tài liệu đối chiếu.", "TẠM DỪNG: Bổ sung tài liệu hoặc thay thuật toán."),
        ("G1. Correctness", "Không vi phạm feasibility, bounds; kiểm tra trên toy benchmark chạy đúng.", "KHÔNG CHỌN: Sửa lỗi mã nguồn trước khi tiếp tục."),
        ("G2. Fairness", "Cùng instance, cùng hạt giống seed, cùng ngân sách FE; log tài nguyên đầy đủ.", "KẾT QUẢ KHÔNG HỢP LỆ: Chạy lại thực nghiệm."),
        ("G3. Quality", "Mức cải thiện trung vị ≥ 5% so với thành phần tốt nhất trên ≥ 60% instances test.", "Phân tích lại giá trị đóng góp hoặc điều chỉnh cơ chế."),
        ("G4. Contribution", "A–B: hai toán tử đóng góp đo đếm được; A–L: A+L > A+R (random) và gain-per-cost > 0.", "Loại thành phần không có tác dụng hoặc đổi chính sách."),
        ("G5. Efficiency", "Thời gian chạy ≤ 1.5× thành phần tốt nhất nếu chất lượng chỉ cải thiện 5–10%.", "Tối ưu overhead, giảm cường độ LS, hoặc đổi thuật toán."),
        ("G6. Robustness", "Không thất bại nghiêm trọng trên > 20% instances; không suy giảm chất lượng > 10%.", "Kiểm tra hiện tượng overfitting bài toán."),
        ("G7. Defensibility", "Có bản giải trình 1 trang vững chắc trước hội đồng, chỉ rõ điểm mới và giới hạn.", "Chưa đủ cơ sở để viết phần đóng góp của bài báo.")
    ]
    create_styled_table(doc, ["Cổng quyết định", "Điều kiện ĐẠT (PASS)", "Hành động khi KHÔNG ĐẠT"], tbl_gates)

    add_styled_paragraph(
        doc,
        "Dựa trên kết quả đánh giá 8 cổng, nhóm đưa ra 1 trong 4 quyết định vận hành chính thức:\n"
        "1. QUYẾT ĐỊNH [GIỮ]: Đạt G0, G1, G2, G7; G3, G4 có bằng chứng đầy đủ; G5, G6 chấp nhận được. Chốt phương án lai A-B/A-L và tiến hành nghiên cứu sâu ở STEP 1.\n"
        "2. QUYẾT ĐỊNH [ĐIỀU CHỈNH]: Các cổng bắt buộc đạt, nhưng chất lượng hoặc chi phí chưa đạt kỳ vọng. Điều chỉnh lịch trình, tần suất gọi, hoặc biểu diễn nghiệm rồi pilot lại.\n"
        "3. QUYẾT ĐỊNH [LOẠI / THAY]: Sai bản chất cơ chế không sửa được, hoặc sau khi điều chỉnh vẫn kém baseline, chi phí quá cao. Giữ nguyên benchmark, tìm thuật toán khác.\n"
        "4. QUYẾT ĐỊNH [CHƯA ĐỦ BẰNG CHỨNG]: Dữ liệu thử nghiệm quá ít, 10 seeds pilot chưa đủ kết luận. Hoàn thiện thực nghiệm xác nhận trước khi đưa ra kết luận."
    )

    format_heading(doc, "2.7. Ba (03) Mẫu giải trình đanh thép trước Hội đồng bảo vệ", level=2)
    
    add_callout_box(
        doc,
        title="MẪU 1 — GIẢI TRÌNH KHI CHỌN LAI HAI METAHEURISTIC A–B",
        text="\"Kính thưa Hội đồng, chúng tôi không chọn cặp lai A–B chỉ dựa trên năm công bố hay phép ẩn dụ mới lạ. Về mặt cơ chế, thuật toán A đặc biệt phù hợp với [đặc tính cấu trúc 1 của bài toán] nhờ toán tử [toán tử của A]; trong khi đó thuật toán B bổ sung khả năng [đặc tính 2] nhờ toán tử [toán tử của B].\n\n"
             "Chúng tôi đã kiểm chứng thực nghiệm nghiêm ngặt trên cùng một bộ instances, cùng tập hạt giống ngẫu nhiên và cùng ngân sách FE cố định, đối chứng trực tiếp với A độc lập, B độc lập, phép lai ngẫu nhiên (Random Hybrid) và baseline SOTA. Kết quả xác nhận phương án lai AB cải thiện trung vị [chỉ số fitness] đạt [X]% so với thành phần tốt nhất. Phân tích bóc tách (Ablation Study) chứng minh thành phần A đóng góp [Y]% và B đóng góp [Z]% vào chất lượng nghiệm cuối cùng. Vì vậy, việc kết hợp có đầy đủ cơ sở khoa học cả về lý thuyết lẫn thực nghiệm.\"",
        box_type="important"
    )

    add_callout_box(
        doc,
        title="MẪU 2 — GIẢI TRÌNH KHI CHỌN LAI METAHEURISTIC VÀ LOCAL SEARCH A–L",
        text="\"Kính thưa Hội đồng, chúng tôi chọn metaheuristic A vì có khả năng thám sát toàn cục xuất sắc, nhưng qua phân tích đường cong hội tụ, thuật toán gặp hiện tượng trì trệ (stagnation) ở giai đoạn cuối tại [dạng cấu trúc nghiệm cục bộ]. Local search L sử dụng cấu trúc lân cận [swap/2-opt/insert] tác động trực tiếp vào đặc điểm này.\n\n"
             "So với A độc lập và A kết hợp với tìm kiếm ngẫu nhiên (A + Random) dưới cùng ngân sách FE, phương án lai A–L cải thiện chất lượng nghiệm đạt [X]% và tỷ lệ tìm thấy nghiệm tối ưu tăng [Y]%. Cụ thể, Local Search L chỉ tiêu tốn [Z]% tổng ngân sách FE nhưng đóng góp vào [W]% số lần tạo ra nghiệm kỷ lục mới (best-so-far). Do đó, sự hiện diện của L không phải là tăng số lần đánh giá một cách cơ học mà thực sự tạo ra giá trị gia tăng đo đếm được.\"",
        box_type="important"
    )

    add_callout_box(
        doc,
        title="MẪU 3 — GIẢI TRÌNH KHI KẾT QUẢ PILOT CHƯA ĐẠT KỲ VỌNG (TÍNH TRUNG THỰC KHOA HỌC)",
        text="\"Kính thưa Hội đồng, kết quả thử nghiệm pilot ban đầu cho thấy phương án lai này hiện chưa tạo ra lợi ích vượt trội có ý nghĩa thống kê so với thành phần độc lập sau khi đã kiểm soát công bằng ngân sách FE. Nhóm nghiên cứu kiên quyết không giữ phương án này chỉ vì tính mới của tên gọi.\n\n"
             "Kế hoạch của nhóm là điều chỉnh lại biểu diễn nghiệm và tần suất kích hoạt, sau đó chạy lại giao thức kiểm định độc lập. Quyết định dũng cảm này loại bỏ hoàn toàn nguy cơ công bố một giải thuật lai thiếu cơ sở thực nghiệm và đảm bảo tính trung thực khoa học cao nhất của đề tài.\"",
        box_type="warning"
    )

    format_heading(doc, "2.8. Sáu (06) Câu hỏi phản biện khó của Hội đồng và số liệu cần chuẩn bị", level=2)
    tbl_diff_q = [
        ("Vì sao không chọn thuật toán C thay vì B hoặc L?", "Bảng so sánh cơ chế ít nhất 3 phương án sơ tuyển, số liệu pilot hoặc lý do loại trừ kỹ thuật rõ ràng."),
        ("Hai thành phần bổ trợ thật hay cùng làm một việc?", "Bảng vai trò toán tử (Operator Roles) và log số lần cải thiện nghiệm phân chia theo từng thành phần."),
        ("Có phải thuật toán đề xuất thắng chỉ vì chạy lâu hơn?", "Biểu đồ so sánh tại cùng ngân sách FE (Equal FE), cùng thời gian thực (Equal Time) và log tài nguyên."),
        ("Đóng góp mới nằm ở đâu nếu A và B/L đều đã có sẵn?", "Chứng minh điểm mới ở cơ chế phối hợp thích ứng, xử lý ràng buộc đặc thù hoặc phân bổ ngân sách tối ưu."),
        ("Nếu bỏ thành phần B hoặc L đi thì kết quả thế nào?", "Bảng số liệu thí nghiệm bóc tách (Ablation Study) khi tắt một thành phần và tái phân bổ ngân sách."),
        ("Nếu chạy trên tập dữ liệu khác thì thuật toán có còn tốt?", "Kết quả kiểm định trên tập dữ liệu kiểm tra độc lập (Held-out instances) và báo cáo trung thực các trường hợp thất bại.")
    ]
    create_styled_table(doc, ["Câu hỏi phản biện hóc búa", "Minh chứng & Số liệu bắt buộc phải có"], tbl_diff_q)

    # =========================================================================
    # PHẦN 3: NGUYÊN TẮC ĐÁNH GIÁ CÔNG BẰNG BẰNG FE
    # =========================================================================
    format_heading(doc, "PHẦN 3: NGUYÊN TẮC ĐÁNH GIÁ CÔNG BẰNG BẰNG FE (FUNCTION EVALUATIONS)", level=1)
    
    format_heading(doc, "3.1. Bản chất của FE và vì sao bắt buộc dùng FE", level=2)
    add_styled_paragraph(
        doc,
        "FE (Function Evaluations / Fitness Evaluations) là tổng số lần thuật toán thực sự gọi hàm đánh giá mục tiêu f(x). Bất cứ khi nào một cấu trúc nghiệm mới được sinh ra và cần tính giá trị thích nghi, bộ đếm FE bắt buộc phải tăng thêm 1.",
        bold_prefix="Định nghĩa cốt lõi: "
    )
    add_styled_paragraph(
        doc,
        "Thước đo số thế hệ (Iterations) hoàn toàn thiên vị khi so sánh thuật toán lai với thuật toán thuần. Thời gian CPU phụ thuộc ngôn ngữ và cấu hình máy. Do đó, FE là thước đo khách quan, độc lập và duy nhất được chấp nhận trong các tạp chí Scopus Q1/Q2 để chuẩn hóa ngân sách tìm kiếm."
    )

    format_heading(doc, "3.2. Bảng quy tắc đếm FE chuẩn xác tuyệt đối", level=2)
    tbl_fe_rules = [
        ("Tạo N nghiệm khởi tạo ban đầu và tính fitness", "+N FE", "Bắt buộc đếm, tuyệt đối không được bỏ quên."),
        ("Chọn lọc cha mẹ / Lai ghép / Đột biến (chưa tính f)", "+0 FE", "Thao tác trên cấu trúc nghiệm, chưa gọi hàm mục tiêu."),
        ("Đánh giá λ cá thể con mới sinh ra", "+λ FE", "Mỗi cá thể con được đánh giá cộng đúng 1 FE."),
        ("Giữ lại cá thể ưu tú (Elitism) đã có điểm", "+0 FE", "Tái sử dụng điểm của nghiệm cũ từ thế hệ trước."),
        ("Hill Climbing / Local Search đánh giá k lân cận", "+k FE", "Bắt buộc cộng dồn vào ngân sách FE chung."),
        ("Hàm sửa nghiệm (Repair) / Xử lý biên có tính lại f(x)", "+1 FE / lần", "Nếu nghiệm thay đổi và phải đánh giá lại."),
        ("Đọc lại fitness từ Cache của nghiệm trùng", "+0 FE", "Phải công khai cơ chế và áp dụng đồng nhất cho mọi thuật toán.")
    ]
    create_styled_table(doc, ["Thao tác / Thành phần thuật toán", "FE cần cộng", "Ghi chú quy chuẩn"], tbl_fe_rules)

    format_heading(doc, "3.3. Nghiên cứu thực tế: GA thuần vs GA + Hill Climbing (HC)", level=2)
    add_styled_paragraph(
        doc,
        "Giả sử bài toán tối thiểu hóa f(x) = (x - 2)², GA có N = 10, mỗi thế hệ tạo λ = 10 con. GA thuần chạy 20 thế hệ: FE = 10 + 20 × 10 = 210 FE. Nếu GA + HC cứ sau 2 thế hệ gọi HC đánh giá 5 lân cận mà vẫn chạy đủ 20 thế hệ GA thì tốn 260 FE. So sánh GA 210 FE với GA+HC 260 FE là GIAN LẬN KHOA HỌC."
    )
    add_styled_paragraph(
        doc,
        "Chuẩn hóa cùng ngân sách 210 FE: GA thuần chạy 20 thế hệ (200 FE con + 10 khởi tạo = 210 FE). GA+HC phải giảm xuống 16 thế hệ GA (160 FE con) và dành 40 FE cho 8 lượt Hill Climbing (8 × 5 = 40 FE). Tổng cộng đúng 210 FE. Khi đó mới khẳng định được ưu thế thực sự của cơ chế lai!",
        bold_prefix="Giải pháp chuẩn hóa: "
    )

    format_heading(doc, "3.4. Mô hình Singleton Centralized Evaluator", level=2)
    add_code_block(
        doc,
        "# Mô hình bộ đếm FE tập trung trong fe_evaluator.py\n"
        "class CentralizedEvaluator:\n"
        "    def __init__(self, objective_func, max_fe, problem_type='min'):\n"
        "        self.objective_func = objective_func\n"
        "        self.max_fe = max_fe\n"
        "        self.current_fe = 0\n"
        "        self.best_fitness = float('inf') if problem_type == 'min' else float('-inf')\n"
        "    \n"
        "    def evaluate(self, x):\n"
        "        if self.current_fe >= self.max_fe:\n"
        "            raise BudgetExceededException('Đã chạm trần ngân sách FE!')\n"
        "        val = self.objective_func(x)\n"
        "        self.current_fe += 1\n"
        "        if val < self.best_fitness:\n"
        "            self.best_fitness = val\n"
        "        return val\n"
    )

    # =========================================================================
    # PHẦN 4: THIẾT KẾ THÍ NGHIỆM CHUẨN MỰC
    # =========================================================================
    format_heading(doc, "PHẦN 4: THIẾT KẾ THÍ NGHIỆM CHUẨN MỰC CHO BÀI BÁO SCOPUS", level=1)
    
    add_styled_paragraph(
        doc,
        "1. Thuật toán: 1 thuật toán đề xuất (ví dụ ABC-SCSO) so với (k - 1) thuật toán đối chứng mạnh.\n"
        "2. Số lần chạy độc lập: N = 30 runs độc lập cho mỗi thuật toán trên từng bài toán/instance.\n"
        "3. Cùng computational budget: Cố định cùng FE_max cho mọi thuật toán.\n"
        "4. Cùng tập hạt giống: Cùng 1 tập gồm 30 seeds ngẫu nhiên cố định (ví dụ seed 1..30).\n"
        "5. Cùng môi trường máy tính: Cùng CPU, RAM, hệ điều hành và phiên bản thư viện.",
        bold_prefix="Năm nguyên tắc vàng: "
    )

    add_callout_box(
        doc,
        title="CHÍNH SÁCH BẢO LƯU DỮ LIỆU THÔ (RAW DATA RETENTION POLICY)",
        text="TUYỆT ĐỐI KHÔNG CHỈ XUẤT KẾT QUẢ TRUNG BÌNH RA CONSOLE!\n\n"
             "Khi bài báo bị Reviewer yêu cầu Major Revision, họ thường bắt nộp bổ sung: (1) Đồ thị hội tụ chi tiết tại từng mốc FE; (2) Kiểm tra lại phân phối ngoại lai hoặc tính thêm effect size; (3) Minh chứng tính trung thực của 30 lần chạy. Nếu không có dữ liệu gốc, nhóm sẽ phải chạy lại toàn bộ thí nghiệm hàng tuần liền!\n"
             "Quy định: Lưu tự động từng lần chạy vào thư mục 'results/raw_runs/{algorithm}/{instance}/run_seed_{seed}.json' gồm đầy đủ metadata, kết quả tối ưu và toàn bộ mảng lịch sử hội tụ.",
        box_type="warning"
    )

    # =========================================================================
    # PHẦN 5: BỐN (04) KỊCH BẢN KIỂM ĐỊNH THỐNG KÊ
    # =========================================================================
    format_heading(doc, "PHẦN 5: BỐN (04) KỊCH BẢN KIỂM ĐỊNH THỐNG KÊ THEO CHỈ ĐẠO CỦA THẦY", level=1)
    
    # Kịch bản 1
    format_heading(doc, "5.1. Kịch bản 1: Đánh giá trên Benchmark Functions (Ảnh 1)", level=2)
    add_styled_paragraph(
        doc,
        "Áp dụng cho các hàm kiểm thử chuẩn quốc tế (18 hàm benchmark cổ điển, CEC 2014, CEC 2017, BBOB). Quy trình kiểm định gồm 7 bước tuần tự:"
    )
    add_styled_paragraph(
        doc,
        "1. 30 independent runs (Chạy 30 lần độc lập trên mỗi hàm benchmark)\n"
        "2. Same FE (Cố định cùng ngân sách FE_max cho mọi thuật toán)\n"
        "3. Mean + Std + Median (Tính trung bình, độ lệch chuẩn và trung vị trên từng hàm)\n"
        "4. Friedman across benchmark functions (Kiểm định Friedman tổng thể qua tất cả các hàm để xác nhận có sự khác biệt thứ hạng)\n"
        "5. Wilcoxon : Proposed vs baselines (Kiểm định cặp có dấu Wilcoxon signed-rank test giữa thuật toán đề xuất và từng baseline)\n"
        "6. Holm (Hiệu chỉnh sai số FWER cho các p-value so sánh cặp theo quy tắc step-down)\n"
        "7. Effect size + W/T/L (Tính kích thước hiệu ứng A12 / Cliff's delta và lập bảng tổng hợp Thắng / Hòa / Thua)."
    )

    # Kịch bản 2
    format_heading(doc, "5.2. Kịch bản 2: Bài toán Ứng dụng trên Nhiều Instances (Ảnh 2)", level=2)
    add_styled_paragraph(
        doc,
        "Khuyên chạy application thì chạy trên nhiều instances (ví dụ: Lập lịch Tour du lịch HUIT có 10-20 kịch bản điểm đến; bài toán TSP với bộ TSPLIB; bài toán VRP). Quy trình kiểm định:\n"
        "• 30 runs / instance (Chạy 30 lần độc lập trên mỗi instance)\n"
        "• Mean + Std + Median (Tính các chỉ số thống kê mô tả)\n"
        "• Friedman across instances (Kiểm định Friedman tổng thể qua các instances)\n"
        "• Wilcoxon + Holm (Kiểm định so sánh cặp ghép đôi kết hợp hiệu chỉnh Holm)\n"
        "• Effect size (Tính toán kích thước hiệu ứng A12 hoặc Cliff's delta)."
    )

    # Kịch bản 3
    format_heading(doc, "5.3. Kịch bản 3: Bài toán Ứng dụng trên DUY NHẤT 1 Instance (Ảnh 3)", level=2)
    add_styled_paragraph(
        doc,
        "Đôi khi không thể có nhiều instance (vì dữ liệu đặc thù của doanh nghiệp không đủ chẳng hạn) thì bắt buộc phải chạy trên 1 instance duy nhất. Khi đó cấu trúc thống kê thay đổi hoàn toàn:"
    )
    add_styled_paragraph(
        doc,
        "• 30 independent runs (Chạy 30 lần độc lập trên cùng 1 instance đó)\n"
        "• Mean + Std + Median + IQR (BẮT BUỘC BỔ SUNG IQR = Q3 - Q1)\n"
        "• Kruskal - Wallis (Kiểm định Kruskal-Wallis so sánh k nhóm độc lập thay cho Friedman)\n"
        "• Mann - Whitney : Proposed vs baselines (Kiểm định Mann-Whitney U test cho 2 mẫu độc lập thay cho Wilcoxon signed-rank)\n"
        "• Holm (Hiệu chỉnh đa giả thuyết Holm-Bonferroni)\n"
        "• A12 / Cliff's delta (Đo lường độ lớn hiệu ứng phi tham số).",
        bold_prefix="Quy trình chuẩn hóa Kịch bản 3: "
    )
    add_callout_box(
        doc,
        title="GIẢI THÍCH TOÁN HỌC TẠI SAO ĐỔI PHÉP KIỂM ĐỊNH Ở KỊCH BẢN 3",
        text="Vì chỉ có 1 instance duy nhất, ta KHÔNG có các khối (blocks) để ghép cặp. Dữ liệu thực chất là k nhóm mẫu độc lập, mỗi nhóm gồm 30 kết quả chạy từ 30 hạt giống. Do đó:\n"
             "• Phép kiểm định tổng thể phi tham số bắt buộc phải là Kruskal-Wallis H-test (One-way ANOVA on ranks).\n"
             "• Phép kiểm định cặp cho 2 nhóm độc lập bắt buộc phải là Mann-Whitney U test (Wilcoxon rank-sum test).\n"
             "• Bắt buộc bổ sung IQR (Khoảng tứ phân vị = Q3 - Q1) để phản ánh độ phân tán phi tham số.",
        box_type="important"
    )

    # Kịch bản 4
    format_heading(doc, "5.4. Kịch bản 4: Mẫu Thiết kế Mặc định cho Hội thảo Giới hạn Số trang (Ảnh 4)", level=2)
    add_styled_paragraph(
        doc,
        "Nếu bài hội thảo có số trang giới hạn (6-8 trang IEEE/ACM), việc đem hết các bảng riêng lẻ vào thì khó khăn. Đây là THIẾT KẾ MẶC ĐỊNH tích hợp trọn vẹn mọi thông tin thống kê vào một bảng duy nhất mà Reviewer không thể bắt bẻ:"
    )
    add_styled_paragraph(
        doc,
        "• 30 runs, same FE (30 lần chạy, cùng ngân sách FE)\n"
        "• Mean ± Std (Trình bày gọn gàng dưới dạng Mean ± Std trên từng bài toán)\n"
        "• Average Rank (Hàng thứ hạng trung bình Friedman ở chân bảng)\n"
        "• Friedman Test (Giá trị thống kê Chi-sq và p-value chứng minh khác biệt tổng thể)\n"
        "• Wilcoxon + Holm (Ký hiệu trực tiếp dấu + / = / - cạnh số liệu Mean ± Std)\n"
        "• W / T / L (Dòng tổng kết Thắng / Hòa / Thua ở đáy bảng)."
    )

    # Bảng mẫu compact
    tbl_cp_data = [
        ("Tour_Instance_01", "1.24e+03 ± 1.2e+01", "1.45e+03 ± 3.4e+01 (+)", "1.38e+03 ± 2.8e+01 (+)", "1.62e+03 ± 4.5e+01 (+)"),
        ("Tour_Instance_02", "2.51e+03 ± 2.5e+01", "2.89e+03 ± 4.1e+01 (+)", "2.75e+03 ± 3.9e+01 (+)", "3.10e+03 ± 5.2e+01 (+)"),
        ("Tour_Instance_03", "4.12e+03 ± 3.8e+01", "4.35e+03 ± 4.8e+01 (+)", "4.15e+03 ± 4.0e+01 (=)", "4.80e+03 ± 6.1e+01 (+)"),
        ("Tour_Instance_04", "5.89e+03 ± 4.2e+01", "6.42e+03 ± 5.5e+01 (+)", "6.10e+03 ± 5.0e+01 (+)", "6.95e+03 ± 7.2e+01 (+)"),
        ("Average Rank", "1.00", "2.75", "2.25", "4.00"),
        ("Friedman Test", "Chi-sq = 11.40, p-value = 9.75e-03 (Có ý nghĩa thống kê ở mức α = 0.05)", "", "", ""),
        ("W / T / L (vs Proposed)", "Base Reference", "4 / 0 / 0", "3 / 1 / 0", "4 / 0 / 0")
    ]
    create_styled_table(
        doc,
        headers=["Instance / Problem", "Proposed (ABC-SCSO)", "Baseline 1 (ABC)", "Baseline 2 (SCSO)", "Baseline 3 (PSO)"],
        data=tbl_cp_data
    )

    # =========================================================================
    # PHẦN 6: CƠ SỞ TOÁN HỌC & CÔNG THỨC KIỂM ĐỊNH
    # =========================================================================
    format_heading(doc, "PHẦN 6: CƠ SỞ TOÁN HỌC VÀ CÔNG THỨC KIỂM ĐỊNH CHI TIẾT", level=1)
    
    add_styled_paragraph(
        doc,
        "1. Thống kê Friedman: χ_F² = [12n / (k(k + 1))] × [ ∑_{j=1}^k R_j² - (k(k + 1)² / 4) ]\n"
        "2. Thống kê Wilcoxon: W = min(R+, R-), với R+ và R- là tổng hạng của các sai khác dương và âm.\n"
        "3. Thống kê Kruskal-Wallis: H = [12 / (N(N + 1))] × ∑_{i=1}^k (R_i² / n_i) - 3(N + 1)\n"
        "4. Thống kê Mann-Whitney: U = n1 n2 + [n1(n1 + 1) / 2] - R1\n"
        "5. Hiệu chỉnh Holm-Bonferroni: p_(1) ≤ p_(2) ≤ ... ≤ p_(m), so sánh p_(i) với ngưỡng α / (m - i + 1)\n"
        "6. Vargha-Delaney A12: Xác suất nghiệm thuật toán đề xuất tốt hơn baseline: A12 = (#better + 0.5 × #equal) / (n1 × n2)\n"
        "7. Cliff's Delta: d = 2 × A12 - 1 (|d| < 0.147: Negligible; 0.147–0.33: Small; 0.33–0.474: Medium; ≥ 0.474: Large)."
    )

    # =========================================================================
    # PHẦN 7: BỘ CÔNG CỤ PYTHON ĐÃ CÀI ĐẶT TRONG DỰ ÁN
    # =========================================================================
    format_heading(doc, "PHẦN 7: BỘ CÔNG CỤ PYTHON ĐÃ CÀI ĐẶT TRONG DỰ ÁN", level=1)
    
    add_styled_paragraph(
        doc,
        "Toàn bộ quy chuẩn trên đã được lập trình sẵn thành 2 module hoàn chỉnh trong thư mục mã nguồn:\n"
        "1. fe_evaluator.py: Điều khiển ngân sách FE tập trung, tự động ngắt an toàn, quản lý 30 seeds và tự động lưu raw logs JSON.\n"
        "2. statistical_analysis.py: Tự động tính toán đầy đủ cả 4 kịch bản (Friedman, Wilcoxon, Kruskal-Wallis, Mann-Whitney, Holm, A12, Cliff's delta, Compact Table)."
    )

    # =========================================================================
    # PHẦN 8: BẢNG KIỂM TRA CHỮ KÝ TRƯỚC KHI NỘP BÀI
    # =========================================================================
    format_heading(doc, "PHẦN 8: BẢNG KIỂM TRA CHỮ KÝ (PRE-SUBMISSION CHECKLIST) 10 ĐIỂM VÀNG", level=1)
    
    checklist_full = [
        ("01", "Đã thực hiện STEP 0: Có bằng chứng cơ chế và đối chứng sơ tuyển lý giải việc chọn cặp lai.", "[  ] ĐÃ ĐẠT"),
        ("02", "Đã trả lời 5 câu hỏi Reviewer: Significance, Novelty, Methodology, Verifiability, Presentation.", "[  ] ĐÃ ĐẠT"),
        ("03", "Cùng ngân sách FE: Tất cả các thuật toán so sánh đều dừng ở cùng FE_max chính xác.", "[  ] ĐÃ ĐẠT"),
        ("04", "Đếm đủ mọi lời gọi hàm: Khởi tạo, sinh con, đột biến và local search đều được tính vào FE chung.", "[  ] ĐÃ ĐẠT"),
        ("05", "Chạy đúng 30 runs độc lập: Mỗi bài toán / instance đều có kết quả từ đúng 30 lần chạy độc lập.", "[  ] ĐÃ ĐẠT"),
        ("06", "Cùng tập 30 hạt giống ngẫu nhiên: Thuật toán đề xuất và các baselines dùng cùng tập seed 1..30.", "[  ] ĐÃ ĐẠT"),
        ("07", "Đã lưu trữ 100% dữ liệu thô: Các file raw JSON/CSV chứa đầy đủ lịch sử hội tụ đã được sao lưu.", "[  ] ĐÃ ĐẠT"),
        ("08", "Chọn đúng kịch bản thống kê: Đúng cặp phép thử (Friedman/Wilcoxon hoặc Kruskal-Wallis/Mann-Whitney).", "[  ] ĐÃ ĐẠT"),
        ("09", "Đã hiệu chỉnh Holm-Bonferroni và Effect Size: Có giá trị A12 hoặc Cliff's delta kèm bảng W/T/L.", "[  ] ĐÃ ĐẠT"),
        ("10", "Khớp cấu trúc bài báo hội thảo: Đã dùng bảng Compact Design theo Ảnh 4 nếu là bài giới hạn trang.", "[  ] ĐÃ ĐẠT")
    ]
    create_styled_table(doc, ["STT", "Hạng mục kiểm tra bắt buộc", "Trạng thái đạt chuẩn"], checklist_full)

    # Ký tên / Lời kết
    p_end = doc.add_paragraph()
    p_end.paragraph_format.space_before = Pt(14)
    p_end.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_end = p_end.add_run("TP. Hồ Chí Minh, Năm học 2025 - 2026\nBAN HƯỚNG DẪN NGHIÊN CỨU KHOA HỌC & ĐỀ TÀI")
    r_end.bold = True
    r_end.font.name = "Segoe UI"
    r_end.font.size = Pt(10)
    r_end.font.color.rgb = COLOR_NAVY

    # Lưu file
    doc.save(output_path)
    print(f"File Word toàn diện đã được tạo thành công tại: {output_path}")


if __name__ == "__main__":
    out_file = r"Huong_Dan_Kiem_Dinh_Thuat_Toan_Chuan_Scopus.docx"
    build_full_document(out_file)
