# Kết quả Power calibration independent gate #1
25/12/2026 — [run 51698197451](https://github.com/trungtiktok1111/Game-2D-Side-Scrolling/actions/runs/51698197451), commit c59ac207ff0716aab9ab6ee600edbc2d977b9407, job 159812956471. GitHub completed/success; **component_pass=false, production_approved=false**. [JSON trích nguyên từ 5 dòng REPORT](../../data/audit/Power_Calibration_Run_51698197451.json).

Phạm vi mỗi profile 4.320 trận danh nghĩa + 4.320 mirror, 60 ô đấu đơn (54 quan sát/ô), 300 ô đội hình (18 quan sát/ô), 0 lỗi đối xứng. Thêm 10 nhóm mixed ×120 trận danh nghĩa và mirror mỗi profile, 0 lỗi. Tổng 22.080 lượt mô phỏng cả hai profile, gồm mirror.

## 1. Đã đạt – giữ bằng chứng, không lặp lại
| Cấp | Baseline ≤5s (trên 270) | Candidate ≤5s (trên 270) |
|---:|---:|---:|
|1|0|0|
|30|0|0|
|60|0|0|
|90|12 (4,44%)|0|
|120|12 (4,44%)|0|
|150|30 (11,11%)|6 (2,22%)|

Tổng ≤5s: 54 → 6/1.620 (giảm 88,89%). ≤8s: 260 → 158/1.620; mọi cấp không tăng. Gate burst đạt tất cả mốc (≤5% mỗi mốc) trong mẫu đối kháng preset chính cùng cấp. Không mở lại chỉ vì có trận kết thúc nhanh khi người chơi chênh đầu tư, không thay quyền miễn/né 100%.

| Chỉ số | Baseline | Candidate | Kết quả |
|---|---:|---:|---|
| Ô đấu đơn ngoài 35–65% |22/60|18/60| Đạt không suy giảm |
| Loss đấu đơn |0,021731|0,017044| Đạt, giảm 21,57% |
| Sai lệch vị trí lớn nhất |28,24 pp|25,00 pp| Đạt |
| Sai lệch nhánh tổng hợp đội | — | — | Đạt không suy giảm theo gate |
| Lỗi mirror |0|0|Đạt|

## 2. Chỉ mở lại ba cổng chưa đạt
| Cổng | Baseline | Candidate | Vấn đề |
|---|---:|---:|---|
| Duel branch outlier | Nga Mi Kiếm 44,75% | 37,04% | Độ lệch từ 50% tăng 7,72 pp, vượt dung sai +5 pp. Đây là nhánh duy nhất vi phạm cổng. |
| Team loss | 0,031080 | 0,033632 | Tăng 8,21% |
| Team flags (ô ngoài 30–70%) | 81/300 | 87/300 | Tăng 6 ô |

Ứng viên thay đồng thời hệ số skill tầng cao CB Chưởng/NM Kiếm và gợi ý chuyển 2 điểm % từ công sang sinh khí của ba nhánh. Chưa phân lập nguyên nhân; không tự kết luận lỗi do một hệ số. Chênh seat lớn nhất giảm nhưng số ô đội bị lệch tăng; lưu bảng nhánh/seat trong JSON. Không chỉnh lại formation mild đã đạt kiểm nghiệm thành phần chỉ vì tương tác mới chưa đạt. Bước sửa tập trung: đối chiếu NM Kiếm với chín nhánh và đội chứa các nhánh chịu thay đổi; phân lập ảnh hưởng hệ số skill và preset gợi ý, giữ nguyên baseline, công thức, thẻ/đồ và các cơ chế đã đạt. Sau khi có sửa hợp lệ, chỉ chạy lại các nhóm bị ảnh hưởng và kiểm an toàn bộc phát phụ thuộc trực tiếp, không lặp audit không liên quan. Nếu cần xác nhận cuối cùng trên toàn phạm vi do thay đổi tương tác đội, dùng lại bằng chứng/seed phù hợp và nêu lý do cụ thể.

## 3. Mixed — quan sát, không phải tiêu chuẩn ép thắng ngang nhau
Bảy cặp màu liên tiếp, khác nhánh, mặc đồ theo mẫu đều cho điểm thắng màu cao hơn 50% (candidate 56,67–67,50%). Chính vs Đen cùng nhánh có trang bị 58,33% → 91,67%; 1 thẻ Đỏ thay Vàng 96,25% → 85,83%. Đồ Đen +10 vs Lam +3 khác nhánh 75,83% → 55,00%. Mỗi nhóm 120 trận. Các thử nghiệm này khác điều kiện các vòng trước (nhánh/gear/seed), không so trực tiếp với kết quả 1.080 trận trước; không duyệt hệ số chỉ vì điểm gần 50%. Người đầu tư hơn được hưởng chỉ số cao hơn. Còn chốt bảng grade/gear, độ hiếm và lỗi làm tròn nguyên ở món cấp thấp; không chỉnh các giá trị đó trong lần lưu báo cáo.

## 4. Trạng thái
Đóng kiểm nghiệm bộc phát của ứng viên trong phạm vi gate này và các kiểm tra số học/đối xứng đã đạt; không mở lại nếu không có thay đổi ảnh hưởng trực tiếp. Mô hình lực chiến hiển thị đã có phép tính và 7 nhóm test riêng tại [display_power](../../research/display_power/README.md). Không khóa sản xuất cho đến khi ba cổng còn tồn tại và các quyết định chưa chốt được giải quyết. Không chạy lại workflow khi ghi báo cáo này.
