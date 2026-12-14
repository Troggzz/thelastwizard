# Bảng cử chỉ hiện có và phạm vi kiểm thử

## Phạm vi

- Bảng này chỉ liệt kê tư thế, nét vẽ, chuyển động cổ tay và chuỗi động tác đã có trong mã nhận dạng. `gesture-bindings.json` là manifest để kiểm tra, runtime hiện đọc `hand_actions.py` chứ không nạp manifest.
- Mọi xác nhận trong tài liệu dựa trên dữ liệu sinh tổng hợp 21 điểm bàn tay hoặc mẫu cổ tay ghi sẵn. Chưa kiểm thử webcam thật.
- Không tự gán cử chỉ cho B, N, Z. Các ô này chờ dữ liệu thật do người chơi cung cấp rồi mới đánh giá.

## Ô chiêu và đường kích hoạt đã có

| Phím | Hành động runtime | Kiểu | Đầu vào hiện có | Tình trạng |
|---|---|---|---|---|
| Q | Q | Giữ / vẽ | `hold.one` 0,12 giây, lặp 0,40 giây; `draw.Z` | Đã kiểm thử dữ liệu sinh |
| E | E | Giữ / vẽ / động tác | `hold.three` 0,15 giây, lặp 1 giây; `draw.O`; động tác `burst` | Đã kiểm thử dữ liệu sinh |
| R | R | Giữ | `hold.four` 0,18 giây, lặp 1,20 giây | Đã kiểm thử dữ liệu sinh |
| X | SOUL · Gọi Hồn | Giữ | `hold.two` 0,30 giây, một lần mỗi lần giữ | Đã kiểm thử dữ liệu sinh |
| Y | SWORDS · Vạn Kiếm | Vẽ / động tác | `draw.DOUBLE_V`; động tác `slash` | Đã kiểm thử dữ liệu sinh |
| T | GRAVITY | Vẽ / động tác | `draw.V`; động tác `absorb` | Đã kiểm thử dữ liệu sinh |
| C | METEOR | Vẽ | `draw.CARET` | Đã kiểm thử dữ liệu sinh |
| B | DRAGON | Chưa gán | — | Chờ mẫu người chơi |
| N | CHAINS | Chưa gán | — | Chờ mẫu người chơi |
| Z | SLOT9 | Chưa gán | — | Chờ mẫu người chơi |

Q/E/R/T/C/B/N/Z là ô theo hệ, theo thứ tự `SLOT_KEYS`; X và Y là hai ô chung nên `school_slot` để trống. Các đường thay thế sau cùng gọi cùng một hành động, không tạo thêm chiêu:

- Q nhận bằng giữ một ngón hoặc vẽ Z.
- E nhận bằng giữ ba ngón, vẽ O hoặc động tác `burst`.
- T gọi GRAVITY bằng vẽ V hoặc động tác `absorb`.
- Y gọi SWORDS bằng vẽ DOUBLE_V hoặc động tác `slash`.

## Tương tác trong menu, truyện và shop

| Ngữ cảnh | Đầu vào nhận dạng | Kết quả |
|---|---|---|
| Truyện | Giữ ngón trỏ `one` 0,24 giây | Sang một trang; giữ nguyên tư thế không lật liên tiếp. Nắm tay ít nhất 0,12 giây để mở lượt tiếp. |
| Menu, chọn hệ và shop | Giữ `one` 0,24 giây | Bắt đầu chọn mục và mở thời hạn xác nhận 3 giây. |
| Menu, xác nhận | Nắm tay `fist` 0,12 giây rồi giữ `one` 0,24 giây trong hạn | Xác nhận một lần. Giữ trỏ liên tục không xác nhận lần hai. |
| Menu, đổi mục | Lướt cổ tay ngang tối thiểu 0,145 theo một hướng | Chuyển đúng một mục. Lượt đưa tay về điểm xuất phát không tính là lượt ngược. |
| Menu, quay lại | Xòe `open` đủ 1 giây, ngoài ngữ cảnh truyện | Quay lại. |

`MenuHand` nhận quyền điều khiển khi game ở menu. Trong ngữ cảnh này, cử chỉ đánh, giữ chiêu và động tác chiến đấu không được phát ra. Lướt ngang trong lúc đang chờ xác nhận sẽ hủy xác nhận. Tay phải quay về gần điểm bắt đầu trước khi có thể lướt lượt mới. Mất dấu bàn tay không được tính là đã hạ ngón để xác nhận.

Lượt lướt cần ít nhất 3 mẫu trong cửa sổ 0,44 giây, thời lượng ít nhất 0,07 giây, độ dịch ngang tối thiểu 0,145 và lớn hơn hai lần độ dịch dọc. Điểm quay về sai khác không quá 0,055 so với điểm xuất phát; thời gian chờ sau lệnh là 0,28 giây.

Shop hiện được `main.py` đưa vào ngữ cảnh menu, nên chọn hàng và xác nhận dùng đường `MenuHand` cùng chuột/bàn phím. `HandNavigation.SHOP_ACTIONS` có ánh xạ một đến bốn ngón thành `buy_1`–`buy_4` và được kiểm thử riêng, nhưng `main.py` hiện không bật chế độ shop đó. Không coi đây là đường mua đang hoạt động trong game.

## Di chuyển và hành động trong chiến đấu

- Tay trái nắm `fist` điều khiển di chuyển theo vị trí cổ tay. Đưa cổ tay lên đủ ngưỡng có thể nhảy; giữ lệch ngang đủ thời gian có thể lướt. Đưa tay gần lại tâm sẽ mở khóa lượt lướt kế tiếp.
- Tay trái trỏ `one` giữ 0,70 giây để tương tác. Khi tay trái đang nắm hoặc trỏ, các đầu vào giữ chiêu và động tác từ tay phải bị khóa để tránh vừa di chuyển/tương tác vừa tung phép.
- Tay phải giữ `rock` 0,60 giây để dùng bình năng lượng, một lần mỗi lần giữ.

### Động tác chiến đấu cố định

| Tên trong mã | Chuỗi đã nhận dạng | Hành động cuối |
|---|---|---|
| absorb | Xòe `open` rồi nắm `fist` | GRAVITY, ô T |
| burst | Nắm `fist` rồi xòe `open` | E |
| shoot | Tư thế `gun` rồi nhấc tay | STORM_SPEAR |
| push | Xòe `open` rồi đẩy tay tới | WIND_02 |
| slash | Xòe `open` rồi vẫy ngang | SWORDS, ô Y |
| heal | Giơ `thumb` rồi giữ | RESTORE |

Các động tác này là chuỗi chuyển động trong `hand_actions.ACTIONS`, không phải cử chỉ giữ mới. Mỗi chuỗi khóa đến khi tay phải ra khỏi vùng nhận dạng 0,20 giây để bắt đầu lượt khác.

### Nét vẽ trên không

- Bắt đầu bằng tay trái xòe và tay phải trỏ, giữ tư thế bắt đầu 0,20 giây. Di chuyển đầu ngón trỏ tay phải để tạo nét. Các hình đã gán là Z, O, V, CARET và DOUBLE_V.
- Chốt bằng ngón cái trái giữ 0,15 giây hoặc nhắm cả hai mắt đủ 0,40 giây sau khi trạng thái mắt mở đã được thấy. Nắm tay đơn thuần không chốt nét.
- Trong lúc vẽ, bộ giữ chiêu và động tác bị đặt lại. Sau khi chốt, hạ ngón trỏ tay phải hoặc đưa tay phải khỏi khung để mở lượt vẽ tiếp. Nét vuông và tam giác phủ định bị từ chối.

## Ngưỡng lọc và thứ tự xử lý

- MediaPipe đặt ngưỡng nhận tay 0,60, hiện diện 0,50 và bám theo 0,50 trong `gesture-kit/gesture_kit/camera.py`. Bộ giữ chiêu cần 4 phiếu trong cửa sổ 6 khung. Mẫu thử giữ tay cách nhau 0,05 giây mỗi khung.
- Ở menu, `MenuHand` xử lý tay trước và bỏ qua đường chiến đấu. Trong chiến đấu, vẽ nét hoặc dùng tay trái để di chuyển/tương tác sẽ đặt lại nhận dạng giữ chiêu và động tác. Một động tác đã khớp giữ khóa đến khi tay phải được hạ khỏi vùng nhận dạng.
- Nếu một hành động có nhiều đường vào, chúng là các cách gọi thay thế cho cùng một hành động. Ví dụ E nhận qua `hold.three`, `draw.O` hoặc `burst`; chúng không phải ba chiêu khác nhau. Ngữ cảnh menu, điều khiển tay trái, nét đang vẽ và khóa động tác ngăn các đường đó kích hoạt chồng lên nhau.
- Nét vẽ được nhận khi khoảng cách tới mẫu không quá 0,20 và không gần mẫu phủ định hơn 0,02. Điểm mẫu được ghi là `1 - distance`.

## Kiểm thử

Các bài sau dùng dữ liệu sinh hoặc mẫu ghi sẵn, không mở webcam. Bài kiểm thử chiến đấu tích hợp dùng tệp lưu tạm riêng.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_slot_gestures.py -v
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_menu_hand.py -v
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_hand_interactions.py -v
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_air_drawing.py -v
.\.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -p test_phase1_hand.py -v
```

Các bài này kiểm tra bộ giữ, hình nét vẽ và mẫu phủ định, chuyển ngữ cảnh, thứ tự ưu tiên, thao tác menu, ánh xạ slot, động tác cố định và điều khiển shop riêng. Chúng không chứng minh khả năng nhận dạng webcam. Người chơi cần thử webcam thật trong điều kiện ánh sáng, khoảng cách và góc tay thực tế trước khi gán thêm B/N/Z hoặc xác nhận độ trễ và độ chính xác của các cử chỉ hiện tại.
