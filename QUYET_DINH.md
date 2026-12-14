# Quyết định triển khai

## Chiêu chiến dịch và hiệu ứng · 14/12/2026

- Giữ nguyên ba trang 01–27 của mỗi hệ. Trang Hành trình dùng Q, E, R, T, Y, C cho 01, 03, 06, 10, 14, 08. B mở chiêu 28 ở cấp 5, N mở chiêu 29 ở cấp 7. X vẫn là Gọi Hồn. Chọn P trên thẻ hệ để thử trước khi đạt cấp.
- Dùng chuyển động, vật thể và mốc va chạm riêng cho 16 chiêu mới. Ví dụ, đàn hạc rung bốn dây, xe băng chạm ba điểm, kim long phun lửa rồi bổ xuống, tàu ma mắc cạn rồi gãy đôi. Các mốc, vị trí và bán kính nằm ở SIGNATURE_STRIKES trong balance_config.py. Chia tổng sát thương theo từng nhịp để số lần trúng không nhân sức mạnh của ô.
- Ưu tiên hình nhận ra được giữa đám quái. Tách lớp ảnh cũ khỏi cá bay, vương miện, rắn và răng núi. Giữ tài nguyên gốc. Âm thanh 28–29 phối từ mẫu hiện có của từng hệ.
- Theo yêu cầu mới, tạm hoãn gán cử chỉ. [Phiếu chọn](CHON_CU_CHI.md) nhóm theo tương tác, di chuyển và hành động. Tám mẫu ra chiêu đi theo ô phím để có thể đổi nguyên tố mà không đổi mẫu.

## Hành trình nguyên tố

- Mỗi hệ đưa tám chiêu từ thư viện vào chiến dịch. Các phím Q, E, R, T, Y, C, B, N tương ứng tám ô trong cấu hình, X luôn là Gọi Hồn. Trong phòng tập vẫn xem được cả thư viện. Chọn lại đầu màn, giữ hệ đã chọn khi tiếp tục giữa trận.
- Giữ nhịp tự chạy của phim. Mỗi thao tác chuyển đúng một trang, Esc phải giữ một giây. Thử chiêu và thử màn dùng bản sao tách khỏi tiền, trang bị và tiến độ chính.
- Tiền gắn với mã quái trong màn. Quái hồi sinh vẫn cho kinh nghiệm. Mỗi màn có tối đa một quỹ thưởng lại giảm giá trị, không tái tạo khi tải bản lưu.

- Nút thử mở bộ chiêu chiến dịch, kể cả ô chưa đủ cấp. Tab hoặc đổi phòng trở về danh mục gốc. Thử bằng P hoặc chuột. Xác nhận hai lần bằng tay ở thẻ nguyên tố luôn chốt hệ.
- Mỗi quầy dùng chung danh mục và giá từ balance_config.py. Giữ cửa hàng trang phục ở menu chính. Bùa mới mua chỉ có hiệu lực ở màn kế, sách nâng các ô chiêu theo hệ đang chọn.
- Kiểm tra tay bằng chuỗi tư thế và tọa độ cổ tay đã lưu trong tests/fixtures. Dữ liệu tổng hợp bắt đầu sau bước nhận dạng hình ảnh. Việc kiểm tra ánh sáng, góc máy và độ trễ nhận dạng cần webcam thật.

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
