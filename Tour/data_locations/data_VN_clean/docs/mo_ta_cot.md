# Bộ dữ liệu điểm du lịch Việt Nam: mô tả các cột

Khóa luận tốt nghiệp CNTT-KLCN139: xây dựng hệ thống lập kế hoạch tour du lịch thông minh sử dụng thuật toán Bee-guided Sand Cat Optimization (BSCO). Số liệu chốt ngày 28/10/2026.

## Các file

| File | Số dòng | Nội dung |
|---|---|---|
| `diem_du_lich_schema_nhom.csv` / `.json` | 1.755 | **File dùng cho thuật toán.** 733 điểm tham quan, 682 quán ăn, 340 khách sạn; 12 cột theo Bảng 3.5 |
| `du_lieu_day_du_khop_ban_do.csv` | 2.525 | Dữ liệu gốc khớp với bản đồ: đủ mọi cột nguồn, ghi chú, lý do duyệt. Gồm 1.755 dòng của file chuẩn hóa (`trong_file_chuan_hoa = 1`) và 770 dòng đã loại (323 điểm tham quan, 447 quán cà phê) |
| `ra_soat_diem_tham_quan_28_10.csv` | 79 | Điểm tham quan bị loại khi rà soát 28/10/2026 và lý do |
| `tra_gia_ve_diem_tham_quan_28_10.csv` | 183 | Tra giá vé từng điểm trên Google 28/10/2026: giá, nguồn, ngày nguồn, trích dẫn (85 có giá, 98 không tìm thấy) |
| `gio_mo_cua_google_maps_dot2.csv` | 409 | Điểm tham quan tra giờ trên Google Maps: 393 có giờ, 16 cần kiểm |
| `gio_mo_cua_google_maps_dot3_quan_an.csv` | 300 | Nhà hàng tra giờ trên Google Maps: 268 có giờ, 32 cần kiểm |
| `tat_ca.csv`, `diem_tham_quan.csv`, `quan_an.csv`, `khach_san.csv` | 2.021 | **Bản cũ đợt 15/10/2026**, trước khi tra giờ Google Maps, tra giá và rà soát. Chỉ giữ để đối chiếu, không dùng cho thuật toán |

File lưu dạng UTF-8 (có BOM), mở bằng Excel không lỗi tiếng Việt.

## File chuẩn hóa (`diem_du_lich_schema_nhom.csv`)

Đã bỏ các điểm bị loại khi duyệt, 447 quán cà phê và 79 điểm tham quan sau rà soát ngày 28/10/2026 (trùng, nằm trong cụm chung vé, chỉ đi bằng tour thám hiểm, bỏ hoang/đã đóng, đảo xa, khu bảo tồn ít hạ tầng, phạm vi quá rộng, ít giá trị tham quan). Quán ăn còn 617 nhà hàng, 63 đồ ăn nhanh, 2 khu ẩm thực.

| Cột | Ý nghĩa |
|---|---|
| `Id` | VNxxxxx = điểm tham quan, DNxxxxx = quán ăn, HTxxxxx = khách sạn |
| `name` | Tên tiếng Việt |
| `X`, `Y` | Kinh độ, vĩ độ (WGS84) |
| `entry` | Chi phí (đồng, 1 người lớn): vé cổng cộng phương tiện gần như bắt buộc (cáp treo, đò, tàu ra đảo). **Ô trống = chưa biết, không phải miễn phí** |
| `visit` | Thời gian ở lại (phút); quán ăn mặc định 60, khách sạn 0 |
| `open`, `close` | Giờ mở, đóng (HH:MM); mở cả ngày ghi 00:00–23:59 |
| `type` | attraction, dining, hotel |
| `category` | Tham quan: worship, nature, historic, museum, beach, viewpoint, amusement, cave, landmark, waterfall, village, market, zoo, farm, park. Quán ăn: restaurant, fast_food, food_court. Khách sạn: hotel, guest_house, hostel, motel |
| `province` | Tỉnh, thành (34 đơn vị sau sáp nhập, NQ 202/2025/QH15) |
| `status` | `active` hoặc `cần kiểm` (Google Maps ghi tạm thời hoặc vĩnh viễn đóng cửa; 15 tham quan, 32 quán ăn). Chữ "Closed · Opens …" chỉ là ngoài giờ, không tính |

### Chi phí (`entry`)

| Loại | Cách lấy |
|---|---|
| Điểm tham quan | 273 điểm có giá, 362 điểm miễn phí, 98 điểm chưa biết. Giá tra từ nguồn có link; 209 điểm chùa đền, bãi biển công cộng, điểm ngắm cảnh, phố, chợ gán mặc định 0 (112 điểm trong số đó gán thêm ngày 28/10/2026). Ngày 28/10/2026 tra Google từng điểm trong 183 điểm còn thiếu: 85 điểm có giá kèm nguồn (29 điểm 0 đ), 98 điểm không thấy giá công bố nên để trống |
| Quán ăn | Mặc định theo loại (độ tin cậy thấp): nhà hàng 250.000 đ/người/bữa (Wise 2026: bữa 3 món cho 2 người tầm trung ~19 USD), đồ ăn nhanh 120.000 đ (menu McDonald's ~4,1 EUR, Numbeo), khu ẩm thực 50.000 đ (bữa trưa bình dân, Numbeo) |
| Khách sạn | Mặc định theo loại (độ tin cậy thấp), đồng/đêm: khách sạn 1.530.000 (KAYAK, trung bình 4 sao), nhà nghỉ bình dân 400.000, guest house 250.000, hostel 150.000 (Pickyourtrail 2026). Nguồn chưa đủ chi tiết để chia theo vùng |

### Giờ mở cửa (`open`, `close`)

| Nguồn | Số dòng |
|---|---|
| Google Maps (tra tay 27–28/10/2026, không dùng API) | 625 |
| Tra thủ công có nguồn | 70 |
| OpenStreetMap | 126 |
| Mặc định theo loại | 934 (53%) |

Quy tắc chuẩn hóa giờ Google Maps: có nghỉ trưa thì lấy khoảng dài hơn; giờ khác nhau giữa các ngày thì lấy khung xuất hiện nhiều nhất trong tuần. Loại kết quả cách tọa độ gốc quá 3 km, kết quả quảng cáo, và (với quán ăn) kết quả có tên không khớp.

## File đầy đủ (`du_lieu_day_du_khop_ban_do.csv`)

Có mọi cột của file chuẩn hóa, cộng thêm:

| Cột | Ý nghĩa |
|---|---|
| `name_en` | Tên tiếng Anh nếu có |
| `old_province` | Tỉnh cũ (63 tỉnh, trước 7/2025) |
| `entry_min` | Chỉ vé vào cổng (tối thiểu bắt buộc) |
| `cost_items` | Diễn giải từng khoản phí, hoặc trích dẫn nguồn giá |
| `entry_source` | Nguồn của giá (xem bảng dưới) |
| `entry_confidence` | Mức tin cậy của giá: cao, trung bình, thấp |
| `entry_source_url`, `entry_source_date` | Nguồn và ngày của nguồn giá |
| `entry_checked_by` | Ai hoặc công cụ nào đã tra giá |
| `hours_source`, `hours_note` | Nguồn và ghi chú của giờ mở cửa (có lịch theo từng ngày nếu tra từ Google Maps) |
| `visit_note`, `full_day` | Ghi chú thời gian tham quan; `full_day = 1` là điểm chiếm trọn một ngày |
| `score`, `reasons`, `official` | Điểm ưu tiên lúc chọn điểm (0–200: UNESCO, di tích quốc gia đặc biệt, vườn quốc gia, số bài Wikipedia…) và lý do. Điểm thêm sau từ bài du lịch có `score = 0`, nên chưa phải điểm độ hấp dẫn |
| `review_action`, `review_target`, `review_reason` | Quyết định duyệt (loại, gộp, sửa tên…), điểm gộp vào, lý do |
| `status` | `active`, `cần kiểm`, `ai_excluded` (đã loại: 323 điểm tham quan và 447 quán cà phê; lý do ở `review_reason`) |
| `trong_file_chuan_hoa` | 1 = có trong file chuẩn hóa 1.755 dòng |
| `snap_m`, `coord_note`, `island` | Khoảng cách tới đường ô tô gần nhất (m), ghi chú tọa độ, điểm trên đảo |
| `osm_id`, `qid`, `csdl_url` | Mã OpenStreetMap, mã Wikidata, link CSDL ngành Du lịch |

### Giá trị của các cột nguồn

| Giá trị | Ý nghĩa |
|---|---|
| `manual` | Tra từ nguồn có link (nghị quyết, trang chính thức, báo, trang du lịch) |
| `osm` | Lấy từ thẻ OpenStreetMap |
| `google_maps` | Giờ mở cửa tra tay trên Google Maps, chưa đối chiếu nguồn thứ hai |
| `default_free` | Mặc định miễn phí theo loại |
| `default_category` | Mặc định theo loại, chưa kiểm chứng |
| `missing` | Chưa có dữ liệu |

## Giới hạn

- 98 điểm tham quan chưa có giá; 53% số dòng còn dùng giờ mặc định theo loại.
- Giá quán ăn và khách sạn là mức mặc định theo loại, chưa theo từng cơ sở.
- Giờ Google Maps chưa đối chiếu với nguồn thứ hai.
- Nguồn: OpenStreetMap (© OpenStreetMap contributors, ODbL), Wikidata, Wikipedia, CSDL ngành Du lịch, Google Maps (chỉ giờ mở cửa, tra tay), các trang du lịch ghi trong cột nguồn giá.
