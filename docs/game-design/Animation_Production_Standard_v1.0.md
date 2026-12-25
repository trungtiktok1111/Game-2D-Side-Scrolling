# Quy chuẩn hoạt ảnh Side-Scrolling v1.0 — thiết kế đề xuất

Ngày 25/12/2026. Dự án Game-2D-Side-Scrolling, độc lập với game isometric. Nghiên cứu kỹ thuật từ tài nguyên tham khảo do người dùng cung cấp; không đưa hình mẫu, thiết kế nhân vật hoặc chuyển động đặc trưng của bên khác vào game. Sản xuất nhân vật và động tác nguyên bản.

## 1. Nguyên tắc hình ảnh
- Hướng ngang, mặt hướng trái/phải, camera của game đã duyệt; không dùng 8 hướng isometric. Hai hướng nhìn là hai biểu hiện của cùng hành động, không phải chạy tiến/chạy lùi. Một hướng có thể lật ngang nếu trang phục, vũ khí và tay thuận cho phép; nếu bất đối xứng có ảnh hưởng nhận diện, vẽ riêng và kiểm tra.
- Tỷ lệ chibi đã duyệt: đầu lớn, thân ngắn, nét sắc sảo, biểu cảm rõ. Trang phục cố định từ cấp 1 tới 150, đẹp ngay từ cấp 1; trang bị chỉ đổi thuộc tính, không đổi hình.
- Giữ nguyên từng đặc điểm thiết kế qua mọi frame (mặt, tóc, y phục, hoa văn, vũ khí, tỉ lệ, màu, ánh sáng). Không tạo mỗi tư thế như một bức vẽ độc lập không liên tục.
- Phần thân thực hiện động tác; hiệu ứng võ công, số sát thương, hiệu ứng độc, khiên, hồi máu, khống chế, bạo kích do hệ thống hiệu ứng điều khiển, độc lập với sprite thân. Thiết kế hài hước bằng biểu cảm và chuyển động, không phá chất võ hiệp.
- Hình ảnh hoạt động liên tục theo thời gian, mọi nhân vật giao tranh đồng thời, không chuyển thành đánh theo lượt.

## 2. Danh mục hoạt ảnh đề xuất
Các lượng frame là mục tiêu sản xuất thử, không phải FPS hay số liệu đã được người dùng chốt. Tùy nhịp động tác có thể khác; dữ liệu gameplay đã chốt quyết định mốc tác động.

| ID | Hành động | Frame mục tiêu | Playback | Phân công |
|---|---|---:|---|---|
| idle | Đứng chờ, thở, áo chuyển nhẹ | 12–20 | loop | mọi nhân vật |
| walk | Đi bộ qua các bước chân | 12–16 | loop | mọi nhân vật |
| run | Chạy, áo và đai có độ trễ | 12–18 | loop | mọi nhân vật |
| ready | Chuyển đứng thường sang thủ thế | 8–12 | once | nhân vật chiến đấu |
| combat_idle | Thế thủ khi chờ đòn | 12–16 | loop | nhân vật chiến đấu |
| basic_attack | Đòn thường, chuẩn bị → tác động → thu chiêu | 12–20 | once | theo nhánh |
| active_skill | Chiêu công kích riêng, chuẩn bị → phát lực → kết thúc | 20–36 | once | theo nhánh |
| support_skill | Hộ thân/hồi máu/độc... nếu có động tác kích hoạt | 16–28 | once | theo nhánh; bị động không tự bắt phát động |
| hit_front | Trúng đòn từ phía trước | 6–10 | once | mọi nhân vật |
| hit_back | Trúng đòn từ phía sau | 6–10 | once | khi gameplay cần |
| hit_top | Trúng đòn từ trên | 6–10 | once | khi gameplay cần |
| guard | Đỡ đòn | 6–12 | once/hold | nếu hệ thống thực sự có đỡ đòn |
| dodge | Né đòn | 8–12 | once | khi kết quả né thành công |
| knockback | Bị đẩy lùi | 8–16 | once | nếu kỹ năng có hiệu ứng |
| knockup | Bị hất lên, rơi xuống | 16–24 | once | nếu kỹ năng có hiệu ứng |
| knockdown | Ngã, nằm | 12–20 | once/hold | nếu kỹ năng có hiệu ứng |
| getup | Đứng dậy | 10–16 | once | nếu có trạng thái ngã |
| stun | Choáng, biểu cảm và vòng sao rời | 10–16 | loop | nếu có khống chế |
| frozen | Đóng băng/giữ tư thế | 1–8 | hold | nếu có hiệu ứng tương ứng |
| shock | Chấn động/điện, phản ứng thân | 12–20 | once/loop | nếu có hiệu ứng tương ứng |
| die | Ngã gục, mất khả năng chiến đấu | 16–24 | once/hold | mọi nhân vật |
| victory | Ăn mừng duyên dáng | 16–24 | once/loop | nhân vật còn sống |
| rest | Ngồi nghỉ, tọa thiền | 12–20 | once/loop | ngoài chiến đấu |
| jump/dash | Bật nhảy/lướt | 12–20 | once | chỉ nếu cơ chế cần |
| entrance | Vào trận | 12–20 | once | nếu trình bày yêu cầu |

Không bắt buộc sản xuất tất cả cho tất cả nhân vật. Ưu tiên bộ 12: idle, walk, run, ready, combat_idle, basic_attack, active_skill, support_skill (nếu kích hoạt), hit_front, dodge, die, victory. Tách trạng thái optional khỏi bộ tối thiểu. Không tạo thêm cơ chế khống chế mới chỉ vì có mẫu đồ họa.

## 3. Quy trình sản xuất
1. Khóa bản thiết kế master Thiếu Lâm Quyền, hai hướng, màu, chi tiết y phục. Duyệt hình tĩnh trước.
2. Tạo key pose cho mỗi clip, rồi vẽ in-between liên tục. Đi/chạy có pha tiếp đất, chịu lực, đi qua, nâng chân; đòn thường có lấy đà, tác động và phục hồi; chiêu có biểu cảm, trọng tâm, follow-through. Không chuyển nguyên hình tĩnh thành GIF lắc toàn thân.
3. Kiểm tra tại kích thước hiển thị thực, với lưới, điểm neo mặt đất. Gợi ý khung nguồn 512×512 hoặc 768×768 cho động tác rộng; khóa nhất quán theo nhân vật, không crop rồi scale riêng từng frame. Nếu trim atlas phải giữ sourceSize, offset/pivot.
4. Xuất PNG RGBA từng frame, số thứ tự 0001... Nền alpha thật; không trắng/đen/ô caro nướng vào ảnh. Tách layer VFX. Xuất atlas có JSON metadata, chia trang 2048/4096 khi cần. Không dùng các strip dài hàng chục nghìn pixel làm texture runtime.
5. Kiểm tra chuyển động bằng trình xem animation có phát/tạm dừng, bước frame, đổi tốc độ, lật hướng, bật điểm neo, va chạm và marker. Duyệt mỗi clip trước nhân rộng.

## 4. Dữ liệu runtime
Mỗi clip có id, frames[], durationMs per frame, loop, sourceSize, pivot (tọa độ nguồn), trimOffset, facing, event markers (impact, projectile_spawn, buff_apply, recover), optional socket vị trí lòng bàn tay/vũ khí. Vùng va chạm gameplay riêng, không lấy alpha bbox làm vùng nhận sát thương. Khung mặt đất định vị theo pivot, không theo đáy ảnh của hiệu ứng hoặc tà áo. World movement do mô phỏng; local animation không tự dịch chuyển thêm. Với bước chân có thể sync tốc độ chu kỳ và quãng đường. Đẩy/hất/nhảy có chuyển động world độc lập nếu simulation quy định.

Thời lượng chiêu lấy từ cấu hình chiến đấu đã chốt, không suy từ frame count. Có thể phát 12–24 fps mục tiêu tùy clip; thời gian phát thực tế theo durationMs. Khi tốc độ xuất chiêu thay đổi, timeline visual và event phải giữ đồng bộ theo quy tắc gameplay. Chỉ một event gameplay hợp lệ được trừ HP, hồi máu hoặc đặt độc; không trừ lại mỗi frame. Đòn xa sinh projectile đúng marker; hit VFX đồng bộ lúc chạm đích. Tầng 1–6 dùng các clip nền nhất quán, VFX và số lần tác động do dữ liệu võ học quy định, chỉ thêm clip thân nếu thực sự khác động tác.

## 5. Tiêu chí nghiệm thu
- Đúng nhân vật, đúng hướng, không đổi tỉ lệ, màu, tóc, vũ khí, trang phục. Không thừa hoặc mất chi.
- Chuỗi frame đủ, không nhảy thứ tự, không cắt xén alpha; frame trống chỉ có lý do rõ.
- Điểm neo ổn định theo chuyển động chủ ý; chân không trượt, không co giãn toàn hình; đầu, tay, chân, áo chuyển động có pha riêng.
- Loop nối không giật (không cần frame cuối trùng pixel frame đầu), non-loop không lặp; chết giữ frame cuối hoặc chuyển trạng thái xác theo gameplay.
- Đúng event hit/skill, không áp trạng thái khi combat resolver không xác nhận. Kiểm tra ngắt chiêu theo quy tắc thực tế, không tự tạo thêm ưu tiên cơ chế.
- Năm nhân vật đồng thời vẫn đọc rõ, không bị bao phủ bởi VFX, không nhấp nháy quá mức. Hai hướng kiểm tra pivot/socket và vị trí tác động.
- Kiểm tra hiệu năng tải texture, memory, kích thước atlas, tốc độ trên thực tế; không tuyên bố sẵn sàng sản xuất cho đến khi đã duyệt chuyển động và tích hợp.

## 6. Bước kế tiếp (chưa thực hiện)
Sản xuất một mẫu Thiếu Lâm Quyền nguyên bản, từ thiết kế áo gấm đã duyệt. Làm idle, walk và basic_attack đầy đủ khung trước, kèm phát thử trực tiếp và sprite sheet. Người dùng duyệt nhịp, hình, biểu cảm và điểm neo; sau đó làm phần còn lại và nhân rộng 16 mẫu nhân vật. Không lấy gói ZIP mẫu bỏ trực tiếp vào game. Không chỉnh lại công thức chiến đấu đã chốt.
