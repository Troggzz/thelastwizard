# Pháp Sư Cuối Cùng · Bản kiểm tra ngày 15/12/2026

**Cấp 1 mở đúng năm ô ở mọi hệ.** Q, E, R dùng ba chiêu đầu của hệ đã chọn. X gọi hồn khi tích đủ ba hồn. Y ra Vạn Kiếm. T, C, B, N, Z lần lượt mở ở cấp 2, 3, 4, 5, 7. Khi đổi hệ đầu màn, nhân vật giữ cấp, xu và trang bị.

![Màn cấp 1 với cần và vòng nhận diện tay mô phỏng](review/hud/stick.png)

[Dịch chuyển](review/hud/blink.png) · [Nét vẽ](review/hud/hand-light.png) · [Chỉnh hiệu ứng tay](review/hud/settings.png)

[Ẩn camera](review/hud/compact-clean.png) · [Phòng tập](review/hud/practice.png) · [Chọn hệ](review/hud/elements.png) · [Bộ chiêu và mã](CHIEU_CHOT.md) · [Bảng cử chỉ](BANG_CU_CHI.md) · [Phiếu chọn mẫu cá nhân](CHON_CU_CHI.md) · [Quyết định](QUYET_DINH.md) · [Tiến độ](TIEN_DO.md)

## Thử nhanh với webcam

1. Chạy CHAY_GAME.bat, nhấn G ở menu để bật tay hoặc chạy CHAY_GAME_CU_CHI.bat. Dùng H trong trận hoặc phòng tập để ẩn hoặc hiện hình camera. Ẩn hình vẫn điều khiển được bằng tay. F7 đổi hiệu ứng tay. F8 giảm rung và chớp. Game lưu hai lựa chọn trong settings.json.
2. Nắm tay nghỉ, lướt sang ngang rồi đưa tay về tâm. Giơ trỏ 0,24 giây, nắm 0,12 giây, giơ trỏ lại trong ba giây để chốt. Xòe một giây để quay lại. Khi đọc truyện, mỗi lần giơ trỏ chỉ tiến một trang. Giữ Esc một giây để bỏ qua.
3. Tại màn chọn hệ, nhấn P vào phòng thử. Thử Q/E/R, X/Y và năm ô sau. Tab đổi Hành trình và Dự bị. F2 mở kho cũ. Nhấn Esc để trở về màn chọn. Phòng tập cho thử Gọi Hồn ngay cả khi chưa tích hồn trong chiến dịch.
4. Trong trận, nắm trái ít nhất 0,12 giây và kéo quá 4,5% chiều ngang để đi. Đứng yên, hạ tay trái, thử gọi hồn bằng hai ngón phải. Để vẽ, xòe trái và giơ trỏ phải 0,20 giây, vẽ bằng đầu trỏ phải rồi giơ cái trái 0,15 giây để chốt. Thử W, V và V ngược.
5. Thử các cặp B/N/Z trong phòng tập. Giơ hai ngón bên trái trước, thêm một, hai hoặc ba ngón bên phải trong 0,30 giây. Hạ bên phải 0,20 giây trước lần kế. Trái/phải theo ảnh đã lật gương. Sau khi đổi hệ, kiểm tra các động tác vẫn gọi cùng vị trí.
6. Đến thương nhân, giơ trỏ trái 0,70 giây. Mua thử một món rồi giữ trỏ để kiểm tra chỉ trừ tiền một lần. Ghi mẫu hay nhầm vào phiếu. Có thể đổi đầu vào của các ô hệ trong [gesture-bindings.json](gesture-bindings.json) rồi khởi động lại.

**Chờ người dùng thử** webcam thật, âm thanh loa, cảm giác va chạm khi nhiều quái đứng sát nhau và độ ổn định 60 FPS khi bật camera. Dữ liệu tay thử nghiệm gồm tọa độ nhân tạo đi qua bộ nhận diện. Ảnh trên dùng trạng thái hiển thị mô phỏng.

## Chạy trọn chiến dịch

Cả hai lượt đi từ menu, đọc truyện, đổi hệ sau mỗi màn, đánh bốn trùm, mua một bình máu ở mỗi shop, xem kết và về lại menu. Mỗi lượt khởi đầu 0 xu, kết thúc cấp 8 với 322 xu. Không có ngoại lệ trong hai lượt. Thời gian là giây trong mô phỏng.

| Đầu vào | Toàn lượt | Trùm 1 | Trùm 2 | Trùm 3 | Trùm 4 |
|---|---:|---:|---:|---:|---:|
| Chuột | 228,1 | 15,20 | 13,20 | 12,30 | 8,90 |
| Tay mô phỏng | 458,0 | 14,60 | 17,05 | 17,45 | 9,90 |

Thời gian đánh trùm tính từ đòn trúng đầu. Hai lượt lần lượt chọn Hỏa, Băng, Lôi, Thủy và thu 152, 178, 232, 260 xu. Bốn hệ còn lại đã thử theo từng ô. [Báo cáo cân bằng](CAN_BANG.md) ghi 57.600 lượt mỗi cấu hình, chênh tối đa 5,5 điểm phần trăm giữa hệ theo chiến lược, mức tăng cao nhất 19,5 điểm cho bộ đồ. Đợt VFX giữ nguyên các hệ số đã đo.

## So sánh hình ảnh và hiệu năng

Đã làm rõ hình chính và nhịp va chạm của 64 chiêu riêng, thêm mặt nạ linh hồn và dải kiếm cho hai chiêu chung. Các chiêu Dự bị giữ thiết kế thư viện và hưởng phần phản hồi va chạm dùng chung. Khung hình giữ 60–90 ms tùy đòn. Tùy chọn giảm hiệu ứng bỏ phần giữ hình này. [Chẩn đoán đồ họa](VFX_CHAN_DOAN.md) có phân tích độ phủ, alpha và cách phóng hình.

| Hệ và bảng tổng | Dải 8 khung | Cặp ảnh cửa sổ | FPS xử lý | p95 (ms) |
|---|---:|---:|---:|---:|
| [Hỏa](review/vfx/hoa/lan2/TONG_HOP.png) | 34 | 15 | 323,65 | 6,49 |
| [Băng](review/vfx/bang/TONG_HOP.png) | 31 | 11 | 290,82 | 7,36 |
| [Lôi](review/vfx/loi/TONG_HOP.png) | 33 | 13 | 204,87 | 8,39 |
| [Thủy](review/vfx/thuy/TONG_HOP.png) | 32 | 15 | 239,71 | 8,08 |
| [Phong](review/vfx/phong/TONG_HOP.png) | 29 | 12 | 177,13 | 9,48 |
| [Thổ](review/vfx/tho/TONG_HOP.png) | 31 | 14 | 324,39 | 6,11 |
| [Quang](review/vfx/quang/TONG_HOP.png) | 32 | 13 | 301,95 | 5,95 |
| [Ám](review/vfx/am/TONG_HOP.png) | 35 | 19 | 344,42 | 5,59 |

Mỗi hệ có 440 mẫu trong SDL giả lập ở 960 × 540 với 24 mục tiêu, mỗi mẫu cập nhật hai bước 1/120 giây và dựng một khung. p95 là thời gian mà 95% mẫu không vượt quá. Game giới hạn 60 FPS. Số trên đo khả năng xử lý khi không phải chờ màn hình thật. Phép đo lấy bốn chiêu mẫu trong thư viện mỗi hệ, chưa đại diện cho mọi cấu hình máy hay cho trận bật webcam.

- 112 cặp ảnh toàn cửa sổ gồm 80 vị trí đang dùng và 32 chiêu Dự bị. Công cụ [window_review.py](tools/window_review.py) dựng lại bản trước từ 6fc6f7a, lấy cùng mốc ở bản sau. Máu bia, tiến độ từng lần trúng và hồi chiêu khớp ở cả 112 lượt.
- 257 dải ảnh đối chiếu ở vùng giao tranh do [school_review.py](tools/school_review.py) xuất, có phép thư viện lặp giữa các hệ. Hàng trên là bản trước, hàng dưới là bản sau. Các dải X/Y lưu riêng theo mỗi bản trong thư mục window. Ảnh đã kiểm tra bằng mắt theo mẫu, chưa đo tự động tỉ lệ chiều cao trên từng khung của mọi chiêu.
- Toàn bộ 186 tệp Python được theo dõi biên dịch thành công. Trong 268 bài, 267 đạt ở lần chạy chung. Một bài giao diện Tk cần thư viện Windows nên được chạy lại riêng cùng nhóm 8 bài phòng tập, cả 8 đạt. [Kịch bản chuột và tay](tools/play_pointer.py) dùng lưu tạm.
- Không sửa, khôi phục hay ghi đè save.json trong đợt này. SHA-256 đầu và cuối cùng bằng 63542D2F8F8D3567196487157CDD6116E400B08622875157EF0213D4CC63E06B.

## Phân việc

| Vai | Kết quả và mốc Git |
|---|---|
| Bộ chiêu | Chuẩn hóa bộ 3+2, thêm trang Dự bị và Kho. f6fe332, 2863747, 5310611 |
| Chẩn đoán và lõi | Chẩn đoán và phản hồi va chạm 4b64ff1, 6864473, 4dce83b |
| Hỏa | Bùng lửa và hình phượng 36d8837. Nhóm Rebalance nhận phần chung X/Y tại 96c7a78 |
| Băng | Kết tinh và vỡ mảnh 863b40d |
| Lôi | Xung điện ngắt nhịp 86e2f98 |
| Thủy | Sóng cuộn và linh thú nước f33a2e4 |
| Phong | Lá và quỹ đạo xoáy 369dacc |
| Thổ | Trọng lượng và đá văng 5f5fbba |
| Quang | Tia sáng, gương và cân 7e42dee |
| Ám | Hút vào và hình bóng riêng aef4b1a, 0a8eea9 |
| Catalog | Khảo sát, cấu hình và nhắc cử chỉ 48a12d9, 8e773bf. Công cụ dải khung 6a6be83 |
| Render | Phát lại menu và chiến đấu bằng chuột và tay b5a461c |
| Điều phối | Ghép HUD 89bdca5, c903a2a, lưu F8 3cafaa1, đối chiếu cửa sổ d97717d, xuất ảnh 160fbe5 |

Tối đa ba agent cùng chạy ngoài điều phối. Nhóm chia lượt theo tệp riêng và giữ các mốc Git độc lập cho từng hệ. Các thay đổi dở ở bộ chiêu, hình ảnh và cân bằng đã có kết quả kiểm tra tương ứng.

## Bảng 80 ô và ảnh đối chiếu

### Hỏa

| Phím | Chiêu | Cấp | Cử chỉ | Ảnh | Dải 8 khung |
|---|---|---:|---|---|---|
| Q | Quạ Tàn Tro | 1 | Trỏ phải hoặc vẽ Z | [Trước](review/vfx/hoa/lan2/window/FIRE_01_before.png) · [Sau](review/vfx/hoa/lan2/window/FIRE_01_after.png) | [So sánh](review/vfx/hoa/lan2/FIRE_01.png) |
| E | Pháo Hạt Than | 1 | 3 ngón phải hoặc vẽ O | [Trước](review/vfx/hoa/lan2/window/FIRE_05_before.png) · [Sau](review/vfx/hoa/lan2/window/FIRE_05_after.png) | [So sánh](review/vfx/hoa/lan2/FIRE_05.png) |
| R | Niết Bàn Vũ | 1 | 4 ngón phải | [Trước](review/vfx/hoa/lan2/window/FIRE_08_before.png) · [Sau](review/vfx/hoa/lan2/window/FIRE_08_after.png) | [So sánh](review/vfx/hoa/lan2/FIRE_08.png) |
| X | Gọi Hồn | 1 | 2 ngón phải · 0,30 s | [Trước](review/vfx/hoa/lan2/window/SOUL_before.png) · [Sau](review/vfx/hoa/lan2/window/SOUL_after.png) | [Trước](review/vfx/hoa/lan2/window/SOUL_8_before.png) · [Sau](review/vfx/hoa/lan2/window/SOUL_8_after.png) |
| Y | Vạn Kiếm | 1 | Vẽ W | [Trước](review/vfx/hoa/lan2/window/SWORDS_before.png) · [Sau](review/vfx/hoa/lan2/window/SWORDS_after.png) | [Trước](review/vfx/hoa/lan2/window/SWORDS_8_before.png) · [Sau](review/vfx/hoa/lan2/window/SWORDS_8_after.png) |
| T | Long Du Xích Diệm | 2 | Vẽ V | [Trước](review/vfx/hoa/lan2/window/FIRE_09_before.png) · [Sau](review/vfx/hoa/lan2/window/FIRE_09_after.png) | [So sánh](review/vfx/hoa/lan2/FIRE_09.png) |
| C | Tâm Nổ Đỏ | 3 | Vẽ V ngược | [Trước](review/vfx/hoa/lan2/window/FIRE_07_before.png) · [Sau](review/vfx/hoa/lan2/window/FIRE_07_after.png) | [So sánh](review/vfx/hoa/lan2/FIRE_07.png) |
| B | Mặt Trời Non | 4 | 2 trái + 1 phải | [Trước](review/vfx/hoa/lan2/window/FIRE_16_before.png) · [Sau](review/vfx/hoa/lan2/window/FIRE_16_after.png) | [So sánh](review/vfx/hoa/lan2/FIRE_16.png) |
| N | Dây Than Sống | 5 | 2 trái + 2 phải | [Trước](review/vfx/hoa/lan2/window/FIRE_14_before.png) · [Sau](review/vfx/hoa/lan2/window/FIRE_14_after.png) | [So sánh](review/vfx/hoa/lan2/FIRE_14.png) |
| Z | Trận Mưa Xỉ | 7 | 2 trái + 3 phải | [Trước](review/vfx/hoa/lan2/window/FIRE_13_before.png) · [Sau](review/vfx/hoa/lan2/window/FIRE_13_after.png) | [So sánh](review/vfx/hoa/lan2/FIRE_13.png) |

[Ảnh cả bộ và Dự bị](review/vfx/hoa/lan2/window/)

### Băng

| Phím | Chiêu | Cấp | Cử chỉ | Ảnh | Dải 8 khung |
|---|---|---:|---|---|---|
| Q | Tâm Tuyết Kết | 1 | Trỏ phải hoặc vẽ Z | [Trước](review/vfx/bang/window/ICE_01_before.png) · [Sau](review/vfx/bang/window/ICE_01_after.png) | [So sánh](review/vfx/bang/ICE_01.png) |
| E | Sen Nở Mùa Đông | 1 | 3 ngón phải hoặc vẽ O | [Trước](review/vfx/bang/window/ICE_06_before.png) · [Sau](review/vfx/bang/window/ICE_06_after.png) | [So sánh](review/vfx/bang/ICE_06.png) |
| R | Sói Gọi Mùa Đông | 1 | 4 ngón phải | [Trước](review/vfx/bang/window/ICE_08_before.png) · [Sau](review/vfx/bang/window/ICE_08_after.png) | [So sánh](review/vfx/bang/ICE_08.png) |
| X | Gọi Hồn | 1 | 2 ngón phải · 0,30 s | [Trước](review/vfx/bang/window/SOUL_before.png) · [Sau](review/vfx/bang/window/SOUL_after.png) | [Trước](review/vfx/bang/window/SOUL_8_before.png) · [Sau](review/vfx/bang/window/SOUL_8_after.png) |
| Y | Vạn Kiếm | 1 | Vẽ W | [Trước](review/vfx/bang/window/SWORDS_before.png) · [Sau](review/vfx/bang/window/SWORDS_after.png) | [Trước](review/vfx/bang/window/SWORDS_8_before.png) · [Sau](review/vfx/bang/window/SWORDS_8_after.png) |
| T | Tuyết Đổ Đèo Cao | 2 | Vẽ V | [Trước](review/vfx/bang/window/ICE_10_before.png) · [Sau](review/vfx/bang/window/ICE_10_after.png) | [So sánh](review/vfx/bang/ICE_10.png) |
| C | Đinh Băng Bắc Cực | 3 | Vẽ V ngược | [Trước](review/vfx/bang/window/ICE_13_before.png) · [Sau](review/vfx/bang/window/ICE_13_after.png) | [So sánh](review/vfx/bang/ICE_13.png) |
| B | Tuyết Sáu Cánh | 4 | 2 trái + 1 phải | [Trước](review/vfx/bang/window/ICE_16_before.png) · [Sau](review/vfx/bang/window/ICE_16_after.png) | [So sánh](review/vfx/bang/ICE_16.png) |
| N | Rìu Phá Núi | 5 | 2 trái + 2 phải | [Trước](review/vfx/bang/window/ICE_19_before.png) · [Sau](review/vfx/bang/window/ICE_19_after.png) | [So sánh](review/vfx/bang/ICE_19.png) |
| Z | Mặt Hồ Đóng Băng | 7 | 2 trái + 3 phải | [Trước](review/vfx/bang/window/ICE_23_before.png) · [Sau](review/vfx/bang/window/ICE_23_after.png) | [So sánh](review/vfx/bang/ICE_23.png) |

[Ảnh cả bộ và Dự bị](review/vfx/bang/window/)

### Lôi

| Phím | Chiêu | Cấp | Cử chỉ | Ảnh | Dải 8 khung |
|---|---|---:|---|---|---|
| Q | Chớp Bậc Thang | 1 | Trỏ phải hoặc vẽ Z | [Trước](review/vfx/loi/window/STORM_01_before.png) · [Sau](review/vfx/loi/window/STORM_01_after.png) | [So sánh](review/vfx/loi/STORM_01.png) |
| E | Sét Đánh Ngược | 1 | 3 ngón phải hoặc vẽ O | [Trước](review/vfx/loi/window/STORM_02_before.png) · [Sau](review/vfx/loi/window/STORM_02_after.png) | [So sánh](review/vfx/loi/STORM_02.png) |
| R | Mạng Dẫn Sét | 1 | 4 ngón phải | [Trước](review/vfx/loi/window/STORM_03_before.png) · [Sau](review/vfx/loi/window/STORM_03_after.png) | [So sánh](review/vfx/loi/STORM_03.png) |
| X | Gọi Hồn | 1 | 2 ngón phải · 0,30 s | [Trước](review/vfx/loi/window/SOUL_before.png) · [Sau](review/vfx/loi/window/SOUL_after.png) | [Trước](review/vfx/loi/window/SOUL_8_before.png) · [Sau](review/vfx/loi/window/SOUL_8_after.png) |
| Y | Vạn Kiếm | 1 | Vẽ W | [Trước](review/vfx/loi/window/SWORDS_before.png) · [Sau](review/vfx/loi/window/SWORDS_after.png) | [Trước](review/vfx/loi/window/SWORDS_8_before.png) · [Sau](review/vfx/loi/window/SWORDS_8_after.png) |
| T | Bản Án Trời | 2 | Vẽ V | [Trước](review/vfx/loi/window/STORM_04_before.png) · [Sau](review/vfx/loi/window/STORM_04_after.png) | [So sánh](review/vfx/loi/STORM_04.png) |
| C | Hổ Xé Tầng Mây | 3 | Vẽ V ngược | [Trước](review/vfx/loi/window/STORM_08_before.png) · [Sau](review/vfx/loi/window/STORM_08_after.png) | [So sánh](review/vfx/loi/STORM_08.png) |
| B | Thiên Lôi Đứt Mạch | 4 | 2 trái + 1 phải | [Trước](review/vfx/loi/window/STORM_10_before.png) · [Sau](review/vfx/loi/window/STORM_10_after.png) | [So sánh](review/vfx/loi/STORM_10.png) |
| N | Mắt Bão Tích Điện | 5 | 2 trái + 2 phải | [Trước](review/vfx/loi/window/STORM_13_before.png) · [Sau](review/vfx/loi/window/STORM_13_after.png) | [So sánh](review/vfx/loi/STORM_13.png) |
| Z | Trống Mây Đen | 7 | 2 trái + 3 phải | [Trước](review/vfx/loi/window/STORM_16_before.png) · [Sau](review/vfx/loi/window/STORM_16_after.png) | [So sánh](review/vfx/loi/STORM_16.png) |

[Ảnh cả bộ và Dự bị](review/vfx/loi/window/)

### Thủy

| Phím | Chiêu | Cấp | Cử chỉ | Ảnh | Dải 8 khung |
|---|---|---:|---|---|---|
| Q | Cá Bay Vượt Thác | 1 | Trỏ phải hoặc vẽ Z | [Trước](review/vfx/thuy/window/WATER_01_before.png) · [Sau](review/vfx/thuy/window/WATER_01_after.png) | [So sánh](review/vfx/thuy/WATER_01.png) |
| E | Bánh Xe Nước | 1 | 3 ngón phải hoặc vẽ O | [Trước](review/vfx/thuy/window/WATER_02_before.png) · [Sau](review/vfx/thuy/window/WATER_02_after.png) | [So sánh](review/vfx/thuy/WATER_02.png) |
| R | Ngục Bong Bóng | 1 | 4 ngón phải | [Trước](review/vfx/thuy/window/WATER_05_before.png) · [Sau](review/vfx/thuy/window/WATER_05_after.png) | [So sánh](review/vfx/thuy/WATER_05.png) |
| X | Gọi Hồn | 1 | 2 ngón phải · 0,30 s | [Trước](review/vfx/thuy/window/SOUL_before.png) · [Sau](review/vfx/thuy/window/SOUL_after.png) | [Trước](review/vfx/thuy/window/SOUL_8_before.png) · [Sau](review/vfx/thuy/window/SOUL_8_after.png) |
| Y | Vạn Kiếm | 1 | Vẽ W | [Trước](review/vfx/thuy/window/SWORDS_before.png) · [Sau](review/vfx/thuy/window/SWORDS_after.png) | [Trước](review/vfx/thuy/window/SWORDS_8_before.png) · [Sau](review/vfx/thuy/window/SWORDS_8_after.png) |
| T | Sóng Vỗ Bờ | 2 | Vẽ V | [Trước](review/vfx/thuy/window/WATER_07_before.png) · [Sau](review/vfx/thuy/window/WATER_07_after.png) | [So sánh](review/vfx/thuy/WATER_07.png) |
| C | Kình Ngư Lật Biển | 3 | Vẽ V ngược | [Trước](review/vfx/thuy/window/WATER_08_before.png) · [Sau](review/vfx/thuy/window/WATER_08_after.png) | [So sánh](review/vfx/thuy/WATER_08.png) |
| B | Ngọc Trai Nảy Sóng | 4 | 2 trái + 1 phải | [Trước](review/vfx/thuy/window/WATER_13_before.png) · [Sau](review/vfx/thuy/window/WATER_13_after.png) | [So sánh](review/vfx/thuy/WATER_13.png) |
| N | Tiếng Vọng Đáy Hồ | 5 | 2 trái + 2 phải | [Trước](review/vfx/thuy/window/WATER_16_before.png) · [Sau](review/vfx/thuy/window/WATER_16_after.png) | [So sánh](review/vfx/thuy/WATER_16.png) |
| Z | Thuồng Luồng Ba Đầu | 7 | 2 trái + 3 phải | [Trước](review/vfx/thuy/window/WATER_18_before.png) · [Sau](review/vfx/thuy/window/WATER_18_after.png) | [So sánh](review/vfx/thuy/WATER_18.png) |

[Ảnh cả bộ và Dự bị](review/vfx/thuy/window/)

### Phong

| Phím | Chiêu | Cấp | Cử chỉ | Ảnh | Dải 8 khung |
|---|---|---:|---|---|---|
| Q | Lá Lượn Lưng Trời | 1 | Trỏ phải hoặc vẽ Z | [Trước](review/vfx/phong/window/WIND_01_before.png) · [Sau](review/vfx/phong/window/WIND_01_after.png) | [So sánh](review/vfx/phong/WIND_01.png) |
| E | Ưng Bắt Mây | 1 | 3 ngón phải hoặc vẽ O | [Trước](review/vfx/phong/window/WIND_08_before.png) · [Sau](review/vfx/phong/window/WIND_08_after.png) | [So sánh](review/vfx/phong/WIND_08.png) |
| R | Vòi Rồng Hút Lá | 1 | 4 ngón phải | [Trước](review/vfx/phong/window/WIND_10_before.png) · [Sau](review/vfx/phong/window/WIND_10_after.png) | [So sánh](review/vfx/phong/WIND_10.png) |
| X | Gọi Hồn | 1 | 2 ngón phải · 0,30 s | [Trước](review/vfx/phong/window/SOUL_before.png) · [Sau](review/vfx/phong/window/SOUL_after.png) | [Trước](review/vfx/phong/window/SOUL_8_before.png) · [Sau](review/vfx/phong/window/SOUL_8_after.png) |
| Y | Vạn Kiếm | 1 | Vẽ W | [Trước](review/vfx/phong/window/SWORDS_before.png) · [Sau](review/vfx/phong/window/SWORDS_after.png) | [Trước](review/vfx/phong/window/SWORDS_8_before.png) · [Sau](review/vfx/phong/window/SWORDS_8_after.png) |
| T | Lưỡi Cắt Xé Mây | 2 | Vẽ V | [Trước](review/vfx/phong/window/WIND_12_before.png) · [Sau](review/vfx/phong/window/WIND_12_after.png) | [So sánh](review/vfx/phong/WIND_12.png) |
| C | Lông Vũ Vút Bay | 3 | Vẽ V ngược | [Trước](review/vfx/phong/window/WIND_18_before.png) · [Sau](review/vfx/phong/window/WIND_18_after.png) | [So sánh](review/vfx/phong/WIND_18.png) |
| B | Quạt Chuối Thần | 4 | 2 trái + 1 phải | [Trước](review/vfx/phong/window/WIND_19_before.png) · [Sau](review/vfx/phong/window/WIND_19_after.png) | [So sánh](review/vfx/phong/WIND_19.png) |
| N | Rừng Lá Cuối Thu | 5 | 2 trái + 2 phải | [Trước](review/vfx/phong/window/WIND_21_before.png) · [Sau](review/vfx/phong/window/WIND_21_after.png) | [So sánh](review/vfx/phong/WIND_21.png) |
| Z | Hạt Bay Trong Gió | 7 | 2 trái + 3 phải | [Trước](review/vfx/phong/window/WIND_22_before.png) · [Sau](review/vfx/phong/window/WIND_22_after.png) | [So sánh](review/vfx/phong/WIND_22.png) |

[Ảnh cả bộ và Dự bị](review/vfx/phong/window/)

### Thổ

| Phím | Chiêu | Cấp | Cử chỉ | Ảnh | Dải 8 khung |
|---|---|---:|---|---|---|
| Q | Đá Lở Sườn Dốc | 1 | Trỏ phải hoặc vẽ Z | [Trước](review/vfx/tho/window/EARTH_01_before.png) · [Sau](review/vfx/tho/window/EARTH_01_after.png) | [So sánh](review/vfx/tho/EARTH_01.png) |
| E | Nắm Đấm Đất Đỏ | 1 | 3 ngón phải hoặc vẽ O | [Trước](review/vfx/tho/window/EARTH_02_before.png) · [Sau](review/vfx/tho/window/EARTH_02_after.png) | [So sánh](review/vfx/tho/EARTH_02.png) |
| R | Răng Núi Trồi | 1 | 4 ngón phải | [Trước](review/vfx/tho/window/EARTH_03_before.png) · [Sau](review/vfx/tho/window/EARTH_03_after.png) | [So sánh](review/vfx/tho/EARTH_03.png) |
| X | Gọi Hồn | 1 | 2 ngón phải · 0,30 s | [Trước](review/vfx/tho/window/SOUL_before.png) · [Sau](review/vfx/tho/window/SOUL_after.png) | [Trước](review/vfx/tho/window/SOUL_8_before.png) · [Sau](review/vfx/tho/window/SOUL_8_after.png) |
| Y | Vạn Kiếm | 1 | Vẽ W | [Trước](review/vfx/tho/window/SWORDS_before.png) · [Sau](review/vfx/tho/window/SWORDS_after.png) | [Trước](review/vfx/tho/window/SWORDS_8_before.png) · [Sau](review/vfx/tho/window/SWORDS_8_after.png) |
| T | Núi Đè | 2 | Vẽ V | [Trước](review/vfx/tho/window/EARTH_04_before.png) · [Sau](review/vfx/tho/window/EARTH_04_after.png) | [So sánh](review/vfx/tho/EARTH_04.png) |
| C | Tê Giác Phá Thành | 3 | Vẽ V ngược | [Trước](review/vfx/tho/window/EARTH_08_before.png) · [Sau](review/vfx/tho/window/EARTH_08_after.png) | [So sánh](review/vfx/tho/EARTH_08.png) |
| B | Hẻm Núi Khép | 4 | 2 trái + 1 phải | [Trước](review/vfx/tho/window/EARTH_14_before.png) · [Sau](review/vfx/tho/window/EARTH_14_after.png) | [So sánh](review/vfx/tho/EARTH_14.png) |
| N | Dư Chấn Lòng Đất | 5 | 2 trái + 2 phải | [Trước](review/vfx/tho/window/EARTH_16_before.png) · [Sau](review/vfx/tho/window/EARTH_16_after.png) | [So sánh](review/vfx/tho/EARTH_16.png) |
| Z | Bước Chân Khổng Lồ | 7 | 2 trái + 3 phải | [Trước](review/vfx/tho/window/EARTH_19_before.png) · [Sau](review/vfx/tho/window/EARTH_19_after.png) | [So sánh](review/vfx/tho/EARTH_19.png) |

[Ảnh cả bộ và Dự bị](review/vfx/tho/window/)

### Quang

| Phím | Chiêu | Cấp | Cử chỉ | Ảnh | Dải 8 khung |
|---|---|---:|---|---|---|
| Q | Mũi Giáo Bình Minh | 1 | Trỏ phải hoặc vẽ Z | [Trước](review/vfx/quang/window/LIGHT_01_before.png) · [Sau](review/vfx/quang/window/LIGHT_01_after.png) | [So sánh](review/vfx/quang/LIGHT_01.png) |
| E | Đôi Cánh Rạng Đông | 1 | 3 ngón phải hoặc vẽ O | [Trước](review/vfx/quang/window/LIGHT_02_before.png) · [Sau](review/vfx/quang/window/LIGHT_02_after.png) | [So sánh](review/vfx/quang/LIGHT_02.png) |
| R | Bướm Mặt Trời | 1 | 4 ngón phải | [Trước](review/vfx/quang/window/LIGHT_05_before.png) · [Sau](review/vfx/quang/window/LIGHT_05_after.png) | [So sánh](review/vfx/quang/LIGHT_05.png) |
| X | Gọi Hồn | 1 | 2 ngón phải · 0,30 s | [Trước](review/vfx/quang/window/SOUL_before.png) · [Sau](review/vfx/quang/window/SOUL_after.png) | [Trước](review/vfx/quang/window/SOUL_8_before.png) · [Sau](review/vfx/quang/window/SOUL_8_after.png) |
| Y | Vạn Kiếm | 1 | Vẽ W | [Trước](review/vfx/quang/window/SWORDS_before.png) · [Sau](review/vfx/quang/window/SWORDS_after.png) | [Trước](review/vfx/quang/window/SWORDS_8_before.png) · [Sau](review/vfx/quang/window/SWORDS_8_after.png) |
| T | Dấu Thập Vàng | 2 | Vẽ V | [Trước](review/vfx/quang/window/LIGHT_07_before.png) · [Sau](review/vfx/quang/window/LIGHT_07_after.png) | [So sánh](review/vfx/quang/LIGHT_07.png) |
| C | Hươu Gõ Cửa Trời | 3 | Vẽ V ngược | [Trước](review/vfx/quang/window/LIGHT_08_before.png) · [Sau](review/vfx/quang/window/LIGHT_08_after.png) | [So sánh](review/vfx/quang/LIGHT_08.png) |
| B | Gương Soi Tâm | 4 | 2 trái + 1 phải | [Trước](review/vfx/quang/window/LIGHT_15_before.png) · [Sau](review/vfx/quang/window/LIGHT_15_after.png) | [So sánh](review/vfx/quang/LIGHT_15.png) |
| N | Thiên Sứ Hạ Phàm | 5 | 2 trái + 2 phải | [Trước](review/vfx/quang/window/LIGHT_18_before.png) · [Sau](review/vfx/quang/window/LIGHT_18_after.png) | [So sánh](review/vfx/quang/LIGHT_18.png) |
| Z | Cân Công Lý | 7 | 2 trái + 3 phải | [Trước](review/vfx/quang/window/LIGHT_19_before.png) · [Sau](review/vfx/quang/window/LIGHT_19_after.png) | [So sánh](review/vfx/quang/LIGHT_19.png) |

[Ảnh cả bộ và Dự bị](review/vfx/quang/window/)

### Ám

| Phím | Chiêu | Cấp | Cử chỉ | Ảnh | Dải 8 khung |
|---|---|---:|---|---|---|
| Q | Bàn Tay Mồ Sâu | 1 | Trỏ phải hoặc vẽ Z | [Trước](review/vfx/am/window/DARK_02_before.png) · [Sau](review/vfx/am/window/DARK_02_after.png) | [So sánh](review/vfx/am/DARK_02.png) |
| E | Vết Rách Màn Đêm | 1 | 3 ngón phải hoặc vẽ O | [Trước](review/vfx/am/window/DARK_03_before.png) · [Sau](review/vfx/am/window/DARK_03_after.png) | [So sánh](review/vfx/am/DARK_03.png) |
| R | Mặt Trời Tắt | 1 | 4 ngón phải | [Trước](review/vfx/am/window/DARK_04_before.png) · [Sau](review/vfx/am/window/DARK_04_after.png) | [So sánh](review/vfx/am/DARK_04.png) |
| X | Gọi Hồn | 1 | 2 ngón phải · 0,30 s | [Trước](review/vfx/am/window/SOUL_before.png) · [Sau](review/vfx/am/window/SOUL_after.png) | [Trước](review/vfx/am/window/SOUL_8_before.png) · [Sau](review/vfx/am/window/SOUL_8_after.png) |
| Y | Vạn Kiếm | 1 | Vẽ W | [Trước](review/vfx/am/window/SWORDS_before.png) · [Sau](review/vfx/am/window/SWORDS_after.png) | [Trước](review/vfx/am/window/SWORDS_8_before.png) · [Sau](review/vfx/am/window/SWORDS_8_after.png) |
| T | Dơi Đói | 2 | Vẽ V | [Trước](review/vfx/am/window/DARK_05_before.png) · [Sau](review/vfx/am/window/DARK_05_after.png) | [So sánh](review/vfx/am/DARK_05.png) |
| C | Quạ Báo Tử | 3 | Vẽ V ngược | [Trước](review/vfx/am/window/DARK_08_before.png) · [Sau](review/vfx/am/window/DARK_08_after.png) | [So sánh](review/vfx/am/DARK_08.png) |
| B | Cổng Bên Kia | 4 | 2 trái + 1 phải | [Trước](review/vfx/am/window/DARK_09_before.png) · [Sau](review/vfx/am/window/DARK_09_after.png) | [So sánh](review/vfx/am/DARK_09.png) |
| N | Đồng Tử Vực Sâu | 5 | 2 trái + 2 phải | [Trước](review/vfx/am/window/DARK_10_before.png) · [Sau](review/vfx/am/window/DARK_10_after.png) | [So sánh](review/vfx/am/DARK_10.png) |
| Z | Đàn Dơi Rời Hang | 7 | 2 trái + 3 phải | [Trước](review/vfx/am/window/DARK_12_before.png) · [Sau](review/vfx/am/window/DARK_12_after.png) | [So sánh](review/vfx/am/DARK_12.png) |

[Ảnh cả bộ và Dự bị](review/vfx/am/window/)
