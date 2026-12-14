# Bảng gán cử chỉ chiến đấu

## Phạm vi

Bảng này ghi các đường vào đã có trong bộ nhận diện hiện tại. Phần kiểm chứng dùng tọa độ 21 điểm sinh tổng hợp trong tests/test_slot_gestures.py. Chưa có kiểm chứng webcam thật. Tệp gesture-bindings.json là manifest để đối chiếu, không được nạp động vào runtime.

## Ô chiêu và cử chỉ đã kiểm chứng

| Ô | Hành động runtime | Cử chỉ giữ | Nét vẽ | Trạng thái |
|---|---|---|---|---|
| Q | Q | Một ngón, giữ 0,12 giây | Z | Đã kiểm chứng dữ liệu sinh |
| E | E | Ba ngón, giữ 0,15 giây | Vòng tròn O | Đã kiểm chứng dữ liệu sinh |
| R | R | Bốn ngón, giữ 0,18 giây | Chưa gán | Đã kiểm chứng dữ liệu sinh |
| X | SOUL | Hai ngón, giữ 0,30 giây | Chưa gán | Đã kiểm chứng dữ liệu sinh |
| Y | SWORDS | Chưa gán | DOUBLE_V | Đã kiểm chứng dữ liệu sinh |
| T | GRAVITY | Chưa gán | V | Đã kiểm chứng dữ liệu sinh |
| C | METEOR | Chưa gán | Mái CARET | Đã kiểm chứng dữ liệu sinh |
| B | DRAGON | Chưa gán | Chưa gán | Chờ mẫu người chơi |
| N | CHAINS | Chưa gán | Chưa gán | Chờ mẫu người chơi |
| Z | SLOT9 | Chưa gán | Chưa gán | Chờ mẫu người chơi |

Các ô Q, E, R, T, C, B, N và Z là các ô theo hệ. X và Y dùng chung cho mọi hệ. B, N, Z được để trống có chủ ý vì chưa có dữ liệu đủ tin cậy để chọn cử chỉ.

## Cử chỉ phụ và đường cố định

- rock giữ 0,60 giây dùng bình năng lượng.
- Các động tác absorb, burst, shoot, push, slash, heal vẫn là đường chuyển động riêng đã có trong runtime. Chúng không được đổi thành ô giữ tay.
- Nét vẽ phải bắt đầu bằng tay trái xòe và tay phải trỏ. Chốt bằng ngón cái trái hoặc nhắm mắt theo đường đang có. Sau khi chốt phải hạ tay phải để mở lượt kế tiếp.

## Ngưỡng và chống nhiễu

- MediaPipe đặt ngưỡng nhận tay 0,60, hiện diện 0,50 và bám theo 0,50 trong gesture-kit/gesture_kit/camera.py.
- Bộ giữ tay lấy 4 phiếu trong cửa sổ 6 khung. Dữ liệu kiểm thử cách nhau 0,05 giây mỗi khung. Thời gian giữ theo từng cử chỉ nằm trong gesture-bindings.json.
- Cử chỉ menu chạy ở ngữ cảnh menu và được tách trước đường chiến đấu. Khi menu mở, bộ điều khiển phát menu_* và không phát Q, E, R, bình hay động tác chiến đấu.
- Khi đang chiến đấu, tay trái nắm hoặc một ngón giữ vai trò điều hướng hoặc khóa phép, còn ô chiêu dùng tay phải. Chuột và bàn phím vẫn là đường điều khiển độc lập.
- Nét vẽ nhận khi khoảng cách mẫu không quá 0,20 và không gần mẫu phủ định hơn 0,02. Điểm mẫu được ghi lại dưới dạng 1 - distance.

## Bằng chứng chạy được

Lệnh kiểm thử chính

    .venvScriptspython.exe -X utf8 -m unittest discover -s tests -p test_slot_gestures.py

Kết quả hiện tại là 4 bài kiểm thử đạt. Các bài kiểm thử tạo tọa độ 21 điểm, đi qua GestureController, kiểm tra 5 đường nét, 5 đường giữ, chuyển ngữ cảnh menu/chiến đấu và đối chiếu manifest với journey_spells, hand_actions, MenuHand.

Các bài kiểm thử webcam thật chưa được chạy. Cần người chơi kiểm tra ánh sáng, khoảng cách, tay trái/phải, độ trễ và khả năng phân biệt B/N/Z trước khi gán thêm cử chỉ.
