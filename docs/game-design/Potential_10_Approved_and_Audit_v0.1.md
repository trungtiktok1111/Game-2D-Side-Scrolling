# Quyết định: nhân vật chính +10 điểm tiềm năng/cấp
Ngày 24/12/2026. Chủ dự án chốt phương án tăng 10 điểm mỗi cấp. Thay thế quy tắc +6 trong thiết kế nhân vật chính; các tài liệu và profile v0.1/v0.2 là đối chứng lịch sử. Dữ liệu nguồn combat chưa được thay thế do vòng kiểm nghiệm đang chạy; cổng sản xuất vẫn BLOCKED.

## Quy tắc thiết kế mới
- 100 điểm tiềm năng tự do cấp 1, thêm đúng 10 điểm tự do mỗi lần lên cấp. B(L)=100+10*(L-1), L nguyên 1–150. Tổng đã cộng + dự trữ = B(L).
- Bảy nhóm giữ nguyên: sinh khí, ngoại công, nội công, ngoại phòng, nội phòng, thân pháp, chính xác. Giữ chuyển đổi 1 sinh khí = 10 HP, phòng và né đối kháng trực tiếp, không ép sát thương tối thiểu; không đổi skill, ngũ hành hoặc AI.
- Không tự cộng điểm nhân vật chính; preset chỉ là gợi ý.
- Các mốc C1/30/60/90/120/150: 100 / 390 / 690 / 990 / 1290 / 1590. C150 hơn đối chứng 596 điểm, 59,96%.
- Hiệp khách giữ bảng ứng viên ban đầu ([v0.1](Lo_trinh_va_Hiep_khach_The_bai_v0.1.md)); không áp +10 cho thẻ. Ngân sách đen C150 1446 < chính 1590; đó không phải phát biểu về tỷ lệ thắng. Chưa phê duyệt hệ số hiệp khách.
- Chưa ghi đè master/preset đã băm nguồn, skill profile hay release gate của v0.2. Khi kết thúc audit mới, cập nhật master phiên bản mới, tất cả bộ sinh điểm và các kiểm thử phụ thuộc +6, hiệu chỉnh lại profile; không dùng chứng nhận cũ cho +10.

## Kiểm nghiệm
Dùng cùng profile kỹ năng ứng viên v0.2, cùng dữ liệu nguồn, seed, đối thủ, vị trí, build; chỉ thay tốc độ tăng điểm. `research/potential10/audit.py` sử dụng simulator đóng băng và lớp Unit riêng chỉ thay kiểm tra giới hạn điểm (cho +10); xác minh SHA-256 engine và hash dữ liệu. Profile v0.2 được áp một lần. Preset dựa trên trọng số gốc; +6 tái tạo chính xác 150 cấp; kiểm tra toàn bộ 12 kiểu build x 10 nhánh x 150 cấp x 2 tốc độ (36.000 kiểm tra tổng). Hai mốc 6/10 có cùng quy tắc cấp 1.
- Quick: 330 ca/rate (270 đấu đơn preset có ngũ hành, 60 thay vị trí đội 5v5 chọn lọc), 660 lượt/rate tính cả mirror. Seed 3101. Kết quả nguyên bản: [quick_comparison.json](../../research/potential10/quick_comparison.json).
- Full: mỗi rate 27.540 ca, 55.080 lượt kể cả mirror, 1.020 ô x 54 lượt; hai rate tổng 110.160 mô phỏng; 6 seed, 6 mốc, 45 cặp, 6 build đấu đơn (có/không ngũ hành), 5 vị trí đội preset. Đội 5v5 chỉ gồm nhánh nhân vật chính giả lập; chưa có hiệp khách/trang bị/quái/boss. Chưa bao phủ hết các build đối kháng khác loại.
- Báo cáo ghi vào log/Summary, không cần Artifact; kiểm ngưỡng nghiên cứu 35–65% đấu đơn, 30–70% đội hình, tỷ lệ trận preset <=5s không quá 5%. 6 seed không phải tất cả không gian build; cần xác nhận độc lập sau hiệu chỉnh.

## Kết quả quick (đã thực hiện)
| Cấp | +6 kết thúc <=5s | +10 kết thúc <=5s |
|---:|---:|---:|
|1|0/45|0/45|
|30|0/45|0/45|
|60|0/45|0/45|
|90|2/45|2/45|
|120|2/45|2/45|
|150|5/45|5/45|
- Lỗi đổi bên: 0 cho cả hai; 330 ca/rate, 180 ô/rate; tổng 1.320 mô phỏng gồm đổi bên.
- Ô đấu đơn ngoài 35–65%: +6 23/60; +10 26/60. Mỗi ô đấu đơn chỉ 9 mẫu; đội mỗi ô 1 mẫu nên không dùng tỷ lệ cờ đội để kết luận cân bằng.
- Cấp 150 tỷ lệ bộc phát 11,11% cả hai, vượt ngưỡng 5% trong mẫu nhỏ. Tăng điểm không tự giải quyết vấn đề bộc phát. Cần chờ audit đầy đủ để định lượng và hiệu chỉnh.
- Chưa tuyên bố cân bằng. Full audit phải được xác nhận trước khi tích hợp chính thức.
