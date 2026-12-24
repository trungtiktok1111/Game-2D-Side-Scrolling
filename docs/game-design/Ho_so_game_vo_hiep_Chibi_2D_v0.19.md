# Hồ sơ thiết kế v0.19 — bổ sung kết quả hiệu chỉnh
Ngày 24/12/2026. Hồ sơ gốc v0.18 DOCX tiếp tục có hiệu lực cho các quyết định đã chốt; tài liệu này chỉ bổ sung trạng thái bước cân bằng. Không có sửa đổi nguyên tắc đã chốt.

## Đã thực hiện
- Mô hình nghiên cứu v0.2, hồ sơ hệ số ứng viên và dữ liệu đã giải hệ số riêng, không ghi đè dữ liệu trước.
- 13.464 trận đối chứng chính; 8.910 trận xác nhận mở rộng cấp trung gian và trung lập; 2.070 trận kiểm đội hình độc (sàng lọc 900, xác nhận 810, xác nhận độc lập 360), không gồm các vòng huấn luyện, đổi bên, hội tụ và fixture.
- 342 fixture đạt; 60/60 tổ hợp nhánh-tầng ở tập 1v1 chính đạt 30–70%; 50/50 tổ hợp nhánh-cấp trung gian đạt 35–65%. Đội thiên độc có thứ tự tốt hơn được xác nhận độc lập, 47,22% so với 25,00%.
- Chi tiết hệ số, giới hạn, điều kiện và lệnh tái lập trong [báo cáo](Bao_cao_hieu_chinh_can_bang_Chibi_v0.2.md).

## Chưa khóa
- Hệ số ứng viên chưa được duyệt: còn trận bộc phát ≤5 giây, sai lệch theo vị trí đội hình và phép thử trung lập cấp 1; cần tăng số mẫu, mô phỏng nhiều đội hơn và thử engine thật.
- Trận công/phòng hoặc né/chính xác triệt tiêu có thể hòa, giới hạn 90 giây theo mô phỏng. Không giảm quyền đạt 100% miễn/né. Cơ chế xếp hạng và phần thưởng hòa chưa duyệt.
- Chưa xây xong lực chiến, thẻ bài 8 phẩm chất/nâng cấp, trang bị và tương tác PvE. Cần đưa các hệ sau vào bộ kiểm nghiệm tích hợp; không công bố hệ thống cân bằng sản xuất trước khi đạt cổng kiểm nghiệm.
- Dữ liệu gốc giữ nguyên để tái lập bản trước. Không đưa hệ số thử nghiệm vào runtime thương mại.

## Việc tiếp theo
1. Tăng độ phủ các trường hợp bộc phát, thay vị trí 5v5 và tình huống trung lập; định lượng các phép kiểm với tiêu chí chấp nhận theo chế độ.
2. Xây dựng mô hình lực chiến phản ánh vai trò thay vì đơn giản tổng điểm. Tách hệ số hiển thị và công thức sát thương. Không dùng lực chiến để cưỡng ép thắng.
3. Xây thẻ bài, độ tăng trưởng phẩm chất, trang bị, quái/boss rồi kiểm nghiệm tích hợp; giữ nhân vật chính bắt buộc, 100 điểm tự do lúc cấp 1 và +6 điểm mỗi cấp.
