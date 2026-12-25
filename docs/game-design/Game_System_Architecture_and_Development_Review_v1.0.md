# Phân tích tổng thể hệ thống game và chiến lược phát triển v1.0
Ngày 25/12/2026. Dự án Game-2D-Side-Scrolling – võ hiệp Chibi 2D, độc lập với Sơn Hà và dự án isometric. Báo cáo đề xuất kiến trúc sản phẩm và lộ trình triển khai; không thay thế thông số đã chốt hoặc mở lại kiểm nghiệm cũ. Tài liệu trạng thái hiện hành: [Sổ tiến độ](Project_Status_and_Completion_Order.md).

## 1. Định vị sản phẩm
Game nhập vai võ hiệp thẻ bài chiến thuật đội hình, màn hình ngang, side-scrolling, camera cuộn theo nhân vật. Nhân vật chính là bản ngã của người chơi, đồng hành xuyên suốt, hiệp khách là những người đồng hành có thể thay thế. Chiến đấu tự động; kỹ năng người chơi nằm ở quyết định trước trận: nuôi ai, phân điểm nào, mang trang bị nào, đứng ở đâu, chọn ngũ hành/vai trò thích hợp, tự vượt hay phối hợp cùng người khác.
Ba trụ cột:
1. Phát triển lâu dài: nhân vật chính có hệ tăng trưởng riêng, hiệp khách 8 phẩm chất, trang bị 8 phẩm chất, 6 tầng võ công.
2. Chiến thuật: năm môn phái, mười nhánh, gần/xa, công/thủ, né/chính xác, hồi máu/độc, vị trí và ngũ hành. Đầu tư nhiều được hưởng sức mạnh thực; công bằng không đồng nghĩa mọi đội hình có tỷ lệ thắng ngang nhau.
3. Chất Chibi vui nhộn: nghiêm túc ở danh xưng, võ học, thế giới; hài hước ở biểu cảm, phản ứng, cử chỉ, tương phản uy nghi và hình dáng nhỏ nhắn. Không dùng lời thoại thô, tên võ công chế giễu, hoặc hoạt ảnh gây khó đọc kết quả chiến đấu.
Cấu trúc khuyến nghị là hành trình giang hồ tuyến ngang theo vùng/ải, không phải MMO thế giới mở khổng lồ. Dùng một khu vực sinh hoạt/lobby nhẹ để chọn hoạt động, rồi vào cảnh side-scrolling. Người chơi xây dựng đội; nhân vật tự tiến/đánh khi vào encounter. Camera bám nhân vật chính và khung hình ưu tiên thấy hành động; tổ đội hiển thị cả 5 nhân vật nếu khả thi, không biến người chơi thành người điều khiển tay. Không cần làm bản đồ rộng, pathfinding 8 hướng hoặc isometric.

## 2. Vòng chơi cốt lõi và động lực
Chu trình: nhận mục tiêu → xem đối thủ/ải → chuẩn bị đội tối đa 5 → chiến đấu tự động → nhận thưởng hoặc xem nguyên nhân thất bại → lựa chọn cách cải thiện → chinh phục nội dung mới.
Nguồn tiến triển chính: EXP cho nhân vật chính/hiệp khách, trang bị, tài nguyên nâng cấp, thẻ/mảnh, mở tầng và danh hiệu. Vòng ngắn: một trận/đợt có kết quả rõ. Vòng trung: vượt một ải, đạt mốc cấp, nâng được một món/thẻ. Vòng dài: xây ít nhất vài phương án đội hình, hoàn thành vùng và Boss cấp cao, sưu tầm đội hình yêu thích, phối hợp tổ đội.
Trong một trận tự động, game vẫn cần:
- Trước trận: thông tin cấp, ngũ hành, vị trí, vai trò, tầm đánh, kỹ năng nguy hiểm của địch. Đề xuất hoặc cảnh báo, không cấm build tự do.
- Trong trận: thanh HP, trạng thái kỹ năng, tiến độ wave, phản hồi trúng/né/miễn/độc/hồi máu; camera/hiệu ứng rõ ràng. Có tua hoặc bỏ qua replay khi điều kiện được duyệt nhưng không thay đổi kết quả.
- Sau trận: sát thương gây/nhận, trị liệu, né, thời điểm chết, nguyên nhân chính khiến đội thua và lựa chọn đổi chiến thuật. Không coi LC là điều kiện đủ để thắng.
Ví dụ: một Boss nội công đánh sau nhiều nhịp, người chơi thiếu nội phòng ở hàng trước; đổi vị trí, nâng nội phòng hoặc đổi hiệp khách hỗ trợ thay vì chỉ nạp hoặc tăng LC. Nếu vẫn chưa qua, mời bạn có nhân vật chính phù hợp. Cùng ải không tăng chỉ số Boss chỉ vì có thêm người. Cơ chế này làm tổ đội có ý nghĩa.

## 3. Bản đồ các hệ thống và sự phụ thuộc
| Nhóm | Hệ thống | Đầu ra cần có | Trạng thái |
|---|---|---|---|
|Danh tính|Tài khoản, tạo nhân vật, giới tính/môn phái/nhánh, hồ sơ|ID, lựa chọn phái, cấp, danh hiệu, điểm chưa cộng|Quy tắc đã chốt; chưa runtime|
|Nhân vật chính|100 điểm tự do C1, +10/cấp, 7 thuộc tính, cấp 1–150, 6 tầng|Snapshot, tăng cấp, tiêu điểm, đổi điểm theo luật|Mô hình đã có; giữ nguyên|
|Hiệp khách|Chiêu mộ, 8 phẩm chất, tăng cấp, đột phá, kế thừa, kỹ năng riêng|Catalog, hồ sơ thẻ sở hữu, nâng cấp, nguồn nhận|Có khung/10 thẻ mẫu; chưa chốt thông số/kinh tế|
|Trang bị|6 vị trí ứng viên, 8 phẩm chất, nâng cấp, kho đồ|Item ID, quyền sở hữu, chỉ số, mặc/tháo, cường hóa|Có mô hình; chưa chốt thông số và độ chính xác làm tròn|
|Chiến đấu|Công/thủ, né/chính xác, võ công, độc, trị liệu, ngũ hành, AI|Kết quả trận có thể tái lập, log sự kiện|Đã có simulator và audit; 3 tiêu chí chưa đạt, production chưa duyệt|
|Đội hình|Vị trí, vai trò, lập đội riêng, preview, hiệu ứng phối hợp|Tối đa 5 đơn vị hợp lệ, tổng LC, cấp phép vào trận|Quy tắc và model đã có; chưa UI/runtime|
|Quái/Boss|5 archetype mỗi cấp, kỹ năng, ngũ hành|Catalog 30 NPC, cấp 1–150|Đã có đặc tả và dữ liệu; chưa runtime|
|Luyện cấp|Bãi quái/ải thường, nhóm quái, lặp, mở khóa vùng|Encounter, EXP, điều kiện thắng/thua|Chưa chi tiết|
|Phó bản|Solo, tổ đội, nhiều đợt, Boss, độ khó công khai|Progress, luật hoàn thành và thưởng cá nhân|Chưa chi tiết|
|Kinh tế|Tiền game, EXP, vật liệu, rơi đồ, nguồn/tiêu tài nguyên|Bảng reward, cost, độ hiếm; chống lạm phát|Chưa khóa; chưa gán giá thực tế|
|Nhiệm vụ|Chính tuyến, môn phái, hướng dẫn, thành tựu|Mục tiêu, điều kiện, phần thưởng lần đầu|Chưa thiết kế|
|Xã hội|Bạn bè, mời tổ đội, ready, chat/report/block|Phòng, quyền đội trưởng, điều phối trận|Có nguyên tắc tổ đội; chưa runtime|
|PvP|Đấu trường tự động, rank, hòa, mùa, replay|Matching, điểm xếp hạng, phần thưởng|Chưa thiết kế; ưu tiên sau PvE|
|Thế giới/UI/đồ họa|Hành trình vùng, menu, trận ngang, nhân vật, FX, âm thanh|Tài nguyên tách layer, animation, UI, accessibility|Chưa triển khai|
|Vận hành|Máy chủ, DB, bảo mật, kiểm soát kinh tế, hỗ trợ, backup, logs|Tài khoản/lưu tiến trình, receipt, theo dõi lỗi|Chưa runtime|
Các hệ thống nguồn tiến trình → snapshot nhân vật → đội hình → trận → kết quả → reward transaction → kho/tiến trình → snapshot mới. Phần thưởng và mở khóa dùng kết quả được máy chủ xác nhận; không để giao diện tự tạo vật phẩm. Không dùng LC thay công thức sát thương.

## 4. Trọng tâm gameplay tiếp theo: luyện cấp và phó bản
Phân ba nguồn hoạt động rõ ràng thay vì mọi thứ đều cùng một màn đánh:
- Luyện cấp: đánh quái thường theo các bãi đã mở; lựa chọn farm theo EXP hoặc vật liệu; nhóm quái đa hệ để tránh chỉ dùng một đội. Lặp có kiểm soát, hỗ trợ dừng/thoát an toàn; chế độ offline chưa chốt, không tự hứa idle reward. Không ép phải tổ đội mới tăng cấp.
- Phó bản tiến trình: nhiều wave và Boss, cấp đề xuất và điều kiện mở rõ; lần đầu mở vùng/ải hoặc trao thưởng đặc biệt, lặp lại có bảng thưởng riêng. Team HP và trạng thái giữa wave áp đặc tả PvE đã có (chưa duyệt hồi sinh/hồi đầy). Hạn encounter tham chiếu 180 giây vốn có. Không sáng tạo bộ chỉ số riêng về sau; dùng ID quái/cấp trong catalog.
- Phó bản tài nguyên/challenge: chọn trước loại tài nguyên, độ khó, chi phí/lượt nếu có; thử thách khác bằng đội quái, vị trí, hệ và Boss, không chỉ tăng HP. Độ khó được công bố trước trận, cùng cấp và độ khó solo/party dùng cùng NPC, chỉ số và reward contract.
Quy tắc tổ đội đã chốt: solo 1 chính + tối đa 4 thẻ. Với 2/3/4/5 người, số chính lần lượt 2/3/4/5, số thẻ còn lại tối đa 3/2/1/0; đội trưởng chọn tối đa 2 thẻ/người, chủ sở hữu chính vẫn bắt buộc. Đề xuất mỗi người xác nhận ready trước khi khóa đội hình, tạo snapshot/version; không đổi trong trận. Một trận có 1 ID, mỗi người tham gia hợp lệ được mở tiến trình/nhận thưởng cá nhân một lần. Không chia một món thưởng chung cho 5 người. Quy tắc mất kết nối/thoát trận, tham gia muộn, AFK, giới hạn lượt, cấp tối thiểu và quyền thưởng khi đã hỗ trợ lần trước phải chốt trong đặc tả phó bản, không tùy tiện giả định. Đề xuất reconnect cùng trận trong thời gian cho phép, không thêm người giữa trận; máy chủ là nguồn kết quả. Thất bại không làm mất trang bị/thẻ; luật tài nguyên tiêu hao cần duyệt.
Đề xuất bố trí sáu khu vực tương ứng 1–29/30–59/60–89/90–119/120–149/150; mỗi dải có nhiều mốc ải để dùng lại 5 đối tượng trong catalog với cấp tăng dần, bố trí/wave khác nhau. Không coi 30 NPC là đủ nội dung toàn bộ bản thương mại.
Bước phát triển thực tế sau bản phân tích: thiết kế encounter schema, ải thường, phó bản mẫu, roster khóa trước trận, lưu clear/receipt, tỷ lệ EXP/drop chỉ khóa sau khi có bảng nguồn/tiêu. Tái dùng catalog PvE và mô hình progression, không tạo lại.

## 5. Kinh tế và tiến triển
Nền kinh tế phải phục vụ hành trình chứ không tạo thêm chồng hệ thống.
- Tách nguồn/tiêu: EXP không dùng như tiền; tiền phổ thông dùng thao tác thông thường; vật liệu chuyên dùng cho nâng cấp/thăng phẩm; nguồn nhận ghi từ quái/ải/nhiệm vụ/sự kiện. Không tự tạo quá nhiều tiền tệ. Giá, EXP/giờ, bảng drop chưa chốt.
- Trang bị tuân theo cấp/màu: cao hơn thì chỉ số cao hơn; khan hiếm hơn khó kiếm hơn. Không giảm chỉ số nhằm ép tỷ lệ thắng ngang nhau. Khắc phục chuyện làm tròn ra chỉ số bằng nhau ở bậc liền kề khi triển khai thật; không phải lý do mô phỏng lại các màu.
- Hiệp khách phải nâng được và sử dụng lâu dài, kế thừa không làm người chơi mất công vô lý. Màu cao hơn là giá trị thực; khác vai trò và ngũ hành vẫn tạo lựa chọn. Nhân vật chính +10 và luôn có mặt; không biến thẻ thành sự thay thế nhân vật chính.
- Phần thưởng dựa trên độ khó, công sức, tần suất và giá trị tiến bộ. Khi có bảng nguồn/tiêu, kiểm số học một lần (EXP/cấp, vật liệu/tuần, tồn kho) và chỉnh nếu phát hiện lỗi, không buộc chi tiền thật để vượt tuyến chính. Không triển khai cửa hàng trả phí hoặc tỷ lệ chiêu mộ trả phí nếu chưa xác định mô hình kinh doanh và yêu cầu pháp lý.
- Không quyết định tỷ lệ rơi màu chỉ bằng mong muốn “hiếm”; cần công bố mức hiếm phù hợp cách chơi. Kinh tế không cần khóa toàn bộ PvP trước khi có thể thiết kế PvE.

## 6. Kiến trúc triển khai thương mại nhưng tiết kiệm
Khuyến nghị bắt đầu từ một game client 2D ngang và backend có thẩm quyền, kiến trúc modular monolith, không làm microservice phức tạp từ đầu. HTML5/TypeScript hoặc engine 2D chuyên dụng là lựa chọn kỹ thuật sẽ xác nhận khi quyết định nền tảng; không coi Python simulator là engine game.
- Data/Content: JSON có schema, version, ID ổn định cho branch, skill, enemy, encounter, item, card, reward; không ghi chỉ số trực tiếp vào UI. Tạo công cụ chỉnh dữ liệu đơn giản, chưa cần editor map hoàn chỉnh.
- Domain: account, progression, inventory, roster, party, battle, encounters, reward ledger; tách module và API rõ; dùng chung code/version công thức giữa client preview và authoritative simulation, kiểm khác biệt log nếu đổi ngôn ngữ. Không copy một bộ công thức riêng cho Boss.
- Backend: xác thực, DB lưu account/character/inventory, lobbies, trận do server quyết định, transaction nguyên tử và idempotency theo encounter_id/account_id, chống sửa client, khóa phiên bản đội hình, xác thực nguồn reward, seed/trận cố định. Không coi UI offline là hệ thống mạng hoàn chỉnh. Lưu kết quả và log đủ để replay; backup/restore, rate limit, moderation, quyền quản trị tối thiểu.
- Client: camera ngang bám nhân vật, sprite animation theo facing trái/phải, damage UI và FX đồng nhất; hiệu ứng cosmetic không can thiệp damage. Có nhiều mức đồ họa, atlas/reuse hiệu ứng, pooling, tải vùng theo nhu cầu; đo FPS và memory trên máy mục tiêu. Không mặc định nhẹ chỉ vì 2D; số sprite/texture/FX quyết định chi phí.
- Multiplayer: tổ đội trong trận tự động có thể dùng phòng/lobby + snapshot + server event stream, không cần đồng bộ điều khiển tay 60Hz như game action. PvP triển khai bất đồng bộ replay trước nếu phù hợp luật xếp hạng, không bắt buộc realtime để ra mắt.
- Scope hình ảnh: một bộ tỷ lệ Chibi, rig/layer hoặc sprite chuẩn dùng lại; 8 hình nhân vật chính cơ bản theo giới tính đã chốt (Thiếu Lâm nam, Nga Mi nữ, ba phái còn lại nam/nữ), 10 hồ sơ nhánh dùng vũ khí/FX khác nhau. Tài nguyên tối thiểu trước, đa dạng trang phục, dáng mặt/biểu cảm sau. Cảnh lớp nền/parallax, sàn, đạo cụ và enemy silhouette. Không thiết kế hàng trăm bản đồ/skin trước runtime.
- Môi trường triển khai: nhánh main ổn định, dữ liệu có version, chạy kiểm tra nhanh cho thay đổi liên quan, báo cáo log thay vì artifact nặng khi không cần; giữ kho bằng chứng và trạng thái. Chỉ mở lại những vấn đề thực sự thay đổi. Không re-run audit cũ để tạo cảm giác tiến độ.

## 7. Lộ trình làm từng lát hoàn chỉnh
| Giai đoạn | Đầu ra hữu dụng | Điều kiện chuyển bước |
|---|---|---|
|A — Thiết kế vòng chơi PvE|Encounter, luyện cấp, phó bản solo/party, reward, tiến trình, hướng dẫn|Dữ liệu đầy đủ, không mâu thuẫn quy tắc 5 slot; ghi chỗ chưa chốt|
|B — Runtime lõi|Một trận tự động chính+hiệp khách vs quái/Boss, snapshot, damage, event/HP, kết thúc, lưu progress|Chơi trọn vẹn chuẩn bị→trận→thưởng→nâng cấp→trận mới|
|C — Nội dung nội bộ C1–30|Một vùng, các ải tăng cấp, một Boss mẫu, các thao tác thẻ/đồ, 1–2 phó bản|Người chơi thật hiểu lý do thắng/thua, đường tăng trưởng có mục đích; sửa lỗi nghiêm trọng|
|D — Tổ đội và lưu tài khoản|Mời 2–5 người, leader, ready, locks, reconnect, reward riêng; tái dùng phó bản|Mỗi người nhận đúng một lần, không mất/nhân đôi dữ liệu|
|E — Mở rộng C30–150|Sáu dải, 10 nhánh, 10 thẻ ban đầu (tăng khi cần), 30 NPC ban đầu, phó bản/nhiệm vụ/economy|Đủ nội dung từng dải, có động lực tiến bộ; không chỉ đổi màu/HP|
|F — Hoàn thiện thương mại|Đồ họa, hoạt ảnh, âm thanh, UI, hiệu năng, xếp hạng/xã hội phù hợp, bảo mật, hỗ trợ, bản phát hành|Không phát hành khi có lỗi mất tài sản, không vượt reward/lock, hoặc lỗi chiến đấu nghiêm trọng; gameplay thật đạt chuẩn đã thống nhất|

C1–30 ở giai đoạn C là lát chơi nội bộ để phát hiện chất lượng sớm, không đổi mục tiêu bản thương mại C1–150. Không cam kết số ngày/chi phí khi chưa biết nhân sự, engine, tài nguyên và thiết bị mục tiêu. Chu kỳ phát triển: thiết kế một hệ → dữ liệu/logic → kiểm đúng một lần theo phạm vi → ghi kết quả → chuyển. Nếu lỗi cản chơi hoặc gây mất tài sản, sửa đúng lỗi trước phát hành, không làm vòng cân bằng không giới hạn. Tạm dùng ứng viên kết quả gần nhất cho thiết kế mới, ghi lỗi còn tồn tại; trước phát hành thật vẫn cần xử lý lỗi nghiêm trọng và xác nhận runtime. Không đánh dấu production_approved=true do chỉ đạo chuyển sang phần mới.

## 8. Đánh giá rủi ro và giải pháp
| Điểm | Đánh giá | Hướng xử lý |
|---|---|---|
|Auto-combat dễ thành xem máy đánh|Rủi ro cao nhất về hấp dẫn|Đội hình, thông tin địch, quyền tự cộng, lựa chọn nâng cấp, phản hồi trận, tổ đội thật; không tạo thao tác tay giả|
|Cấp 1–150 thiếu nội dung|Cần lộ trình tăng trưởng và mục tiêu|Thiết kế ải/vùng và nhịp mở khóa trước, dùng lại đối tượng có tổ hợp mới, mở rộng dựa trên trải nghiệm thật|
|Phẩm chất cao làm thẻ thấp mất giá trị|Chênh sức mạnh là cần thiết; chỉ cần không phá lựa chọn và đầu tư|Hiệu quả vai trò, kế thừa, nguồn tiến triển; không ép màu cao thắng ~50%|
|Mất cân bằng trong mẫu đã biết|3 cổng chưa đạt; không được bảo đảm sản xuất|Dùng bản gần nhất cho nội dung mới, giữ biên bản, sửa lỗi ảnh hưởng trải nghiệm thực tế ở giai đoạn hoàn thiện|
|Chi phí đồ họa|2D ngang thuận lợi hơn isometric nhưng không tự động rẻ|Chuẩn sprite/layer và FX tái sử dụng, giới hạn màn, một mẫu nhân vật mỗi giới tính phái|
|Online và kinh tế|Máy chủ/quyền sở hữu/phần thưởng dễ phát sinh lỗi|Server authority, receipt, DB transaction, reconnect, backup, test giao dịch một lần đúng phạm vi|
|Quá nhiều hệ thống|Làm chậm phát hành|Không thêm thú cưỡi, pet, bang hội chiến quy mô lớn, nhà ở, đấu giá, chế tạo phức tạp, map mở ngay từ bản đầu; chỉ thêm nếu có lợi ích rõ|

## Kết luận
Ý tưởng có điểm nhận diện phù hợp chi phí: nhân vật chính xuyên suốt + hiệp khách + 5 người thật có thể tham chiến cùng nhau, với chiến đấu tự động side-scrolling và Chibi biểu cảm. Nhưng sức mạnh được tính đúng chỉ là điều kiện cần, còn gameplay loop, nội dung, quyền sở hữu và phần thưởng mới quyết định người chơi muốn ở lại. Khuyến nghị làm tiếp luyện cấp & phó bản, gắn với core đã có và catalog PvE, sau đó hoàn thiện nguồn/tiêu tài nguyên và dựng runtime lát chơi hoàn chỉnh; không mở lại thiết kế võ học/thuộc tính vì không cần. Đây là đánh giá thiết kế, chưa phải kết quả khảo sát thị trường hay xác nhận game thương mại thành công.
