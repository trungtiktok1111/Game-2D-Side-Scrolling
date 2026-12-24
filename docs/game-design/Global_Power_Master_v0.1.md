# Quy chuẩn sức mạnh • GDD v0.20 • dự thảo
Giữ nguyên thông số chính thức. Không dùng điểm lực chiến để tính sát thương, né hoặc kết quả trận.
## Thứ tự xử lý
1. Kiểm cấp nguyên 1–150. Bảy thuộc tính nguyên không âm. Tổng đã cộng + dự trữ = 100 + 6 × (cấp − 1). Sinh khí đóng góp 10 HP/điểm.
2. Tách nguồn: nhân vật chính, hiệp khách, trang bị, tăng trưởng bổ sung. Mỗi hiệu ứng có ID nguồn, chủ sở hữu, đích, quy tắc cộng dồn. Từ chối nguồn trùng hoặc chưa định nghĩa. Không cộng lại phần đã đưa vào dữ liệu resolved.
3. Đội có đúng một nhân vật chính, 0–4 hiệp khách. Tính hiệu ứng đội theo trạng thái sống và quy tắc Ngũ Hành; không tính hai lần trên sát thương đã chốt.
4. Đánh giá bằng cặp trận cùng đối thủ, vị trí, seed, cấp; đổi đúng một nguồn. Điểm = (thắng + 0,5 × hòa)/N. Báo cáo chênh lệch điểm phần trăm, số trận, hòa và thời lượng. Không cộng cơ học các chênh lệch vì có tương tác.
5. Không áp hạn ngạch 35/30/20/10/5. Chưa định lượng thẻ và trang bị. Không thay thế sát thương bằng lực chiến.
## Kiểm nghiệm
Chạy python tools/audit_v03.py từ gốc repo. So sánh research_baseline.json và research_trial.json. Đánh giá riêng từng cấp, mỗi ô 54 trận, không coi lượt đổi bên là mẫu độc lập. Ngưỡng cảnh báo đề xuất: trên 5% trận preset có Ngũ Hành ≤5 giây; ngoài 35–65% ở đối kháng tổng hợp hoặc 30–70% ở vị trí. Không tự động duyệt. Kiểm lại bằng seed mới trước khi khóa.
