# Lộ trình phát triển và hệ thống hiệp khách thẻ bài v0.1
Ngày 24/12/2026 — dự thảo thiết kế, chưa duyệt hệ số chiến đấu. Dự án độc lập Sơn Hà Xã Tắc.
Nguồn: [Global Power Master](Global_Power_Master_v0.1.md), [Hồ sơ v0.19](Ho_so_game_vo_hiep_Chibi_2D_v0.19.md), [Combat master v1.1](../../data/combat/Combat_Stats_Master_v1.1.json). Không sửa dữ liệu combat hoặc workflow đang chạy.

## 1. Lộ trình theo ưu tiên
| STT | Hệ thống | Ưu tiên | Trạng thái |
|---|---|---|---|
|1|Hiệp khách thẻ bài|Rất cao|Đang thiết kế sức mạnh & tăng trưởng|
|2|Trang bị nhân vật|Rất cao|Chưa hoàn thiện thiết kế|
|3|Đội hình và tổ đội|Rất cao|Đã có nguyên tắc; chưa hoàn thiện chi tiết|
|4|Quái vật và Boss|Cao|Chưa hoàn thiện thiết kế|
|5|Luyện cấp và phó bản|Cao|Đã có nguyên tắc; chưa hoàn thiện chi tiết|
|6|Kinh tế và tài nguyên|Cao|Chưa thiết kế|
|7|Nhiệm vụ và thành tựu|Trung bình|Chưa thiết kế|
|8|Đấu trường và xếp hạng|Trung bình|Chưa thiết kế|
|9|Thế giới và bản đồ|Trung bình|Chưa thiết kế|
|10|Đồ họa, hoạt ảnh và hiệu ứng|Triển khai sau|Chưa triển khai|

Kiểm nghiệm combat nhân vật chính v0.3 thực hiện song song; không dùng kết quả kiểm số học dưới đây để duyệt game.

## 2. Quy định đã thống nhất
- Bắt buộc một nhân vật chính do người chơi chọn 1/5 môn phái, không thể bỏ khỏi đội; đội solo tối đa 5 gồm chính và tối đa 4 thẻ bài.
- Tổ đội tối đa 5 người, mỗi người bắt buộc mang nhân vật chính, đội trưởng phân bổ tối đa 2 thẻ bài/người cho các ô còn lại; không vượt tổng 5. Trường hợp tổ đội 2 người cần phân bổ 2+1 hoặc 1+2 để đủ 5; nếu thiếu thẻ vẫn có thể thiếu ô, quy tắc vận hành cần duyệt.
- Năm môn phái: Thiếu Lâm/Kim, Nga Mi/Thủy, Ngũ Độc/Mộc, Cái Bang/Hỏa, Võ Đang/Thổ. Hiệp khách cùng hệ, nhánh võ học và tầm đánh tương ứng, võ công riêng; chỉ Nga Mi có võ công trị liệu sinh lực.
- Màu thẻ từ thấp tới cao: trắng, xanh lục, xanh lam, tím, vàng, cam, đỏ, đen.
- Nhân vật chính cộng điểm tự do 100 + 6*(L-1) ở cấp L; không thay đổi công thức, không dùng phẩm chất thẻ trên nhân vật chính.
- Hiệp khách dùng cùng 7 thuộc tính, đơn vị và công thức công/thủ, chính xác/thân pháp; 1 sinh khí = 10 HP. Giữ nguyên khả năng miễn sát thương và né hoàn toàn khi đủ chỉ số. Không cộng chuẩn chính xác nền 100 vào ngân sách. Không dùng lực chiến để thay sát thương.

## 3. Ngân sách tiềm năng hiệp khách (ứng viên nghiên cứu v0.1)
Mục tiêu: phân biệt phẩm chất bằng cả vốn ban đầu và tốc độ tăng trưởng. Đối tượng so sánh cùng cấp, cùng vai trò, chưa trang bị, chưa hiệu ứng võ công. Không nhân một hệ số phẩm chất lần thứ hai lên sát thương, HP, điểm né hay hệ số skill.
Công thức nguyên: B(q,L) = B1[q] + floor(G100[q]*(L-1)/100); 1 <= L <= 150. G100 là tốc độ tăng trưởng tính theo phần trăm của một điểm, không phải hệ số nhân. Cấp tối đa 150 cho mọi màu là đề xuất để màu thấp vẫn dùng được lâu dài.
| Phẩm chất | B1 | Điểm tăng TB/cấp | C1 | C30 | C60 | C90 | C120 | C150 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Trắng|60|3.00|60|147|237|327|417|507|
|Xanh lục|72|3.50|72|173|278|383|488|593|
|Xanh lam|85|4.00|85|201|321|441|561|681|
|Tím|100|4.60|100|233|371|509|647|785|
|Vàng|120|5.30|120|273|432|591|750|909|
|Cam|145|6.10|145|321|504|687|870|1053|
|Đỏ|175|7.10|175|380|593|806|1019|1232|
|Đen|210|8.30|210|450|699|948|1197|1446|
|Nhân vật chính (tham chiếu đã chốt)|100|6.00|100|274|454|634|814|994|

Vàng -> đỏ: +45.83% ngân sách ở cấp 1; +35.53% ở cấp 150; cấp 150 có 323 điểm chênh lệch. Đen -> đỏ: +17.37% ngân sách ở C150 (đen cao hơn đỏ). Các tỷ lệ chỉ là ngân sách, không phải DPS, lực chiến hoặc tỷ lệ thắng. Tướng đỏ cùng vai trò và build có lợi thế số học; tướng vàng vẫn có thể thắng nhờ chỉ số đối kháng, vị trí, ngũ hành hoặc kỹ năng. Hiệp khách đỏ/đen có ngân sách cao hơn nhân vật chính ở cấp 150; nhân vật chính có tuyến phát triển riêng chưa định lượng, không cam kết nhân vật chính luôn mạnh nhất solo.

### Phân phối điểm tự động (đề xuất)
Mỗi hiệp khách có vector trọng số nguyên 7 chiều, tổng 100, ít nhất sinh khí >0; võ công đơn hệ dành trọng số cho loại công kích đúng. Thứ tự: sinh khí, ngoại công, nội công, ngoại phòng, nội phòng, thân pháp, chính xác. Không tự cộng điểm bằng người chơi. Để giữ từng chỉ số không giảm khi lên cấp, dùng chuỗi cấp phát từng điểm theo độ thiếu hụt, không phân lại theo làm tròn ở mỗi cấp:
```python
def allocate(budget, weights):
    assert budget >= 0 and len(weights) == 7
    assert sum(weights) == 100 and all(w >= 0 for w in weights)
    a = [0] * 7
    for k in range(budget):
        i = max((i for i, w in enumerate(weights) if w > 0),
                key=lambda i: ((k+1)*weights[i]-100*a[i], -i))
        a[i] += 1
    return a
```
Yêu cầu dữ liệu từng thẻ bảo đảm HPmax > 0 tại mọi cấp. Nếu thay bộ trọng số do đổi nhánh/đột phá cần kiểm nghiệm lại, không tự ý giảm chỉ số.
Ví dụ thẻ ngoại công vai trò sát thương, w=[30,32,0,10,10,6,12], chỉ minh họa:
| Cấp 150 | Sinh khí | Ngoại công | Nội công | Ngoại phòng | Nội phòng | Thân pháp | Chính xác cộng | HP | Chính xác tổng |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Vàng|273|291|0|91|91|54|109|2730|209%|
|Đỏ|370|394|0|123|123|74|148|3700|248%|
Đòn ngoại công 100% ở cùng điều kiện không thủ/khắc hệ/các hệ số phụ, trước hệ số Scale(L) nếu có, ngân sách công lần lượt 291 và 394. Không diễn giải là kết quả sát thương thực tế cấp 150. Chuẩn hóa nguồn mỗi lần duy nhất, không nhân phẩm chất vào chỉ số trang bị hoặc võ công.

## 4. Những quyết định đề xuất, chưa chốt
- Cố định màu khi chiêu mộ để bảo toàn khác biệt phẩm chất; không cho tiến hóa trắng -> đen mặc định. Cần chủ dự án duyệt trước khi làm cơ chế nâng phẩm chất.
- Tăng cấp bằng EXP; có thể kế thừa EXP khi thay thẻ nhưng phải trừ tài nguyên theo quy tắc hoàn trả được duyệt. Không bắt buộc hy sinh tướng vàng để dùng đỏ. Không cho sao/đột phá trùng ngân sách một cách vô hạn.
- Võ công riêng mỗi thẻ; đề xuất tối đa một đánh cơ bản, một công kích, một bổ trợ để dễ quản lý, với mốc tầng 1/30/60/90/120/150 là phương án cần kiểm nghiệm riêng. Khống chế, sát thương, chống chịu, độc và hồi máu phải giữ vai trò môn phái; trị liệu chỉ Nga Mi.
- Chiêu mộ từ nhiệm vụ, phó bản, sự kiện và hệ thống chiêu mộ; chưa khóa tỷ lệ rơi, giá, cơ chế bảo hiểm, giới hạn hoặc đổi mảnh.
- Thẻ trùng giữ dưới dạng mảnh hoặc tài nguyên riêng theo thiết kế được duyệt; không tự lấy thẻ đang lên trận. Không bắt buộc nạp để vượt nội dung chính.
- Không dùng nhiều tướng trùng cùng ID trên một đội trong bản đề xuất; không cấm nhiều hiệp khách khác nhau cùng nhánh.
- Tăng phẩm chất, sao, EXP/breakthrough, công thức lực chiến và kế thừa tài nguyên cần xây chi tiết ở bước kế tiếp. Không nhập hệ số này vào bộ cân bằng chính đang chạy.

## 5. Kiểm tra và điều kiện khóa
Đã kiểm bằng JS 8 màu × 150 cấp = 1.200 cấu hình ngân sách, mảng phân bổ mẫu ngoại công: tổng chính xác, màu cao hơn màu trước tại cùng cấp, từng thuộc tính không giảm khi lên cấp, nội công bằng 0 với ví dụ ngoại công; không lỗi. Chưa chạy mô phỏng chiến đấu thẻ bài, chưa chứng minh cân bằng.
Tiếp theo:
1. Thiết kế danh mục hiệp khách, vai trò và võ công riêng từng thẻ qua 6 tầng. Dùng preset cho thử nghiệm chứ không ép tướng chính.
2. Kiểm ngân sách và vai trò đủ 10 nhánh và 8 màu, tất cả cấp (phòng/né 100% đúng quy chuẩn).
3. So màu kề nhau và vàng/đỏ trong đấu đơn cùng vai trò và 5v5 đổi đúng 1 thẻ; đo outcome, bộc phát, hòa, thời gian, khắc hệ, vị trí; đổi bên và giữ seed.
4. Kiểm sức mạnh tổ đội với 1–4 thẻ và nhân vật chính, kiểm nhiều thẻ hỗ trợ cùng đội, giữ luật Nga Mi trị liệu duy nhất.
5. So chi phí cơ hội khi đổi thẻ, chi phí tăng cấp và kế thừa, xác suất rơi. Xây lực chiến hiển thị sau khi có dữ liệu.
6. Chỉ khóa thông số sau kiểm nghiệm tích hợp và duyệt chủ dự án.

Production gate: BLOCKED — chưa có dữ liệu mô phỏng thẻ bài.
