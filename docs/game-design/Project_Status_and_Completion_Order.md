# Sổ trạng thái và thứ tự hoàn thiện — 25/12/2026
Dự án độc lập Game-2D-Side-Scrolling. Đây là chỉ mục tiến độ hiện hành, không thay thế đặc tả từng hệ thống.

## Quy tắc quản lý công việc đã chốt
- Không thiết kế, hiệu chỉnh hoặc chạy lại một hạng mục đã hoàn thành/đạt yêu cầu nếu không phát hiện lỗi mới, thay đổi yêu cầu hoặc thay đổi phụ thuộc thực sự ảnh hưởng đến hạng mục đó.
- Tận dụng bằng chứng kiểm nghiệm đã có; ghi rõ commit, run, phạm vi và kết quả. Không đánh đồng hoàn thành đặc tả, đạt kiểm nghiệm mô hình và duyệt runtime sản xuất.
- Nếu có lỗi mới, chỉ mở lại phần bị ảnh hưởng, nêu lỗi cụ thể và kiểm thử phần sửa cùng các phụ thuộc cần thiết. Không lặp audit toàn bộ chỉ vì sang phiên làm việc mới.
- Ưu tiên hạng mục thiếu hoặc chưa đạt; một lần hoàn thành ghi bằng chứng vào sổ này, không biến thành vòng nghiên cứu không giới hạn.
- Trang bị: cùng chủng loại/cùng cấp, phẩm chất cao hơn có chỉ số tốt hơn; cùng chủng loại/cùng phẩm chất, cấp cao hơn có chỉ số tốt hơn. Tám màu Trắng, Xanh lục, Xanh lam, Tím, Vàng, Cam, Đỏ, Đen; màu quý hơn khó rơi/nhận hơn. Không đặt mục tiêu ép tỷ lệ thắng của hai trang bị khác phẩm chất về 50/50, không giảm chỉ số đã đầu tư. Kiểm tra công thức, lỗi làm tròn/trùng nguồn và tính hợp lệ của các chỉ số khi triển khai, không mô phỏng lại để chứng minh quy luật hiển nhiên.
- Nếu nguồn lịch sử mâu thuẫn, quyết định mới nhất của chủ dự án có hiệu lực. Đặc biệt quy tắc +10 thay +6; giữ nguyên dữ liệu audit lịch sử.

## A. Đã chốt / có bằng chứng — giữ nguyên trong phạm vi đã đạt
| Hạng mục | Phạm vi hoàn thành | Bằng chứng |
|---|---|---|
| Hướng game, 5 phái/10 nhánh, ngũ hành, chiến đấu tự động, 3 võ công mỗi nhánh, 6 tầng | Đã có thiết kế và bộ dữ liệu; không làm lại danh sách hoặc cơ chế đã chốt. Hệ số ứng viên chưa duyệt sản xuất | [Hồ sơ v0.19](Ho_so_game_vo_hiep_Chibi_2D_v0.19.md), data/combat |
| Nhân vật chính | 100 điểm ở C1, +10 mỗi cấp; 1590 ở C150; 7 thuộc tính tự cộng, miễn sát thương/né hoàn toàn hợp lệ | [Quyết định +10](Potential_10_Approved_and_Audit_v0.1.md) |
| Quy tắc đội hình | 1 chính bắt buộc + tối đa 4 thẻ solo; tổ đội 2–5 người, mỗi người chính bắt buộc, trưởng nhóm chọn tối đa 2 thẻ/người trong tổng 5 đơn vị | [Mô hình progression](../../research/progression_core/README.md) |
| Luyện cấp, truyền công, tăng màu, đột phá | Đã có mô hình chuyển trạng thái và kiểm nghiệm số học; EXP/chi phí kinh tế chưa duyệt, chưa có server | [CI 51688036309](https://github.com/trungtiktok1111/Game-2D-Side-Scrolling/actions/runs/51688036309) |
| Khung hiệp khách/trang bị | Có 10 thẻ mẫu, 6 slot/18 biến thể, ledger, adapter và kiểm nghiệm số học; hệ số ứng viên chưa duyệt. Không viết lại khung này | [CI 51694575887](https://github.com/trungtiktok1111/Game-2D-Side-Scrolling/actions/runs/51694575887), [mô hình](../../research/power_integration/README.md) |
| Thành phần hiệu chỉnh vị trí đội hình | component_pass=true, 0 lỗi đối xứng; không đồng nghĩa khóa cân bằng tổng thể | [CI 51687356468](https://github.com/trungtiktok1111/Game-2D-Side-Scrolling/actions/runs/51687356468) |
| Kiểm nghiệm tự động | Workflow đã thiết lập; dùng lại, không tạo thêm workflow trùng chức năng | .github/workflows |

## B. Chưa hoàn thành — chỉ xử lý phần thiếu, theo thứ tự
1. **Đã có kết quả:** [Báo cáo Power calibration](Power_Calibration_Run_51698197451.md). Bộc phát đạt ngưỡng mọi mốc; 3 cổng chưa đạt: Nga Mi Kiếm lệch đấu đơn, team loss và team flags. Chỉ xử lý ba điểm này, không kiểm nghiệm lại phần đạt nếu không có phụ thuộc bị ảnh hưởng. Không coi chênh phẩm chất/gear là lỗi tự thân.
2. **Chưa khóa:** chốt bảng ngân sách thẻ và đồ theo giá trị tiến triển, độ hiếm và nguyên tắc mới. Tận dụng catalog/model đã có. Làm rõ quy tắc làm tròn (ngân sách nguyên hiện có có thể tạo hai bậc liền nhau bằng điểm, hoặc món trắng cấp thấp 0 điểm), không tự hạ chỉ số người chơi. Đã bổ sung [công thức LC hiển thị và test tham chiếu](../../research/display_power/README.md) cho 7 thuộc tính/đội 1–5; 7/7 nhóm test đạt. Còn chốt đơn vị hiển thị, phạm vi hiệu ứng kỹ năng và thuộc tính mở rộng. Lực chiến không dùng để tính damage hay cưỡng ép kết quả. Các thuộc tính nâng cao đã đặc tả nhưng chưa có hỗ trợ runtime đầy đủ không được tuyên bố xong.
3. **Đã xây đặc tả và catalog:** [quái thường, tinh anh, Boss v0.1](../../research/pve_catalog/README.md) — 30 đối tượng, 150 cấp, 750 cấu hình kiểm số học đạt. Theo chỉ đạo mới, dùng kết quả sức mạnh gần nhất làm tham chiếu và chuyển sang nội dung mới dù cổng sản xuất còn khóa; không lặp audit cũ. Chưa có runtime PvE. Tiếp theo: luyện cấp và phó bản.
4. **Đã xây đặc tả và logic tham chiếu:** [Luyện cấp, phó bản và thưởng](../../research/pve_content/README.md) — 150 mốc luyện cấp, 16 phó bản duy nhất cho cả solo và tổ đội, wave, điều kiện, receipt cá nhân, first clear. [Quy định 3 lượt thắng miễn phí + 3 lượt thắng dùng vé](../../research/pve_content/Dungeon_Entry_Policy.md) đã bổ sung; 4/4 test logic lượt thắng đạt; chỉ thắng mới trừ, thua không trừ. Giá, chu kỳ reset chưa chốt. Ghi nhận Nguyên Bảo và Nguyên Bảo khóa, tạm hoãn thiết kế/triển khai tiền tệ. Kiểm 6 nhóm một lần đều đạt; chưa runtime/server.
5. **Đã có bảng ứng viên:** reward, nguồn/tiêu và bảng drop gear 8 màu trong content_v0.1.json. Tái dùng chi phí progression/gear; chưa khóa EXP/giờ, tỷ lệ chiêu mộ và kinh tế thương mại.
6. **Đã có đặc tả 8 nhiệm vụ tân thủ; chưa runtime nhận nhiệm vụ.** Tiếp theo triển khai lát gameplay thực tế, kết nối NPC/engine, lưu tiến trình. Thành tựu, đấu trường/xếp hạng, server và kiểm tra quyền vẫn chưa hoàn thành.
7. **Triển khai sau:** bản đồ, đồ họa/hoạt ảnh, UI hoàn chỉnh. Không mở rộng lúc nền sức mạnh còn chưa ổn định.

Trạng thái lúc ghi: run 51698197451 completed/success, component_pass=false, production_approved=false. Chưa có gameplay hoàn chỉnh. Không sửa engine, hệ số sức mạnh, dữ liệu audit hay workflow; không khởi động lại kiểm nghiệm chiến đấu cũ.


## C. Cập nhật giai đoạn mỹ thuật theo chỉ đạo ngày 25/12/2026
- Thứ tự mới: sửa sáu concept ưu tiên, bổ sung 8 concept hiệp khách/chiến đấu, quy chuẩn mỹ thuật, danh mục sản xuất, sau đó sản xuất asset và runtime. Giữ 15 concept còn lại; chỉ sửa lỗi dữ liệu cụ thể khi thực hiện.
- Đã lưu [quy chuẩn mỹ thuật/UI v0.1](Art_UI_Production_Master_v0.1.md) và [manifest 324 hạng mục](../../data/art/Asset_Production_Backlog_v0.1.json). Cả hai là **dự thảo chờ duyệt mỹ thuật**; đã kiểm ID duy nhất, nguồn 16 biến thể main/10 thẻ/30 địch/16 dungeon, không đồng nghĩa 324 hình ảnh đã sản xuất. 120 mục VFX là cấu hình dùng lại asset theo tầng.
- Concept là ảnh tham khảo, chữ/số/tên kỹ năng và phân màu trong ảnh không có quyền ghi đè nguồn dữ liệu. Cần duyệt camera, style, UI và thực hiện mẫu lát dọc trước khi sản xuất hàng loạt. Chưa tạo runtime trong cập nhật này. Không sửa data/combat, công thức, CI hay audit. production_approved=false.

## D. Duyệt phong cách và chuyển sang sản xuất — 25/12/2026
- Chủ dự án duyệt phong cách hiện tại; không làm lại concept. Những điểm thiếu/sai sẽ chỉnh sau khi thiết kế tài nguyên và dựng màn game.
- Yêu cầu mới bắt buộc: cảnh world mở rộng liên tục theo chiều ngang, camera cuộn theo nhân vật; không giới hạn vào ảnh 16:9. Xem mục 6 của [quy chuẩn](Art_UI_Production_Master_v0.1.md). Bắt đầu sản xuất asset và dựng màn mẫu dài, kiểm trực tiếp. Phong cách đã duyệt; runtime và cân bằng sản xuất chưa hoàn thành.
