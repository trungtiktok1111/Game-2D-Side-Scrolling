# Nghiên cứu cân bằng tách biệt đội hình và đấu đơn
**Trạng thái:** ứng viên đội hình mild vượt qua sàng lọc và holdout, chưa được phê duyệt sản xuất. Không đổi engine, công thức, tầm đánh, phân bổ 100 + 10 mỗi cấp.

- orthogonal.py: 27.540 mô phỏng (9.180 mirror). So sánh chi tiết 6.480 trận đấu đơn giữa hai profile trên hai seed; digest giống nhau. Holdout: ô đội hình 123→110; loss 0.05244856→0.05471193 (xấu hơn), Ngũ Độc Đao 40,37→57,04%, tử trận chưa gây sát thương 14→3/270. Mạnh quá, không chọn.
- burst_search.py: 13.656 lượt thực tế, trong đó 2.160 mirror. 24 cấu hình thử + baseline tại cấp 150, tái sử dụng các cặp không liên quan. Ứng viên giảm bộc phát 5/45→2/45 trên hai seed độc lập, nhưng điểm thắng đấu đơn CB Chưởng 53,24→29,63%, NM Kiếm 45,37→21,07%. Loại.
- projectile_search.py: 13.656 lượt thực tế (2.160 mirror), giữ khóa xuất chiêu cũ, đợt sau đã phát ra. Holdout 5/45→4/45 mỗi seed; loss 0.036021→0.038799. Loại.
- team_tune.py: 26.325 lượt (8.100 mirror), train 5 profile ×2.025 trận trên 3 seed; mild được chọn trước holdout. Holdout 3 seed mới ×6 cấp ×45 cặp ×5 vị trí =4.050 trận/profile và mirrored. Ô lệch chuẩn 105→92; loss 0.03639460448→0.03175125743; worst seat distance 32.716→32.099 điểm %. Ngũ Độc Đao 28.025→33.519%; Cái Bang Chưởng 69.815→66.296%. 0 lỗi mirror, cả ba gate team đạt. Võ Đang Khí còn yếu, Nga Mi Chưởng hơi yếu hơn; vẫn giữ vai trò và chưa phê duyệt.
- Tổng mới 81.177 lượt thực tế (21.600 mirror, 59.577 nominal), 0 lỗi mirror trong các test được kiểm nghiệm đối xứng. Mỗi phép thử có phạm vi khác nhau.

## Full component independent
full_component.py, 6 seed mới 11701–11706, 27.540 trận nominal + 27.540 mirror mỗi profile; tổng 110.160. Yêu cầu 1020 ô, 54 quan sát/ô, exact duel digest, team flags/loss/worst seat không xấu hơn, mỗi nhánh không xa 50% thêm >5 điểm %, burst không đổi (component không xử lý burst), 0 lỗi đối xứng. Không tự động phê duyệt production.

## Next
Kiểm soát bộc phát riêng bằng ngân sách sát thương thực theo HP, khả năng phòng thủ và thời gian tác động của từng tầng; không chấp nhận ứng viên làm yếu nhánh. Sau component full test mới tổng hợp và kiểm nghiệm cả ba tiêu chí. Tiếp theo hệ thống thẻ bài, trang bị, tổ đội và PvE cần hoàn thiện/kiểm nghiệm cùng nguồn dữ liệu.
