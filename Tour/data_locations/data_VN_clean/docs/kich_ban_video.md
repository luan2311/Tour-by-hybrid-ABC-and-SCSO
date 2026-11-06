# Kịch bản 3 video báo cáo bộ dữ liệu điểm du lịch Việt Nam

Khóa luận tốt nghiệp CNTT-KLCN139: xây dựng hệ thống lập kế hoạch tour du lịch thông minh sử dụng thuật toán Bee-guided Sand Cat Optimization (BSCO). Video 1 và 2 dùng số liệu chốt ngày 15/10/2026, video 3 dùng số liệu ngày 28/10/2026. File này chép lại toàn bộ nội dung 3 video dưới dạng chữ để AI hoặc người đọc nhanh: mỗi slide có mốc thời gian, chữ hiện trên slide và lời đọc.

## Video 1: Tổng quan bộ dữ liệu

Điểm tham quan, quán ăn, khách sạn; giờ mở cửa, giá vé và bảng chấm chất lượng.

### [0:00] Slide 1: Bộ dữ liệu điểm du lịch Việt Nam: tổng quan và chất lượng

**Trên slide:**

Điểm tham quan, quán ăn, khách sạn trên 34 tỉnh, thành · giờ mở cửa, giá vé và đánh giá độ tin cậy

**Lời đọc:**

Đây là báo cáo tổng quan bộ dữ liệu điểm du lịch Việt Nam, phục vụ đề tài lập kế hoạch tour bằng thuật toán A B C, S C S O. Video trình bày số lượng điểm tham quan, quán ăn và khách sạn, tình trạng giờ mở cửa và giá vé, cùng đánh giá chất lượng của từng phần dữ liệu.

### [0:16] Slide 2: Hơn 2.000 điểm trên 34 tỉnh, thành

**Trên slide:**

- 552: Điểm tham quan (34 tỉnh, thành · đã qua lọc và duyệt)
- 1.129: Quán ăn (3 quán gần nhất, trong 3 km quanh mỗi điểm tham quan)
- 340: Khách sạn (10 khách sạn mỗi tỉnh × 34 tỉnh)
Mỗi điểm có tọa độ, loại, tỉnh mới và tỉnh cũ, giờ mở – đóng cửa, chi phí tại điểm, thời gian tham quan dự kiến và cột ghi nguồn cho từng giá trị . Kèm ma trận quãng đường và thời gian đi đường bộ thực tế giữa các điểm.

**Lời đọc:**

Sau khi lọc và duyệt, bộ dữ liệu có 552 điểm tham quan, 1129 quán ăn và 340 khách sạn, trải trên cả 34 tỉnh, thành sau sáp nhập. Mỗi điểm có tọa độ, loại, giờ mở cửa, chi phí tại điểm và thời gian tham quan dự kiến. Điều quan trọng là mỗi giá trị đều có một cột ghi rõ nguồn, để biết số nào đã kiểm chứng và số nào chỉ là mặc định.

### [0:40] Slide 3: Vị trí các điểm trên bản đồ

**Trên slide:**

[Hình: 3 bản đồ Việt Nam chấm vị trí điểm tham quan, quán ăn, khách sạn]

**Lời đọc:**

Bản đồ cho thấy điểm tham quan phủ đều cả nước, dày nhất ở Hà Nội, Thành phố Hồ Chí Minh, Đà Nẵng và Huế. Quán ăn tập trung quanh các cụm điểm tham quan, vì chúng được chọn theo khoảng cách tới điểm tham quan. Khách sạn được chia đều mười cơ sở cho mỗi tỉnh.

### [0:57] Slide 4: Theo loại hình và theo tỉnh

**Trên slide:**

Theo loại hình
- Điểm tham quan chung: 153
- Chùa, đền, nhà thờ: 102
- Bảo tàng: 82
- Di tích lịch sử: 56
- Vườn quốc gia, thiên nhiên: 53
- Bãi biển: 30
- Điểm ngắm cảnh: 25
- Hang động: 21
- Khu vui chơi: 16
- Thác nước: 8
- Sở thú: 4
- Công viên: 2
Nhiều nhất
- TP.HCM: 64
- Hà Nội: 60
- Đà Nẵng: 42
- Huế: 34
- Lâm Đồng: 29
- Ninh Bình: 25
Ít nhất
- Sơn La: 3
- Nghệ An: 5
- Hà Tĩnh: 6
- Cần Thơ: 6
- Lai Châu: 6

**Lời đọc:**

Nhóm lớn nhất là chùa, đền, nhà thờ với 102 điểm, tiếp theo là bảo tàng và di tích lịch sử. Thành phố Hồ Chí Minh và Hà Nội có nhiều điểm nhất, mỗi nơi khoảng 60. Ngược lại, Sơn La chỉ còn 3 điểm, Nghệ An, Hà Tĩnh và Cà Mau dưới 7 điểm. Những tỉnh này nên được bổ sung nếu bài toán cần tour dài ngày ở đó.

### [1:19] Slide 5: Một nửa số điểm đã có giá kèm nguồn

**Trên slide:**

Nguồn của giá
Tỷ lệ: 47% / 18% / 33%
- Có nguồn (nghị quyết, trang chính thức, báo): 258
- Từ thẻ OpenStreetMap: 14
- Mặc định miễn phí (chùa, bãi biển…): 97
- Chưa có: 183
Chi phí tại điểm là gì?
Vé vào cổng cộng phương tiện gần như bắt buộc để tới phần chính: cáp treo lên đỉnh, đò Tràng An, thuyền vào động. Dịch vụ tùy chọn không tính.
- 168: điểm thu phí
- 50k: giá giữa (của các điểm thu phí, đồng)

**Lời đọc:**

Về giá, 258 điểm có giá tra từ nguồn rõ ràng như nghị quyết của tỉnh, trang chính thức hoặc bài báo, thêm 14 điểm lấy từ OpenStreetMap. 97 điểm như chùa, bãi biển được mặc định miễn phí, và còn 183 điểm chưa có giá. Giá ở đây là chi phí tại điểm, gồm vé cổng cộng cáp treo hoặc đò nếu gần như bắt buộc. Trong các điểm thu phí, mức giữa là 50 nghìn đồng.

### [1:44] Slide 6: Các điểm có chi phí cao nhất

**Trên slide:**

Điểm | Tỉnh | Chi phí (đ) | Gồm
VinWonders Phú Quốc | An Giang | 1.050.000 | Vé vào cửa người lớn (từ 140cm) 1.050.000đ
Sun World Bà Nà Hills | Đà Nẵng | 1.000.000 | Vé cáp treo khứ hồi kèm tham quan (Cầu Vàng
Công viên nước Aquatopia | An Giang | 850.000 | vé người lớn
Đinh Núi Phan Xi Phăng | Lai Châu | 800.000 | Cáp treo khứ hồi người lớn 800.000 (ngày thường/Chủ nhật
Khu Du Lịch Cầu Kính Rồng Mây | Lai Châu | 500.000 | vé người lớn đã gồm thang máy hai chiều (sunparadiseland, tính đến 2025)
Quần thể Hương Sơn ( Chùa Hương ) | Hà Nội | 490.000 | Phí thắng cảnh 118.000 (NQ 16/2023/NQ-HĐND Hà Nội)
Khu du lịch Núi Bà Đen | Tây Ninh | 460.000 | Vé cổng 10.000 + cáp treo Vân Sơn lên đỉnh khứ hồi 450.000 (tuyến Chùa…

**Lời đọc:**

Các điểm đắt nhất là khu vui chơi và điểm có cáp treo: VinWonders Phú Quốc và Sun World Bà Nà khoảng một triệu đồng, đỉnh Phan Xi Păng 800 nghìn đồng tiền cáp treo. Những khoản này ảnh hưởng lớn tới ngân sách tour, nên đều được ghi rõ từng thành phần và link nguồn.

### [2:00] Slide 7: Giờ và thời lượng phần lớn vẫn là mặc định

**Trên slide:**

Giờ mở cửa · điểm tham quan
Tỷ lệ: 25% / 13% / 62%
- Tra có nguồn: 136
- Từ OpenStreetMap: 71
- Mặc định theo loại: 345
Mặc định theo loại (có căn cứ từ tour thực tế)
Loại | Giờ | Ở lại
Bảo tàng | 08:00–17:00 | 90 phút
Chùa, đền, nhà thờ | 06:00–18:00 | 45 phút
Hang động | 07:00–16:30 | 120 phút
Khu vui chơi | 08:00–17:30 | 180 phút
Vườn quốc gia | 07:00–17:00 | cả ngày
59 điểm chiếm trọn một ngày · 22 điểm nổi tiếng có thời lượng riêng

**Lời đọc:**

Giờ mở cửa yếu hơn giá: chỉ 136 điểm có giờ tra từ nguồn và 71 điểm lấy từ OpenStreetMap, còn 345 điểm đang dùng giờ mặc định theo loại. Thời gian ở lại tại điểm không có nguồn chính thức nào, nên dùng thời lượng mà các tour thực tế thường bố trí. Vườn quốc gia và khu vui chơi lớn được tính là trọn một ngày, tổng cộng 59 điểm.

### [2:21] Slide 8: Quán ăn và khách sạn: vị trí tốt, chưa có giá

**Trên slide:**

Quán ăn · 1.129
- Nhà hàng: 617
- Cà phê: 447
- Đồ ăn nhanh: 63
Chọn 3 quán gần nhất trong 3 km quanh mỗi điểm tham quan · 173 quán có giờ từ OSM, còn lại mặc định 10:00–21:00
Khách sạn · 340 · hạng sao
- 5 sao: 39
- 4 sao: 38
- 3 sao: 25
- 2 sao: 19
- 1 sao: 6
- Chưa ghi: 213
Xếp theo hạng sao, có website, có trên Wikidata và gần cụm điểm tham quan của tỉnh · 10 cơ sở mỗi tỉnh

**Lời đọc:**

1129 quán ăn gồm nhà hàng, quán cà phê và đồ ăn nhanh, chọn ba quán gần nhất quanh mỗi điểm tham quan. 340 khách sạn được xếp hạng theo số sao, website và khoảng cách tới cụm điểm tham quan. Chỉ 127 khách sạn có ghi hạng sao. Cả quán ăn và khách sạn đều chưa có giá, đây là phần cần bổ sung nếu mô hình tính chi phí ăn ở.

### [2:44] Slide 9: Bảng chấm chất lượng theo từng trường

**Trên slide:**

Vị trí | Giá | Giờ mở cửa | Thời lượng / hạng
Điểm tham quan | Tốt trung vị 47 m tới đường; 54 điểm > 1 km
Trung bình 49% có nguồn, 33% chưa có
Yếu 38% có nguồn
Yếu 96% mặc định theo loại
Quán ăn | Tốt trung vị 11 m tới đường
Chưa có | Yếu 15% từ OSM
Mặc định 60 phút mỗi bữa
Khách sạn | Tốt trung vị 17 m tới đường
Chưa có | Không cần nhận khách 24/7
Yếu hạng sao: 37% có ghi
Thang: Tốt ≥ 70% có nguồn hoặc đạt · Trung bình 40–70% · Yếu < 40%. Vị trí tính theo khoảng cách tới đường ô tô gần nhất.

**Lời đọc:**

Tổng hợp lại: vị trí là phần tốt nhất, trung vị chỉ vài chục mét tới đường ô tô. Giá của điểm tham quan ở mức trung bình, khoảng một nửa có nguồn. Giờ mở cửa và thời lượng tham quan còn yếu vì phần lớn là mặc định. Quán ăn và khách sạn chưa có giá.

### [3:02] Slide 10: Điểm tham quan được kiểm chứng ra sao

**Trên slide:**

- 225: khớp CSDL ngành Du lịch (csdl.vietnamtourism.gov.vn)
- 139: có cả giá lẫn giờ có nguồn (nhóm đánh dấu Giữ)
- 153: chưa có giá, giờ mặc định (ưu tiên tra tay)
- 54: điểm cách đường > 1 km (vườn quốc gia, vịnh, đảo)
Mức tin cậy của giá
Tỷ lệ: 15% / 51% / 34%
- Cao: văn bản nhà nước, trang chính thức: 42
- Trung bình: báo, trang du lịch gần đây: 138
- Thấp: nguồn cũ hoặc không thống nhất: 92

**Lời đọc:**

Về độ tin cậy, 225 điểm tham quan khớp với Cơ sở dữ liệu ngành Du lịch của nhà nước. 139 điểm có cả giá lẫn giờ từ nguồn rõ ràng. Còn 153 điểm chưa có giá và đang dùng giờ mặc định, đây là nhóm cần ưu tiên tra tay. Riêng 54 điểm cách đường hơn một ki lô mét, chủ yếu là vườn quốc gia, vịnh và đảo, nơi tọa độ nằm giữa rừng hoặc biển.

### [3:26] Slide 11: Dùng được cho mô hình, kèm các giới hạn đã ghi rõ

**Trên slide:**

Đã dùng được
- Danh sách điểm đã lọc, duyệt và gộp trùng
- Tọa độ và ma trận đường bộ thực tế
- Giá có nguồn cho khoảng một nửa điểm tham quan
Còn thiếu
- 183 điểm chưa có giá; giờ đa số mặc định
- Giá bữa ăn và giá phòng khách sạn
- Thời gian di chuyển chưa tính kẹt xe
- Chờ nhóm duyệt cách xử lý dữ liệu thiếu

**Lời đọc:**

Kết luận, bộ dữ liệu đã đủ để chạy mô hình lập tour: danh sách điểm đã được lọc và duyệt, tọa độ và quãng đường là đường bộ thực tế. Những giới hạn cần ghi trong báo cáo là: một phần điểm chưa có giá, giờ mở cửa đa số là mặc định, chưa có giá ăn và giá phòng, và thời gian đi đường chưa tính kẹt xe. Video tiếp theo trình bày chi tiết cách thu thập và xử lý dữ liệu.

## Video 2: Thu thập và xử lý dữ liệu

Nguồn dữ liệu, cách chọn và lọc điểm, tra giá giờ có kiểm chứng, ma trận đường bộ.

### [0:00] Slide 1: Thu thập và xử lý dữ liệu điểm du lịch

**Trên slide:**

Từ dữ liệu bản đồ mở tới bộ dữ liệu có nguồn: các bước, quy tắc và cách kiểm tra

**Lời đọc:**

Video thứ hai trình bày cách bộ dữ liệu được thu thập và xử lý: lấy từ nguồn nào, lọc và chọn điểm ra sao, tra giá và giờ thế nào, và mỗi bước được kiểm tra bằng cách nào.

### [0:11] Slide 2: Chỉ dùng nguồn mở, có giấy phép rõ ràng

**Trên slide:**

Nguồn | Dùng cho
OpenStreetMap (Geofabrik, 12/10/2026) | Tọa độ, loại, quán ăn, khách sạn, mạng đường
Wikipedia tiếng Việt | Danh sách chính thức: 150 di tích quốc gia đặc biệt, 37 vườn quốc gia, 23 di sản UNESCO
Wikidata | Tọa độ bổ sung, mức độ nổi tiếng
CSDL ngành Du lịch | Xác nhận điểm có thật (1.050 điểm đến)
Văn bản, trang chính thức, báo | Giá vé, giờ mở cửa, có link từng dòng
Không dùng
- Dữ liệu Google Maps: điều khoản cấm lưu trữ
- Giờ, giá do AI tự điền hàng loạt, không có nguồn

**Lời đọc:**

Toàn bộ dữ liệu lấy từ nguồn mở. OpenStreetMap cho tọa độ, quán ăn, khách sạn và mạng đường. Wikipedia cho các danh sách chính thức như di tích quốc gia đặc biệt, vườn quốc gia và di sản UNESCO. Cơ sở dữ liệu ngành Du lịch dùng để xác nhận điểm. Giá và giờ lấy từ văn bản, trang chính thức hoặc báo, mỗi dòng đều có link. Nhóm không dùng dữ liệu Google Maps vì điều khoản cấm lưu trữ, và không dùng giờ, giá do AI tự điền mà không có nguồn.

### [0:41] Slide 3: Tám bước từ dữ liệu thô tới bộ dữ liệu cuối

**Trên slide:**

- 38.862: Điểm thô từ OSM (tham quan, ăn uống, lưu trú)
- 9.974: Ứng viên tham quan (gộp OSM, Wikidata, danh sách chính thức)
- 1.000: Chọn theo điểm số (giữ mọi điểm chính thức)
- 552: Sau lọc, gộp, duyệt (máy đề xuất, nhóm quyết)
- CSDL: Đối chiếu nhà nước (225 điểm khớp)
- Giá · giờ: Tra web có nguồn (tải lại trang để kiểm)
- OSRM: Ma trận đường bộ (quãng đường, thời gian)
- Web: Trang duyệt nhóm (bấm Giữ, Loại, Gộp)

**Lời đọc:**

Quy trình có tám bước. Từ 38862 điểm thô trên OpenStreetMap, ghép với Wikidata và danh sách chính thức được gần mười nghìn ứng viên tham quan. Chấm điểm và chọn một nghìn điểm, rồi lọc, gộp trùng và duyệt còn 552. Sau đó đối chiếu với cơ sở dữ liệu nhà nước, tra giá và giờ, tính ma trận đường bộ, và đưa lên trang web để nhóm duyệt.

### [1:05] Slide 4: Chấm điểm độ nổi tiếng để chọn 1.000 điểm

**Trên slide:**

Điểm thô từ OpenStreetMap
- Ăn uống: 18.297
- Tham quan: 12.262
- Lưu trú: 8.303
Gán tỉnh theo ranh giới 34 tỉnh mới và 63 tỉnh cũ
Công thức điểm
Di sản UNESCO | +120
Di tích quốc gia đặc biệt | +100
Vườn quốc gia | +80
2 × số ngôn ngữ Wikipedia có bài (tối đa 30) | ≤ +60
Loại du lịch rõ, thẻ di sản, có website… | +3…+15
Giữ mọi điểm chính thức · mỗi tỉnh ít nhất 12 điểm

**Lời đọc:**

Bước đầu, trích từ OpenStreetMap 38862 điểm thô và gán vào tỉnh theo ranh giới mới. Mỗi ứng viên được chấm điểm độ nổi tiếng: di sản UNESCO cộng 120, di tích quốc gia đặc biệt cộng 100, vườn quốc gia cộng 80, cộng thêm theo số bài Wikipedia và các thẻ du lịch. Mọi điểm trong danh sách chính thức đều được giữ, mỗi tỉnh ít nhất 12 điểm, phần còn lại lấy theo điểm số cho đủ một nghìn.

### [1:31] Slide 5: Máy đề xuất, nhóm quyết định

**Trên slide:**

Claude rà tự động · 469 điểm
- Giữ: 168
- Ẩn: 263
- Gộp vào điểm khác: 38
Nhóm duyệt trên trang web · 281 quyết định
- Loại: 144
- Giữ: 66
- Gộp: 63
- Sửa tọa độ: 7
Những gì bị loại hoặc gộp
- Chuồng thú trong vườn thú bị ghi thành điểm riêng
- Cửa hàng, công ty, quán karaoke lọt vào danh sách
- Một nơi hai tên: Việt và Anh, cách viết khác nhau
- Bộ phận nhỏ trong một khu lớn (trong Đại Nội, tuyến đò Tràng An)
- Cầu giao thông, chợ dân sinh, nhà thờ giáo xứ
Quyết định của nhóm luôn ghi đè đề xuất của máy

**Lời đọc:**

Bước lọc chia làm hai lớp. Claude rà tự động 469 điểm, đề xuất giữ, ẩn hoặc gộp kèm lý do. Sau đó nhóm duyệt trực tiếp trên trang web, tổng cộng 281 quyết định. Những điểm bị loại thường là chuồng thú trong vườn thú bị ghi thành điểm riêng, cửa hàng hay công ty lọt vào, một nơi có hai tên Việt và Anh, hoặc bộ phận nhỏ của một khu lớn. Quyết định của nhóm luôn được ưu tiên hơn đề xuất của máy.

### [1:57] Slide 6: Cơ sở dữ liệu ngành Du lịch chỉ dùng để xác nhận

**Trên slide:**

- 1.050: Điểm đến trên CSDL (csdl.vietnamtourism.gov.vn)
- 300: Ghép được (theo tên, tỉnh và khoảng cách)
- 225: Điểm đang dùng có link (được bảo vệ, không bị ẩn)
Quy tắc
- Chỉ dùng để xác nhận điểm đã có; không thêm điểm mới từ CSDL
- Kiểm tọa độ có nằm đúng tỉnh trước khi nhận khớp, tránh nhầm điểm trùng tên ở tỉnh khác
- Tọa độ giữ theo OpenStreetMap để đồng bộ với mạng đường

**Lời đọc:**

Bước bốn, nhóm thu thập 1050 điểm đến trên Cơ sở dữ liệu ngành Du lịch và ghép với danh sách theo tên, tỉnh và khoảng cách, được 300 cặp. Hiện 225 điểm đang dùng có link tới trang nhà nước và được bảo vệ khỏi bị ẩn. Nguồn này chỉ dùng để xác nhận, không thêm điểm mới, và luôn kiểm tọa độ nằm đúng tỉnh, để tránh ghép nhầm hai nơi trùng tên ở hai tỉnh khác nhau.

### [2:20] Slide 7: Mỗi con số phải có link, và link phải chứa con số

**Trên slide:**

- 560: Điểm được tra (17 đợt, tác tử Haiku tìm web)
- 213: Có kết quả (kèm link nguồn, ngày nguồn)
- 89 · 141: Giá · giờ qua kiểm (tải lại trang, tìm đúng con số)
Lỗi đã bắt được khi kiểm
- Lấy giá của khu lớn bao quanh cho điểm nhỏ bên trong
- Cộng dịch vụ tùy chọn vào vé, gán khoảng giá thành một số
- Link lỗi hoặc trang không chứa đúng con số: 45 dòng bị loại

**Lời đọc:**

Bước năm là tra giá và giờ. Các tác tử AI tra web cho 560 điểm, nhưng mỗi kết quả bắt buộc có link nguồn. Một script tải lại từng trang và kiểm tra con số có thật sự nằm trong trang hay không. Chỉ những dòng qua kiểm mới được nhận, gồm 89 giá và 141 giờ. Bước kiểm này đã bắt được nhiều lỗi, như lấy giá của khu lớn cho điểm nhỏ bên trong, cộng dịch vụ tùy chọn vào vé, hoặc đoán link.

### [2:47] Slide 8: Ai đã nhập giá, và nhóm tự tra thế nào

**Trên slide:**

306 dòng giá có nguồn
- Claude tra: 127
- Haiku, Claude kiểm mẫu: 115
- Haiku, qua kiểm tự động: 64
Nhóm tự tra
- File Excel liệt kê điểm còn thiếu giá hoặc giờ
- Thành viên dán link bài viết vào cột vàng
- Claude đọc trang, trích con số, kiểm lại rồi mới nhập
Đợt đầu: 102 link, thêm 16 giá và 13 giờ

**Lời đọc:**

Hiện có 306 dòng giá có nguồn, do Claude tra trực tiếp hoặc do tác tử Haiku tra rồi được kiểm. Với những điểm máy không tìm được, nhóm dùng một file Excel: thành viên dán link bài viết vào cột màu vàng, Claude đọc trang, trích con số và kiểm lại trước khi nhập. Đợt đầu, 102 link mang về thêm 16 giá và 13 giờ.

### [3:08] Slide 9: Không có nguồn thì mặc định, nhưng luôn gắn cờ

**Trên slide:**

Cột nguồn đi kèm từng giá trị
Giá trị cờ | Ý nghĩa
manual | Tra tay hoặc tác tử, có link và ngày nguồn
osm | Lấy từ thẻ OpenStreetMap
default_free | Mặc định miễn phí: chùa, bãi biển công cộng
default_category | Mặc định theo loại, chưa kiểm chứng
missing | Chưa có: để trống, không phải miễn phí
Đề xuất xử lý dữ liệu thiếu (chờ nhóm duyệt)
- Có cổng bán vé: lấy giá giữa của cùng loại, gắn cờ
- Không có cổng: giá 0, mở cả ngày, gắn cờ
- Không thực sự tham quan được: đề xuất loại
- Chạy thử mô hình với giá × 0,5 và × 1,5 để đo độ nhạy

**Lời đọc:**

Khi không có nguồn, dữ liệu dùng giá trị mặc định theo loại, nhưng luôn gắn cờ trong cột nguồn, để người dùng mô hình biết giá trị nào chưa kiểm chứng. Ô giá để trống nghĩa là chưa biết, không phải miễn phí. Nhóm đang cân nhắc cách lấp phần thiếu: điểm có cổng dùng giá giữa của cùng loại, điểm không có cổng tính bằng không, và chạy thử mô hình với giá tăng giảm một nửa để xem kết quả có nhạy hay không.

### [3:31] Slide 10: Ma trận đường bộ tính bằng OSRM tự chạy

**Trên slide:**

- 35: ma trận (34 tỉnh + 1 ma trận toàn quốc cho điểm tham quan)
- 47 m: trung vị (từ điểm tham quan tới đường ô tô gần nhất)
- OSRM v6 chạy trên Docker, bản đồ đường OpenStreetMap, hồ sơ ô tô
- Mỗi cặp điểm có quãng đường (m) và thời gian (giây); ma trận không đối xứng
- Đảo không nối đường bộ (Côn Đảo, Phú Quốc, Lý Sơn…) để trống, không tính sai
- Giới hạn: thời gian lúc đường thông thoáng, chưa tính kẹt xe

**Lời đọc:**

Bước bảy thay khoảng cách đường chim bay bằng quãng đường đường bộ thực tế. Nhóm tự chạy công cụ định tuyến O S R M trên bản đồ OpenStreetMap, tạo 35 ma trận quãng đường và thời gian, gồm 34 tỉnh và một ma trận toàn quốc. Các đảo không có đường bộ nối đất liền được để trống thay vì tính sai. Giới hạn là thời gian đi tính lúc đường thông thoáng, chưa có kẹt xe.

### [3:54] Slide 11: Cả nhóm duyệt trên một trang web chung

**Trên slide:**

[Hình: ảnh chụp trang duyệt, bản đồ bên trái, danh sách điểm bên phải]
- Bản đồ, bộ lọc theo tỉnh, loại, nguồn
- Bấm Giữ, Loại, Gộp, sửa tọa độ và ghi chú
- Lựa chọn lưu chung cho cả nhóm
- Claude đọc lại và chạy lại toàn bộ quy trình

**Lời đọc:**

Bước cuối là trang duyệt. Toàn bộ điểm hiện trên bản đồ, có bộ lọc theo tỉnh, loại và nguồn dữ liệu. Thành viên bấm giữ, loại, gộp hoặc ghi chú ngay trên trang, lựa chọn được lưu chung. Claude đọc lại các lựa chọn này và chạy lại toàn bộ quy trình để ra bộ dữ liệu mới.

### [4:13] Slide 12: Nguyên tắc xuyên suốt

**Trên slide:**

- Có nguồn hoặc gắn cờ: mọi giá trị đều biết từ đâu ra
- Máy đề xuất, người quyết: quyết định của nhóm luôn ghi đè
- Kiểm lại bằng script: link phải chứa đúng con số được nhập
- Chạy lại được: mọi bước là script, dựng lại từ đầu bằng một chuỗi lệnh
Việc tiếp theo
- Nhóm chốt cách xử lý dữ liệu thiếu
- Tiếp tục tra tay giá và giờ
- Bổ sung giá ăn, giá phòng nếu mô hình cần

**Lời đọc:**

Tóm lại, bốn nguyên tắc xuyên suốt là: mọi giá trị có nguồn hoặc được gắn cờ, máy chỉ đề xuất còn nhóm quyết định, mọi con số được kiểm lại bằng script, và toàn bộ quy trình chạy lại được từ đầu. Việc tiếp theo là nhóm chốt cách xử lý dữ liệu thiếu, tiếp tục tra tay giá và giờ, và bổ sung giá ăn, giá phòng nếu mô hình cần. Cảm ơn đã theo dõi.


## Video 3: Giờ mở cửa và thống kê bộ dữ liệu chuẩn hóa

Cách tra giờ trên Google Maps, quy tắc chuẩn hóa và lọc, kết quả từng loại, thống kê file data/diem_du_lich_schema_nhom.csv bản 1.755 dòng (đã bỏ quán cà phê, bỏ 79 điểm tham quan sau rà soát, đã tra giá). Số liệu ngày 28/10/2026.

### [0:00] Slide 1: Giờ mở cửa và bộ dữ liệu chuẩn hóa

**Lời đọc:**

Video này trình bày cách nhóm lấy giờ mở cửa cho các địa điểm, và thống kê lại file dữ liệu chuẩn hóa dùng cho thuật toán BSCO. Số liệu chốt ngày 28 tháng 10 năm 2026.

### [0:13] Slide 2: Vì sao cần giờ mở cửa

**Lời đọc:**

Vì sao cần giờ mở cửa? Đề cương khóa luận yêu cầu lịch trình phải thỏa ràng buộc giờ mở cửa của từng địa điểm. Trước đợt này, phần lớn địa điểm chỉ có giờ mặc định theo loại hình, ví dụ bảo tàng 8 giờ đến 17 giờ, quán ăn 10 giờ đến 21 giờ. OpenStreetMap có giờ nhưng chỉ cho một phần nhỏ địa điểm.

### [0:33] Slide 3: Tra tay trên Google Maps, không dùng API

**Lời đọc:**

Nhóm tra giờ trên Google Maps theo cách một người dùng bình thường vẫn làm, không dùng API. Với mỗi địa điểm, nhóm tìm theo tên kèm tỉnh, chọn kết quả nằm gần tọa độ trong dữ liệu, mở bảng giờ đủ 7 ngày rồi lưu lại, kèm khoảng cách giữa kết quả và tọa độ gốc. Giá trên Google Maps không được dùng.

### [0:52] Slide 4: 7 ngày → một cặp giờ mở, giờ đóng

**Lời đọc:**

Bảng giờ 7 ngày được chuẩn hóa về một cặp giờ mở và giờ đóng. Nếu có nghỉ trưa, lấy khoảng dài hơn. Ví dụ Shrimp Garden mở 11 giờ 30 đến 14 giờ 30 và 17 giờ đến 22 giờ, ghi nhận 17 giờ đến 22 giờ. Mở cửa cả ngày ghi 0 giờ đến 23 giờ 59. Nếu giờ khác nhau giữa các ngày, lấy khung giờ xuất hiện nhiều nhất trong tuần. Toàn bộ lịch theo ngày vẫn được giữ ở cột ghi chú.

### [1:21] Slide 5: Hai kiểu “đóng cửa” trên Google Maps

**Lời đọc:**

Hai quy tắc khác. Google Maps có hai kiểu chữ đóng cửa. Nếu ghi đóng cửa kèm giờ mở lại, đó chỉ là lúc tra đang ngoài giờ, nhóm vẫn lấy bảng giờ như bình thường. Nếu ghi tạm thời đóng cửa hoặc đóng cửa vĩnh viễn, Maps không có bảng giờ, nhóm giữ giờ cũ và chuyển địa điểm sang trạng thái cần kiểm, không xóa. Khi Google Maps và OpenStreetMap khác nhau, nhóm ưu tiên Google Maps và ghi lại giờ cũ để đối chiếu.

### [1:49] Slide 6: Maps không phải lúc nào cũng ra đúng chỗ

**Lời đọc:**

Google Maps không phải lúc nào cũng trả về đúng địa điểm. Tìm Sunshine Kiên Giang lại ra một trường mầm non cách 117 ki lô mét. Tìm một quán ăn ở Cần Thơ lại ra quán khác cách 4 ki lô mét. Vì vậy nhóm loại mọi kết quả cách tọa độ gốc quá 3 ki lô mét, loại kết quả quảng cáo, và với quán ăn thì tên trên Maps phải khớp với tên trong dữ liệu.

### [2:11] Slide 7: 806 điểm tham quan tra → 393 điểm nhận giờ

**Lời đọc:**

Kết quả với điểm tham quan. Nhóm tra 806 điểm. 38 điểm không tìm thấy hoặc chỉ ra nơi quá xa, 346 điểm có trên bản đồ nhưng không ghi giờ. 406 điểm có bảng giờ, và 393 điểm được nhận sau khi lọc. Ngoài ra 16 điểm đang ngưng hoạt động, gồm 11 điểm tạm thời đóng cửa như Nhà thờ Đức Bà và 5 điểm đóng cửa vĩnh viễn, được chuyển sang cần kiểm.

### [2:37] Slide 8: 617 nhà hàng tra → 268 quán nhận giờ

**Lời đọc:**

Với quán ăn, nhóm chỉ tra 617 nhà hàng. 2 lượt tra bị lỗi, 148 lượt không ra đúng quán, 106 quán không ghi giờ. 361 quán có giờ hoặc ghi ngưng hoạt động, 336 quán nằm trong phạm vi 3 ki lô mét. Sau khi so tên, 268 quán được nhận giờ từ Google Maps, và 32 quán ngưng hoạt động được chuyển sang cần kiểm. Với khách sạn, nhóm thử tra mẫu và thấy Google Maps không ghi giờ mở cửa, nên khách sạn giữ mặc định mở 24 giờ.

### [3:09] Slide 9: Thống kê file diem_du_lich_schema_nhom.csv (1.755 dòng)

**Lời đọc:**

Bây giờ là thống kê file chuẩn hóa. Nhóm đã bỏ 447 quán cà phê, vì lịch trình chỉ cần chỗ ăn bữa chính. Sau đó nhóm rà lại điểm tham quan và bỏ thêm 79 điểm, chủ yếu là điểm trùng lặp, điểm nằm trong một cụm chung vé như phố cổ Hội An hay Hoàng thành Huế, và nơi khó đưa vào tour. File còn 1755 dòng, phủ đủ 34 tỉnh thành, gồm 733 điểm tham quan, 682 quán ăn và 340 khách sạn. Mỗi dòng có đủ các cột theo bảng 3 chấm 5 của báo cáo, cộng thêm loại, nhóm, tỉnh và trạng thái.

### [3:44] Slide 10: 625 dòng từ Google Maps, 53% vẫn là mặc định

**Lời đọc:**

Về nguồn của giờ mở cửa: 625 dòng lấy từ Google Maps, 70 dòng tra thủ công có nguồn, 126 dòng từ OpenStreetMap. 934 dòng, tức khoảng 53 phần trăm, vẫn dùng giờ mặc định. Phần mặc định gồm 353 quán ăn, 292 khách sạn và 289 điểm tham quan.

### [4:06] Slide 11: Khung giờ phổ biến

**Lời đọc:**

Các khung giờ phổ biến. Ở điểm tham quan, mở cả ngày có 123 điểm, 8 giờ đến 17 giờ có 98 điểm, 7 giờ đến 17 giờ có 97 điểm. Ở quán ăn, khung 10 giờ đến 21 giờ, cũng là giờ mặc định, chiếm 358 quán. Với 268 quán có giờ từ Google Maps, giờ đóng cửa phổ biến nhất là 22 giờ và 23 giờ.

### [4:31] Slide 12: Cột chi phí: tra Google 183 điểm → 85 có giá

**Lời đọc:**

Cột chi phí. Với 183 điểm tham quan còn thiếu giá, nhóm tra Google từng điểm và ghi lại nguồn. 85 điểm tìm được giá, 98 điểm không có giá công bố nên để trống. Hiện 273 điểm có giá, 362 điểm miễn phí như chùa, bãi biển, phố đi bộ, còn 98 điểm chưa biết. Điểm đắt nhất là VinWonders Phú Quốc với 1 triệu 50 nghìn đồng. Quán ăn và khách sạn dùng giá mặc định theo loại: nhà hàng 250 nghìn một người một bữa, khách sạn 1 triệu 530 nghìn một đêm.

### [5:04] Slide 13: Thời gian tham quan, trạng thái, tỉnh

**Lời đọc:**

Các cột còn lại. Thời gian tham quan phổ biến nhất của điểm tham quan là 60 phút, quán ăn mặc định 60 phút. 47 dòng đang ở trạng thái cần kiểm, gồm 15 điểm tham quan và 32 quán ăn. Về phân bố, Thành phố Hồ Chí Minh nhiều nhất với 214 dòng, ít nhất là Sơn La với 20 dòng.

### [5:25] Slide 14: Giới hạn và việc tiếp theo

**Lời đọc:**

Giới hạn và việc tiếp theo. Giờ từ Google Maps chưa được đối chiếu với nguồn thứ hai. Giá quán ăn và khách sạn mới là mức mặc định, chưa theo từng cơ sở. 98 điểm tham quan chưa có giá. Vài tỉnh còn rất ít quán ăn, như Thanh Hóa chỉ còn 1 quán. Dù vậy, mọi dòng đã có đủ giờ mở và giờ đóng, nên file có thể đưa vào thuật toán ngay.
