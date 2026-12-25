# Lực chiến hiển thị — đặc tả tham chiếu v0.1
25/12/2026. Hoàn thiện phép tính hiển thị cho 7 thuộc tính hiện hành, dùng snapshot từ mô hình power_integration, không thay engine hoặc thông số. Đề xuất đơn vị 10 lực chiến/điểm để nhân vật C1 phân bổ hết 100 điểm hữu dụng có 1.000 lực chiến. Chưa duyệt production; không dự đoán thắng/thua.

## 1. Tính lực chiến
- Mỗi 1 điểm Sinh khí, Công đúng loại nhánh, Ngoại phòng, Nội phòng, Thân pháp, Chính xác **đã cộng và có hiệu lực** đều đóng góp 10 LC. Không ưu tiên sát thương hơn phòng thủ/né/chính xác. Tách giá trị sáu nhóm trên UI để nhận biết thiên hướng. Sinh khí 1 = 10 HP nhưng chỉ thêm 10 LC, không nhân HP lần thứ hai.
- LC tiềm năng = 10 × tổng điểm hữu dụng đã cộng; LC trang bị = 10 × tổng điểm hữu dụng từ trang bị hợp lệ. LC cá nhân = LC tiềm năng + LC trang bị. Công sai loại không tính LC hữu dụng nhưng vẫn được phép cộng, hiện riêng dưới cảnh báo. Điểm chưa phân bổ, chính xác nền 100 và HP hiện tại không được tính; không cắt thân pháp hoặc phòng ngự.
- LC đội hình = tổng LC cá nhân đang xuất trận (1–5 đơn vị). Quy tắc chính bắt buộc, quyền trưởng nhóm và slot do core.formation kiểm trước. Không cộng lực chiến hiệp khách đang ở kho. Không cộng trùng ID trang bị hoặc nhân vật.
- Không nhân hệ số màu/cấp/cường hóa lần hai, vì các nguồn đó đã sinh điểm thật. Võ công sáu tầng, hệ, vai trò, năng lực hồi máu/độc, điều kiện khắc chế, bộ kỹ năng riêng và trạng thái trong trận hiển thị riêng; không cộng điểm giả định vô căn cứ. Cùng LC không đồng nghĩa cùng DPS, khả năng thắng hoặc hiệu quả trong đội hình. Chỉ Nga Mi có trị liệu sinh lực, không biến điểm chữa trị thành điểm công.
- Chỉ số mở rộng (bạo kích, bạo thương, xuyên phòng, phản đòn, kháng...) sẽ bổ sung vào LC khi có dữ liệu thực thi và quy đổi đã duyệt. Không dùng tỷ trọng tùy ý cho hiệu ứng chưa có trong engine. LC này là chỉ số đầu tư hữu dụng, chưa phải thước đo hoàn chỉnh mọi kỹ năng hoặc trang bị mở rộng. Không dùng duy nhất LC để chặn phó bản/đấu hạng hay đảm bảo kết quả trận.

## 2. Ví dụ số liệu
| Cấp | Ngân sách chính | LC hữu dụng nếu cộng đủ, không trang bị |
|---:|---:|---:|
|1|100|1.000|
|30|390|3.900|
|60|690|6.900|
|90|990|9.900|
|120|1.290|12.900|
|150|1.590|15.900|

C1 có 30 sinh khí, 31 công đúng nhánh, 12 ngoại phòng, 10 nội phòng, 8 thân pháp, 9 chính xác: tổng 100 -> 1.000 LC; 300 HP; chính xác 109%. Nếu một món hợp lệ thêm 2 công và 3 sinh khí, LC thêm 50; HP tăng 30, công tăng 2, không nhân màu lần nữa. Nếu năm nhân vật có LC 1.050, 800, 750, 700, 650 thì tổng 3.950 LC. 

## 3. Phạm vi chưa chốt
- 10 LC/điểm là đơn vị đề xuất; không có tác dụng lên chiến đấu. Không tự sửa bảng phẩm chất/gear hoặc kỹ năng đang kiểm nghiệm. Đọc gate 51698197451 trước khi khóa thông số.
- Vấn đề kỹ thuật cụ thể còn mở: thiết kế trang bị dùng floor ngân sách nguyên có thể làm cùng loại ở hai cấp/màu liền nhau có cùng điểm (thậm chí 0 ở món cấp thấp). Quy tắc cấp/màu cao hơn của chủ dự án đòi tăng chỉ số thực tế. Cần chốt độ phân giải chỉ số hoặc danh mục mốc cấp trang bị; không giả vờ đạt chỉ vì thứ tự không giảm. Đây là kiểm lỗi biểu diễn số, không phải lý do kiểm nghiệm tỷ lệ thắng của màu khác nhau.
- Chưa tính lực chiến nâng cao cho hiệu ứng/võ công riêng ngoài chỉ số đã giải; cần khóa phạm vi hiển thị trước khi coi LC chính thức hoàn tất. Không ghi đè hồ sơ combat master lịch sử.

## 4. Kiểm tra số học một lần
`cd research/display_power && python -m unittest -v`
7 nhóm test đạt cục bộ: 300 tổ hợp cấp/loại công, mốc tier, vai trò khác nhau cùng đầu tư, chênh đúng mỗi điểm, nguồn tiềm năng/đồ, đội hình 1–5/chặn trùng, snapshot lỗi và điểm chưa cộng. Test dùng snapshot fixture tương thích model, không phải kiểm nghiệm runtime, không chạy lại mô phỏng chiến đấu.
