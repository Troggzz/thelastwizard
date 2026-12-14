# Tiến độ hoàn thiện

## VFX và rà soát cử chỉ · 15/12/2026

- Đã đóng mốc lõi VFX va chạm ở commit `6864473`. Mảnh văng có hướng, tái sử dụng qua pool, lớp vẽ được giữ lại; giảm hiệu ứng vẫn không thay đổi hit-stop 0,025/0,045 giây. Bảy test lõi và va chạm đạt.
- Đã ghi chẩn đoán renderer, alpha, kích thước sprite, thứ tự phủ và phần chưa thể xác minh khi chơi thật trong [VFX_CHAN_DOAN.md](VFX_CHAN_DOAN.md), commit `4b64ff1`.
- Đã rà đường cử chỉ hiện có và cập nhật [BANG_CU_CHI.md](BANG_CU_CHI.md), `gesture-bindings.json`, cùng kiểm tra manifest, commit `555a689`. Năm nhóm dữ liệu tổng hợp đạt 22 test. Chưa mở webcam. B/N/Z còn chờ mẫu người chơi. Manifest ghi rõ runtime chưa nạp cấu hình này.
- Hai lượt VFX đang chạy riêng cho Hỏa (`fire_vfx.py`) và Băng (`ice_fx.py`), không sửa dữ liệu chiến đấu hoặc tệp dùng chung. Các hệ còn lại sẽ được chia theo lượt do môi trường hiện cho phép tối đa ba agent ngoài điều phối chạy đồng thời.
- Trong `review/vfx`, hiện có bảng trước/sau cho bảy hệ. Ám mới có `before.json`; bộ ảnh sau và dải khung chưa đủ tám hệ. Chưa tuyên bố hoàn tất phần ảnh hoặc đo FPS cho lượt chỉnh hiện tại.
- `save.json` chưa được chỉnh trong lượt này. SHA-256 đang là `63542D2F8F8D3567196487157CDD6116E400B08622875157EF0213D4CC63E06B`.

## Bộ chiêu 10 ô · 15/12/2026

- Đã xếp mỗi Hành trình thành 8 chiêu riêng theo hệ và 2 chiêu chung. Q/E/R mở sẵn, X gọi hồn, Y Vạn Kiếm. T/C/B/N/Z mở lần lượt cấp 2/3/4/5/7.
- Màn chọn, hotbar chiến dịch và phòng thử dùng cùng thứ tự. Phòng thử mở thẳng Hành trình; Tab bật Dự bị khi có, F2 mở Kho 28–29 và các trang cũ. Đã kiểm tra màn hình chọn, chiến dịch và phòng thử bằng bản lưu tạm. Không nạp hoặc sửa nội dung save.json trong phần chỉnh roster. SHA-256 quan sát lúc đầu là 1BAA7DFB0BF1FDE1453E40EE90FC070DEBC87FC8C82F54839CF3F5F304ABBCB5, khi kết thúc là 63542D2F8F8D3567196487157CDD6116E400B08622875157EF0213D4CC63E06B. Nguyên nhân khác biệt chưa rõ nên giữ nguyên tệp hiện tại, không khôi phục.
- Mô phỏng 57.600 lượt mỗi cấu hình, 200 lượt mỗi ô, dùng bộ chiêu mới và Vạn Kiếm. Chênh giữa hệ tối đa 5 điểm phần trăm, bộ đồ tốt nhất tăng 19,5 điểm. Xem [CAN_BANG.md](CAN_BANG.md).
- Rà soát tĩnh bao phủ 8 ID riêng mỗi hệ, cấp mở, tên, thứ tự nút, Dự bị và cặp chiêu đặc biệt. Hai lượt phát lại chiến dịch bằng chuột và bàn phím đã thắng trước khi xếp lại bộ chiêu 3+2, nên chưa xác nhận trọn chiến dịch với danh sách cuối. Theo yêu cầu, không chạy lại lượt game; chờ bạn kiểm thử.
- Còn người chơi xem độ nặng VFX, độ dễ đọc khi nhiều hiệu ứng chồng và xác nhận tên chiêu. Phần gán cử chỉ đang chờ bộ dữ liệu người chơi.

## Tích hợp 16 chiêu chiến dịch · 14/12/2026

Nội dung giai đoạn trước được giữ bên dưới làm lịch sử. Mô tả phím và bộ chiêu ở mục này đã được thay bằng cập nhật 15/12/2026 phía trên.

## Giai đoạn 3 · 14/12/2026

Đã có [phòng thử độc lập](PHONG_THU_CU_CHI.bat) với [158 thẻ trong 8 nhóm](gesture-kit/TIEN_DO.md). 182 bài kiểm thử tự động đạt, gồm phát lại 10 lượt mỗi thẻ bằng mốc giả lập. Đã thử giao diện, bài âm tính, lưu và nạp kết quả, nhập và xuất mẫu, CSV. [Nguồn dữ liệu](NGUON_DU_LIEU.md). Chờ người chơi thử webcam và chọn cử chỉ giữ lại. Chưa đóng ZIP.

## Giai đoạn 2 · 14/12/2026

Đã tách [gesture-kit](gesture-kit/README.md), nối sự kiện với game và thêm demo độc lập. Đã sửa mất nét khi còn mốc nhưng chưa rõ tư thế, xung đột bộ lọc hai tay và mẫu hình vuông tự khai báo. 149/149 kiểm thử tự động đạt. Demo chạy trong thư mục tách riêng với mốc giả lập và camera cấp ảnh trống. Chưa đo webcam người thật, chưa đóng ZIP.

## Chốt nét · 14/12/2026

Đã nối nhắm cả hai mắt hoặc giơ ngón cái trái để chốt nét. Nắm trái khi vẽ tạm giữ nét. Đã thử tín hiệu giả lập, chờ thử webcam thật.

## Giai đoạn 1 · 14/12/2026

Sáu động tác dùng chung hand_actions.py. Đã thử bằng mốc giả lập ở phòng tập và chiến dịch. Chờ thử webcam thật theo README. Chưa đóng ZIP.

## Hành trình nguyên tố · feature/element-journey

- Đã ghép 8 hệ, 64 chiêu, 4 chương, chọn hệ và thử chiêu, menu tay, NPC, cửa hàng và sổ thưởng. Đã qua bốn cổng bằng chuột, dữ liệu cử chỉ và bàn phím với bản lưu riêng. Đã sửa lỗi bấm cổng dừng thiếu một bước và tiếp tục giữa trận lại phải chọn hệ.
- Đã khớp bộ thử với 64 chiêu chiến dịch, sửa lướt trong lúc chờ xác nhận, hiển thị bùa và sách khi mua lại, thống nhất giá và giao dịch NPC. Đã xem ảnh chọn hệ, phòng tập và quầy hàng.
- Chạy 130/130 kiểm tra thành công. Sau khi hợp nhất giao dịch, chạy lại 24/24 kiểm tra liên quan và cả hai chiến dịch bằng tools/play_pointer.py. Không thấy lỗi console. Bản lưu cá nhân giữ nguyên SHA-256.
- Hai lượt chuột và tay đều qua bốn cổng, mua bốn bình, trở về menu ở cấp 8 với 322 xu. Thu lần lượt 152, 178, 232, 260 xu. Từ đòn trúng đầu đến khi hạ boss mất 9,4–14 giây. Cử chỉ dùng dữ liệu tổng hợp đã lưu, chưa thử camera thật.
- Đã chạy 57.600 trận mỗi cấu hình trước và sau. Chênh hệ tối đa 5,5 điểm phần trăm theo chiến lược mua và 6 điểm theo từng bộ trong 4.634 trường hợp. Mức tăng cao nhất 19 điểm. Xem [báo cáo](CAN_BANG.md) để biết giả định, kết quả theo màn và nội dung cần chơi thử.

## Các đợt trước

- Đã khảo sát mã, tài liệu và tài nguyên. Tạo mốc ban đầu trong Git và nhánh finish/playable-campaign. Đã mở ảnh, đối chiếu 136 ID và tách 136 sheet vào assets/vfx/elemental. Mỗi sheet có 8 ô không trống. Đã đồng bộ tên.
- Đã chạy qua 4 trùm, 4 quầy, xem lại kết, đọc bản lưu hoàn thành rồi chơi lại. Đã thêm Enter để qua từng câu. Đã chạy riêng 03 cả tám hệ, sửa sai lệch điểm trúng rồi mới gắn đủ 136 ảnh. Ba kiểm tra về 1.088 khung, tâm, hướng và nhịp trúng đã qua. Xem VFX_DOI_CHIEU.md.
- Đã thêm nhạc theo cảnh, âm giao diện, thanh âm lượng và phòng tập có thể dừng, bước, lặp, xem vùng trúng và so sánh tám hệ. Đã kiểm tra chuột, bàn phím, lưu/đọc, 30 trang và 265/265 chiêu trên bia. Đã xem ảnh menu, tạm dừng, sân tập và so sánh. 89 bài kiểm tra qua ở lượt tích hợp.
- Đã điều chỉnh phản ứng trúng chiêu, sửa Gọi Hồn còn đánh sau đặt lại và khôi phục cửa sổ sau F11. Bản cuối qua 89/89 kiểm tra, hai lần bật/tắt F11, qua 4 cổng và chơi lại. Đã viết BAO_CAO_SANG.md. Không còn lỗi chặn đường chơi được phát hiện.
- Chưa nghe loa hay thử webcam thật. Tệp test đi kèm MediaPipe trong môi trường Python có lỗi cú pháp khi quét ngoài mã dự án. Thư viện nạp được và 90 tệp Python của dự án đều biên dịch được.
- Một lần chạy thử ban đầu ghi vào bản lưu. Đã khôi phục đúng mã SHA256 và cách ly bản lưu khi kiểm tra. Không có quy trình đóng gói riêng.
- Đã lưu chuyển động gốc 21 chiêu ở bước mô phỏng 1/120 giây, tách sáng nền, chỉnh dáng 8 linh thú và 4 rồng. Đã kiểm tra 136 sheet và các khung trúng hai hướng, bổ sung phản ứng trúng theo hệ.
- Đã chạy đủ 12 điểm thử màn, hội thoại tại cổng, cân bằng J và MP. Trước đợt Gọi Hồn, 92/92 kiểm tra và cả chiến dịch đã qua.
- Đã kiểm tra Gọi Hồn 5 ô, hoạt cảnh thu hồn, hồi quái 12 giây, hồi sinh bị khóa sau khi hạ trùm, 12 điểm vào của bốn màn, mua đồ, qua cổng, bản lưu và hội thoại NPC.
- Đã thêm 12 khung truyện minh họa nối ba lần qua màn, bốn cảnh mỗi lần, 2,5 giây/cảnh. Enter đi từng cảnh, Space/nhấp chuột bỏ qua. Thế giới và đồng hồ dừng. Tiến trình khởi đầu màn lưu đúng cảnh bị ngắt. Ba tiếng gõ dùng âm gõ hiện có.
- Đã bổ sung lời nghĩ manh mối và cao trào riêng từng màn. Giữ đồng bộ các câu mở màn với mạch minh họa. Bài kiểm tra liên quan truyện, checkpoint, chọn màn và qua cổng: 12/12 đạt.
- Đã hoàn tất lượt VFX độc lập: chớp va chạm ngắn và gọn hơn, giữ màu riêng từng hệ để dáng linh thú không bị lóa; giữ nguyên sheet, sát thương và hitbox.
- Hoàn tất kiểm tra cuối: 104/104 bài test qua; biên dịch 101 tệp Python; chạy tự động từ menu qua cả bốn màn, bốn trùm, 12 cảnh truyện, ngày/đêm, chiến thắng, xem lại kết, tải bản thắng và chơi mới.
- Lượt mô phỏng thắng ở 295,2 giây. Đội Gọi Hồn đạt cấp 5/10/15/16 và sức chứa 2/3/4/5. Không sửa bản lưu cá nhân; test dùng tệp tạm.
- Không còn lỗi chặn đường chơi được phát hiện. Việc còn để người chơi duyệt trên máy thật: webcam, loa, cảm giác điều khiển/độ khó và giọng thu tùy chọn của NPC.
# Đợt VFX theo roster 3+2 · 15/12/2026

- Tiếp tục từ các mốc đã commit `6864473`, `4b64ff1`, `555a689`, `7c7c24d`; nhánh hiện tại là `feature/element-journey`. Trạng thái đầu lượt có sửa chưa commit ở `fire_vfx.py`, `ice_fx.py`, `tests/test_fire_vfx.py` và test Băng mới. Không đụng `save.json`. SHA-256 được kiểm tra là `63542D2F8F8D3567196487157CDD6116E400B08622875157EF0213D4CC63E06B`.
- Quy tắc roster giữ nguyên theo `CHIEU_CHOT.md`: cấp 1 gồm ba chiêu hệ đầu, X · Gọi Hồn và Y · Vạn Kiếm; năm chiêu hệ còn lại mở ở cấp 2/3/4/5/7. Tài liệu và test hiện có khóa đủ năm ô đầu.
- Điều phối chạy 13 test liên quan tới hành trình, cast, hit feedback và Hỏa, tất cả đạt. Hỏa hoàn tất ở commit `36d8837`, test riêng 7/7. Băng hoàn tất ở commit `863b40d`, test VFX 11/11. Test Băng xác nhận hướng di chuyển/độ phủ hai phía, không đòi khớp pixel-perfect vốn không cần cho gameplay.
- Phong hoàn tất ở commit `369dacc`; test chuyên biệt cùng test thư viện, hit và huyền thoại đạt 19/19. Lôi hoàn tất ở commit `86e2f98`; 8 test mới, 4 test signature và 1 test cast chiến dịch đạt. Phân công hiện chạy: Render — Thủy (`water_fx.py`, `tests/test_water_vfx_distinct.py`); Rebalance — Thổ (`earth_fx.py`, `tests/test_earth_vfx_distinct.py`); Catalog — Quang (`light_fx.py`, `tests/test_light_vfx_distinct.py`). Capture `after` chưa chạy vì ảnh sẽ lỗi thời khi artwork còn đang sửa.
- QA chỉ đọc xác nhận baseline ảnh có cho cả tám hệ; ảnh `after` hiện có cũ hơn sửa đổi gần nhất, và Ám còn thiếu bộ `after`. Chụp lại sau khi các agent VFX hoàn tất.
- Toàn bộ suite lần đầu chạy 217 test, một test preview lỗi vì truy cập ô thứ hai của Dự bị Băng chỉ có một chiêu. Đã sửa test dùng phím đầu tiên hợp lệ và xác nhận test riêng đạt; commit kiểm thử `5310611`. Cần chạy lại toàn bộ suite sau khi các VFX hệ còn lại hoàn tất.
- Cử chỉ được kiểm bằng dữ liệu giả lập. Webcam chưa được thử trong lượt này.
- Kiểm tra lại quy tắc người chơi nhắc lại: ở mọi hệ Q/E/R là ba chiêu hệ mở sẵn, X là Gọi Hồn và Y là Vạn Kiếm. Bài kiểm tra cấu hình 3/3, cast chiến dịch 1/1, sổ chiêu 10/10 và hành trình 4/4 đều đạt bằng Python 3.12.10, Pygame 2.6.1.
- Thủy hoàn tất ở commit f33a2e4, Quang ở 7e42dee, Thổ ở 5f5fbba. Phần Thổ qua test riêng 4/4, fault test 1/1, VFX pack 3/3, signature 4/4. Chưa chụp ảnh after vì còn hệ Ám và các thay đổi đang diễn ra.
- Cử chỉ theo ô đã được kiểm thêm ở commit ba9d4e9. Test phát động tác qua GestureController và Game cho Q/E/R ở đủ tám hệ; X/Y giữ Gọi Hồn/Vạn Kiếm. Tổng nhóm test tay liên quan đạt 26/26 bằng dữ liệu tổng hợp. Webcam thật chưa xác minh.
- Catalog đang sửa công cụ xuất bảng và dải 8 khung trong tools/fire_review.py, tools/school_review.py cùng test. Rebalance đã chuyển sang Ám. Phần review ảnh sau và chạy toàn bộ test vẫn còn.
- Pytest chưa cài trong môi trường dự án. Bài kiểm tra được chạy bằng unittest discovery qua Python trong .venv; không cài thêm phụ thuộc.
