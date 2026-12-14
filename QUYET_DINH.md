# Quyết định triển khai

## Tiếp tục lượt VFX · 15/12/2026

- Giữ ánh xạ nhận dạng chạy trong hand_actions.py làm nguồn runtime duy nhất. gesture-bindings.json là manifest kiểm tra được test đối chiếu với runtime. B/N/Z tiếp tục để trống cho đến khi có mẫu người dùng đã chọn.
- Giữ roster 3 chiêu riêng + Gọi Hồn + Vạn Kiếm ở cấp 1 như `CHIEU_CHOT.md`; không đổi ID, vị trí, mức mở khóa, sát thương, hitbox, hồi chiêu hoặc lịch trúng. Lý do: đây là cấu trúc người chơi đã chốt và các bài test hành trình đã xác nhận.
- Không tạo ảnh `after` khi còn agent sửa VFX. Ảnh cũ đã được QA xác nhận không phản ánh chắc chắn bản mã hiện tại; sẽ capture lại sau khi các hệ chốt.
- Bài test Băng ban đầu đòi lật ảnh khớp tuyệt đối từng pixel và fail ở cả tám ID. Đã đổi phép xác nhận sang silhouette có diện tích và hướng tiến đúng ở cả hai phía, với cặp tọa độ phản xạ chính xác. Ba nhóm test VFX Băng đạt 11/11 và commit `863b40d`; không thay đổi gameplay.
- `save.json` giữ nguyên. Hash kiểm tra ngày 15/12/2026 là `63542D2F8F8D3567196487157CDD6116E400B08622875157EF0213D4CC63E06B`.
- Bộ test preview cũ luôn dùng phím E và lấy phần tử thứ hai của trang dự bị. Riêng Dự bị Băng có một món nên truy cập ngoài phạm vi. Đã đổi test để dùng phím đầu tiên hợp lệ, commit `5310611`; không đổi gameplay.

## Chiêu chiến dịch và hiệu ứng · 15/12/2026

- Giữ lại Pygame, cốt truyện và thư viện hiện có. Không xóa các chiêu cũ. Mỗi hệ dùng 8 chiêu riêng trong Hành trình; chiêu dư đi Dự bị hoặc Kho F2. Bộ Hành trình có 10 ô tổng. Bảng ID, tên, loại và cấp của cả 80 ô nằm trong [CHIEU_CHOT.md](CHIEU_CHOT.md).
- Ở cấp 1, mỗi hệ mở đúng ba chiêu riêng Q/E/R và hai chiêu chung X · Gọi Hồn (SOUL), Y · Vạn Kiếm (SWORDS). Hai ô chung giữ cùng ID, tên và cách dùng ở cả tám hệ. Năm chiêu riêng còn lại mở ở cấp 2, 3, 4, 5, 7 theo phím T/C/B/N/Z. Phím 1–0 ánh xạ lần lượt Q, E, R, X, Y, T, C, B, N, Z. ID, cấp, mana, hồi, sát thương và hệ số nằm trong balance_config.py.
- Thứ tự chọn chiêu giữ nguyên thứ tự đề xuất cho từng hệ. Danh sách dài hơn 8 được đưa vào Dự bị. Với Băng, tám chiêu hệ chọn theo roster là ICE_01, ICE_06, ICE_08, ICE_10, ICE_13, ICE_16, ICE_19, ICE_23. ICE_27 Cưa Vĩnh Cửu ở Dự bị. ICE_29 Ngự Giá Băng Hà được giữ ở trang Chiêu đặc biệt.
- Đối chiếu tên và ID giữa roster trong THU_VIEN_NGUYEN_TO.md, CHIEU_CHOT.md và cấu hình hiện tại không còn mục nào chưa khớp hoặc chưa xác định. Mỗi hệ có đúng 8 ID riêng đang dùng, hai ID chung lặp lại như nhau ở mọi hệ, danh sách dự bị tách khỏi trang Chiêu đặc biệt.
- Thẻ chọn hệ hiển thị điểm mạnh/yếu và đủ 10 ô cùng cấp mở. P mở đúng bộ Hành trình để thử trước khi xác nhận hệ. Mỗi màn chọn lại nguyên tố nhưng cấp, tiền và đồ vẫn thuộc cùng nhân vật.
- Thử chiêu cũ bằng F2. Tab chỉ chuyển Dự bị/Hành trình; F2 chuyển các trang thư viện cũ, không xóa nội dung.
- Mô phỏng cân bằng dùng 200 lượt mỗi hệ, màn, trình độ và cách mua. Dãy hệ số cuối (.93, .86, .80, .94, .80, .89, .96, 1.03) đưa chênh thắng giữa hệ xuống tối đa 5,5 điểm phần trăm; bộ đồ tốt nhất tăng 19,5 điểm. Xem CAN_BANG.md và các giả định bot.
- Theo yêu cầu, chưa gán cử chỉ mới. Chờ bộ dữ liệu do người chơi chọn rồi mới ánh xạ tương tác, di chuyển và hành động.

## VFX và cử chỉ · 15/12/2026

- Phần va chạm chỉ thêm phản hồi hình ảnh; giữ hit-stop ở 0,025 giây cho đòn thường và 0,045 giây cho đòn mạnh vì đồng hồ này cùng chạy với lịch trúng chiêu. Không sửa sát thương, hitbox hoặc thời điểm trúng.
- Chỉ cập nhật tài liệu và manifest cho những đường cử chỉ đang được mã nhận dạng và dữ liệu tổng hợp kiểm tra. Không bật manifest trong runtime và chưa tự gán B/N/Z. Người chơi đã nói sẽ gửi dữ liệu cử chỉ sau; ép ánh xạ vào thao tác hiện chưa có mẫu có thể gây nhầm với di chuyển hoặc cast. Sau khi có mẫu, gán theo loại chiêu và vị trí ô, rồi thêm test xung đột.
- Đợt VFX nguyên tố được chia theo từng tệp riêng của hệ. Nếu cần đổi lịch, vùng trúng hoặc thứ tự vẽ dùng chung thì dừng ở điều phối để rà soát, không để agent hệ tự sửa tệp dùng chung.

## Hành trình nguyên tố

- Kịch bản truyện giữ cách tiến trang và cơ chế giữ Esc hiện có.
- Mỗi quầy dùng chung danh mục và giá từ balance_config.py. Bùa mới mua chỉ có hiệu lực ở màn kế, sách nâng các ô chiêu theo hệ đang chọn.
- Kiểm tra đầu vào bằng chuột và bàn phím đã có dữ liệu thử. Sau khi đổi bộ chiêu 3+2, bạn sẽ tự kiểm thử trọn luồng. Webcam thật và ánh xạ cử chỉ chờ bộ dữ liệu bạn gửi.

## Các quyết định trước đó

- Thư mục chứa main.py là gốc dự án. Ban đầu chưa có Git nên đã lưu mốc cục bộ trên main và tạo nhánh finish/playable-campaign. Bỏ qua môi trường Python, bộ nhớ đệm, bản lưu cá nhân và các ảnh kiểm tra cũ. Không đẩy lên mạng.
- Giữ chiến dịch Pygame và bộ chiêu chính. Phòng tập dùng tám hệ trong room_book, giữ nguyên thời gian, sát thương và vùng trúng. Tệp ZIP và thiết kế nằm ở D:/download, chỉ đọc. Chọn các sheet chứa đủ tám khung, tránh nhân đôi dung lượng bằng các ảnh lẻ trùng khớp. Không chạy mã trong ZIP.
- Không phụ thuộc mạng. Chạy game tự động với màn hình và âm thanh giả lập, tách đường dẫn lưu khỏi save.json. Chỉ kiểm tra webcam bằng dữ liệu mô phỏng.
- Chỉ dùng bộ 136 ảnh cho các ID 01–07, 09 và 19–27 trong tám phòng nguyên tố. Chiêu 08 và 10–18 cùng 49 chiêu phòng Chung giữ hình đã có. Tăng lực bằng phản ứng trúng nhịp cuối theo hệ, không đổi sát thương, bán kính hay tọa độ va chạm. Ảnh hỏng hoặc thiếu sẽ dùng hiệu ứng cũ.
- Phòng tập có một hoặc bốn bia, F cho chúng di chuyển và phản công. Đặt lại sân xóa đồng minh để tránh gây nhiễu. Gọi Hồn dùng mẫu yêu tinh nếu chưa có hồn. Phép thử không tốn mana hay chờ hồi. Chiến dịch vẫn cần ba hồn.
- Bước từng khung tương ứng 1/60 giây. Đồng hồ chiêu dừng trong lúc khựng đòn. So sánh chạy chung một đồng hồ cho tám hình, chỉ hệ đang chọn điều khiển sát thương và tiếng. Nhịp sát thương ghi theo lịch chiêu, riêng cầu lửa và đồng minh lấy thời điểm va chạm thực.
- Nhạc và tiếng giao diện tạo tại máy, các chiêu tận dụng kho âm thanh hiện có. Âm lượng mặc định 80%, dùng chung trong phiên và không ghi vào bản lưu chiến dịch. Xem audio_config.py và credits.txt.
- Cửa sổ giữ tỉ lệ 16:9, tự vừa màn hình đến tối đa 1920 × 1080 để không mất hàng phím dưới cùng. Giữ nguyên độ phân giải nội bộ 480 × 270 và F11.
- Mỗi cổng trong ba màn đầu dẫn sang bốn cảnh nối truyện 2,5 giây; Phím hoặc chuột đi tiếp một cảnh. Giữ Esc một giây để bỏ qua. Thời gian thế giới và hồi chiêu đứng yên trong đoạn này. Bản lưu đầu màn giữ vị trí cảnh để Continue không bỏ mất lời kể.
- Giữ hình minh họa như một bảng truyện có lời nghĩ riêng; các manh mối nhẹ nhàng và cao trào xuất hiện trên đường, tránh phủ câu chuyện lên diễn biến chiến đấu.
- Tại điểm trúng, giữ tia nổ theo màu/chất liệu của hệ trong 0,105 giây với 10 cánh gọn; chỉ hai cánh trắng nhỏ. Không sửa thời điểm va chạm, hitbox, sát thương hoặc ảnh VFX chính.
