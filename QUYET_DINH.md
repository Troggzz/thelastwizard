# Quyết định triển khai

## Gán điều khiển và thu mẫu · 15/12/2026

- Phiếu [PHIEU_GAN_CU_CHI.xlsx](PHIEU_GAN_CU_CHI.xlsx) tách yêu cầu chung, ngoại lệ theo cảnh, theo hệ và mẫu tự đặt. Ghép từng mã lệnh với mã mẫu và tên tệp khi nhận dữ liệu. Chưa tự động nhập phiếu. Chỉ các cử chỉ đã có bộ nhận dạng mới dùng ngay trong F6.
- Giữ chung các ô điều khiển cho tám hệ. Tách cách gán trong menu, tay trái và động tác phép để cùng tư thế dùng lại được ở các cảnh khác nhau. Tạm ngừng thế giới khi mở bảng. Đưa các thao tác ít dùng vào F4. Camera khởi động bằng phím hoặc chuột khi đang tắt. Giữ Esc và các phím số để thoát, chọn nhanh và tập.
- Sau khi đối chiếu the-last-wizard, dùng chiều cao ảnh làm thước đo chung cho hai trục khi nhận lòng bàn tay. Thay ngưỡng cũ trong mục bên dưới bằng vùng nghỉ 5,5%, mép cần 22% và mở lại dưới 16,5%. Khi mất dấu, ngừng đi ngay, giữ tâm tối đa 160 ms. Đợi tư thế nghỉ sau lệnh tắt để tránh nhận nhầm lướt lúc đưa tay về giữa.

## Cần điều khiển và hiệu ứng tay · 15/12/2026

- Tham khảo hand_control.js, game.js và capture_fx.js của the-last-wizard. Tâm điều khiển lấy từ năm mốc lòng bàn tay. Giữ độ kéo tối đa 16% ngang và vùng chết 4,5% đã hiệu chỉnh cho game này. Nắm tay hiện cần riêng ở góc trái dưới. H chỉ ẩn video.
- Giữ mép ngang 180 ms dịch chuyển tức thời. Dùng chung tầm, hồi chiêu, miễn sát thương và âm thanh với Shift. Shift và nút chuột vẫn lướt trong 0,24 giây. Giữ tên sự kiện dash_left và dash_right để tương thích dữ liệu cử chỉ cũ.
- Mặc định vòng sáng ở mức Nhẹ 30%. F7 hoặc các nút trong màn tạm dừng đổi giữa 0%, 30%, 55% và 85%. F8 ngừng quay và tắt hạt. Mức Tắt vẫn vẽ nét phép và cần điều khiển.

## Giao diện trong trận · 15/12/2026

- Bỏ bảng hướng dẫn và bảng trạng thái tay. Khung camera tối đa 100 × 75 trên khung game 480 × 270, giữ tỉ lệ ảnh nguồn. Trong phòng tập, khung nằm dưới nút quay lại. Trên video có vòng sáng mờ và nét phép. Bỏ khung xương tay và đường phân đôi. H ẩn hoặc hiện hình, G bật hoặc tắt nhận diện. Menu giữ vòng xác nhận để tránh mua nhầm.
- Chỉ thu nhỏ chữ ở thanh chiêu, thông tin nhân vật, thông tin màn, phòng tập và phần chi tiết khi chọn hệ. Khu vực cảnh lộ ra phía trên thanh chiêu nhận lệnh đi. Bấm vào ảnh camera không di chuyển nhân vật.
- Gói GestureLibrary_Docs_20261215_0244.zip có 15 tư thế được chọn, chưa có bảng gán cho mười ô phép trong game. Báo cáo webcam trong gói có 0 mẫu. Giữ cách gán hiện tại trong gesture-bindings.json và quy tắc ba chiêu riêng, hai chiêu chung.

## Chốt tích hợp ngày 15/12/2026

| Vấn đề | Lựa chọn đã chốt | Lý do |
|---|---|---|
| Nền tảng trong mô tả và trong mã khác nhau | Giữ Python/Pygame, cửa sổ theo tỉ lệ 16:9, kiểm tra tại 960 × 540 | Đây là đường chạy thật của hai tệp BAT. Dự án web chỉ dùng để đối chiếu cử chỉ. |
| Tên viết tắt hoặc thiếu dấu | Giữ ID và tên đầy đủ gần nhất trong thư viện, dùng đúng thứ tự người chơi đã ghi | Tên rút gọn trên thanh không thay đổi ID. Xem từng vị trí ở [CHIEU_CHOT.md](CHIEU_CHOT.md). |
| Quạt tàn tro, Phượng niết bàn vũ, trận mưa sỉ, hỏa tăng | Chọn Quạ Tàn Tro, Niết Bàn Vũ, Trận Mưa Xỉ, Hỏa Táng | Thư viện có hình quạ và phượng. Cách hiểu “quạt” thành “quạ” là giả định, có thể đổi khi người chơi chọn lại. |
| Hai chiêu Mặt Trời | Hỏa dùng FIRE_16 Mặt Trời Non ở B, Ám dùng DARK_04 Mặt Trời Tắt ở R | Hỏa tỏa ra, Ám hút vào. Hai ID riêng. |
| Rơi đói, đàn rơi, đòi hồn | Dơi Đói, Đàn Dơi Rời Hang, Bàn Tay Đòi Hồn | Chiêu cuối ở Dự bị Ám. Gọi Hồn ở X là phép triệu hồi chung. |
| Sói tuyết, bạch hổ, cá voi, đại bàng, quạt chuỗi, chuỳ gau | Sói Gọi Mùa Đông, Hổ Xé Tầng Mây, Kình Ngư Lật Biển, Ưng Bắt Mây, Quạt Chuối Thần, Chùy Gai Phá Lũy | Khớp linh thú hoặc vật thể đã có trong từng hệ. |
| Băng từng có chiêu tạm | Cưa Vĩnh Cửu ở Dự bị, Ngự Giá Băng Hà ở Kho F2 | Tám ô hệ đã đủ. Giữ tài nguyên để thử lại. |
| Đang đợi mẫu tay cá nhân nhưng mục tiêu mới yêu cầu gán đủ | Đọc gesture-bindings.json lúc khởi động. Dùng ô làm đơn vị chọn trực tiếp, phân biệt chiêu hệ, gọi hồn và kiếm chung. Giữ phép tay phụ tách biệt | Trong từng hệ các ô có hình dạng khác nhau. Chọn trực tiếp tránh thêm bước đổi ô và cho phép thay mẫu sau. |
| B, N, Z dễ trùng cử chỉ một tay | Hai ngón trái cùng một, hai, ba ngón phải. Giữ 0,30 giây rồi hạ phải 0,20 giây | Có kiểm thử xung đột với Q, X, E. Nắm trái kéo quá 4,5% sau 0,12 giây mới đi. Nắm phải 0,22–0,60 giây, dịch tối đa 4,5% rồi xòe mới ra Cầu lửa phụ. |
| Muốn dừng hình lâu hơn nhưng phải bảo toàn lịch trúng | Giữ khung hình 60/75/90 ms theo sức nặng. Duy trì đồng hồ mô phỏng cũ 25/45 ms | So sánh máu và thời điểm trúng trước và sau. F8 lưu tùy chọn giảm rung và chớp cùng nhau trong settings.json. |
| Lưu cá nhân từng đổi mã băm | Tách tệp lưu kiểm thử, giữ nguyên bản gốc và dữ liệu cũ | Không thêm trường bắt buộc vào dữ liệu nhân vật. Bộ chiêu tra theo hệ và cấp khi chạy, không cần chuyển đổi tệp. |
| Ảnh cũ chỉ có vùng chiến đấu | Dùng mã ở 6fc6f7a để dựng lại ảnh cả cửa sổ trước thay đổi, giữ dải so sánh gốc riêng | Mốc này đã có đúng 10 ô. Git lưu PNG và số đo. Các GIF ngoài bộ Hỏa có sẵn chỉ giữ trong thư mục làm việc để tránh phình kho. |

## Tiếp tục lượt VFX · 15/12/2026

- Giữ roster 3 chiêu riêng + Gọi Hồn + Vạn Kiếm ở cấp 1 như `CHIEU_CHOT.md`; không đổi ID, vị trí, mức mở khóa, sát thương, hitbox, hồi chiêu hoặc lịch trúng. Lý do: đây là cấu trúc người chơi đã chốt và các bài test hành trình đã xác nhận.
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

## VFX và cử chỉ · 15/12/2026

- Phần va chạm chỉ thêm phản hồi hình ảnh; giữ hit-stop ở 0,025 giây cho đòn thường và 0,045 giây cho đòn mạnh vì đồng hồ này cùng chạy với lịch trúng chiêu. Không sửa sát thương, hitbox hoặc thời điểm trúng.
- Đợt VFX nguyên tố được chia theo từng tệp riêng của hệ. Nếu cần đổi lịch, vùng trúng hoặc thứ tự vẽ dùng chung thì dừng ở điều phối để rà soát, không để agent hệ tự sửa tệp dùng chung.

## Hành trình nguyên tố

- Kịch bản truyện giữ cách tiến trang và cơ chế giữ Esc hiện có.
- Mỗi quầy dùng chung danh mục và giá từ balance_config.py. Bùa mới mua chỉ có hiệu lực ở màn kế, sách nâng các ô chiêu theo hệ đang chọn.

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
