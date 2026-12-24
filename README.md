# Game-2D-Side-Scrolling — Võ hiệp Chibi 2D

Dự án game thẻ bài võ hiệp, góc nhìn ngang side-scrolling và chiến đấu tự động. Đây là dự án độc lập với Sơn Hà Xã Tắc, đang ở giai đoạn thiết kế.

## Hồ sơ hiện hành

| Tài liệu | Phiên bản | Trạng thái |
| --- | --- | --- |
| [Hồ sơ thiết kế game](docs/game-design/Ho_so_game_vo_hiep_Chibi_2D_v0.12.docx) | v0.12 | Quyết định đã chốt và kế hoạch |
| [Hệ thống sức mạnh nhân vật chính](docs/game-design/He_thong_suc_manh_nhan_vat_chinh_v0.2.docx) | v0.2 | Hướng phân bổ tự do đã chốt |
| [Bộ võ công 10 nhánh](docs/game-design/Bo_vo_cong_10_nhanh_v0.5.docx) | v0.5 | Cơ chế dự thảo, hệ số đang nghiên cứu |
| [Bộ thông số 10 võ công cơ bản](docs/game-design/Bo_thong_so_10_vo_cong_co_ban_v0.2.docx) | v0.2 | Dự thảo định lượng, đã kiểm số học; chờ duyệt |
| [Dữ liệu 10 đòn cơ bản](data/combat/Chibi_Basic_Attacks_v0.2.json) | v0.2 | 330 đối chiếu DPS trung lập, không phải mô phỏng thực chiến |
| [Quy chuẩn Master chiến đấu](docs/combat-master/Bo_quy_chuan_Master_thuoc_tinh_va_cong_thuc_chien_dau_v1.1.docx) | v1.1 | Khung công thức; thông số mở rộng cần duyệt |
| [Dữ liệu Master JSON](data/combat/Combat_Stats_Master_v1.1.json) | v1.1 | Đặc tả và test vector, chưa phải engine thực thi |

## Quy định đã chốt

- 5 môn phái: Thiếu Lâm, Cái Bang, Võ Đang, Nga Mi, Ngũ Độc; 10 nhánh.
- Võ Đang Kiếm đánh gần, Võ Đang Khí đánh xa (cả đánh thường và skill); đánh thường 5 gần/5 xa, skill công kích 3 gần/7 xa.
- Nhân vật chính bắt buộc trong đội hình tối đa 5; chiến đấu tự động.
- 7 thuộc tính tiềm năng: Sinh khí, Ngoại công, Nội công, Ngoại phòng, Nội phòng, Thân pháp, Chính xác.
- Cấp 1 có 100 điểm tự do, mỗi lần tăng cấp nhận thêm 6 điểm tự do; cấu hình khuyến nghị không bắt buộc.
- Công/thủ và Chính xác/Thân pháp đối kháng trực tiếp. Có thể miễn sát thương hoặc né hoàn toàn.
- 6 tầng võ công ở cấp 1, 30, 60, 90, 120, 150.

## Việc tiếp theo

1. Xây dựng 10 cấu hình cộng điểm khuyến nghị và kiểm định.
2. Duyệt thông số 10 võ công cơ bản v0.2; định lượng 10 skill công kích và 10 skill bổ trợ, hoàn thiện các tầng.
3. Chốt Ngũ Hành, AI, đội hình, hệ số và kiểm thử cân bằng.
4. Hoàn thiện lực chiến, thẻ bài và trang bị.

Chưa có mã game chạy, chưa triển khai gameplay. README trỏ đến tài liệu hiện hành; các bản trước được giữ trong Library hoặc lịch sử Git.
