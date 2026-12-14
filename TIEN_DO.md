# Tiến độ hoàn thiện

## Tích hợp 16 chiêu chiến dịch · 14/12/2026

- [Thư viện](THU_VIEN_NGUYEN_TO.md) có 232 tên riêng cho tám hệ. Cộng 49 phép chung là 281 chiêu trên 38 trang. Đã thử từ cả tám thẻ bằng P, B, N, V, Tab, Esc. Đã kiểm tra khóa cấp, thiếu mana, bấm dồn, thời gian hồi và sát thương từng nhịp trên bia đứng yên trong chiến dịch.
- Đã xem khung hình 64 chiêu chiến dịch và ảnh không màu của 16 chiêu mới. Chỉnh độ cao của đầu rồng, cánh phi luân, diều, hình rắn và cá, làm lại vương miện và răng núi. Mỗi chiêu mới có kiểm tra hình bóng, điểm chạm, hai hướng và thời điểm biến mất. Cần người thật đánh giá cảm giác lực, độ rõ khi nhiều chiêu chồng nhau và âm thanh qua loa.
- Bộ kiểm thử chạy 193 bài, 192 đạt trong lượt chung. Bài cửa sổ phòng thử thiếu đường dẫn Tk trong môi trường hạn chế đã đạt khi chạy riêng bằng camera giả lập. Sau chỉnh đầu rồng, 14 bài VFX và bài tích hợp B/N tiếp tục đạt.
- Chuột đi qua bốn màn với Hỏa, Băng, Lôi, Thủy, về menu cấp 8 còn 322 xu. Bàn phím đi qua bốn màn với Phong, Thổ, Quang, Ám, hạ 144 quái, thử lại kết, tải bản thắng và chơi mới. Bản lưu cá nhân giữ nguyên SHA-256.
- [Mô phỏng](CAN_BANG.md) chạy 57.600 lượt mỗi cấu hình. Chênh lệch tối đa giữa hệ là 5,5 điểm phần trăm theo cách mua, 7,5 điểm theo từng bộ đồ trong 4.634 trường hợp. Mức tăng cao nhất do mua đồ là 19 điểm.
- [Phiếu cử chỉ](CHON_CU_CHI.md) đã sẵn sàng. Kịch bản tay cũ dừng ở màn đầu sau thay đổi ánh xạ. Chờ bộ mẫu người chơi gửi để gán và thử lại trọn chiến dịch. Chưa kiểm tra webcam thật.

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
