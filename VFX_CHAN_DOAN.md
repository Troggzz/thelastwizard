# Chẩn đoán VFX và đường hiển thị

Ngày rà soát 15/12/2026. Phạm vi gồm mã Pygame, sprite sheet, ảnh tổng hợp có sẵn và phép ghép lớp Pygame độc lập. Không chạy toàn bộ game, không đọc hay sửa `save.json`, không chỉnh mã game.

## Sau khi tích hợp

Phần dưới ghi chẩn đoán ban đầu. Sau đó nhóm đã tăng độ dày và hình dáng riêng tại từng điểm trúng, thêm mảnh văng theo hướng, tách thời gian giữ hình 60–90 ms khỏi đồng hồ sát thương. F8 giảm rung và chớp, lưu ngoài dữ liệu nhân vật. Đã kiểm tra lại bằng 112 cặp ảnh cửa sổ 960 × 540, trong đó có cả hai phép chung và toàn bộ Dự bị. Xem [số đo và ảnh](BAO_CAO_SANG.md). Kích thước cảm nhận và độ sáng trên thiết bị thật vẫn **chờ người dùng thử**.

## Kết luận ngắn

- Renderer chính là Pygame với canvas logic 480 × 270. Cảnh được phóng nearest-neighbor để giữ nét pixel. Không có đường render bằng HTML, CSS, browser canvas hoặc `devicePixelRatio` trong các module game đã kiểm tra.
- Ảnh chiêu có ô gốc 96 × 96. Bộ nạp hiện phóng lên 144 × 144 cho chiêu ngoài bậc 2 và 192 × 192 cho chiêu bậc 2, rồi còn thay đổi kích thước theo nhịp hoạt ảnh. Kiểm tra nạp riêng xác nhận đủ 136 chiêu đang dùng, gồm 64 ô 144 × 144 và 72 ô 192 × 192. Đây là kích thước trên canvas logic.
- Không thấy lớp mờ toàn màn hình trong trạng thái chơi thường. Lớp chiêu có alpha toàn bề mặt, song đạt alpha 255 ở phần lớn thời lượng. Vì vậy, mờ liên tục ít có khả năng đến từ phép phóng hoặc alpha fade chung. Dấu hiệu phù hợp hơn với hình chiêu chiếm ít diện tích ô, các dáng mảnh và phần tử khác vẽ đè lên vùng va chạm.

## Renderer và kích thước hiển thị

- `main.py` khởi tạo Pygame và tạo cửa sổ bằng `pygame.display.set_mode` (`main.py` quanh dòng 68–79). Canvas logic là 480 × 270. Hàm `window_size` giữ tỷ lệ 16:9 và giới hạn cửa sổ thường ở 1920 × 1080. F11 chọn mode toàn màn hình 16:9 khi SDL cung cấp (`main.py` quanh dòng 2627–2651).
- Cuối `Game.render`, `pygame.transform.scale(CANVAS, WINDOW.get_size(), WINDOW)` phóng toàn cảnh theo nearest-neighbor (`main.py` quanh dòng 3991). Không có `smoothscale` trên toàn cảnh chiến đấu. Một số ảnh xem trước riêng được `smoothscale`, nhưng chúng không phải đường render gameplay.
- Tìm trong `main.py`, `room_vfx.py`, `training.py` và `presentation.py` không thấy HTML, CSS, DOM, browser canvas hoặc `devicePixelRatio`. `requirements.txt` khai báo Pygame. Một số tệp HTML trong `review` là tư liệu tham khảo, không được gọi bởi đường render trên.
- Kết luận có thể xác nhận từ mã là việc phóng toàn cảnh không dùng bộ lọc làm mềm. Nearest-neighbor giữ cạnh sắc nhưng cũng giữ nguyên nét mảnh, nên một hình dạng nhỏ hoặc dạng vạch trong ô gốc vẫn có thể trông như thanh sau khi phóng.

## Kích thước và độ đặc của sprite

- `room_vfx.frames()` kiểm tra sheet 384 × 192 rồi cắt thành 8 ô 96 × 96 theo lưới 4 cột × 2 hàng (`room_vfx.py` quanh dòng 31–49). Mỗi ô được phóng 1,5 lần, hoặc 2 lần khi `tier == 2`. Kết quả danh nghĩa là 144 × 144 hoặc 192 × 192 pixel trên canvas logic. Ở cửa sổ 1920 × 1080, toàn cảnh được phóng thêm 4 lần, trước khi áp dụng biến thiên kích thước trong hoạt ảnh.
- `_motion()` và `_draw_sprite()` điều chỉnh tỷ lệ theo pha chiêu, vì vậy 144 và 192 là kích thước khung cơ sở, không phải kích thước bất biến ở mọi khung hình (`room_vfx.py` quanh dòng 82–145).
- Kiểm tra độc lập bằng Pygame 2.6.1 đã gọi `frames()` cho 136 ID có sprite. Không có ID nào thiếu khung. Kết quả gồm 64 chiêu có ô 144 × 144 và 72 chiêu có ô 192 × 192. Đây là kiểm tra module và tài nguyên, chưa phải chạy game.
- Phân tích alpha của 408 ô tấn công, gồm khung 3–5 của 136 sheet, cho thấy alpha trung vị của pixel nhìn thấy là 255. Không ô nào trong mẫu có pixel nhìn thấy với alpha dưới 128. Tỷ lệ pixel không trong suốt trung vị là 14,4% diện tích ô gốc. Từng khung có tỷ lệ trung vị 12,7% ở khung 3, 16,6% ở khung 4 và 15,6% ở khung 5.
- Một số dáng va chạm có khung bao hẹp theo chiều ngang, ví dụ `LIGHT_27` khung 5 là 36 × 65 pixel và `EARTH_01` khung 5 là 42 × 66 pixel trước khi phóng. Đây là bằng chứng cụ thể cho các hình dựng đứng hoặc giống vạch. Không đại diện cho mọi chiêu.

## Fade, lớp phủ và thứ tự vẽ

- `room_vfx.draw()` dựng chiêu trên bề mặt `SRCALPHA` cục bộ rồi ghép lên cảnh (`room_vfx.py` quanh dòng 222–290). Alpha chung của lớp theo công thức `255 × min(1, t / 0,055, (duration - t) / fade)`. Fade-in kéo dài 55 ms. Fade-out kéo dài 340 ms, riêng `WIND_08` là 120 ms. Trong khoảng giữa, lớp đạt alpha 255. Các chiêu sprite đang dùng có thời lượng tối thiểu 790 ms, nên fade không buộc toàn bộ chiêu phải mờ ở pha va chạm.
- Một phép thử bề mặt Pygame riêng ghép nền `(200, 200, 200)` với lớp đỏ alpha 128 và nhận `(228, 100, 100)`. Lớp hiệu ứng bán trong suốt làm màu của hình chiêu nhạt đi và để lộ nền, nhưng không phủ một lớp đen lên toàn cảnh. Cùng phép thử, một lớp phủ tối `(5, 7, 24)` alpha 105 cho kết quả `(120, 120, 127)`. Kết quả chỉ xác nhận phép ghép alpha của Pygame, không mô phỏng toàn bộ game.
- Trong lượt chơi thường, `draw_world()` gọi `spell_lighting.draw()` trước khi vẽ hiệu ứng chiêu (`main.py` quanh dòng 3629–3645). `spell_lighting.py` nhân màu vùng cảnh `(0, 0, 480, 215)` để tối cảnh vật quanh đòn đánh, sau đó VFX được vẽ lên trên. Lớp này làm nền và nhân vật phía sau tối đi, không nhân tối sprite chiêu được vẽ sau đó.
- Các lớp phủ tối đậm hơn thuộc các màn riêng như cửa hàng, sảnh, nâng cấp, tạm dừng và thất bại (`main.py` quanh dòng 3729–3910). Chúng có thể làm cảnh nền tối khi màn đó mở, nhưng không nằm trong đường render chơi thường.
- Thứ tự vẽ có thể che một phần hình chiêu. Hiệu ứng được vẽ sau phần lớn nhân vật, một số quái đang lùi hoặc bật lên được vẽ lại phía trước ở cuối `draw_world()` (`main.py` quanh dòng 3653–3683). Số sát thương được thêm vào hàng đợi chữ trong `presentation.draw()` rồi vẽ trên cửa sổ sau khi toàn cảnh đã phóng (`presentation.py` quanh dòng 582–670, `main.py` quanh dòng 3991–3994). Chữ và số nằm đúng vị trí va chạm có thể phủ lên nét VFX nhỏ.
- Khi `fire.hold > 0`, `draw_world()` có thể ghép khung hình đã chụp từ trước lên cảnh mới trong 45–83 ms (`main.py` quanh dòng 3686–3690, `fire_vfx.py` quanh dòng 112–143). Đây là dừng hình có chủ đích cho một số đòn Hỏa. Nó có thể giữ khung cũ trong khoảnh khắc, nhưng không giải thích hiện tượng mờ kéo dài.

## Nguyên nhân có căn cứ và việc nên làm

1. **Chiêu trông nhỏ hoặc như thanh.** Sprite được thiết kế trong ô 96 × 96, nhưng phần nhìn thấy chiếm trung vị 14,4% diện tích ô. Một số khung có dáng hẹp, dựng đứng. Nên tăng diện tích hình chính và bề dày khối ở các khung va chạm, thêm mảng tác động có silhouette riêng và giữ khác biệt bằng hình dạng/chuyển động thay vì đổi màu.
2. **Chiêu bị lẫn với nhân vật hoặc số sát thương.** Thứ tự vẽ để một số quái và chữ nằm trước mắt người xem dù hiệu ứng đã chạy đúng. Nên tránh đặt số sát thương giữa hình chính, giảm chồng lớp quanh mục tiêu và thử đưa nét va chạm phụ ra ngoài silhouette của quái.
3. **Mờ trong vài khung đầu/cuối.** Alpha chung giảm ở 55 ms đầu và đoạn cuối tối đa 340 ms. Nếu ảnh thử được chụp đúng các pha này, nên so sánh ở khung va chạm giữa chiêu. Khi đánh giá độ mạnh ở pha va chạm, mã hiện tại đã giữ alpha chung 255.
4. **Mờ do phóng toàn cảnh.** Chưa có bằng chứng cho nguyên nhân này trong mã. Đường gameplay dùng nearest-neighbor. Nên giữ bộ lọc hiện tại cho pixel-art và đánh giá lại từ ảnh chụp thật ở cửa sổ lẫn toàn màn hình trước khi thay đổi.

## Mức độ xác minh

- **Đã xác nhận bằng mã nguồn:** Pygame renderer, canvas 480 × 270, tỷ lệ 16:9, phóng nearest-neighbor, cắt ô 96 × 96, tỷ lệ khung cơ sở 144/192, công thức alpha, thứ tự vẽ và các lớp phủ theo từng màn.
- **Đã chạy độc lập:** nạp 136 sprite qua `room_vfx.frames()`, phân tích alpha khung 3–5 và thử ghép hai bề mặt alpha Pygame.
- **Chưa xác minh khi chơi:** độ sáng cảm nhận trên màn hình của người chơi, kích thước cửa sổ thực tế, mọi lớp cùng lúc trong một trận và console trong phiên chạy. Muốn chốt nguyên nhân cuối cùng cần ảnh hoặc video mới từ gameplay ở thời điểm va chạm.
