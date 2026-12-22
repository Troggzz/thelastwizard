# Tiến độ hoàn thiện

## Bảng điều khiển và phiếu bên ngoài · 15/12/2026

- 0788fca thêm [phiếu Excel](PHIEU_GAN_CU_CHI.xlsx) gồm 69 lệnh chung, 58 tình huống, 80 ô chiêu tính cả hai ô chung ở từng hệ và 30 dòng mẫu mới. Đối chiếu đủ mã lệnh chung, tên, phím và cấp mở từng ô với game. Đã kiểm tra cấu trúc và danh sách chọn, chưa mở trên Excel máy thật.
- 526abc9, 90bbdb9, 05fd739, af1c565 và 84cd969 ghép [F6](review/hud/controls.png), [F4](review/hud/controls-quick.png), chuyển ngữ cảnh và lưu cài đặt. 756dae5, f50d1d2 và 1160f05 chỉnh cần, nhận lại tay và chuyển sang phép. [Cách dùng](BANG_CU_CHI.md).
- Bộ 325 bài có 324 đạt trong lượt chung. Bài giao diện Tk bị bỏ qua đã đạt khi chạy riêng nhóm phòng tập 8/8. Phát lại tools/play_pointer.py bằng chuột và mẫu tay đều thắng bốn trùm, về menu cấp 8 với 322 xu. Kiểm tra đổi phím và cử chỉ dùng cài đặt tạm. Giữ nguyên bản lưu và cài đặt cá nhân. Chờ thử webcam thật và mẫu xuất từ the-last-wizard.

## Cần, dịch chuyển và vòng sáng · 15/12/2026

- ed07970, 234f2aa và 9f06eb8 bổ sung cần, vòng bám tay và kiểm tra hướng kéo. c2ca5a0 ghép vào chiến dịch và phòng tập. f1a6755 và 3116c0a thêm mức hiệu ứng tay lưu theo lựa chọn. [Ảnh cài đặt](review/hud/settings.png) · [Cần](review/hud/stick.png) · [Dịch chuyển](review/hud/blink.png).
- Kiểm thử 291 bài, 290 đạt trong lượt chung, một bài cần Tk đạt khi chạy lại riêng cả nhóm 8 bài. Hai lượt chiến dịch bằng chuột và tay mô phỏng qua đủ bốn màn. Phát lại nắm tay kéo hết cần và giữ thấy nhân vật dịch một lần 110 px. Thử mức Nhẹ và Rõ, đổi bằng chuột ngay trong tạm dừng. Dùng khung camera và tay giả lập, chưa thử webcam thật. Bản lưu cá nhân giữ nguyên.

## Thu gọn giao diện và ô camera · 15/12/2026

- e9c0cda và 6ad25ca thay bảng nhắc bằng khung camera giữ tỉ lệ và thu gọn các thẻ thông tin. 75f7b63 tích hợp vào chiến dịch và phòng tập, sửa vùng bấm, giảm cỡ tên chiêu ở màn chọn hệ. Thanh dưới giảm từ 55 xuống 40 trên chiều cao 270.
- 6da70b4 chỉ vẽ nét phép trên ảnh camera, giữ nhận diện ngầm. [Ảnh 960 × 540](review/hud/compact-camera.png) và [ảnh 1920 × 1080](review/hud/wide.png) dùng nền và nét Z mô phỏng. Chưa bật webcam thật.
- Kiểm tra giao diện và luồng chơi với tệp lưu tạm. Trong 276 bài có 275 đạt và một bài Tk bỏ qua. Chạy lại riêng nhóm phòng tập có Tk đạt 8/8. Sau khi bỏ hình khớp tay đã chạy lại 26 bài camera, nét vẽ và điều khiển tay, tất cả đều đạt. Cả chuột và tay mô phỏng qua bốn màn, về menu ở cấp 8 với 322 xu.

## Kết quả tích hợp · 15/12/2026

Đã hoàn thành bản 3+2 trên nhánh feature/element-journey. Trạng thái bên dưới thay cho các ghi chú trung gian. Xem [báo cáo](BAO_CAO_SANG.md). Giới hạn phiên làm việc là ba agent cùng lúc ngoài điều phối nên tám hệ được chia theo lượt song song, mỗi hệ có commit riêng. Các agent gửi kết quả để điều phối ghép vào tệp chung.

### Bộ chiêu và cân bằng

- Catalog chốt 80 ô, 32 chiêu Dự bị và Kho F2. Các mốc c6d6464, c71e153, f6fe332, 2863747. Đã sửa test trang Băng có một chiêu ở 5310611. Mô phỏng của Rebalance tại f98eb37 và 84f8b85 có trước đợt tinh chỉnh hình ảnh. Không đổi hệ số chiến đấu ở đợt này.

### Lõi và từng hệ

- Chẩn đoán 4b64ff1, lõi 6864473, giữ hình 4dce83b, lưu lựa chọn F8 tại 3cafaa1. Hỏa 36d8837, Băng 863b40d, Phong 369dacc, Lôi 86e2f98, Thủy f33a2e4, Thổ 5f5fbba, Quang 7e42dee, Ám aef4b1a và 0a8eea9.
- Rebalance phụ trách hai chiêu chung theo vai Hỏa tại 96c7a78. Gọi Hồn hiện mặt nạ ngọc và dải linh khí. Vạn Kiếm xòe bảy lưỡi rồi chốt bằng kiếm lớn ở giữa, giữ tám lần trúng từ 0,55 đến 1,53 giây.

### Cử chỉ và chơi thử

- Catalog hoàn tất cấu hình và HUD ở 48a12d9, 8e773bf. Kiểm tra 46 bài Python và 22 bài Node ở dự án tham khảo. Điều phối ghép ở 89bdca5 và c903a2a, chụp lại bảng nhắc sau khi chỉnh chữ và vị trí. Webcam thật **chờ người dùng thử**.
- Render sửa phát lại ở b5a461c. Hai lần chạy đủ bốn màn bằng chuột và dữ liệu tay nhân tạo đều về menu ở cấp 8, 322 xu. Đã chạy lại sau khi ghép.

### Kiểm chứng cuối

- Công cụ 6a6be83 và d97717d, ảnh 160fbe5. Đủ 257 lượt xuất dải 8 khung cùng bảng cho 8 hệ và 112 cặp ảnh cửa sổ. Cả 112 dấu vết mô phỏng trùng mốc trước. So sánh ảnh cho thấy 112 cặp có thay đổi điểm ảnh.
- Kiểm tra toàn bộ 268 bài, 267 đạt và một bài giao diện Tk bị bỏ qua do trình chạy thiếu quyền truy cập thư viện. Chạy riêng lại nhóm phòng tập 8/8 đạt, bao gồm bài Tk đó. Biên dịch 186 tệp Python. SHA-256 của save.json giữ nguyên 63542D2F8F8D3567196487157CDD6116E400B08622875157EF0213D4CC63E06B từ đầu đến cuối lượt này.

## Bộ chiêu 10 ô · 15/12/2026

- Đã xếp mỗi Hành trình thành 8 chiêu riêng theo hệ và 2 chiêu chung. Q/E/R mở sẵn, X gọi hồn, Y Vạn Kiếm. T/C/B/N/Z mở lần lượt cấp 2/3/4/5/7.
- Màn chọn, hotbar chiến dịch và phòng thử dùng cùng thứ tự. Phòng thử mở thẳng Hành trình; Tab bật Dự bị khi có, F2 mở Kho 28–29 và các trang cũ. Đã kiểm tra màn hình chọn, chiến dịch và phòng thử bằng bản lưu tạm. Không nạp hoặc sửa nội dung save.json trong phần chỉnh roster. SHA-256 quan sát lúc đầu là 1BAA7DFB0BF1FDE1453E40EE90FC070DEBC87FC8C82F54839CF3F5F304ABBCB5, khi kết thúc là 63542D2F8F8D3567196487157CDD6116E400B08622875157EF0213D4CC63E06B. Nguyên nhân khác biệt chưa rõ nên giữ nguyên tệp hiện tại, không khôi phục.
- Mô phỏng 57.600 lượt mỗi cấu hình, 200 lượt mỗi ô, dùng bộ chiêu mới và Vạn Kiếm. Chênh giữa hệ tối đa 5 điểm phần trăm, bộ đồ tốt nhất tăng 19,5 điểm. Xem [CAN_BANG.md](CAN_BANG.md).

## Tích hợp 16 chiêu chiến dịch · 14/12/2026

Nội dung giai đoạn trước được giữ bên dưới làm lịch sử. Mô tả phím và bộ chiêu ở mục này đã được thay bằng cập nhật 15/12/2026 phía trên.

## Giai đoạn 3 · 14/12/2026

Đã có [phòng thử độc lập](PHONG_THU_CU_CHI.bat) với [158 thẻ trong 8 nhóm](gesture-kit/TIEN_DO.md). 182 bài kiểm thử tự động đạt, gồm phát lại 10 lượt mỗi thẻ bằng mốc giả lập. Đã thử giao diện, bài âm tính, lưu và nạp kết quả, nhập và xuất mẫu, CSV. [Nguồn dữ liệu](docs/NGUON_DU_LIEU.md). Chờ người chơi thử webcam và chọn cử chỉ giữ lại. Chưa đóng ZIP.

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
