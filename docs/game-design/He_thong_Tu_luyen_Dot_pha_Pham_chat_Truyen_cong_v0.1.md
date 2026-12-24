# Hệ thống luyện cấp, đột phá, phẩm chất và truyền công hiệp khách v0.1
24/12/2026 — DỰ THẢO CẦN DUYỆT. Dự án Game-2D-Side-Scrolling, không liên quan Sơn Hà.
Nguồn: [Lộ trình hiệp khách](Lo_trinh_va_Hiep_khach_The_bai_v0.1.md), [quyết định nhân vật chính +10](Potential_10_Approved_and_Audit_v0.1.md). Bảng hiệp khách v0.1 là ứng viên, chưa nghiệm thu chiến đấu. Quy tắc +10 chỉ áp cho nhân vật chính. Không sửa combat hay workflow đang chạy.

## 1. Tách bốn lớp phát triển
- **Danh tính thẻ**: ID, môn phái, nhánh, hệ, bộ võ công riêng, phẩm chất gốc và phẩm chất hiện tại. Không chuyển danh tính, phẩm chất, võ công riêng khi truyền công.
- **Hồ sơ tu luyện**: ID duy nhất, tu vi đã đầu tư (EXP tích lũy nguyên), tầng đột phá đã mở (1–6), nhật ký chi phí đột phá. Cấp hiệu dụng được tính từ EXP, tầng và cấp nhân vật chính, không lưu song song một cấp có thể lệch. Mỗi thẻ sở hữu tối đa một hồ sơ; mỗi hồ sơ gắn đúng một thẻ hoặc chưa gắn. Bốn thẻ solo tối đa; kho có thể lớn hơn. Không tự động cộng điểm vào nhân vật chính.
- **Trang bị**: nguồn riêng; không tính trùng vào ngân sách phẩm chất hoặc EXP; thiết kế sau.
- **Tài nguyên chung**: Tu vi đan (đơn vị EXP), Đột phá đan, Ấn phẩm (dùng nâng màu). Ba tài nguyên độc lập; chưa quyết định tốc độ rơi, giá, mua bán. Không dùng quy đổi tiền/tỷ lệ chiêu mộ chưa chốt.

## 2. Luyện cấp hiệp khách
- Mọi phẩm chất có cấp tối đa 150; cấp hiệu dụng không vượt nhân vật chính. Cấp 1 EXP=0. Chiến đấu và nhiệm vụ thưởng EXP hiệp khách vào kho chung mỗi tài khoản, một lần theo reward ID; không nhân số thẻ lên trận và không chia mất phần thưởng người khác khi tổ đội. Vật phẩm EXP cũng vào kho chung.
- Tiêu EXP kho vào hồ sơ thẻ thủ công, cho phép tự động theo lựa chọn người chơi. Lưu EXP đã nạp nguyên và không làm mất phần lẻ quá mốc đột phá. EXP dư vượt nhu cầu cấp 150 không nạp, vẫn trong kho. Có thể nạp vượt cấp hiệu dụng do khóa tầng/cấp chính, nhưng không vượt tổng XP C150; UI báo “tu vi bảo lưu”.
- Cùng một công thức EXP cho mọi phẩm chất nhằm chuyển công không hao hụt, thuận lợi thay đổi đội hình. Tướng cao màu không tốn EXP hơn; độ hiếm/Ấn phẩm/đặc tính võ học bảo toàn giá trị, không dùng thời gian luyện cấp nhân tạo để phạt người chơi.
- EXP chuyển L -> L+1: E(L)=100+20*(L-1)+2*(L-1)^2, 1<=L<=149. X(L)=sum(E(i), i=1..L-1). Đây là đơn vị thử nghiệm, chưa phải số giờ/ngày; phải cân với nguồn cung PvE.
- Cấp hiệu dụng = min(cấp cao nhất với X(L)<=EXP hồ sơ, giới hạn tầng, cấp nhân vật chính,150).
- Ngân sách thuộc tính = B1[phẩm chất hiện tại]+floor(G100[phẩm chất hiện tại]*(cấp hiệu dụng-1)/100), đúng bảng v0.1. Phân phối tự động theo trọng số riêng; không nhân phẩm chất lần hai vào skill, HP, thân pháp, chính xác hoặc trang bị. 1 sinh khí=10 HP, chính xác nền 100% không nằm trong ngân sách.

|Cấp|EXP tích lũy|EXP lên cấp kế|
|---:|---:|---:|
|1|0|100|
|10|2.028|442|
|20|9.538|1.202|
|29|24.220|2.228|
|30|26.448|2.362|
|45|78.188|4.852|
|60|173.578|8.242|
|90|549.308|17.722|
|100|744.018|21.682|
|120|1.261.638|30.802|
|150|2.418.568|—|

## 3. Đột phá
Đột phá khác nâng màu: mở tầng võ công và trần cấp, không cộng thêm điểm phẩm chất hoặc hệ số sát thương ẩn. Tầng võ công hiệu dụng là tầng theo cấp hiệu dụng, không vượt tầng đã mở. Cấp 1/30/60/90/120/150 tương ứng tầng 1–6; mỗi thẻ có một đánh cơ bản, một công kích, một bổ trợ dự kiến. Bộ kỹ năng riêng từng thẻ chưa thiết kế hệ số; chỉ Nga Mi hồi sinh lực, giữ đặc trưng ngũ hành/cận xa.
|Tầng|Cấp mở|Trần cấp trước tầng sau|Đột phá đan cần|
|---:|---:|---:|---:|
|1|1|29|0|
|2|30|59|10|
|3|60|89|25|
|4|90|119|50|
|5|120|149|90|
|6|150|150|150|
Tổng 325 đan nếu mở đủ. Điều kiện: hồ sơ đã đạt trần hiện tại, EXP đủ mốc cấp mới, cấp chính >= mốc, đủ đan; tiêu đan một lần và mở tầng kế trong cùng transaction, tính lại cấp. Không RNG, không thất bại, không tụt cấp. EXP đã tích lũy còn nguyên ngay cả khi thiếu đan. Không bổ sung vàng phí đột phá trong v0.1. Nguồn đan: nhiệm vụ, luyện cấp/phó bản, sự kiện; chưa khóa phần thưởng.

## 4. Nâng phẩm chất (phương án cần chủ dự án chốt)
Thay vì khóa màu gốc vĩnh viễn, đề xuất cho mọi thẻ nâng lần lượt đến đen, với điều kiện cấp nhân vật chính và Ấn phẩm ngày càng cao. Tướng màu cao tự nhiên được chiêu mộ sẵn ở màu đó, không phải nộp chi phí các bậc trước. Mục đích: tướng trắng yêu thích không bị buộc bỏ; tướng đỏ/đen tự nhiên vẫn tiết kiệm thời gian, tài nguyên và có chiêu thức riêng. Khi cùng phẩm chất hiện tại, cùng cấp, cùng trọng số, ngân sách bằng nhau không phân biệt xuất xứ; không thưởng hệ số ẩn cho màu gốc. Chiến đấu vẫn khác nếu bộ võ công, vai trò khác.
|Màu trước -> sau|Cấp chính tối thiểu|Ấn phẩm cần|Lũy kế từ trắng|
|---|---:|---:|---:|
|Trắng -> Xanh lục|10|20|20|
|Xanh lục -> Xanh lam|20|40|60|
|Xanh lam -> Tím|30|80|140|
|Tím -> Vàng|60|160|300|
|Vàng -> Cam|90|320|620|
|Cam -> Đỏ|120|640|1260|
|Đỏ -> Đen|150|1280|2540|
- Chỉ nâng một bậc/lần, xác nhận trước, thành công 100%, không yêu cầu hy sinh thẻ hoặc một bản sao cụ thể. Đen là trần. Phẩm chất gốc lưu bất biến, phẩm chất hiện tại giữ mãi; cấp và EXP, tầng, trang bị, môn phái, tên võ công không đổi. Dùng ngân sách B theo màu mới mỗi lần, tính lại cùng trọng số; vì B tăng ở mọi cấp, phân phối tuần tự không giảm thuộc tính. Không áp thêm hệ số skill một lần nữa.
- Điều kiện mở theo cấp chính chứ không theo hồ sơ được truyền công, tránh vòng lặp mở màu phụ thuộc cấp có thể thay. Hiệp khách cao màu tự nhiên có thể xuất trận ở cấp 1 nếu đã sở hữu, khác với nâng màu.
- Chiêu mộ trùng ID: chỉ sở hữu một bản thẻ theo đề xuất, không tự nhận cấp/skill; trùng chuyển thành Ấn phẩm theo **màu gốc của bản nhận được** (trắng 1, lục 2, lam 4, tím 8, vàng 16, cam 32, đỏ 64, đen 128). Không dùng màu mà chủ thẻ đã nâng để tính trùng. Có nguồn Ấn phẩm qua phó bản/nhiệm vụ/sự kiện để không bắt buộc trùng hoặc nạp. Chưa khóa tỉ lệ chiêu mộ hay tốc độ cung vật liệu; các con số là ứng viên kinh tế.
- Phẩm chất là đầu tư vĩnh viễn gắn danh tính; không chuyển và không hoàn trả vật liệu nâng màu trong thiết kế truyền công. Khi để thẻ nghỉ, vẫn có màu và võ công để dùng lại. Đây là đánh đổi có chủ ý: nếu hoàn vật liệu màu đồng thời giữ màu sẽ nhân bản sức mạnh. Có thể bàn chỉnh chính sách hoàn màu riêng trước phát hành, không tự áp.

## 5. Kế thừa / truyền công — 100% phần tu luyện
- Đổi hiệp khách không hy sinh thẻ. Truyền công là hoán đổi toàn bộ **hồ sơ tu luyện** (XP đã nạp, quyền mở tầng, nhật ký đan) giữa hai hiệp khách thuộc cùng tài khoản. Không cộng dồn hai hồ sơ. Thẻ nguồn nhận hồ sơ của đích (nếu đích chưa luyện, nhận hồ sơ cấp 1/tầng 1); đích nhận hồ sơ nguồn. Sau đó tính lại cấp, tầng hiệu dụng, thuộc tính và kỹ năng riêng của từng thẻ. Màu hiện tại, thẻ gốc và Ấn phẩm đã tiêu không đi theo; trang bị xử lý riêng sau này.
- Không thu phí, không giới hạn lượt ngoài trận trong phương án hiện tại. Không trả lại thêm EXP/đan vào kho; hai thẻ không thể đồng thời hưởng một hồ sơ, không giữ quyền đột phá sao chép. Khóa truyền công khi một trong hai thẻ đang bị khóa trận, giao dịch hoặc xếp hàng chiến đấu; preview cả hai trước xác nhận, không tự gọi. Đội hình phải tính lại trước trận tiếp, giữ tối đa 5, không thay nhân vật chính.
- Transaction server: kiểm owner và 2 card ID khác nhau, trạng thái bận, khóa cả hai card + ledger theo thứ tự ID, kiểm version, operation_id idempotent, hoán đổi con trỏ, tăng version, ghi nhật ký, commit; lỗi rollback. Snapshot chiến đấu không thay đổi giữa trận. Không cho chuyển tài nguyên giữa người chơi.
- Ví dụ: Vàng C100 T4, XP 744.018 (đan đã tiêu 10+25+50=85); Đỏ C45 T2 XP 78.188 (đan 10). Truyền công: Vàng C45 T2, Đỏ C100 T4, cả hai giữ màu/skill. Tổng XP vẫn 822.206, tổng đan quyền mở vẫn 95, không tốn thêm. Ngân sách C100 cùng trọng số tăng từ 644 (vàng) lên 877 (đỏ), +36,18%, không coi là tỷ lệ sát thương. Nếu Đỏ mới nhận C1, Vàng trở về C1. Lần nữa truyền ngược khôi phục trạng thái. Chỉ chuyển nguyên hồ sơ, không nhân bản.
- Tách quyền mở tầng khỏi cấp hiệu dụng để khi cấp bị khóa, quyền vẫn lưu trong hồ sơ, skill hiệu dụng không vượt mốc theo cấp. EXP bảo lưu chuyển theo hồ sơ, không thất thoát.

## 6. Kiểm tra và nghiệm thu
Đã kiểm bằng JS: 8 màu x 150 cấp = 1.200 cấu hình B tăng theo cấp và màu; 6 tầng x 150 cấp = 900 trường hợp giới hạn cấp theo EXP/cấp chính/trần tầng; công thức X(150)=2.418.568; mô phỏng đổi hồ sơ ví dụ bảo toàn XP và màu. Tổng 2.100 cấu hình ngân sách/trần cấp, cộng kiểm chênh EXP và ví dụ riêng. Chưa triển khai transaction thực, chưa mô phỏng võ công thẻ, chưa cân đối lượng rơi với thời gian chơi. Không coi các chi phí dự thảo là đã duyệt.
Kiểm thử cần thêm khi có hệ thống:
- Nạp lượng XP ngay dưới/bằng/vượt ngưỡng; hết đan; cấp chính thấp hơn; từ chối vượt 150 và giữ XP thừa trong kho.
- Đột phá lặp, nâng màu lặp, thao tác đồng thời/rollback, tài nguyên âm, thẻ trùng và màu gốc, đổi hồ sơ 2 lần, chuyển giữa account, khóa combat, một hồ sơ chỉ một chủ.
- Cấp hiệu dụng và ngân sách nâng màu monotonic; không cộng trùng skill/trang bị. Mẫu đội 1 chính + 0–4 hiệp khách và đội nhiều người đúng luật hiện có.
- Kiểm tính khả thi thời gian đạt 30/60/90/120/150; cung EXP, đan, Ấn phẩm từ PvE; cân giá trị thẻ tự nhiên vs nâng. Thiết kế danh mục thẻ và võ công trước audit tích hợp.
- Release gate BLOCKED: chưa duyệt cơ chế/các con số, chưa có mô phỏng thẻ bài, không ảnh hưởng run +6/+10 hiện tại.

Quyết định cần chủ dự án xác nhận: mọi màu có thể nâng đến đen; màu nâng gắn danh tính không truyền; truyền công hoán đổi XP + đột phá 100% không phí; mốc cấp 150 và chi phí trên là đề xuất.
