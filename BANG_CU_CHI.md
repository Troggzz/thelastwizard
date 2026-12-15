# Bảng cử chỉ cho Pháp Sư Cuối Cùng

[Điền phiếu Excel bên ngoài](PHIEU_GAN_CU_CHI.xlsx) · [Cách ghi mã mẫu](CHON_CU_CHI.md) · [Xem bảng trong game](review/hud/controls.png)

Các phím và tư thế dưới đây là mặc định. Bật camera bằng G hoặc bấm Camera ở menu chính. Dùng H trong trận hoặc phòng tập để ẩn hoặc hiện hình camera. Khi ẩn hình, game vẫn nhận cử chỉ. T và P trong công thức hai tay là nửa trái và nửa phải của ảnh xem trước sau khi lật gương. Bắt đầu cầm cần ở nửa trái, sau đó tay đang cầm cần có thể đi qua giữa ảnh. Khi tung phép một tay, hạ tay trái khỏi khung để tránh chế độ di chuyển.

## Đổi điều khiển trong game

- Mở **Cài đặt** ở menu chính hoặc khi tạm dừng, nhấn **F6** ngoài truyện, hoặc giơ hai ngón 0,55 giây trong menu. Trong bảng có 69 dòng thuộc 7 nhóm, bao gồm các dòng chỉ hướng dẫn.
- Nhấp ô bàn phím rồi nhấn phím mới. Nhấp ô cử chỉ để [chọn tư thế hoặc nét vẽ](review/hud/pick-hand.png). Dùng Tab đổi nhóm, mũi tên chọn dòng và cột, Enter chọn, Esc quay lại. Dùng tay thì lướt trái từ dòng đầu để chọn nhóm, lướt đến nhóm cần dùng rồi xác nhận. Lướt qua dòng cuối để đến Mặc định.
- Khi đổi cử chỉ trong cùng nhóm điều khiển, hai lệnh đổi chỗ. Các ô chiêu dùng chung cách gán trên tám hệ. Các thao tác cố định như hướng kéo cần, lướt đổi mục và nhặt đồ chỉ có mô tả. Ghi yêu cầu riêng theo hệ hoặc mẫu mới vào phiếu Excel.
- Game lưu thay đổi vào settings.json, tách khỏi tiến trình chơi. Esc luôn là đường thoát. Các phím số dành cho chọn nhanh và phòng tập. Trong bảng, F5 rồi Enter khôi phục toàn bộ phím và cử chỉ mặc định.
- Trong trận hoặc phòng tập, nhấn **F4** hoặc giữ trỏ và út trái 0,45 giây để mở [Lệnh nhanh](review/hud/controls-quick.png). Nắm tay để trở về tư thế nghỉ rồi lướt, chọn và xác nhận như menu. Giữ ba ngón trái 0,45 giây để tạm dừng. Khi phòng tập đang dừng, xòe 1 giây để tiếp tục, giơ ngón cái để mở Lệnh nhanh hoặc ba ngón để tiến một khung hình.
- Các lệnh phụ trong menu cần giữ 0,55 giây. Ở menu chính, ba ngón vào tập, bốn ngón mở trang phục và ngón cái mở thử màn. Lúc chọn hệ, ba ngón thử chiêu. Khi tạm dừng chiến dịch, bốn ngón lưu, trỏ và út lưu rồi về menu.

## Chọn chiêu

Mỗi cử chỉ chọn và tung trực tiếp một ô. Đổi hệ giữ nguyên động tác. X và Y là hai ô chung. Các mã GRAVITY, METEOR, DRAGON, CHAINS và SLOT9 chỉ đến vị trí trong hàng chiêu của hệ đã chọn. Tên phép thực tế của từng hệ có trong CHIEU_CHOT.md. Cạnh ô chưa mở, C và số chỉ cấp yêu cầu. Phòng tập Hành trình cho thử cả ô chưa mở.

| Phím | Ô | Cấp | Cử chỉ | Mã sự kiện |
|---|---|---:|---|---|
| Q | Hệ 1 | 1 | Trỏ phải 0,12 giây, lặp sau 0,40 giây hoặc vẽ Z | Q |
| E | Hệ 2 | 1 | Ba ngón phải 0,15 giây, lặp sau 1 giây hoặc vẽ O | E |
| R | Hệ 3 | 1 | Bốn ngón phải 0,18 giây, lặp sau 1,20 giây | R |
| X | Gọi Hồn | 1 | Hai ngón phải 0,30 giây, một lần mỗi lượt khi đủ hồn | SOUL |
| Y | Vạn Kiếm | 1 | Vẽ W liền nét | SWORDS |
| T | Hệ 4 | 2 | Vẽ V | GRAVITY |
| C | Hệ 5 | 3 | Vẽ ∧ | METEOR |
| B | Hệ 6 | 4 | 2T + 1P | DRAGON |
| N | Hệ 7 | 5 | 2T + 2P | CHAINS |
| Z | Hệ 8 | 7 | 2T + 3P | SLOT9 |

- **Hai tay**. Bắt đầu bằng hai ngón trỏ và giữa ở nửa trái. Ở nửa phải, giơ trỏ cho B, trỏ và giữa cho N, thêm ngón áp út cho Z. Giữ hai tay 0,30 giây sau khi ổn định. Hạ tay phải khỏi khung ít nhất 0,20 giây để sẵn sàng lượt sau. Hạ tay trái trước vẫn khóa tay phải để tránh gọi thêm Q, X hoặc E. Giữ hai ngón trái và giơ bốn ngón phải để đánh thường. Dùng trỏ và út phải cùng hai ngón trái để uống bình máu. Trỏ và út phải đứng riêng 0,60 giây dùng bình năng lượng.
- **Nét vẽ**. Xòe hoặc giơ bốn ngón trái và trỏ phải 0,20 giây. Vẽ bằng đầu ngón trỏ phải. Giơ ngón cái trái 0,15 giây để chốt hoặc nhắm cả hai mắt 0,40 giây sau khi camera đã thấy mắt mở. Hạ trỏ phải để mở lượt mới. Hạ ngón khi đang vẽ quá 1,20 giây để hủy. Nắm tay không chốt nét trong game. Nét vuông và tam giác là mẫu loại trừ.

## Tương tác và di chuyển

Nắm tay gần giữa nửa trái ảnh gương để còn khoảng kéo cả hai hướng. [Cần](review/hud/stick.png) nằm bên trái màn chơi, vẫn hiện khi ẩn camera bằng H. Vòng vàng báo thời gian giữ, vòng tím báo hồi chiêu, núm cam nhắc trả cần. [F7 hoặc Esc → Hiệu ứng tay](review/hud/settings.png) chỉnh độ đậm của vòng sáng trên video. Tắt vòng vẫn giữ nét và cần.

| Tình huống | Thao tác |
|---|---|
| Nghỉ trong menu | Nắm tay để giữ quyền điều khiển. Mất dấu tay không thay thế động tác hạ ngón. |
| Đổi mục, chọn màn, đổi hệ, đổi món hoặc chọn chỉ số | Lướt ngang một lần, đưa về điểm đầu trước lần tiếp. Lướt khi đang chờ xác nhận sẽ hủy lựa chọn. |
| Chọn, xác nhận, mua hoặc mặc đồ | Giơ trỏ 0,24 giây, nắm 0,12 giây, giơ trỏ lại 0,24 giây trong vòng 3 giây. Giữ trỏ liên tục chỉ tính một lần. |
| Quay lại, đóng shop | Xòe 1 giây. Trong truyện chỉ có giữ Esc 1 giây mới bỏ qua. |
| Truyện | Mỗi lần trỏ 0,24 giây lật một trang. Nắm 0,12 giây rồi mới lật tiếp. |
| Tương tác, nâng cấp, rời phòng tập | Trỏ trái 0,70 giây. Gặp NPC khi có thể giao dịch, mở bảng nâng cấp khi có điểm và thương nhân chưa sẵn sàng, hoặc thoát phòng tập. |
| Đi trái hoặc phải | Nắm trái ít nhất 0,12 giây, kéo ngang quá 5,5% chiều cao ảnh. Mất dấu sẽ dừng ngay và giữ tâm tối đa 0,16 giây. Về tâm hoặc thả để dừng. Giữ nắm tại tâm sẽ đứng yên. |
| Dịch chuyển | Kéo ngang ít nhất 22% chiều cao ảnh, giữ 0,18 giây, lệch dọc tối đa một nửa quãng ngang tính bằng pixel. Dịch ngay 110 px theo hướng kéo, dừng ở biên màn. Về dưới 16,5% chiều cao ảnh để mở lại. Hồi 0,85 giây chung với Shift. |
| Nhảy | Nâng cổ tay đang nắm lên hơn 14% chiều cao, về dưới 6% để mở lại. |
| Nhặt đồ và qua cổng | Đi chạm vật phẩm hoặc tới cổng đã mở. |

Menu dùng MenuHand.update trong menu_hand.py. Lượt lướt cần tối thiểu 3 mẫu trong 0,44 giây, kéo dài ít nhất 0,07 giây, dịch ngang tối thiểu 14,5% và lớn hơn hai lần độ dịch dọc. Khi đưa tay về, sai số cho phép là 5,5%. Thời gian chờ sau lệnh là 0,28 giây. Trong quầy, main.py dùng cùng tuyến menu. HandNavigation.SHOP_ACTIONS là thử nghiệm riêng cho bốn món cũ.

## Sáu phép phụ và động tác mặc định

Trong main.py, Game.apply_gesture chuyển động tác sang cast_motion, dùng hồi chiêu riêng. Đổi hệ giữ nguyên sáu phép dưới đây. Ví dụ nắm rồi xòe vẫn gọi Cầu lửa ở hệ Băng, còn giơ ba ngón sẽ ra chiêu E của Băng. Hạ tay phải khỏi khung 0,20 giây để mở lượt sau.

| Tên trong mã | Tay phải | Phép |
|---|---|---|
| absorb | Xòe rồi nắm | Trọng lực |
| burst | Nắm 0,22–0,60 giây rồi xòe. Cổ tay cách điểm đầu tối đa 0,045 trong cả lượt, kể cả khi quay về. | Cầu lửa |
| shoot | Tạo dáng súng rồi nhấc lên | Thương sét |
| push | Xòe rồi đẩy tới | Gió |
| slash | Xòe rồi vẫy ngang qua lại | Mưa kiếm |
| heal | Giơ ngón cái lên 0,42 giây | Hồi máu |

## Kiểm tra

Các gán gốc nằm trong gesture-bindings.json. Dùng F6 để thay đổi gán cá nhân. Xem test_control_integration.py cho các ca đổi phím, đổi tay, lưu, khôi phục, chuyển từ cần sang menu và phát lại sau khi đổi. Xem test_stick_recovery.py cho chuyển động qua giữa ảnh và mất dấu.

| Mã nhận dạng đã đọc | Phạm vi đã kiểm tra |
|---|---|
| gesture-kit/gesture_kit/__init__.py, classify_hand, Tracker.update, HoldTrigger.update | 21 điểm, 4 phiếu ổn định trong tối đa 6 khung, sau đó tính thời gian giữ. test_slot_gestures.py và test_soul_gesture.py |
| gesture_control.py, GestureController.feed_frame, _pair_frame và _burst_ready | Tách trạng thái menu, trái, phải, hai tay và nét vẽ. test_slot_binding.py, test_phase1_hand.py, test_menu_hand.py |
| gesture-kit/gesture_kit/strokes.py, AirDrawing.update và recognize | Nhận hình, chống nhận nhầm, yêu cầu chốt. test_air_drawing.py còn kiểm tra lớp tương thích cũ. Game dùng Engine trực tiếp. |
| hand_navigation.py, HandNavigation.update và _dash | Đi, dịch chuyển, nhảy và tương tác. test_campaign.NavigationTests, test_hand_interactions.py, test_slot_binding.py |
| hand_actions.py, compile_bindings và camera_preview.py, draw | Cấu hình, đổi gán, hai ô chung và khung camera. test_slot_binding.py, test_slot_gestures.py và test_camera_preview.py |

Ở dự án tham khảo E:/CodeGame/the-last-wizard, đã đọc web/src/game/action_gestures.js, hand_control.js qua các bài thử, npc_shop_gesture.js và bộ chọn trong web/src/gesture-kit/reader.js. Đã chạy 22/22 bài Node của selected_gestures, action_gestures và npc_shop_gesture. Bộ chọn phát lại 30 mẫu của 15 kiểu open, pinch, gun, thumb, down_thumb, hi, fist, ok, ell, rock, shoot, snap, pick, squeeze, one. Các kiểu chỉ có ở dự án tham khảo chưa được đưa vào game Python.

Chạy lại kiểm thử tại thư mục game, không mở camera. Các bài chiến dịch dùng bản lưu tạm.

~~~powershell
$env:SDL_VIDEODRIVER='dummy'
$env:SDL_AUDIODRIVER='dummy'
$env:PYTHONPATH='tests'
.venv/Scripts/python.exe -B -X utf8 -m unittest test_slot_binding test_slot_gestures test_gesture_kit test_phase1_hand test_menu_hand test_air_drawing test_soul_gesture test_hand_interactions test_campaign.NavigationTests test_lab_hands
~~~

Đã đạt 46/46 bài Python bằng mẫu giả lập hoặc tọa độ cổ tay ghi sẵn. **Chờ người dùng thử** độ trễ webcam, độ ổn định khi hai tay ở sát đường giữa, mức nhầm khi chuyển nắm sang xòe và thao tác hạ một tay trước sau khi dùng B, N, Z.
