# Hiệp khách – Trang bị – Sức mạnh tích hợp v0.1
25/12/2026. **Ứng viên thực nghiệm, chưa duyệt sản xuất**. Dự án độc lập Game-2D-Side-Scrolling. Không sửa engine, bộ dữ liệu combat, workflow đang chạy, lõi progression, hay các quyết định đã chốt.

## 1. Hiệp khách
Danh mục vòng đầu 10 hiệp khách (một cho mỗi nhánh, đủ năm phái); mỗi hiệp khách có ID, tên hư cấu, vai trò, phẩm chất gốc đề xuất, tỷ trọng 7 thuộc tính và 3 tên võ công riêng. Không có hệ thống giới tính mới hay chiêu mộ/nạp; phẩm chất gốc trong catalog là dữ liệu thử. Tầm cơ bản và skill, hệ, loại công, topology, nhóm cơ chế và sáu tầng lấy từ dữ liệu nhánh đã có. Bộ skill thẻ thử giữ cùng cơ chế nhánh, khác nhịp đánh, hệ số công kích, bổ trợ (trường dữ liệu rõ, không nhân theo phẩm chất lần nữa); không phải 30 cơ chế hoạt ảnh mới. Chỉ Nga Mi Chưởng có hồi sinh lực; Nga Mi Kiếm giữ hỗ trợ hiện tại. Không thêm hồi máu cho phái khác.

Ngân sách/cấp hiệu dụng/phẩm chất/truyền công vẫn gọi lõi progression. Phân bổ nguyên từng điểm theo độ thiếu hụt lớn nhất, không giảm thuộc tính khi tăng ngân sách. L1–150: nhân vật chính 100+10*(L-1); không tự cộng điểm. Thẻ dùng B1 và G100 theo bảng cũ, không dùng phẩm chất cho chính. Không chỉnh lại giá, EXP hoặc màu gốc cũ.

## 2. Trang bị (đề xuất thông số, chưa chốt)
Sáu vị trí: vũ khí (28% ngân sách), áo (22%), mũ (15%), giày (15%), đai (10%), phụ kiện (10%). Vũ khí đúng nhánh, chỉ tăng loại công phù hợp; phụ kiện tự ánh xạ công đúng loại. Các slot khác tăng sinh khí, thủ, thân pháp, chính xác theo catalog. Mỗi slot có 3 hướng phân bổ (tiêu chuẩn và hai biến thể), 18 cấu hình tổng cộng: chọn công/chính xác, ngoại/nội phòng, sinh khí/thủ, thân pháp/chính xác hoặc công/sinh tồn tùy slot. Cùng ngân sách, không tạo điểm bổ sung. Nguồn thuộc tính giai đoạn đầu chỉ là 7 chỉ số đã kiểm nghiệm. Bạo kích, xuyên phòng, phản thương, kháng... giữ trong Master; không đưa vào trang bị thực nghiệm cho đến khi engine hỗ trợ và audit riêng, không giả lập bằng điểm tiềm năng.

Cấp vật phẩm nguyên 1–150, không vượt cấp hiệu dụng người mặc. 8 phẩm chất thử, trắng -> đen với hệ số 50/60/70/80/90/100/110/120%; +0..+10, mỗi nấc +2% ngân sách gốc. Mỗi món: floor(B_main(cấp món) × 20% × tỷ trọng slot × hệ số màu × (1 + 0.02×cường hóa)). Làm tròn nguyên một lần ở điểm ngân sách; phân bổ đúng ngân sách theo trọng số. Tổng cả bộ không quá 28.8% ngân sách nhân vật chính cùng cấp (nếu cùng cấp đen +10, trước làm tròn). Không nhân toàn bộ sức mạnh. Trắng cấp thấp có thể có 0 điểm ở slot rất nhỏ do làm tròn; không cam kết mức chênh 1 điểm trên từng món.

|Cấp|Chính|Vàng|Đỏ|Đen|Bộ gear đen +10|
|---:|---:|---:|---:|---:|---:|
|1|100|120|175|210|26|
|30|390|273|380|450|109|
|60|690|432|593|699|194|
|90|990|591|806|948|281|
|120|1290|750|1019|1197|369|
|150|1590|909|1232|1446|454|

Gear có UID, owner, slot, cấp, màu, cường hóa, nhánh vũ khí. Kho nguồn sự thật; mặc/tháo/đổi slot (món cũ về kho), một UID không mặc hai nhân vật, không chuyển chủ, nâng không làm mất món. Chi phí đá cường hóa ứng viên: (nấc mới)×(grade index+1)×tầng theo cấp món. Thành công xác định, không RNG. Chưa quyết định lượng đá nhận, giá, drop, nâng màu đồ, bộ hiệu ứng hoặc giao dịch. Ledger thuần kiểm replay ID, version, tài nguyên, quyền và cổng level; server thật phải xác thực phần thưởng, danh tính, khóa khi trận bắt đầu và lưu receipt giao dịch nguyên tử. Không giả định client được quyền grant.

## 3. Ghép sức mạnh
Tách snapshot tiềm năng, trang bị và tổng điểm cho mỗi nhân vật; chỉ nguồn hợp lệ một lần. HP tối đa = sinh khí tổng ×10, chính xác nền 100% do simulator xử lý, không cộng vào ngân sách. Không ép min damage, không cắt điểm né/kháng, không nhân công lực, không thay công thức. Chỉ số đầu tư hiển thị thử = tổng 7 điểm hiệu dụng trừ công không dùng của nhánh; đội = tổng chỉ số từng thành viên. Đây không phải điểm đánh giá vai trò đầy đủ, không dùng quyết định thắng, không áp dụng vào sát thương, không công bố lực chiến chính thức trước kiểm nghiệm đa vai trò/kỹ năng. Slot chính bắt buộc, đội trưởng và giới hạn thẻ gọi core. Quyền tài khoản/khóa giao dịch phải do server thực thi.

Adapter sử dụng engine hiện có cùng profile nghiên cứu v0.2 và xác thực hash nguồn; tạo unit placeholder hợp lệ với giới hạn +6 lịch sử rồi thay snapshot trước khi trận bắt đầu để kiểm +10, thẻ và gear. Không sửa engine gốc; đối chứng cùng điểm cấp 1 kết quả khớp hoàn toàn. Card skill overlay tác động riêng từng unit, giữ topology và thời gian hồi chiêu đã có, không ghi lại vào data. Đây là mô phỏng headless, chưa phải runtime game, chưa tích hợp ứng viên formation đang audit độc lập.

## 4. Kiểm thử và cổng nghiên cứu
Chạy từ thư mục này:
```
python -m unittest -v
python audit.py
python cross_audit.py
python grade_screen.py
```
- 8/8 nhóm test đạt cục bộ; 12.000 cấu hình card (10×8×150), 79.200 item (6×8×150×11), kiểm tính đơn điệu, HP dương, khớp phân bổ của core tại các mốc, 60 phép ghép chính/gear, 1.080 phép phân bổ biến thể, 10 phép đối chứng simulator, khóa/mặc/đổi/chi phí/replay/trị liệu.
- Kiểm tích hợp audit: 1.080 trận danh nghĩa + 1.080 đổi bên, 0 lỗi đối xứng. 180 trận mỗi phép so sánh trên 10 nhánh × 6 cấp × 3 seed.
- Cross audit độc lập: 1.080 trận khác nhánh + 1.080 mirror, 0 sai lệch; đỏ thắng 1.077, vàng thắng 3, hòa 0, 102 trận ≤5 giây. Phẩm chất cao có ý nghĩa nhưng mức áp đảo gần tuyệt đối chưa tốt cho chiến thuật.
- Tích hợp: đỏ/vàng và đen/đỏ cùng nhánh thắng 100% cho màu cao; trang bị cả bộ đen +10 so với không đồ thắng 100%; chính vs đen cùng nhánh điểm thắng 54.17% tổng hợp, 0% ở cấp 1/30, 43.33% cấp 60, 86.67% cấp 90, 100% cấp 120, 95% cấp 150. Đây là thử từng cấp cùng vai trò, không chứng minh mọi đối kháng.
- 5v5 đổi đúng một vàng thành đỏ: điểm 55.28% -> 96.11%, 122/180 cải thiện, 1/180 giảm, 57 không đổi. Hai đội cùng cấp, giữ đối thủ/seed/ô trong cặp. Đội vàng đối chứng có 97 hòa; không xem điểm 55.28% là sai lệch lớn đã được xác nhận thống kê do mẫu ít.
- Bộc phát solo: đỏ/vàng 21.67%, đen/đỏ 13.33%, chính/đen 16.67%, cả bộ đồ vs không đồ 15%; các đội 5v5 thử không kết thúc ≤5 giây. Cần định mức riêng theo đối kháng chênh cấp/phẩm chất; không lấy điều này làm cớ sửa công thức.
- Grade sensitivity: kiểm ngân sách đỏ = 100/110/115/120% vàng so với bảng gốc trên cùng 270 trận khác nhánh mỗi ứng viên, mốc 1/60/150, cùng seed độc lập. Kết quả cùng seed: ngang ngân sách 135/270 (50%), +10% 222/270 (82.22%), +15% 238/270 (88.15%), +20% 258/270 (95.56%), bảng gốc 269/270 (99.63%). Bộc phát lần lượt 8/11/12/16/24; 0 lỗi đổi bên. Nên kiểm sâu +10–15% làm ứng viên tham khảo và cân cơ chế võ công/độ hiếm; chênh điểm nhỏ không đồng nghĩa chênh chiến đấu nhỏ. Đây là phương án nghiên cứu, **không thay bảng grade cũ**.
- Cổng phát hành luôn khóa: production_approved=false. Cần chọn mục tiêu giá trị phẩm chất và ngưỡng mở thẻ hiếm (không tự chốt), xử lý bộc phát và kiểm bộ trang bị đồng cấp/khác vai trò. Chỉ mở rộng sau khi khóa các điểm này; không làm đồ họa/bản đồ.

Dữ liệu báo cáo chi tiết được tái tạo từ các lệnh trên; summary.json là bản chụp kết quả cục bộ. Tổng 3.510 trận danh nghĩa + 3.510 đổi bên (2.160 kiểm tích hợp/cross và 1.350 độ nhạy), 0 lỗi. Không đưa tệp kết quả lớn lên artifact; workflow in báo cáo ra log.
