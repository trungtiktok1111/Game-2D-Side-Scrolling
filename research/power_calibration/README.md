# Ứng viên hiệu chỉnh sức mạnh v0.1 — 25/12/2026
Chưa duyệt sản xuất; không sửa lõi progression, combat, catalog, trang bị, hoặc build người chơi.
Nguồn: power_integration và báo cáo GitHub run 51687356468, 51694575887. Phiên thử cục bộ trước bị gián đoạn trước khi lưu báo cáo chi tiết; bảng dưới đây là số liệu đã quan sát trực tiếp trong phiên đó, không phải kết quả CI mới. Mã gate mới dưới đây được phục dựng để tái kiểm nghiệm độc lập.

|Chỉ tiêu|Bản trước|Ứng viên|
|---|---:|---:|
|Đỏ vs Vàng khác nhánh (1080 trận mỗi profile)|99.63%|86.48%|
|Đen vs Đỏ khác nhánh (1080)|91.57%|72.87%|
|Chính vs Đen cùng nhánh (120)|54.17%|90.83%|
|Trang bị đen +10 vs lam +3 khác nhánh (1080)|87.41%|76.11%|
|Preset cấp 150 <=5s (270)|11.11%|2.22%|
|Preset cả 6 cấp, <=5s (1620)|54|6|
|Preset ô ngoài 30–70% (60 ô)|8|5|
|Preset MSE|0.0209762|0.0158322|

Không áp trần né, thủ, điểm tiềm năng. Chỉ thay đường ngân sách hiệp khách, ngân sách đồ, hệ số skill nghiên cứu T4–T6 của CB Chưởng/NM Kiếm (giữ tăng danh nghĩa tối thiểu 2% tầng liền kề), và chuyển 2 điểm phần trăm trọng số công sang sinh khí ở *gợi ý tùy chọn* CB Chưởng/NM Kiếm/ND Chưởng, không sửa điểm người chơi. Mức 12% cho gear là ngân sách gốc, tối đa trước làm tròn 17.28% khi cả bộ Đen +10. Các hệ số thử giữ nguyên cho đến khi có báo cáo độc lập.

Gate: kiểm preset 1v1 đủ 6 mốc, 6 seed mới, 270 trận mỗi cấp; 5v5 toàn bộ cặp/5 vị trí, 2 seed, áp mild trên cả hai profile. Kiểm thêm 7 cặp màu kề, chính vs Đen, 5v5 đổi 1 thẻ Vàng→Đỏ và đồ Đen +10 vs Lam +3 khác nhánh. Mỗi trận có mirror. Cổng 5 giây chỉ áp preset chính cùng cấp; tự do cộng điểm không bị cắt. Báo loss, flag, worse seat, nhánh, burst theo cấp, và so sánh 8 giây. Chưa khóa công thức lực chiến, kinh tế hoặc phát hành. Job success chỉ nói chạy xong; kiểm JSON gate.
