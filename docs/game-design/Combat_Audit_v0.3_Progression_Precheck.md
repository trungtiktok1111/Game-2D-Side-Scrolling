# Combat audit v0.3 — kiểm tra trước về tăng tiến võ học

- Nguồn: commit `2ccef9adfdd474eed8353bb72990b5d33b2f5751`, workflow run [51616507283](https://github.com/trungtiktok1111/Game-2D-Side-Scrolling/actions/runs/51616507283).
- Trạng thái khi ghi nhận: mô phỏng đang chạy; chưa có kết quả cân bằng v0.3. Không thay đổi dữ liệu combat hay profile chính.
- Phương pháp: dùng hàm ngân sách đơn mục tiêu `tier_budget` của `tools/calibrate_balance_v02.py`: cộng hệ số các event theo quy tắc fallback (chain/fan dùng fallback_cap; rear/between dùng fallback_coef nếu có; new_ring bằng 0), nhân active_scale của profile. Trial áp dụng các hệ số [1, 1, .98, .96, .94, .92] và riêng Võ Đang Kiếm tầng 1 nhân .96. Đây là ngân sách danh nghĩa ở cùng công kích và hệ số cấp, không phải sát thương thực tế: chưa bao gồm Scale(L), phòng thủ, né, khắc hệ, điều kiện trúng, đa mục tiêu, thời gian và tốc độ.
- Các giá trị sau được làm tròn 2 số thập phân để đọc; so sánh dùng số chưa làm tròn.

| Nhánh | T1 | T2 | T3 | T4 | T5 | T6 | Tầng giảm so với trước |
|---|---:|---:|---:|---:|---:|---:|---:|
| Thiếu Lâm Côn |192.86|236.99|282.68|361.80|390.28|417.91|—|
| Thiếu Lâm Quyền |269.23|317.96|317.83|317.57|317.17|318.09|3,4,5|
| Cái Bang Bổng |198.69|283.75|341.73|341.45|396.91|486.08|4|
| Cái Bang Chưởng |175.12|242.41|314.07|422.77|448.20|498.49|—|
| Võ Đang Kiếm |304.76|350.45|383.01|400.06|401.67|400.99|6|
| Võ Đang Khí |196.97|238.49|312.15|311.89|364.36|377.40|4|
| Nga Mi Kiếm |220.19|276.60|309.40|340.49|353.34|400.15|—|
| Nga Mi Chưởng |196.43|229.70|235.28|273.44|273.63|304.04|—|
| Ngũ Độc Đao |275.96|297.00|296.88|296.64|296.27|295.77|3,4,5,6|
| Ngũ Độc Chưởng |126.79|171.61|202.85|258.99|305.07|374.97|—|

5/10 nhánh, 10/50 chuyển tầng có giảm ngân sách danh nghĩa. Baseline v0.2 không có chuyển tầng giảm theo phép tính này. Tăng sức mạnh thực tế có thể vẫn xảy ra do tăng cấp hoặc hiệu ứng và cần đo riêng.

## Khóa nghiệm thu (đề xuất kỹ thuật, chưa phê duyệt)
1. Giữ run hiện tại để so sánh baseline/trial cùng seed; không dùng trial làm cấu hình sản xuất.
2. Kiểm nghiệm kỹ thuật: đủ 1.020 ô/biến thể, 54 quan sát/ô, lỗi đối xứng 0. Ngưỡng nghiên cứu hiện tại 35–65% đấu đơn, 30–70% thay vị trí trong đội; tỷ lệ kết thúc trong 5 giây <=5% cho preset có ngũ hành theo cấp.
3. Bổ sung kiểm tra tăng tiến nominal cho từng nhánh/tầng theo ngân sách đơn mục tiêu (hàm project của bộ hiệu chỉnh có mục tiêu +2%); đo riêng nâng tầng thực tế tại cùng chỉ số, thêm hiệu ứng đa mục tiêu, hỗ trợ và thời gian hồi. Điều chỉnh phiên bản thử nghiệm riêng, không sửa dữ liệu gốc.
4. Đánh giá báo cáo baseline/trial cả số outlier, độ lớn lệch và các tình huống cụ thể; không lấy trung bình để che nhóm bất thường. Chạy xác nhận độc lập sau khi hiệu chỉnh.
5. Mô phỏng hiện chưa bao gồm trang bị, thẻ bài, quái/boss, bản đồ chướng ngại; không suy rộng thành cân bằng sản phẩm hoàn chỉnh.

Release gate: BLOCKED — chưa nghiệm thu.
