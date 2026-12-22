# Bàn giao — webcam tay phải để vẽ, Pháp Sư V3

## Kiểm nhanh bản hiện tại

```powershell
Set-Location -LiteralPath 'D:\download\phap_su_cuoi_cungv3\phap_su_cuoi_cung'
& '.\.venv\Scripts\python.exe' '.\main.py' --gesture
```

Ở menu bấm `P` vào Phòng tập. `G` bật/tắt webcam; `H` chỉ ẩn/hiện hướng dẫn. MediaPipe đọc ảnh camera gốc để gán nhãn tay, sau đó V3 mới lật ảnh và tọa độ để hiển thị kiểu gương. Camera chỉ dùng mốc được gán nhãn tay phải. Tay trái để trên bàn phím; không dùng `--solo` khi kiểm bản mặc định.

| Cử chỉ | Hành động |
|---|---|
| `A` / `D`, `Space`, `F` | Đi trái / phải, nhảy, tương tác |
| Giữ riêng trỏ phải **0,5 giây** đến khi báo `Đang vẽ`, rồi vẽ | Chỉ ghi nét sau khi đếm xong. Đổi sang **1 giây** tại **F6 → Hệ thống → Giữ trỏ trước khi vẽ**. |
| `F` hoặc nắm tay phải một nhịp | Chốt nét; `Esc` hủy nét. Khi không vẽ, `F` vẫn tương tác với NPC/cổng. |
| `V` / `Z` / `∧` / `O` / `W` / `L` / `C` | `T` / `Z` / `C` / `Q` / `Y` / `B` / `N` (bộ mặc định) |
| Ngón cái / xòe tay / Rock / một ngón giữa, áp út hoặc út / 2 ngón / 3 ngón / 4 ngón | `Q` / `R` / `Y` / `Q` / `X` / `E` / `R`; giữ tiếp để webcam tự nạp sau 0,5 giây, nhưng game vẫn kiểm tra hồi chiêu và mana |

Có thể vừa bấm phím di chuyển vừa vẽ tay phải. Ngón trỏ đứng riêng chỉ dùng để vẽ; nắm tay chỉ dùng để chốt. Giơ thế tay chỉ gọi chiêu, không điều khiển menu, bình thuốc, pause hay nâng cấp. Đổi/tắt gán ở `F6 → Thế tay`; dấu OK có dữ liệu nhưng mặc định tắt. Nhóm `F6 → Nét vẽ` xếp nét cơ bản trước; đây là thứ tự gợi ý theo độ đơn giản, không phải bảng xếp hạng đo trên webcam. Bộ gốc thay nét `L/C` bằng sao/vô cực. GestureKit độc lập và `--solo` giữ cách dùng cũ.

- `tools/import_game_samples.mjs` xuất **9 mẫu nét và 11 thế tay** từ GestureKit ngoại tuyến; không dùng mẫu thu người tham gia. Matcher dùng 9 nét làm mẫu bổ sung, còn 11 thế tay dùng để phát lại kiểm thử (runtime phân loại thế bằng hình học).
- V3 chịu mất dấu ngắn tối đa 0,5 giây và đánh dấu đúng đầu trỏ trên ảnh gương. Các mẫu thư viện thử xuôi/ngược ở tỷ lệ 4:3 và 16:9; phần so khớp quy về tỷ lệ pixel và dùng DTW 32 điểm. Chưa hiệu chỉnh ngưỡng bằng người thật. Các ngưỡng mặc định nằm ở đầu `gesture-kit/gesture_kit/strokes.py`.
- Sau khi tách ảnh nhận diện khỏi ảnh gương: **32/32 kiểm thử chọn lọc và 397/397 kiểm thử toàn dự án đạt**. Đã kiểm luồng ảnh bằng camera giả lập và các thông báo nhận/từ chối. Nét ngang vẫn chưa gán; nét `O` có thể gán hoặc tắt. Chưa xác nhận nhãn tay trên webcam thật.
- Sau khi thêm đếm ngược 1,5 giây: **28/28 kiểm thử liên quan đạt**, gồm phát lại toàn bộ ánh xạ nét đã gán của hai bộ cử chỉ theo cả hai chiều. Không đổi dữ liệu mẫu hay ngưỡng DTW.
- Nét đã chốt tự mở lại sau ít nhất **0,5 giây**; không cần hạ tay. Thời gian giữ trỏ để bắt đầu nét mới vẫn là tùy chọn riêng **0,5 / 1 giây**.
- Nhạc nền (phối lại lần 2 vì bản trước còn “ru ngủ”): menu **110 BPM**, hành trình **124 BPM**, giao chiến **148 BPM**, boss **168 BPM**. Nhạc dùng trống/bass/hook ngắn, bớt pad dài; boss có riff thấp và nhịp dày hơn journey. `SCORE_VOLUME` nâng lên **0.72** (home/journey/battle/boss gain 0.82/0.80/0.80/0.84, peak WAV ~0.89 còn headroom). Quái sống trong 128 px kích hoạt nhạc giao chiến; ra ngoài vùng 192 px đủ 2 giây mới về nhạc hành trình; crossfade 480 ms; giữ bản boss đến hết cảnh kết liễu; Phòng tập vẫn tắt nhạc. Tái tạo bằng `tools/build_score.py --music-only`. **Chưa nghe nghiệm thu bằng tai/loa thật.**
- Đã tăng nhẹ gain tiếng va chạm/SFX khi trộn (`audio_config.py`: hit/heavy/fire-loop .22, cast .26, spell-cast .36, SFX khác .50; beast .72/.66) để không bị nhạc lấn. Đã phối lại `assets/audio/mix/hit.wav`, `heavy.wav`, `storm.wav` (nguồn `tools/build_combat_fx.py`). Không đổi lời thoại/tiếng báo đòn/thời lượng cue.

## Sàng lọc nét và dữ liệu nhận diện

- Webcam có thêm biến thể hẹp/bè cho `V`, `∧`, `W`, `Z`, `L`. Nét người chơi vẫn được chuẩn hóa đồng đều hai trục theo tỷ lệ pixel của camera; không xoay nét, không tăng ngưỡng nhận. Mẫu giả lập giữ đúng nhãn ở 4:3 và 16:9, cỡ nhỏ/lớn, hai chiều; chưa đo độ chính xác trên webcam thật.

- Chuẩn hóa nét camera (local, chưa webcam thật): lọc 1 điểm vọt MediaPipe (`_camera_despike`) để khỏi kéo méo nét; khi đang vẽ mà đầu ngón nhảy xa > ngưỡng tái nối (`_CAMERA_MAX_REJOIN`) thì không nối điểm mà giữ nét và báo “Đưa trỏ về cuối nét” (về gần cuối nét sẽ vẽ tiếp). Hủy nét xóa luôn trạng thái nét cũ. Test mới/đã qua: `test_right_pen_tracking`, `test_right_camera_pipeline`, `test_novel_stroke_templates`, `test_camera_shortcuts`, `test_bundle_replay`, `test_air_drawing`, `test_two_hand_hud` (**31/31 OK**, SDL dummy).
- Bảng **F6 → Nét vẽ** mô tả đường đi của ký hiệu đang gán, kể cả sau khi đổi chỗ hai phép. Bắt đầu thử với `V`, `Z`, `∧`, `O` trong Phòng tập trước khi thử các nét nhiều đoạn.
- Chưa bật `△` và `□`: replay hình học ở 4:3 và 16:9 cho thấy hình thang có thể nhầm tam giác, còn nét vuông bắt đầu giữa cạnh có thể nhầm `O`. Nét ngang vẫn chưa gán để không đổi cơ chế di chuyển bằng phím. `tests/test_novel_stroke_templates.py` kiểm nét cũ và từ chối đa giác, nét ngang, nét cụt, nhiễu.
- Mẫu GestureKit và sách phép The Last Wizard dùng cho đối chiếu hình học. [Quick, Draw!](https://github.com/googlecreativelab/quickdraw-dataset) và [UJI Pen v2](https://archive.ics.uci.edu/dataset/177/uji+pen+characters+version+2) là dữ liệu chuột/cảm ứng hoặc bút, không phải webcam. Không dùng chúng để báo độ chính xác webcam, không nhập dữ liệu người tham gia và chưa huấn luyện CNN.
- Để hiệu chỉnh bằng webcam: thu mốc tọa độ ẩn danh, không lưu video; có nét xuôi/ngược, nét lệch, nét ngắn và nền nhiễu. Chọn mẫu và ngưỡng trên tập train/validation theo người, rồi đánh giá trên người chưa xuất hiện ở hai tập đó. So riêng các cặp dễ nhầm trước khi gán thêm phép.

## Phản hồi trúng đòn

- Cầu lửa ở ô `Q` khi chơi hệ Lửa (nét `O` với gán mặc định) và đòn gậy `J` có dấu chạm bám đúng điểm trúng khoảng 0,1 giây, có viền tối và nghiêng theo hướng đánh. Quái cận chiến đánh trúng người chơi có dấu va chạm riêng; khung bất tử, tick độc và chế độ giảm hiệu ứng không tạo dấu bổ sung. Không đổi sát thương, hồi chiêu hay lịch va chạm. **3/3** bài `test_gesture_spell_visuals` đã qua với SDL giả lập.
- Lượt tích hợp âm thanh, hiệu ứng và sàng lọc nét: **16/16 bài kiểm thử đạt** với SDL giả lập. Một lượt đầy đủ dừng do Windows `access violation`; lượt đầy đủ độc lập sau đó hoàn tất **420/420 đạt** với cảnh báo LiteRT, không có bài thất bại.

## Tham chiếu chế độ `--solo` trước đây

- Chạy: `.\.venv\Scripts\python.exe main.py --gesture`. Menu dùng phím/chuột: `P` vào Phòng tập, `G` bật/tắt webcam, `H` ẩn/hiện bảng. Menu/cửa hàng/bình thuốc/tương tác/tạm dừng/cài đặt không nhận cử chỉ.
- **Di chuyển** mặc định: giữ tay ở vị trí trung tính, kéo trái/phải để đi, kéo lên để nhảy. Chụm cái–trỏ **0,55 s**, rồi thả để đổi chế độ.
- **Ra chiêu**: giữ 1–5 ngón để gọi ô 1–5 (ô hiện tại trong Phòng tập; `Q/E/R/T/C` trong chiến dịch, vẫn theo cấp/mana/hồi chiêu). Muốn vẽ thì di chuyển ngón trỏ ngay, nắm tay để chốt. Mất dấu hủy nét; giữ tư thế không bắn lặp.
- **Nét:** `O` Cầu lửa, `Z` Thương sét, `V` Băng trụ, `—` Dịch chuyển, `∧` Hồi máu, `W` Gió. DTW 32 điểm từ hướng dẫn `web/src/symbol_guides.js`, `preprocess.js`, `dtw.js` và ngưỡng tham chiếu của The Last Wizard; không lấy dữ liệu người tham gia.
- **Mã:** `main.py` (tích hợp + vẽ khung camera), `solo_gesture.py` (camera nền, ưu tiên tay phải, phát ảnh xem trước), `gesture-kit/gesture_kit/camera.py` (`pick_hand` chọn tay phải theo nhãn MediaPipe, dự phòng theo vị trí ảnh đã lật gương; không nhận diện mặt trong game), `v41_solo_hand.py`, `v41_air_spells.py`, `v41_solo_panel.py`. Gesture Kit độc lập cũ được giữ; game không dùng luồng hai tay.

```powershell
$env:SDL_VIDEODRIVER='dummy'
$env:SDL_AUDIODRIVER='dummy'
$env:PYTHONPATH='.;tests'
.\.venv\Scripts\python.exe -B -m unittest test_solo_handedness test_solo_hand test_air_spells test_solo_panel test_solo_v3_integration
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p 'test_*.py'
```

- Đo Pygame giả lập tại 300 khung ổn định: p50 trước **2,723 ms**, sau **3,188 ms**; p95 trước **3,230 ms**, sau **3,811 ms**; max trước **10,401 ms**, sau **5,586 ms**. DTW riêng khoảng **0,250 ms/nét**, chạy ngoài luồng vẽ. Đây không phải số đo FPS khi mở webcam thật.
- Bộ kiểm thử liên quan sau chỉnh: **100/100 đạt** (một tay, DTW, bảng, tích hợp, tiến trình, luồng lab/menu/pointer/stick); chạy lại lần cuối sau khi sửa `camera.py` vẫn **100/100**. Gồm 4 bài tay phải/giao diện cam và bài mới kiểm tra `H` chỉ ẩn bảng, ô camera vẫn giữ. MediaPipe nạp được mô hình ở chế độ `VIDEO`, `num_hands=1`, `prefer_hand='right'`.
- Hai bài bổ sung cũng đạt: đưa đủ **sáu nét qua mốc tay giả lập đến phép thật** (gồm mana, hồi máu, dịch chuyển), và giữ DTW chờ có chủ đích để xác nhận luồng game vẫn đọc được trạng thái, tạm dừng và loại kết quả cũ.
- Bộ đầy đủ: **367/367 đạt**. Nguyên nhân 110 lỗi cũ là `Pen.finish(self)` trong `gesture-kit/gesture_kit/lab.py` ghi đè `finish(now=None)`; đã khớp chữ ký. 8 thất bại cũ là test kỳ vọng cấu hình cũ, đã cập nhật theo v3: `Z` → `SLOT9`, vòng tròn không còn nhận, bình máu bằng giữ ngón cái, quay menu bằng ngón út, tổ hợp hai tay không bắn ngoài Phòng tập, dash trái ở **1,5 s**.
- Chạy riêng 7 module luồng cũ (`lab_flow`, `lab_room`, `air_drawing`, `menu_hand`, `menu_remap`, `play_pointer`, `stick_navigation`): **40/40 đạt**, xác nhận không import mã một tay. Ảnh Phòng tập và webcam giả lập đã kiểm tra (khung cam hiện rõ), còn cần người dùng thử tay thật.

### Chỉnh lại theo phản hồi (15/12/2026)

- **Tay phải làm tay điều khiển:** `Camera(..., num_hands=1, prefer_hand='right')`. `pick_hand` ưu tiên nhãn `Right` của MediaPipe; nếu thiếu nhãn thì chọn phía bên phải trên ảnh đã lật gương (`x >= 0.5`). Trạng thái/hint trong báo là `Webcam tay phải đang hoạt động`, `Chờ tay phải · đưa tay phải vào khung`. Tay trái không được chọn làm tay điều khiển.
- **Giao diện cam/nhận diện ngón tay trở lại:** `snapshot()['preview']` phát khung RGB nhỏ; `main.Game.render()` vẽ viền khung trên `CANVAS` rồi scale chung, sau đó `blit_gesture_preview()` blit ảnh ở độ phân giải cửa sổ. Ảnh chụp Phòng tập xác nhận ô camera góc trên phải có nội dung (không còn ô trống), bảng cử chỉ một tay vẫn hiện.
- Test mới `tests/test_solo_handedness.py` (4 bài) kiểm tra chọn đúng tay phải theo nhãn và theo vị trí, giữ nguyên API camera cũ và `snapshot()` có `preview`.

### Đối chiếu camera với The Last Wizard (15/12/2026)

Tham chiếu: `E:\CodeGame\the-last-wizard\web\src\tracking.js`, `air_writing.js`, `config.js`, `camera_viewport.js`, `hand_control.js`.

- Ảnh webcam được lật gương trước khi đưa vào MediaPipe; landmark và `preview` dùng cùng hệ tọa độ đã lật, tránh lệch giữa nét vẽ và khung cam (cơ chế `cameraViewport`/overlay của bản web).
- Chọn tay theo nhãn `handedness` `Right`; chỉ dự phòng bằng vị trí `x >= 0.5` trên ảnh gương khi thiếu nhãn. Không dùng tay trái làm tay điều khiển và không đổi ngưỡng confidence khi chưa thử tay thật.
- Giữ baseline chống rung hiện có: chụm **0,55 s**, thả **0,12 s**, khoảng trống tối đa **0,25 s**, nắm chốt **0,10 s**, resample **32 điểm**/DTW. Web có thêm `PINCH_HOLD_FRAMES`, `AIR_FIST_FRAMES`, `AIR_POSE_GRACE_MS`; bản một tay dùng thời gian tương đương, không nhân đôi ngưỡng.
- Mất đọc camera quá 60 khung thì báo **Webcam đã ngắt kết nối**, dừng sạch và hủy nét đang vẽ. Bản một tay không dùng face/low-light nên lỗi mô hình phụ không chặn vòng camera chính.
- Giao diện giữ ô camera; bảng hướng dẫn nay là bản nhỏ **300×100** (hiện chế độ, số ngón, tay, nhận dạng). `H` ẩn/hiện riêng bảng, không tắt ô camera.

### Đo webcam thật (cần người thực hiện cử chỉ)

Bấm đúp `DO_WEBCAM_MOT_TAY.bat` ngay trong thư mục V3 (không cần mở PowerShell hay cài lại). Hoặc chạy:

```powershell
.\.venv\Scripts\python.exe tools\measure_solo_webcam.py --cam 0
```

Công cụ vào thẳng Phòng tập, không dùng save gốc. Thử đi trái/phải và nhảy; đổi sang chế độ phép, giữ tay yên **3 giây**, thử **1–5 ngón**, rồi **vẽ/chốt ít nhất 5 nét**. Đóng cửa sổ để nhận `review/webcam-*/summary.txt` và CSV thời gian; không lưu hình, video hay tọa độ tay. Báo cáo tách khung chờ và khung **±100 ms** quanh chốt; tệp `strokes.csv` ghi thời gian DTW riêng.

- **15/12/2026, máy Windows 11 hiện tại:** Camera `0` (ACER FHD User Facing) qua MediaPipe `VIDEO` một tay trả **24 khung 640×480**, **0 lần đọc lại**, trung vị khoảng giữa khung **31,0 ms**. Camera đã đóng, không lưu hình. Đây chỉ là đo đường camera/MediaPipe, **chưa xác nhận tay thật thực hiện đúng cử chỉ hoặc đo khung game khi chốt nét**.
