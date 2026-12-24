# Kết quả audit đầy đủ — 25/12/2026
Nguồn [Combat audit #3](https://github.com/trungtiktok1111/Game-2D-Side-Scrolling/actions/runs/51619111538), [Potential +6/+10 #1](https://github.com/trungtiktok1111/Game-2D-Side-Scrolling/actions/runs/51626310051). Cả hai success kỹ thuật, không phải chứng nhận cân bằng; release BLOCKED. Đã đọc REPORT_META/CELL/FLAG cả 3 job. V0.3 baseline và +6 trùng khớp toàn bộ 1.020 ô. Mỗi biến thể 27.540 ca chính, 55.080 lượt kể cả mirror, 54 quan sát/ô, 720 ô đấu đơn, 300 ô đội, 0 lỗi mirror. 6 seed, 6 mốc, 45 cặp, build đồng loại; không phải mô phỏng hiệp khách thực tế.
| Biến thể | Ô đấu đơn ngoài 35–65% | Ô đội ngoài 30–70% | Cấp vượt bộc phát preset >5% |
|---|---:|---:|---:|
| +6 baseline |301/720|77/300|1|
| +6 trial v0.3 |305/720|77/300|1|
| +10 baseline |321/720|77/300|1|
Bảng cờ tổng 379,383,399 bao gồm riêng 1 cờ bộc phát mỗi biến thể. Trial v0.3 giảm hệ số bộc phát nhưng không giảm tổng cờ; năm nhánh có giảm ngân sách danh nghĩa khi lên tầng (xem precheck).
| Cấp | +6 preset ngũ hành <=5s | +6 trial | +10 |
|---:|---:|---:|---:|
|1|0/270|0/270|0/270|
|30|0/270|0/270|0/270|
|60|0/270|0/270|0/270|
|90|12/270|6/270|12/270|
|120|12/270|12/270|12/270|
|150|30/270|24/270|30/270|
+10: cấp 150 11,11% >5%. Không áp trial v0.3 như hệ số chính thức.
| Cấp | +10 cờ solo/120 | +10 cờ đội/50 |
|---:|---:|---:|
|1|65|13|
|30|48|14|
|60|52|13|
|90|43|11|
|120|47|13|
|150|66|13|
+6/+10 tất cả build đấu đơn: 1.314/19.440 và 1.296/19.440 trận <=5s; hòa 12 và 42; trung bình 16,535s và 17,897s. Đội 5v5: 0/8.100 trận <=5s ở cả hai, hòa 339 và 323, trung bình 21,249s và 21,370s. Ô vị trí +10 có cờ: 14/60,7/60,15/60,19/60,22/60 từ slot 1 đến 5. Cờ theo nhánh +10 (gồm 102 ô/nhánh across 6 cấp, đấu đơn và đội): TL Côn 34, TL Quyền 44, CB Bổng 34, CB Chưởng 35, VĐ Kiếm 47, VĐ Khí 38, NM Kiếm 29, NM Chưởng 38, NĐ Đao 35, NĐ Chưởng 64. Cờ không phân biệt mạnh/yếu, không phải ranking sức mạnh; cần truy nguyên từng ô (thí dụ C1 không ngũ hành VĐ Kiếm guard 100%, NĐ Chưởng balanced 0%, NM Chưởng offense 0%). C1 +6/+10 đồng nhất; mất cân bằng sẵn có không do tăng tốc điểm.
## Việc ưu tiên
1. Giữ quyết định +10; hiệu chỉnh riêng trên dữ liệu +10, tập trung cặp/build/vị trí lệch, bộc phát, tăng tầng, hòa. Không sửa quy tắc phòng/né 100%. Dùng profile riêng, train seed khác, hold-out seed mới; so sánh cờ, mức lệch, thời lượng, vai trò; không hạ đồng đều toàn bộ skill.
2. Song song thiết kế danh mục hiệp khách và cách chiêu mộ, nhưng chưa khóa hệ số thẻ hoặc giá trị kinh tế. Hoàn thiện quyết định nâng màu, truyền công.
3. Sau hiệu chỉnh, kiểm nghiệm tích hợp runtime, hiệp khách, trang bị, PvE. Không triển khai sản xuất khi chưa được duyệt.
