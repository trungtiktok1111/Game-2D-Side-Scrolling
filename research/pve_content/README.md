# Luyện cấp, phó bản, phần thưởng, kinh tế và nhiệm vụ v0.1
25/12/2026 — Game-2D-Side-Scrolling. Bổ sung phần 1–5 của lộ trình [kiến trúc](../../docs/game-design/Game_System_Architecture_and_Development_Review_v1.0.md). Không mở lại kiểm nghiệm combat. Quy tắc tham chiếu và mô hình thuần, chưa phải runtime/máy chủ đã triển khai, chưa duyệt các thông số kinh tế. Dùng trực tiếp catalog quái/Boss và progression_core hiện có.

## 1. Luyện cấp
- 150 mốc luyện cấp, đúng một mốc cho mỗi cấp 1–150, mở ngay khi nhân vật chính đạt cấp tương ứng. Có thể chơi bãi cũ. Không có cổng lực chiến cứng; không tự tăng sức mạnh quái khi người chơi mạnh.
- Mốc C1–4: một đợt hai quái. Mốc C5–150: ba quái, mỗi mốc chia hết cho 5 từ C30 có bốn quái. Dùng ID quái đúng dải và cấp cố định từ catalog. Không bắt buộc lặp một bãi; người chơi chọn mốc đã mở. Bản đầu luyện cấp solo 1 chính + tối đa 4 thẻ; phó bản cho cả solo/party.
- Đề xuất lặp trận khi người chơi bật tùy chọn ngoài trận, tự dừng khi thua, yêu cầu dừng, mất kết nối quá giới hạn hoặc không đủ điều kiện. Không có EXP offline/nhận thưởng trận chưa thực sự hoàn thành. Không bắt buộc có stamina trong bản tham chiếu.
- Nhân vật chính nhận EXP riêng, không trừ vào Tu vi đan dùng cho hiệp khách. Dùng bảng XP đã có của progression_core làm đề xuất cho chính, không tạo đường tăng trưởng thứ hai tùy tiện. Mỗi cấp +10 tiềm năng tự do theo quyết định trước; chưa tự cộng điểm. Thẻ dùng kho XP chung, không nhân phần thưởng theo số thẻ trên trận. C150 chính dừng nhận XP; thẻ vẫn nhận tu vi.
- Bãi thấp: chênh cấp chính 0–5 nhận 100% EXP chính; 6–15 nhận 50%; từ 16 nhận 0 EXP chính. Người cấp cao giúp bạn vẫn nhận đầy đủ phần thưởng cá nhân khác (item đúng cấp ải, tu vi thẻ và vật liệu cố định); không hạ hiệu quả đầu tư hay thay đổi chỉ số trận. Đây là cơ chế tránh farm EXP chính ở bãi quá thấp, cần duyệt và có thể thay sau trải nghiệm thật.

## 2. Phó bản
16 phó bản hành trình, 3 wave/phó bản; solo và tổ đội dùng cùng ID, cấp quái, cấu trúc wave, điều kiện và bảng thưởng. Cấp mở lần lượt 5/15/25/35/45/55/65/75/85/95/105/115/125/135/145/150. Không yêu cầu phó bản trước mới luyện cấp; không ép người chơi phải có bạn để qua tuyến chính. 
| Dải | Phó bản |
|---|---|
|1–29|Thanh Trúc Tiểu Kính (5), Hắc Phong Sơn Trại (15), Trấn Cốc Mật Đạo (25)|
|30–59|Hoàng Sa Cổ Lộ (35), Hàn Uyên Thủy Động (45), Kim Sa Đao Vực (55)|
|60–89|Hàn Nham U Cốc (65), Thiên Mộc Linh Đài (75), Huyền Nham Thạch Điện (85)|
|90–119|Tử Kim Cổ Quan (95), U Cốc Độc Trận (105), Huyền Thổ Địa Cung (115)|
|120–149|Thiết Vân Kiếm Các (125), Cửu Diệp U Lâm (135), Thiên Hỏa Huyền Điện (145)|
|150|U Mộc Thiên Cảnh (150)|

Wave 1: ba quái thường; Wave 2: một tinh anh và hai quái thường; Wave 3: Boss (từ cấp 30 có một quái chống chịu đi cùng). 5 quái đồng thời tối đa; dùng giới hạn 180 giây cho toàn encounter (đề xuất cách áp dụng tham số AI), giữa wave 1 giây, không mặc định hồi đầy HP/hồi sinh; tại timestamp cuối xử lý hết sự kiện hợp lệ rồi mới xác định thắng/thua theo AI. Thắng khi diệt hết đối thủ của wave cuối và đội còn sống; cả hai bên chết hết hoặc hết giờ là không hoàn thành. Không thưởng nhặt từng wave để chống khai thác bỏ trận; trận thua, timeout, rút lui không mất đồ/thẻ và không có thưởng thành công. Giới hạn lượt **chiến thắng** theo [quy định lượt phó bản v0.3](Dungeon_Entry_Policy.md): chung một phó bản, 3 lượt thắng miễn phí và tối đa 3 lượt thắng bổ sung tốn vé; chỉ trừ lượt/vé khi thắng, không trừ khi thất bại. Chu kỳ reset mỗi ngày vẫn là đề xuất.

## 3. Tổ đội
- Solo: chính + tối đa 4 thẻ. 2/3/4/5 người: chính của mỗi người bắt buộc, số thẻ trống lần lượt 3/2/1/0; đội trưởng chọn tối đa 2 thẻ/người, giới hạn 5 đơn vị. Cho phép đội chưa đầy nếu tất cả đã sẵn sàng; không cưỡng ép bổ sung thẻ. Tái dùng core.formation để kiểm quyền, chủ sở hữu và giới hạn; mọi thành viên cần lượt cá nhân còn hiệu lực, cùng một bộ đếm cho solo/tổ đội. Dùng entry_policy.admit để giữ chỗ không trừ lượt sau xác nhận roster; entry_policy.settle_admitted xác nhận kết quả, chỉ trừ lượt/vé khi thắng, giải phóng giữ chỗ khi thua.
- Tất cả thành viên đủ cấp mở ải, xác nhận ready; khóa snapshot, cấp, đội hình và version trước trận. Không được sửa roster hoặc đồ đang khóa, không thêm người giữa trận. Server có nguồn duy nhất cho seed và kết quả. Prototype logic không phải dịch vụ xác thực.
- Nếu mất mạng, cho tái kết nối đúng run đang diễn ra; đề xuất vẫn để AI của nhân vật locked tiếp tục đánh. Thành viên mất mạng vẫn hợp lệ nếu còn nằm trong roster bắt đầu và trận được server xác nhận thắng; không yêu cầu thao tác tay trong game auto. Quy tắc phạt AFK có chủ đích và timeout phòng chờ chốt khi triển khai online.
- Mỗi người có một receipt theo cặp ID trận/tài khoản, không chia phần thưởng 5 người, không nhân 5 lần cho một người. Clear lần đầu được tính theo account+encounter, dùng chung solo/party. Thắng cả đội mở ghi nhận cho mọi người hợp lệ; chết trong trận không loại khỏi thưởng. Khi hỗ trợ người khác lần nữa vẫn có thưởng lặp. Khi replay receipt chỉ trả kết quả cũ, không cấp lại.
- Model thuần settle cập nhật EXP chính và EXP thẻ/đan/ấn bằng core.apply. Gear/đá là intent cố định để gọi gear_state; không tạo kho song song. DB thực cần gộp mọi cập nhật, receipt, clear và giao dịch gear cùng transaction (hoặc outbox idempotent có bảo đảm phục hồi); không coi hàm này là đã bảo mật server. Run đã thành công phải lưu outcome và grants, không được tạo lại ID; chống concurrent replay khi triển khai.

## 4. Phần thưởng và XP
E(L) là lượng EXP lên cấp tiếp theo theo bảng XP hiện có (C150 dùng E(149) để tính tu vi thẻ, EXP chính = 0). Làm tròn lên theo từng khoản.
| Hoạt động | EXP chính | Tu vi thẻ | Đan đột phá | Ấn phẩm | Đá cường hóa | Trang bị |
|---|---:|---:|---:|---:|---:|---|
|Luyện cấp thắng|10% E|16% E|1 từ C20|1 từ C10|T|8% có một món|
|Phó bản thắng lặp|25% E|40% E|2T|3T|4T|25% có một món|
|Thưởng thêm phó bản lần đầu|20% E|20% E|5T|10T|5T|bảo đảm tổng 1 món|
T = tầng mốc cấp của quái/ải, 1–6. Lần đầu train_001 đảm bảo áo trắng C1 thay cho roll ngẫu nhiên để hướng dẫn trang bị. Các lượt khác dùng bảng. Một trận tối đa một món, item cấp đúng cấp encounter, +0, bound theo chủ, vũ khí nếu trúng đúng nhánh chính của người nhận. Slot chọn đều 6 vị trí, kiểu tiêu chuẩn. RNG server sinh độc lập theo run/owner; lưu kết quả trước khi cam kết thưởng. Không nhập lại hệ số sức mạnh món đồ ở đây.

### Tỷ lệ màu có điều kiện khi nhận được trang bị (%)
| Cấp | Trắng | Lục | Lam | Tím | Vàng | Cam | Đỏ | Đen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|1–29|70|24|6|0|0|0|0|0|
|30–59|53|28|13|5|1|0|0|0|
|60–89|45|27|15|8,5|3,5|1|0|0|
|90–119|40|26|16,5|10|5|2|0,5|0|
|120–149|35|25|18|11|6,5|3|1,3|0,2|
|150|31|24|18,5|12,5|7,5|4|2|0,5|
Mỗi dòng tổng 100%; trong các màu đã mở, màu quý khó nhận hơn. Ví dụ C150 phó bản lặp có 25% nhận món và 0,5% trong số món là đen, nên cơ hội đen trên một lần thắng = 0,125% (kỳ vọng 1/800 trận, không phải cam kết). Mức này là thông số thử thiết kế cần xem lại khi có thời gian chơi/giá trị kinh tế thật; không phải số đã được chủ dự án duyệt. Không chạy mô phỏng để chứng minh điều hiển nhiên, không dùng hệ số này để đổi sức mạnh màu. Tỷ lệ hiệp khách chiêu mộ riêng chưa chốt, không dùng tỷ lệ gear cho thẻ.

## 5. Nguồn thu và tiêu hao
| Tài nguyên | Nguồn | Tiêu |
|---|---|---|
|EXP chính|Luyện cấp, phó bản, nhiệm vụ sau này|Tự tăng cấp theo XP, không chi tiêu như tiền|
|Tu vi thẻ (XP kho)|Luyện cấp, phó bản, nhiệm vụ|Nạp hồ sơ tu luyện qua core.train, kế thừa giữ luật cũ|
|Đột phá đan|Luyện cấp/phó bản/nhiệm vụ|Mở tầng thẻ 10/25/50/90/150 như core|
|Ấn phẩm|Phó bản, luyện cấp, nhiệm vụ, thẻ trùng|Nâng phẩm chất theo 20/40/80/160/320/640/1280 như core|
|Đá cường hóa|Luyện cấp, phó bản, nhiệm vụ|Cường hóa theo gear_state: nấc mới × (grade+1) × tầng cấp món|
|Trang bị|Drop, thưởng một lần|Mặc/đổi/nâng cấp; chưa thêm phân giải/bán/giao dịch|
|Hiệp khách|Nhiệm vụ tân thủ; sự kiện/chiêu mộ sau|Sử dụng/tu luyện, không hy sinh thẻ|
Ghi nhận Nguyên Bảo, Nguyên Bảo khóa (không giao dịch giữa người chơi, có thể kiếm hạn chế, đặc biệt qua sự kiện), và ý tưởng dùng Nguyên Bảo mua Vé Phó Bản. Tạm hoãn toàn bộ thiết kế tiền tệ/giá/shop/nạp và phạm vi sử dụng Nguyên Bảo khóa. Không tạo vàng/tiền tệ khác không có sink. Không thêm nhiễu như 10 loại tiền. Tỷ lệ drop và giá công sức là ứng viên; thời gian trận chưa được đo ở runtime nên chưa có cam kết EXP/giờ. Tách vấn đề “đủ dữ liệu để phát triển gameplay” khỏi “duyệt nền kinh tế thương mại”.

## 6. Nhiệm vụ dẫn dắt
8 nhiệm vụ với điều kiện rõ ràng: Nhập Môn (tạo chính), Khai Mạch (phân điểm hợp lệ, tối thiểu một sinh khí để có HP, không ép phân 100 điểm), Sơ Nhập Giang Hồ (clear train_001), Hộ Thân Lợi Khí (mặc món được thưởng), Kết Giao Hiệp Khách (chọn 1 trong 2 thẻ trắng Tuệ/độc theo ID hk_tl_quyen hoặc hk_nd_dao trong catalog; được thưởng một lần bằng core.recruit), Đồng Tâm Tu Luyện (nạp XP thẻ), Tiểu Thí Phong Mang (clear dungeon_005), Hiệp Lực Đồng Hành (optional: clear phó bản party). Quest cuối không khóa tuyến solo.
Từng quest ID và prerequisite/reward có trong JSON. Nếu đạt sự kiện từ trước thì đọc trạng thái máy chủ, không ép làm lại hành động. Chọn thẻ trực tiếp từ catalog, dùng tên hiện có của hai thẻ (Viên Nghiêm hoặc Mạc Tử Xà); không tạo nhân vật mới. Đã sở hữu thẻ có thể nhận theo quy tắc thẻ trùng cũ. Quest reward là giao dịch riêng account+quest_id, một lần; mô hình hiện chỉ có đặc tả tĩnh quest, chưa có state machine nhận nhiệm vụ. Không coi là hoàn thành UI.

## 7. Kết quả và bước tiếp
[Catalog](content_v0.1.json), [logic tham chiếu](content.py), [kiểm tra](test_content.py) — một lần chạy `python -m unittest -v`, 6/6 nhóm đạt: 166 encounter hợp lệ (150 luyện cấp, 16 phó bản), 6 bảng màu, 150 ngưỡng XP, party 5 người thưởng riêng và replay, từ chối điều kiện lỗi, cap cấp và chuỗi 8 quest. Không mô phỏng chiến đấu thực tế, không chạm workflow cũ. 
Bước kế tiếp: dựng gameplay thực tế một lát chơi nhỏ có thể hoàn thành (tạo nhân vật → luyện cấp → thưởng → lên cấp/hiệp khách → phó bản). Kết nối adapter NPC và event combat sẵn có, nhận result xác thực; giữ số liệu kinh tế ở dạng dữ liệu có thể điều chỉnh. Mốc C1–30 thử nội bộ, lộ trình thương mại C150 giữ nguyên. 
