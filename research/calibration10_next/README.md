# Báo cáo hiệu chỉnh +10 — nghiên cứu tiếp theo (25-12-2026)

Trạng thái: CHƯA ĐẠT, không đưa vào dữ liệu chính thức.

Giữ 100 điểm ở cấp 1, 10 điểm/cấp, 1590 ở cấp 150; không thay đổi công thức phòng thủ/chính xác/thân pháp, tầm đánh, ngũ hành, tự do cộng điểm hay nguồn dữ liệu gốc. Các cơ chế mới trong thử nghiệm chỉ là giả thuyết, chưa được thông qua.

## Lượt kiểm nghiệm mới
- phase.py: 36.720 mô phỏng tổng cộng, 9.180 phản chiếu, 0 lỗi phản chiếu. Tất cả 5 vị trí, 6 cấp độ, 6 kiểu build, 2 điều kiện ngũ hành ở đấu đơn; mỗi seed 4.590 trận/1.020 ô/9 quan sát. Trì hoãn lượt skill đầu 3,5s và nhịp đánh/đòn phụ không đạt: holdout baseline đấu đơn 370, đội 122, burst L150 5/45; kết hợp 505, 144, 7/45. Loại bỏ.
- compensated.py: 27.540 mô phỏng, 9.180 phản chiếu, 0 lỗi; holdout 10101 baseline 372 ô solo/136 ô team, candidate 378/131; L150 5/45→4/45. Average squared distance from 50% solo 0.035742→0.037517; team 0.059877→0.060144. Vẫn không đạt. Các hệ số support/taper được lưu cùng báo cáo.
- poison_focus.py: 3.672 mô phỏng, 1.224 phản chiếu, 0 lỗi; chỉ 17 cặp gồm ít nhất một nhánh Ngũ Độc, preset elemental solo và toàn bộ vị trí đội. NĐ Chưởng độc mục tiêu phụ 55%, mục tiêu chính giữ nguyên; NĐ Đao cap độc 3 từ T4. Holdout 10301: điểm thắng đội Ngũ Độc Đao 28,89→29,07%, Chưởng 76,85→71,85%. Đấu đơn riêng 2 nhánh và burst trên bộ này không đổi. Sàng lọc 8301: 14,07→14,07% và 67,22→66,11%. Không đủ sửa chênh lệch.
- Tổng mới: 67.932 mô phỏng = 48.348 nominal + 19.584 phản chiếu. Kết quả lấy từ các file JSON được tạo ra bởi công cụ. Đây là các phép sàng lọc và phép thử tập trung, không phải bằng chứng cân bằng toàn diện.

## Nguyên nhân xác định qua trace
- L150 seed 8101, Cái Bang Chưởng gặp Thiếu Lâm Côn: 855+977+2964 = 4796 sát thương active trong 600ms từ 1,509 đến 2,109 giây; mục tiêu 5410 HP, sau đó bị hạ vào 4,424 giây. Không phải toàn bộ vấn đề do tempo.
- L150 seed 10301, 5v5, thay Ngũ Độc Đao/Chưởng ở cùng vị trí, bốn đồng đội giống nhau (Nga Mi Kiếm, Võ Đang Kiếm, Thiếu Lâm Quyền, Cái Bang Chưởng): ở vị trí 3, Đao tung skill 2,296s nhưng chết 3,155s, sát thương 0; Chưởng tung skill 1,5s, sát thương cuối trận 5434 gồm 3985 active; đội Chưởng thắng. Ở vị trí 1 Đao chết 2,605s, gây 474; Chưởng gây 6055. Đây là dấu hiệu bất lợi tiếp cận và tập trung hỏa lực chứ không chỉ do độc. Một trace không đại diện cho mọi trận.
- Hệ số danh nghĩa của một số nhánh đã được chiếu để tăng ít nhất 2% mỗi tầng (Thiếu Lâm Quyền, Ngũ Độc Đao, Võ Đang Kiếm có các đoạn gần ngưỡng). Chưa đủ xác nhận cảm giác đột phá/sức mạnh thực; cần đo hiệu ứng và sát thương thực.

## Cổng kiểm nghiệm
gate.py không cho phép chấp nhận nếu bất kỳ trục nào xấu hơn, burst preset elemental từng cấp vượt 5%, đối xứng lỗi/thiếu, thiếu full matrix 54 quan sát/ô, hoặc nhánh lệch >5 điểm % thêm so với baseline. Các ngưỡng là tiêu chí nghiên cứu, không phải luật chiến đấu. Không tự động approve production. Kiểm tra thực tế compensated: failed duel flags, duel loss, team loss, burst, full matrix. Không triển khai.

## Bước cần tiếp tục
1. Tách phân tích giai đoạn tiếp cận, sống sót trước khi tung skill, sát thương trong 0–5s, 5–12s và từ 12s; phân biệt direct/secondary/DOT/guard/heal và status. Dữ liệu trace thí điểm đã cho thấy cần tập trung vào thời gian tiếp cận và tập trung mục tiêu.
2. Thử chính sách bảo vệ/né/chống chịu thích hợp cho nhánh cận chiến qua hiệu ứng võ học bổ trợ, không ép né/miễn sát thương tối thiểu/tối đa; không cho tầm xa thành cận hay ngược lại. Một cơ chế mới cần review trước triển khai.
3. Đo ngân sách sát thương thực theo HP tham chiếu ở từng tầng, tính cả thời gian/điều kiện trúng, thay cho chỉ cộng coefficient; giữ vai trò và đột phá từng tầng.
4. Chờ full diagnostic cũ #1 (run 51634355397); không khởi tạo lại trùng lặp. Lưu báo cáo độc lập rồi mới chọn cấu hình đủ điều kiện kiểm nghiệm quy mô lớn. 
