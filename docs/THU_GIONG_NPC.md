# Thu giọng cho bốn người ở cổng

[Mục lục tài liệu](README.md)

Tạo thư mục assets/audio/voices/ trong thư mục game. Mỗi câu là một tệp riêng. Bạn có thể thu một câu trước để thử. Game đọc WAV PCM hoặc OGG Vorbis, ưu tiên WAV nếu có cả hai. Nếu tệp thiếu hoặc không đọc được, người chơi vẫn thấy lời thoại. Không có giọng máy thay thế.

Thu giọng gần mic, bỏ khoảng lặng đầu và chừa khoảng 0,10 giây trước khi bong bóng biến mất. Cột cuối là thời gian hiển thị tính từ lúc câu hiện lên, làm tròn đến 0,01 giây. Game ngắt bản thu khi đổi câu. Nếu thu OGG, đổi đuôi .wav thành .ogg và giữ nguyên phần tên.

| Người nói | Tệp | Lời thu nguyên văn | Hiện (giây) |
|---|---|---|---:|
| Lữ khách rừng xanh | gate-01-greeting.wav | Lũ trẻ mắc dưới hầm. Tôi biết lối! | 2,62 |
| Lữ khách rừng xanh | gate-01-reply.wav | Lũ trẻ đấy. Gõ lại ba tiếng, chúng sẽ mở cửa. | 2,90 |
| Lữ khách rừng xanh | gate-01-shop.wav | Xuống hầm nhớ mang theo bình máu. | 2,54 |
| Người giữ đèn | gate-02-greeting.wav | Qua rồi! Tôi treo đèn suốt dọc đèo. | 2,69 |
| Người giữ đèn | gate-02-reply.wav | Rồi. Con bé quay lại thắp đèn cho người đi sau. | 2,90 |
| Người giữ đèn | gate-02-shop.wav | Qua đèo à? Cài bùa vào áo đi. | 2,23 |
| Thợ rèn xứ tuyết | gate-03-greeting.wav | Bé khăn đỏ hỏi bao giờ lớp mở lại. | 2,62 |
| Thợ rèn xứ tuyết | gate-03-reply.wav | Đây. Tôi rèn thêm một chiếc cho bé khăn đỏ. | 2,90 |
| Thợ rèn xứ tuyết | gate-03-shop.wav | Nhấc tay lên, tôi đo vai cho. | 2,23 |
| Người giữ bình minh | gate-04-greeting.wav | Đèn bên cửa lớp vẫn còn dầu đấy. | 2,46 |
| Người giữ bình minh | gate-04-reply.wav | Ông ấy bảo để đèn sáng. Có đứa hay về muộn. | 2,90 |
| Người giữ bình minh | gate-04-shop.wav | Chọn đi. Tôi trông đèn cho cậu. | 2,38 |

Sau trận trùm, đến gần người ở cổng và đợi câu chào. Để nghe lại lời đáp, nhấn **Enter** khi đã hết hội thoại và đang đứng gần người bán. Nhấn **F** mở quầy để nghe lời mời mua hàng. Elandor và các thông báo mua hàng vẫn dùng chữ.

Mỗi bong bóng chỉ phát giọng một lần. **Enter** bỏ câu hiện tại. **M** tắt tiếng. Lời đang phát cũng dừng khi tạm dừng, rời màn hoặc đi xa khiến người bán khuất khỏi khung hình. Dùng **− / +** để chỉnh âm lượng chung.
