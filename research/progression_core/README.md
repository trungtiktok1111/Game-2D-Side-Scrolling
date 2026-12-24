# Lõi kiểm tra thiết kế: sức mạnh, tu luyện và đội hình v0.1
25/12/2026. **Reference model**, không phải runtime/server. Không thay đổi dữ liệu combat. Nguồn: [quy tắc +10](../../docs/game-design/Potential_10_Approved_and_Audit_v0.1.md), [hiệp khách](../../docs/game-design/Lo_trinh_va_Hiep_khach_The_bai_v0.1.md), [tu luyện](../../docs/game-design/He_thong_Tu_luyen_Dot_pha_Pham_chat_Truyen_cong_v0.1.md).

## Quyết định đã chốt
- Nhân vật chính: 100 điểm ban đầu tự do cộng, +10 mỗi lần lên cấp, 1590 tại cấp 150. Không áp dụng bảng +6 lịch sử, không áp phẩm chất thẻ lên nhân vật chính. 7 thuộc tính: sinh khí, ngoại công, nội công, ngoại phòng, nội phòng, thân pháp, chính xác. Giữ công thức combat hiện có.
- Solo: 1 chính bắt buộc + tối đa 4 thẻ. Tổ đội 2–5 người: mỗi người 1 chính bắt buộc; đội trưởng chọn tối đa 2 thẻ của mỗi người, tổng không quá 5. Đội trưởng chỉ có quyền chọn thẻ sở hữu hợp lệ; không chuyển quyền sở hữu.
- Tầng theo mốc 1/30/60/90/120/150. Chỉ Nga Mi có trị liệu sinh lực; bộ võ công riêng của thẻ không thuộc model này.

## Ứng viên, chưa duyệt kinh tế hoặc gameplay
Giữ nguyên bảng phẩm chất, EXP, đột phá, tăng màu và truyền công trong tài liệu nguồn; triển khai ở dạng chuyển trạng thái thuần, số nguyên, không RNG. Cấp hiệu dụng không vượt trần tầng hay cấp chính; EXP dư giữ lại. Truyền công hoán đổi hồ sơ, thẻ giữ danh tính/màu; không sao chép tài nguyên. Nâng màu tuần tự, không nhân hệ số công lực lần hai. Cho phép đội chưa đủ 5 là phương án thử, không phải quyết định phát hành. Cùng ID thẻ của hai chủ tài khoản khác nhau được phân biệt bằng owner; chưa áp quy tắc cấm trùng danh tính khác chủ vì chưa chốt.
Phần thưởng đi vào kho tài khoản một lần qua ID phía server; bất kỳ replay thành công nào với ID và dữ liệu cũ là no-op, ID trùng dữ liệu khác bị từ chối. Tài nguyên thực tế và tỉ lệ chiêu mộ chưa được duyệt.

## Chạy kiểm tra
```sh
cd research/progression_core
python -m unittest -v
```
Kết quả cục bộ: 7/7 nhóm đạt, gồm 150 cấp nhân vật chính, 1200 tổ hợp màu/cấp, 900 trường hợp cấp/tầng (và các ngưỡng XP), 365 phương án số thẻ theo quy mô đội, phân bổ điểm không giảm, kiểm lỗi giao dịch.
Không dùng kết quả này để tuyên bố cân bằng chiến đấu.

## Cổng phát hành còn khóa
- Chưa có DB/server: phải xác thực quyền với server, khóa giao dịch, lưu ledger/receipt, chống concurrent replay và phục hồi sự cố; model chỉ kiểm chuyển trạng thái thuần + version.
- Chưa có danh mục thẻ và hệ số skill từng thẻ; cần kiểm HP dương với trọng số catalog, audit tích hợp phẩm chất/đội hình/trang bị.
- Tỉ lệ rơi/EXP theo giờ, giá và chi phí vật liệu là ứng viên. Không tự cho phép nạp tiền hay chốt kinh tế.
- Vị trí chiến thuật, chọn mục tiêu, PvP, bộc phát, khắc hệ và thời gian trận phải được kiểm bằng simulator hiện có. Không thay thế audit đang chạy.
