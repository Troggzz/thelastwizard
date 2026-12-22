# Gesture Kit cho Python

## Phòng thử 8 nhóm

Mở PHONG_THU_CU_CHI.bat ở thư mục game. Nếu chạy thư viện riêng, dùng PowerShell trong thư mục gesture-kit sau khi cài theo mục Cài riêng bên dưới.

~~~powershell
python room.py --model .\models\hand_landmarker.task
python room.py --simulate
python room.py --check
~~~

1. Chọn tab và thẻ. Nhấn **Bật webcam** khi đã sẵn sàng. Ảnh gương chỉ xử lý tại máy. Dùng --camera 1 nếu cần đổi thiết bị. Bấm Esc để đóng và nhả camera.
2. Chọn **Chữ A–Z** hoặc **Số 0–9** ở tab 5. Tab 6 chỉ nhận hình. O, 0, tròn nằm ở ba chế độ riêng. S và 5, Z và 2 cũng tách riêng. Chưa có chữ tiếng Việt có dấu. Với combo, thẻ quy định chế độ của từng bước.
3. Làm theo hình động, bắt đầu vẽ tại chấm vàng rồi đi theo mũi tên. Xòe trái và trỏ phải, chờ 0,2 giây. Giữ trỏ ở điểm cuối và nhắm cả hai mắt 0,4 giây hoặc giơ cái trái 0,15 giây. Gập tay không xác nhận. Hạ tay phải giữa các nét. Giữa các lượt chấm, hạ cả hai tay khỏi ảnh ít nhất 0,15 giây.
4. **Thử 10 lần** đếm ngược 3 giây, dành 8 giây cho từng bước và nghỉ 2 giây giữa các lượt. Lấy kết quả đầu tiên trong nhóm đang bật. Một nhãn khác tính sai, hết giờ tính bỏ sót. Với chuỗi, xem số bước sai hoặc hết giờ và nhãn nhận nhầm. Hủy, đổi thẻ hoặc mất webcam sẽ bỏ bài dở.
5. **Không làm gì** và **Cử động bình thường** chạy riêng từng bài 30 giây sau đếm ngược. Mỗi lần bộ nhận trong nhóm và chế độ đang chọn phát sự kiện đều được ghi theo thẻ đang thử. Với combo chỉ tính khi hoàn tất chuỗi. Xem số lần, tổng số giây và tên nhận nhầm trong Tổng hợp. Đây là hai phép đo riêng với bài 10 lượt.
6. **Thu mẫu** đếm ngược rồi ghi thời gian tương đối, 21 cặp tọa độ mỗi tay, trạng thái nhắm mắt nếu có và đường vẽ đã chốt cho thẻ nét đơn. Bấm **Lưu mẫu** sau khi làm xong hoặc **Hủy / Tự do** để bỏ. Được lưu cả khi nhận sai. Kiểm tra nhãn trước khi lưu vì mẫu nét đơn được dùng để so khớp từ lượt mới. Mẫu tay và chuỗi dùng cho phát lại, chưa tự huấn luyện lại quy tắc. Nhập và xuất JSON chỉ chuyển mẫu, bỏ qua bản trùng, không chép điểm hoặc huy hiệu.
7. **Tổng hợp / CSV** cho lọc theo nhóm và huy hiệu. Chọn hàng để xem nhầm thành gì, nhấp đúp để trở lại thẻ. CSV chỉ xuất hàng đang lọc. Trạng thái bật/tắt, mẫu và lịch sử được lưu trong thư mục người dùng ở .gesture-kit/lab.json, tách khỏi save.json của game.

Huy hiệu lấy bài webcam 10 lượt gần nhất. **Bắt tốt** khi đúng ít nhất 8 lượt, **Cần chỉnh** khi thấp hơn. **Chưa thử** dành cho thẻ đã có kiểm thử giả lập nhưng chưa đủ một bài webcam, **Chỉ có mẫu** dành cho thẻ mới có mẫu. Nguồn kiểm chứng của từng thẻ trong bảng và CSV là một trong ba giá trị **webcam thật**, **test giả lập**, **mới có mẫu**. Tất cả 158 thẻ tích hợp đã có bài giả lập. Chế độ --simulate không thu mẫu, không ghi điểm, không trao huy hiệu. Điểm webcam phản ánh bài tự thử với các mẫu và cử chỉ đang bật.

### Dùng các nhóm mở rộng trong dự án khác

~~~python
from gesture_kit.lab import CARDS, Events

print([(key, c['title']) for key, c in CARDS.items() if c['group'] == 2])
reader = Events('wave', enabled=['wave', 'push'])
for event in reader.update(hands, now, eyes_closed=None):
    print(event.name, event.confidence, event.hand, event.timestamp)
reader.set_enabled(['wave'])
~~~

Truyền hands và now như mục Nối camera. Tên đầu chọn nhóm hoặc chế độ. Với thẻ ghép, mỗi bộ nhận theo dõi đúng một chuỗi. Chẳng hạn Events('letters_LC') chỉ phát khi vẽ L rồi C. Điểm tin cậy lấy số khung tay liên tục chia 8 và chặn ở 1, hoặc 1 trừ khoảng cách nét. Chuỗi lấy điểm thấp nhất. Đây là chỉ báo kỹ thuật, chưa hiệu chuẩn bằng webcam. Danh sách rỗng tắt toàn bộ. Bước trung gian của một chuỗi bật vẫn được nhận nội bộ. Tạo lại bộ nhận khi chuyển chế độ. Truyền samples từ Store để thêm đường vẽ cá nhân.

Xem [bảng tiến độ](TIEN_DO.md) và [nguồn dữ liệu](../docs/NGUON_DU_LIEU.md).

Thư viện nhận 21 mốc mỗi tay, làm mượt quỹ đạo và chuẩn hóa theo lòng bàn tay. Bộ phân loại đọc tư thế trên mốc gốc để tránh tạo tư thế giả khi đổi ngón. Ứng dụng nhận sự kiện và tự quyết định tác dụng. Gói không nhập Pygame hoặc mã trò chơi.

## Thử nhanh từ thư mục game

Chạy một trong ba lệnh PowerShell sau. Lệnh đầu mở webcam, lệnh thứ hai mở giao diện giả lập, lệnh cuối kiểm tra không cần cửa sổ.

~~~powershell
.\.venv\Scripts\python.exe .\gesture-kit\demo.py
.\.venv\Scripts\python.exe .\gesture-kit\demo.py --simulate
.\.venv\Scripts\python.exe -X utf8 .\gesture-kit\demo.py --check
~~~

Đóng game trước khi thử nếu webcam đang bận. Dùng `--camera 1` để chọn thiết bị khác. Esc đóng cửa sổ. Cột phải đưa sự kiện mới nhất lên đầu. Chế độ giả lập phát lặp chuỗi xòe hai tay rồi nắm phải và hai nét V, lần lượt chốt bằng ngón cái và mắt.

## Vẽ và xác nhận

1. Giữ mỗi cổ tay ở một nửa ảnh gương. Xòe trái, trỏ phải khoảng 0,2 giây. Chờ báo Vẽ rồi di chuyển đầu ngón trỏ phải. Mở mắt để hệ thống có mốc ban đầu.
2. Thử V từ trên trái xuống giữa rồi lên phải. Các mẫu có sẵn gồm O, Z, V, ∧ (CARET), W (DOUBLE_V). Demo thêm gạch ngang trái sang phải.
3. Giữ trỏ ở điểm cuối. **Nhắm cả hai mắt 0,4 giây** hoặc **giơ ngón cái trái 0,15 giây**. Chỉ cần một cách. Đường vẽ ngừng nhận điểm trong khi xác nhận. Nháy mắt quá nhanh hoặc mất tín hiệu mắt sẽ ngắt đếm thời gian nhắm.
4. Hạ tay phải để bắt đầu lượt khác. Gập tay không duyệt nét. Khi đổi tư thế, nét tạm dừng tối đa 1,2 giây. Mất dấu tay phải quá 0,2 giây sẽ hủy nét. Nếu không nhận được mắt, dùng ngón cái trái.

Khi đang vẽ, các hành động khác bị khóa. Ngoài chế độ vẽ, thử xòe cả hai rồi nắm phải sau khoảng 0,3 giây để xem together, close và sequence. Hạ tay phải khỏi ảnh ít nhất 0,25 giây sau động tác.

## Cài riêng

Sao chép thư mục gesture-kit. Với Python 3.12 có Tkinter, chạy từ bên trong thư mục vừa chép. Chỉ cần cài các gói trong requirements.txt khi dùng camera. Lõi và --check dùng thư viện chuẩn Python.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe demo.py --model .\models\hand_landmarker.task
~~~

Chép hand_landmarker.task từ assets của dự án vào models. Để nhận mắt, đặt face_landmarker.task cạnh tệp tay. Demo mặc định tìm trong ../assets. Không tải dữ liệu khi chạy demo. Ảnh được xử lý tại máy và không lưu. Nếu ứng dụng đã có tọa độ, chỉ cần đặt thư mục gesture_kit cạnh mã ứng dụng.

## Thêm cử chỉ bằng cấu hình

~~~python
from gesture_kit import Engine, SIGNS, Rule, Hold

kit = Engine(
    signs={**SIGNS, '0001': ('pinky', 'call')},
    rules={'close': Rule('open', 'fist'), 'raise': Rule('one', 'up')},
    holds={'two': Hold(.35)},
    pairs={'together': ('open', 'open')},
    combos={'sequence': ['together', 'close']}, timeout=1.5,
    strokes={'line': [(0, 0), (1, 0)]},
)
kit.set_enabled(['sequence', 'line', 'V'])
~~~

- Bốn bit lần lượt là trỏ, giữa, áp út và út. 1 là duỗi. Hai nhãn ứng với cái thu hoặc mở. Riêng 0000 xét cái hướng lên. Giữ các nhãn one, gun, open, four và thumb khi dùng bút.
- Rule nhận tư thế đầu ở tay phải rồi tư thế đích hoặc chuyển động up, push, wave, hold. Hold nhận thời gian giữ và tùy chọn khoảng lặp theo giây. Phân biệt sự kiện pose và hold cùng tên qua kind.
- pairs khai báo trái rồi phải. combos liệt kê tên sự kiện theo thứ tự trong khoảng timeout tính từ bước đầu. Bước trung gian vẫn được nhận nội bộ dù chỉ bật tên chuỗi.
- strokes nhận các cặp (x, y) tuần tự, trục y hướng xuống. Có thể dùng danh sách điểm đã thu từ kit.pen.points trước khi xác nhận. Nét được lấy lại 32 điểm và giữ tỷ lệ, không tự xoay. Dùng tên riêng cho mẫu mới.
- set_enabled([]) tắt toàn bộ, set_enabled(None) bật lại. Đổi bộ lọc hủy thao tác dở. Gọi kit.reset() khi đổi màn hoặc tạm dừng.

## Nối camera và nhận sự kiện

Dùng tiếp biến kit ở trên. Thay print bằng hàm của ứng dụng. Trong game, hand_actions.py giữ cấu hình ánh xạ phép.

~~~python
from threading import Event
from contextlib import closing
from gesture_kit.camera import Camera

camera, stop = Camera(0), Event()
frames = camera.frames('models/hand_landmarker.task', stop,
                       watch_eyes=lambda: kit.pen.drawing)
with closing(frames):
    for _, rgb, raw, now in frames:
        if rgb is None:
            kit.reset()
            continue
        height, width = rgb.shape[:2]
        hands = [[(p.x, p.y) for p in hand] for hand in raw]
        for event in kit.update(hands, now, width, height, eyes_closed=camera.eyes_closed):
            print(event.name, event.confidence, event.hand, event.timestamp, event.kind)
~~~

Dừng bằng Ctrl+C hoặc gọi stop.set() từ luồng điều khiển. Khi tự cấp mốc, truyền tọa độ ảnh gương chuẩn hóa 0–1, danh sách rỗng khi mất tay, thời gian đơn điệu tính bằng giây. Khoảng cách khung trên 0,26 giây đặt lại bộ nhận. eyes_closed nhận True, False hoặc None khi chưa rõ.

hand là left, right hoặc both theo vị trí cổ tay trên ảnh, chưa theo dõi danh tính tay khi bắt chéo. kind gồm pose, hold, motion, pair, drawing và combo. confidence từ 0 đến 1 biểu thị độ ổn định theo khung, độ khớp nét hoặc điểm thấp nhất của chuỗi. Đây là chỉ báo theo quy tắc, chưa được hiệu chuẩn thành xác suất đúng.

## Phạm vi kiểm chứng

Đã thử giả lập bằng mốc tổng hợp, tín hiệu mắt giả và khung hình trống qua mô hình cục bộ. Chưa đo trên webcam người thật. Khi thử trực tiếp, hãy kiểm tra cả hai cách chốt, chớp mắt nhanh, gập tay giữa nét và đưa tay ra khỏi ảnh. Mỗi lượt hợp lệ chỉ nên có một sự kiện drawing.
