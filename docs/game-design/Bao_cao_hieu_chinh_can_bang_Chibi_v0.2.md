# Hiệu chỉnh cân bằng chiến đấu Chibi — v0.2

Ngày 24/12/2026. Phạm vi: 10 nhánh nhân vật chính, 6 tầng võ học, PvP mô phỏng 1D. **Ứng viên nghiên cứu, chưa được duyệt cho sản xuất hoặc phát hành đấu hạng.** Đây không phải dự án Sơn Hà.

## 1. Nguyên tắc không được phá bỏ

- Cấp 1: 100 điểm tự phân bổ; mỗi lần lên cấp: +6; cấp 150: 994 điểm. 7 thuộc tính tiềm năng, 1 Sinh khí = 10 HP. Không khóa điểm theo phái hoặc ép người chơi dùng preset.
- Đối kháng công/phòng và Chính xác/Thân pháp, có thể triệt tiêu hoàn toàn. Không thêm sát thương tối thiểu, tỷ lệ trúng tối thiểu hay tăng công ngầm. Chính xác 120% trừ né 100% còn 20% xác suất trúng mỗi sự kiện; kỳ vọng 20% tổng sát thương nếu các điều kiện khác không đổi.
- Giữ sáu mốc 1/30/60/90/120/150, một đòn cơ bản và một skill công kích, một skill bổ trợ cho mỗi nhánh. Võ Đang Khí đánh xa. Chỉ Nga Mi hồi HP đồng đội; Ngũ Độc duy trì độc và kháng độc. Thiếu Lâm Côn bảo hộ chứ không hồi HP.
- Không sửa file nguồn; dữ liệu kiểm thử xây trên bản sao, SHA-256 của 7 nguồn được ghi trong profile và audit. Giữ phiên bản cũ để đối chứng.
- Mọi hệ số đòn, buff, hình học, và tiêu chí sau đây là đề xuất thử nghiệm chưa được người dùng duyệt.

## 2. Hiệu chỉnh định lượng

1. Điều chỉnh nhịp đòn thường theo từng nhánh (1,4111–1,667 giây), giữ hệ số 100% cấp 1 và tăng trưởng theo cấp. Windup/recovery cùng tỷ lệ để không lệch chu kỳ.
2. Điều chỉnh hệ số từng sự kiện công kích theo từng tầng, giữ số hit, thời gian hồi, khoảng đánh và các cơ chế riêng, trừ phạm vi đa mục tiêu Ngũ Độc đã ghi rõ. Tổng hệ số danh nghĩa 1 mục tiêu tăng tối thiểu khoảng 2% mỗi tầng, chưa kể tăng trưởng cấp; kiểm tra toàn bộ 60 cấu hình bằng fixture.
3. Thiếu Lâm Côn bảo hộ ×1,05; Quyền giảm sát thương ×0,74; Cái Bang Chưởng tăng công nội ×1,25; Võ Đang Kiếm các hiệu ứng né ×0,65; Nga Mi Chưởng các công thức hồi HP ×0,62; Ngũ Độc Đao lượng độc ×0,90; Ngũ Độc Chưởng lượng độc ×1,60. Các giá trị khác giữ nguyên trừ thay đổi diện rộng sau đây. Không nhân lại các hệ số khi sử dụng bản resolved.
4. Ngũ Độc Chưởng tầng 1 có tối đa hai mục tiêu; giới hạn diện rộng và độc tăng 2/3/3/4/4/5 theo tầng; Ngũ Độc Đao mở rộng cap sự kiện area lên 3 ở những tầng có area. Hệ số mục tiêu phụ tối đa 90% mục tiêu chính; vòng mới tối đa 90% sự kiện chính lớn nhất của tầng. Không dùng hệ số riêng theo số thành viên đội.
5. Sửa mô hình nghiên cứu và đối chiếu sát thương, kiểm tra độc, kháng, bảo hộ, hồi HP, ngắt chiêu, thứ tự sự kiện. Không coi fixture là bằng chứng kiểm hết mọi tình huống hình học.

Nguồn đầy đủ: `data/combat/Chibi_Combat_Balance_Profile_v0.2.json` và `data/combat/Chibi_Combat_Resolved_v0.2.json`. Bản resolved đã áp dụng profile, chỉ dùng một trong hai cách, không nhân hai lần.

## 3. Kiểm nghiệm dành riêng cho bản hiệu chỉnh

Cùng phiên bản simulator v0.2, cùng bộ tình huống, cùng seed: 6.732 trận trước + 6.732 trận sau = 13.464 trận chính. Không tính các lượt huấn luyện và kiểm tra phụ. Sáu mốc × 45 cặp nhánh khác nhau × 14 lần/build-seed trong tập chính = 3.780 trận cho mỗi bản, mỗi nhánh/cấp 126 trận. Điểm thắng = (thắng + 0,5 × hòa)/số trận.

| Chỉ tiêu | Trước | Sau |
|---|---:|---:|
| Điểm thắng nhỏ nhất–lớn nhất (60 nhánh-tầng) | 14,29–84,52% | 41,27–65,08% |
| Nhánh-tầng vượt dải 30–70% | 17/60 | 0/60 |
| Nhánh-tầng vượt dải mong muốn 35–65% | 28/60 | 1/60 |
| Hòa ở tập chính | 101/3780 | 2/3780 |
| Thời gian trung bình cấp 1 | 16,26 s | 18,96 s |
| Thời gian trung bình cấp 150 | 7,27 s | 12,34 s |
| Khác build, nhánh-tầng ngoài 30–70% | 9/60 | 0/60 |
| Hoán đổi bên (giữ seed) thất bại | 0/378 | 0/378 |

199/199 fixture tổng hợp và 143/143 fixture bổ trợ. 36/36 đối chiếu đổi bước mô phỏng từ 50 ms xuống 25 ms giữ kết quả thắng/hòa (không chứng minh chính xác cho mọi cảnh). 60/60 võ công công kích tiến triển tổng hệ số danh nghĩa 1 mục tiêu; 60/60 oracle sát thương đích đơn tĩnh khớp.

### Thời lượng theo tầng (trung bình; không phải thời lượng tối thiểu)

| Cấp | Trước (s) | Sau (s) |
|---|---:|---:|
| 1 | 16,258 | 18,959 |
| 30 | 14,207 | 17,341 |
| 60 | 11,541 | 15,534 |
| 90 | 10,502 | 14,066 |
| 120 | 8,763 | 13,068 |
| 150 | 7,273 | 12,341 |

Cấp 150 vẫn còn 81/630 trận ≤5 giây. Không được che giấu vấn đề đòn bộc phát ở các build/đối thủ đặc thù; phải kiểm theo chế độ đấu hạng thực tế.

## 4. Đội hình 5 người: tách cân bằng nhánh khỏi chất lượng bố trí

| Đội thử nghiệm cố định | Trước | Sau |
|---|---:|---:|
| Đủ ngũ hành | 48,33% | 58,33% |
| Đội thiên cận/chống chịu | 56,67% | 50,00% |
| Đội thiên xa | 50,00% | 56,67% |
| Đội thiên độc (thứ tự ban đầu) | 23,33% | 21,67% |
| Đội thiên hồi phục | 71,67% | 58,33% |
| Đội thiên bộc phát | 50,00% | 55,00% |

Mỗi đội 60 trận. Đội độc vẫn yếu ở thứ tự ban đầu, không được ghi đạt. Điều tra riêng: 60 hoán vị của cùng 5 nhân vật (2 Ngũ Độc Đao trùng nhánh), 900 trận sàng lọc ở cấp 1/60/150; 9 đội hình vào vòng xác nhận, 810 trận qua sáu cấp và ba seed độc lập. Thứ tự ban đầu đạt 25,56% (23/90); thứ tự tốt nhất trong vòng xác nhận: Nga Mi Chưởng – Ngũ Độc Đao – Ngũ Độc Chưởng – Thiếu Lâm Côn – Ngũ Độc Đao đạt 47,78% (43/90). Đây là thứ tự từ trước ra sau lúc xuất hiện, không ép người chơi dùng. Cách bố trí đầu tiên được sàng lọc tốt nhất đạt 43,33%; thứ tự 47,78% được chọn *sau* khi xem vòng xác nhận, đã được đem vào vòng xác nhận riêng sau đây, vẫn chưa phải cấu hình gợi ý chính thức. Kiểm tra xác nhận lần thứ ba bằng 6 seed hoàn toàn mới, 180 trận cho mỗi đội hình: cũ 45/180 (25,00%), đề xuất 85/180 (47,22%). Giữ nguyên võ công và nhân vật, chỉ đổi vị trí. Đạt dải thử nghiệm cho bộ đối thủ này; không phải cả 60 bố trí đều mạnh ngang nhau, cũng không nên như vậy.

Thử thay một vị trí, 4 đồng đội giữ nguyên, 540 trận: điểm thắng tổng hợp 10 nhánh 36,11–69,91%. Theo từng mốc/vị trí, 14/60 tổ hợp nằm ngoài 30–70% (mỗi tổ hợp chỉ 18 quan sát). Ngũ Độc Chưởng 69,91%, Cái Bang Chưởng 66,67%; Võ Đang Kiếm 36,11%, Ngũ Độc Đao 37,96%. Đây là vùng cần tiếp tục kiểm nghiệm đa đội hình, không nên tăng Ngũ Độc Chưởng vô điều kiện chỉ vì đội hình độc sai vị trí.

## 5. Chống bế tắc mà không phá quyền đầu tư điểm

Kết quả stress 360 trận: build dồn né hòa 50/60, ngoại phòng hòa 23/60, nội phòng hòa 19/60. Đúng nguyên tắc miễn/né 100%; không sửa bằng sát thương bắt buộc. Giới hạn 90 giây đã có: nếu cả hai bên còn sống thì mô phỏng trả hòa; PvE cần quy tắc vượt ải riêng, không đồng nhất hòa với thắng. Đề xuất PvP hệ thống ghi hòa và không trao phần thưởng thắng; giới hạn lượt/phần thưởng để tránh farm hòa sẽ thiết kế ở hệ thống đấu hạng. Chưa có xác nhận của người dùng về phần thưởng.

## 6. Cổng duyệt trước khi khóa hệ số

- Đạt yêu cầu kỹ thuật đang kiểm: 342/342 fixtures, 378/378 đổi bên, 36/36 đối chiếu thắng/hòa khi đổi bước thời gian.
- Đạt dải thử nghiệm chính 30–70% (không phải bắt mọi kèo 50–50). Mục tiêu 35–65% còn Võ Đang Kiếm cấp 1 đạt 65,079%. Cần kiểm nhịp bộc phát ở cấp cao.
- Kiểm mở rộng cấp trung gian 4.050 trận, 50/50 tổ hợp đạt dải 35–65%, nhỏ nhất 42,59%, lớn nhất 59,26%. Kiểm mở rộng trung lập (tắt ngũ hành) 4.860 trận: 59/60 trong dải 30–70%, Võ Đang Kiếm cấp 1 đạt 75,31%, Ngũ Độc Chưởng cấp 1 đạt 33,95%. Đây là chế độ chẩn đoán, không phải luật chơi đã chốt, nhưng phải kiểm tiếp nếu thiết kế nội dung không ngũ hành.
- Đội hình độc có cách bố trí khả thi đã tìm thấy, nhưng mẫu thử thay một vị trí còn lệch; cần đa đội, đa build, các chính sách AI thật, bản đồ/hộp va chạm thực.
- Chưa có thẻ bài, trang bị, boss và kinh tế đã định lượng/kiểm nghiệm; không thể chứng nhận hệ thống game hoàn chỉnh. Không triển khai đấu hạng hoặc khóa hệ số sản xuất từ ứng viên này. Không thay đổi bảy thuộc tính hay tổng điểm.
- Không coi khắc hệ/counter hợp lý là lỗi; đánh giá theo tổng thể, không đòi mọi kèo hoặc mọi đội hình có tỷ lệ giống nhau.

## 7. Tái lập

Chạy từ gốc repo bằng Python 3, không cần cài gói bên ngoài:

```bash
python tools/audit_balance_v02.py --data-dir data/combat --profile data/combat/Chibi_Combat_Balance_Profile_v0.2.json --out-dir audit-output --workers 8
python tools/validate_support_balance_v02.py --data-dir data/combat --profile data/combat/Chibi_Combat_Balance_Profile_v0.2.json --output audit-output/support.json
python tools/optimize_poison_formation_v02.py --data-dir data/combat --profile data/combat/Chibi_Combat_Balance_Profile_v0.2.json --out-dir audit-output --workers 8
python tools/confirm_poison_formation_v02.py --data-dir data/combat --profile data/combat/Chibi_Combat_Balance_Profile_v0.2.json --out-dir audit-output --workers 8
python tools/audit_intermediate_v02.py --data-dir data/combat --profile data/combat/Chibi_Combat_Balance_Profile_v0.2.json --out-dir audit-output --workers 8
python tools/export_resolved.py data/combat data/combat/Chibi_Combat_Balance_Profile_v0.2.json audit-output/resolved.json
```

Audit JSON, hai CSV nén GZIP từng trận, fixture bổ trợ, thử nghiệm đội hình, và code được lưu riêng. Preliminary là checkpoint từ vòng hiệu chỉnh trước thử đội; lịch sử đầy đủ mọi vòng trước checkpoint không còn, code và checkpoint vẫn cho phép tái lập profile cuối từ vòng đội hình. Không thay đổi dữ liệu v0.1 hoặc báo cáo lịch sử.
