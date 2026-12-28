# Game-2D-Side-Scrolling — Võ hiệp Chibi 2D

Dự án game thẻ bài võ hiệp, góc nhìn ngang side-scrolling và chiến đấu tự động. Đây là dự án độc lập với Sơn Hà Xã Tắc, đang ở giai đoạn thiết kế.

## Hồ sơ hiện hành

**[Sổ trạng thái và thứ tự hoàn thiện](docs/game-design/Project_Status_and_Completion_Order.md)** — nguồn tra cứu tiến độ hiện hành: không làm lại hạng mục đã đạt nếu không có lỗi hoặc thay đổi ảnh hưởng thực sự.

**Cập nhật v0.19 — 24/12/2026:** Đã hiệu chỉnh mô hình cân bằng, chưa khóa hệ số sản xuất. [Phụ lục hồ sơ v0.19](docs/game-design/Ho_so_game_vo_hiep_Chibi_2D_v0.19.md) · [Báo cáo hiệu chỉnh v0.2](docs/game-design/Bao_cao_hieu_chinh_can_bang_Chibi_v0.2.md) · [Cổng duyệt](data/audit/Chibi_Combat_Release_Gate_v0.2.json).

| Tài liệu | Phiên bản | Trạng thái |
| --- | --- | --- |
| [Hồ sơ thiết kế game](docs/game-design/Ho_so_game_vo_hiep_Chibi_2D_v0.18.docx) | v0.18 | Quyết định đã chốt và kế hoạch |
| [Hệ thống sức mạnh nhân vật chính](docs/game-design/He_thong_suc_manh_nhan_vat_chinh_v0.2.docx) | v0.2 | Hướng phân bổ tự do đã chốt |
| [Bộ võ công 10 nhánh](docs/game-design/Bo_vo_cong_10_nhanh_v0.5.docx) | v0.5 | Cơ chế dự thảo, hệ số đang nghiên cứu |
| [Bộ thông số 10 võ công cơ bản](docs/game-design/Bo_thong_so_10_vo_cong_co_ban_v0.2.docx) | v0.2 | Dự thảo định lượng, đã kiểm số học; chờ duyệt |
| [Dữ liệu 10 đòn cơ bản](data/combat/Chibi_Basic_Attacks_v0.2.json) | v0.2 | 330 đối chiếu DPS trung lập, không phải mô phỏng thực chiến |
| [Thông số 10 skill công kích, 60 cấu hình](docs/game-design/Bo_thong_so_10_skill_cong_kich_v0.1.docx) | v0.1 | Định lượng dự thảo; chưa duyệt cân bằng |
| [Dữ liệu skill công kích](data/combat/Chibi_Active_Attacks_v0.1.json) | v0.1 | 60 cấu hình và bảng kiểm số học |
| [Kiểm tra thông số công kích](tools/validate_active_attacks.py) | v0.1 | Kiểm toán số học, không phải runtime |
| [Thông số 10 skill bổ trợ](docs/game-design/Bo_thong_so_10_skill_bo_tro_v0.1.docx) | v0.1 | 60 cấu hình; định lượng dự thảo, chưa cân bằng thực chiến |
| [Dữ liệu skill bổ trợ](data/combat/Chibi_Support_Skills_v0.1.json) | v0.1 | 60 cấu hình, quy tắc trạng thái và fixture |
| [Kiểm toán bổ trợ](tools/validate_support_skills.py) | v0.1 | 7.500 kiểm tra chuyển tầng, 924 biên, hai tình huống độc |
| [10 cấu hình điểm tiềm năng](docs/game-design/Bo_cong_diem_tiem_nang_10_nhanh_v0.1.docx) | v0.1 | 10 preset tự nguyện, đủ cấp 1–150; chưa cân bằng thực chiến |
| [Dữ liệu preset](data/combat/Chibi_Potential_Presets_v0.1.json) | v0.1 | 1.500 phân bổ, 600 cặp tại sáu mốc, tổng hợp 150 cấp |
| [Kiểm toán preset](tools/validate_potential_presets.py) | v0.1 | 1.490 chuyển cấp, 15.000 đối chiếu có hướng, 420 cấu hình cực đoan |
| [Hệ thống Ngũ Hành](docs/game-design/He_thong_Ngu_Hanh_v0.1.docx) | v0.1 | Dự thảo F13 +15/−10%, Sinh +5pp, chờ duyệt |
| [Dữ liệu Ngũ Hành](data/combat/Chibi_Five_Elements_v0.1.json) | v0.1 | Ma trận, quy tắc, 600 cặp ở 6 mốc và kiểm toán |
| [Kiểm toán Ngũ Hành](tools/validate_five_elements.py) | v0.1 | 15.000 cặp nhánh-cấp, 15.876 cặp đội, 111.110 trạng thái sống; không mô phỏng trận |
| [Hệ thống AI chiến đấu](docs/game-design/He_thong_AI_chien_dau_v0.1.docx) | v0.1 | Dự thảo C06; mục tiêu, di chuyển, nhịp, gián đoạn, kết thúc trận |
| [Dữ liệu AI](data/combat/Chibi_Combat_AI_v0.1.json) | v0.1 | Cấu hình 10 nhánh, quy tắc và fixture |
| [Kiểm toán AI](tools/validate_combat_ai.py) | v0.1 | 88.947 phép kiểm tra tham chiếu, chưa mô phỏng trận |
| [Báo cáo kiểm nghiệm cân bằng](docs/game-design/Bao_cao_kiem_nghiem_can_bang_Chibi_v0.1.docx) | v0.1 | 1.950 trận chính, 1.590 lượt đổi bên; phát hiện mất cân bằng, chưa chỉnh tham số |
| [Mã mô phỏng nghiên cứu](tools/combat_simulator.py) | v0.1 | Headless 1D, dữ liệu nguồn; không phải engine game hoàn chỉnh |
| [Chạy kiểm nghiệm](tools/run_balance_audit.py) | v0.1 | Tái lập audit theo seed, có fixture, đổi bên và kiểm bước thời gian |
| [Kết quả tổng hợp JSON](data/audit/Chibi_Combat_Balance_v0.1.json) | v0.1 | SHA-256 nguồn, tỷ lệ theo nhánh, cặp, seed và giới hạn |
| [Chi tiết trận CSV](data/audit/Chibi_Combat_Battles_v0.1.csv) | v0.1 | 1.950 trận chính |
| [Replay JSON](data/audit/Chibi_Combat_Replays_v0.1.json) | v0.1 | 2 trận 5v5 mẫu cấp 1 và 150 |
| [Quy chuẩn Master chiến đấu](docs/combat-master/Bo_quy_chuan_Master_thuoc_tinh_va_cong_thuc_chien_dau_v1.1.docx) | v1.1 | Khung công thức; thông số mở rộng cần duyệt |
| [Dữ liệu Master JSON](data/combat/Combat_Stats_Master_v1.1.json) | v1.1 | Đặc tả và test vector, chưa phải engine thực thi |

## Quy định đã chốt

- 5 môn phái: Thiếu Lâm, Cái Bang, Võ Đang, Nga Mi, Ngũ Độc; 10 nhánh.
- Võ Đang Kiếm đánh gần, Võ Đang Khí đánh xa (cả đánh thường và skill); đánh thường 5 gần/5 xa, skill công kích 3 gần/7 xa.
- Nhân vật chính bắt buộc trong đội hình tối đa 5; chiến đấu tự động.
- 7 thuộc tính tiềm năng: Sinh khí, Ngoại công, Nội công, Ngoại phòng, Nội phòng, Thân pháp, Chính xác.
- Cấp 1 có 100 điểm tự do, mỗi lần tăng cấp nhận thêm 10 điểm tự do ([quyết định +10](docs/game-design/Potential_10_Approved_and_Audit_v0.1.md); +6 là lịch sử); cấu hình khuyến nghị không bắt buộc.
- Công/thủ và Chính xác/Thân pháp đối kháng trực tiếp. Có thể miễn sát thương hoặc né hoàn toàn.
- 6 tầng võ công ở cấp 1, 30, 60, 90, 120, 150.

## Cân bằng v0.2

- [Hệ số ứng viên](data/combat/Chibi_Combat_Balance_Profile_v0.2.json) và [dữ liệu đã giải hệ số](data/combat/Chibi_Combat_Resolved_v0.2.json) (không áp dụng profile lần thứ hai).
- [Audit đối chứng](data/audit/Chibi_Combat_Balance_Audit_v0.2.json), [cấp trung gian/trung lập](data/audit/Chibi_Intermediate_Neutral_Audit_v0.2.json), [sàng lọc đội độc](data/audit/Chibi_Poison_Formation_Audit_v0.2.json), [xác nhận đội độc](data/audit/Chibi_Poison_Formation_Confirmation_v0.2.json), [fixture bổ trợ](data/audit/Chibi_Support_Fixtures_v0.2.json).
- [Simulator v0.2](tools/combat_simulator_v02.py), [audit tái lập](tools/audit_balance_v02.py), [cổng duyệt fail-closed](tools/check_balance_release_v02.py).
- 13.464 trận đối chứng; 8.910 trận mở rộng; 2.070 trận kiểm đội độc; 342 fixture. Cổng phát hành **BLOCKED**: bộc phát, một số vị trí đội hình, chẩn đoán trung lập, chưa tích hợp runtime và chưa duyệt hệ số.

## Việc tiếp theo

1. Giải quyết các trường hợp còn lệch và thử nghiệm gameplay thật; không phá khả năng miễn/né 100%.
2. Chỉ khóa profile sau khi cổng duyệt hợp lệ và chủ dự án duyệt.
3. Hoàn thiện lực chiến, hiệp khách thẻ bài, trang bị và gameplay thực; kiểm nghiệm tích hợp.


Đã có chương trình mô phỏng nghiên cứu, chưa có game chạy hoặc gameplay hoàn chỉnh. Chạy audit tích hợp: `python tools/run_balance_audit.py --data-dir data/combat --out-dir audit-output`. Dùng `--quick` để thử nhanh. Cả hai báo cáo không phải chứng nhận cân bằng cuối. Chạy kiểm toán số học: `python tools/validate_active_attacks.py --active data/combat/Chibi_Active_Attacks_v0.1.json --basic data/combat/Chibi_Basic_Attacks_v0.2.json`. Kiểm toán bổ trợ: `python tools/validate_support_skills.py data/combat/Chibi_Support_Skills_v0.1.json data/combat/Chibi_Basic_Attacks_v0.2.json`. Kiểm toán preset: `python tools/validate_potential_presets.py --data-dir data/combat`. Kiểm toán Ngũ Hành: `python tools/validate_five_elements.py --data-dir data/combat`. Kiểm toán AI: `python tools/validate_combat_ai.py --data-dir data/combat`. README trỏ đến tài liệu hiện hành; các bản trước được giữ trong Library hoặc lịch sử Git.

## Bản chơi thử trên GitHub Pages

- Đường dẫn cố định: <https://trungtiktok1111.github.io/Game-2D-Side-Scrolling/> (GitHub Actions tự động xuất bản từ nhánh `main`, qua `.github/workflows/game-pages.yml`).
- Bản chạy v0.3: hai cảnh toàn cảnh Thanh Trúc trấn và Trúc Ảnh lâm, hoạt ảnh chờ 12 khung và đi 16 khung, tiền cảnh parallax, hiệu ứng lá bay và nước, nhiệm vụ khảo sát. Hoạt ảnh đang ở mức review, chưa nối NPC hoặc chiến đấu. Mã nguồn tại `index.html`, `style.css`, `world.js`, `game.js`, `assets/`.
- Mọi cập nhật bản chạy cần commit vào chính kho này, nhánh `main` để đường dẫn game không đổi. Giữ nguyên tài liệu thiết kế và dữ liệu cân bằng.
