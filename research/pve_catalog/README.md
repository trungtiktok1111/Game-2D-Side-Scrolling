# Hệ thống quái vật và Boss v0.1 — 25/12/2026
Dự án Game-2D-Side-Scrolling độc lập. Theo quyết định chuyển sang phần mới, lấy kết quả sức mạnh gần nhất (run 51698197451) làm tham chiếu; không mở lại các nghiên cứu cũ. Cổng cân bằng tổng thể trước đó vẫn chưa đạt; không tuyên bố đã cân bằng sản xuất. Đây là đặc tả PvE, chưa có adapter runtime cho quái.

## 1. Danh mục khởi đầu (30 đối tượng)
Mỗi cấp có 3 quái thường đại diện ba lối tấn công, 1 tinh anh và 1 Boss. Cả 5 hệ xuất hiện trong mỗi dải; không áp phẩm chất thẻ lên quái.

| Cấp | Quái chống chịu | Quái linh hoạt | Quái đánh xa | Tinh anh | Boss |
|---|---|---|---|---|---|
|1–29|Sơn Lâm Tiểu Hổ|Hắc Phong Tiểu Tặc|Thanh Trúc Yêu Hồ|Thiết Tí Sơn Tặc|Trấn Cốc Hùng Vương|
|30–59|Hoàng Sa Thạch Vệ|Hỏa Vũ Đao Khách|Bích Xà Ẩn Sĩ|Hàn Uyên Thủy Sứ|Kim Sa Đao Vương|
|60–89|Hàn Nham Lang Vệ|Xích Diệm Du Hiệp|Thiên Mộc Linh Sứ|Kim Giáp Hộ Vệ|Huyền Nham Thạch Quân|
|90–119|Tử Kim Hổ Vệ|U Cốc Độc Khách|Bạch Lãng Linh Sứ|Liệt Dương Hỏa Sứ|Huyền Thổ Ma Tướng|
|120–149|Thiết Vân Kiếm Vệ|Huyền Sa Kỵ Vệ|Hàn Quang Huyền Sứ|Cửu Diệp Độc Sứ|Thiên Hỏa Ma Quân|
|150|Kim Quang Thiên Vệ|Xích Phong Hỏa Vệ|Bích Lạc Thủy Sứ|Huyền Nham Hộ Pháp|U Mộc Linh Tôn|

## 2. Chỉ số
B(L)=100+10×(L−1), cấp nguyên 1–150. Dùng điểm thuộc tính tương thích quy chuẩn combat: mỗi nhóm nhân tỷ lệ dưới đây rồi làm tròn half-up một lần. Công chỉ vào đúng loại công của quái; loại còn lại là 0. Không áp ngân sách cộng điểm của người chơi lên NPC. Không nhân hệ số sức mạnh lần hai. HP=10×Sinh khí; Chính xác hiệu dụng=100+điểm chính xác; dùng Ngũ Hành và pipeline công/thủ, né/chính xác hiện có, không ép min damage.

| Vai trò | Sinh khí | Công | Ngoại phòng | Nội phòng | Thân pháp | Chính xác thêm |
|---|---:|---:|---:|---:|---:|---:|
|Quái chống chịu|35%|29%|11%|8%|5%|8%|
|Quái linh hoạt|28%|34%|8%|8%|9%|9%|
|Quái đánh xa|23%|33%|7%|8%|6%|11%|
|Tinh anh|85%|38%|13%|13%|7%|12%|
|Boss|210%|46%|16%|16%|6%|15%|

Tăng chủ yếu sinh lực Boss để tạo trận dài hơn thay vì tăng đồng loạt sức công phòng. Các tỷ lệ là ứng viên thiết kế đầu tiên, không tự động điều chỉnh theo lực chiến hay số người đang chơi. Cùng ID quái và cấp luôn sinh cùng chỉ số, dù solo hay tổ đội.

| Cấp | HP quái chống chịu | HP tinh anh | HP Boss | Công Boss |
|---:|---:|---:|---:|---:|
|1|350|850|2.100|46|
|30|1.370|3.320|8.190|179|
|60|2.420|5.870|14.490|317|
|90|3.470|8.420|20.790|455|
|120|4.520|10.970|27.090|593|
|150|5.570|13.520|33.390|731|

## 3. Chiến đấu và võ công NPC
- Quái thường: chỉ đánh cơ bản 100% công, theo tầm cố định; ưu tiên mục tiêu gần nhất còn hợp lệ. Nhóm chống chịu/linh hoạt cận chiến; nhóm đánh xa 7u. Chu kỳ 1,3–1,6 giây tùy vai trò.
- Tinh anh: thêm một võ công 130% công, tối đa 2 mục tiêu, hồi 15 giây, xuất chiêu 1 giây; cận chiến hoặc tầm xa theo loại công đã ghi trong dữ liệu.
- Boss: một đánh cơ bản và hai kỹ năng. Skill chính 150% công, tối đa 3 mục tiêu, hồi 14 giây, báo trước 1,4 giây, lần đầu sẵn sàng sau 14 giây. Skill phụ hồi 18 giây: hoặc hộ thể 15 điểm % trong 3 giây, hoặc công kích 120% tối đa 2 mục tiêu, hoặc công kích 80% và tổng DOT 60% chia 3 tick. Không khóa hành động cưỡng bức hoặc cơ chế yêu cầu né tay. Hộ thể là hiệu ứng miễn thương có thời hạn, không phải trạng thái bất tử.
- Keyframes/animation telegraph chỉ giúp người chơi nhìn rõ hành động. Thắng phụ thuộc thuộc tính, kỹ năng, đội hình, khắc hệ và AI tự động. Hai mục tiêu cùng khoảng cách: quy tắc tie-break ổn định của AI; front_arc trong side-scrolling chọn mục tiêu hợp lệ theo hướng đang đối diện gần nhất, line theo các vị trí trên trục ngang; một mục tiêu chỉ nhận một hit của skill cùng sự kiện.
- DOT chỉ gắn lên mục tiêu bị đòn hợp lệ; dùng loại công kế thừa và quy tắc DOT/kháng trong master, không phải trừ HP tuyệt đối, không áp dụng phòng/khắc hệ hai lần. Làm mới thời hạn cùng nguồn, không cộng chồng cùng nguồn. Không thêm hồi máu cho NPC. Chết trong windup hủy kỹ năng; các hiệu ứng hộ thể kết thúc khi chết.
- Phong cách hài hước ở biểu cảm như hổ giật mình, tên cướp loạng choạng, hùng vương ôm đầu khi trúng đòn; không đặt tên đùa cho kỹ năng nghiêm túc.

## 4. Luật gặp quái dùng cho bước phó bản
Tối đa 5 quái đồng thời trong một đợt, 180 giây/encounter theo AI hiện có, 1 giây giữa đợt. Đề xuất không tự hồi đầy HP hoặc hồi sinh giữa đợt; không chữa trị ngoài cơ chế hợp lệ. Luyện cấp dùng nhóm quái thường; tinh anh và Boss là nội dung thử thách do định nghĩa encounter quyết định. Không tự tăng sức mạnh theo số người vì tổ đội tồn tại để giúp qua khó khăn. Cùng một phó bản solo/party dùng đúng quái và cấp đã công bố; có thể có chế độ độ khó khác được chọn công khai trước trận. Chưa chốt lượng quái/đợt, EXP, bảng rơi đồ, lượt vào hoặc phần thưởng: đây là hệ thống tiếp theo, không trùng thiết kế quái.

## 5. Dữ liệu và nghiệm thu phạm vi thiết kế
[Catalog JSON](monster_catalog_v0.1.json) chứa ID ổn định, ngũ hành, loại công, hành vi, range, skill, bộ hệ số, snapshot mốc đầu mỗi dải. [Generator](build_catalog.py) tạo dữ liệu và kiểm một lần: 30 ID, 18 thường/6 tinh anh/6 boss, bao phủ 150 cấp, 750 cấu hình quái-cấp; HP dương, công đúng loại, chỉ số không giảm, giới hạn skill hợp lệ, mỗi cấp đúng 5 archetype. Kết quả đạt. Không chạy lại mô phỏng PvP; chưa thử chiến đấu quái thật. Không sửa simulator hiện hành, không thêm workflow. Không coi thông số Boss là cân bằng sản xuất; tiếp tục ngay phần luyện cấp/phó bản và cũng không lặp lại định nghĩa quái.
