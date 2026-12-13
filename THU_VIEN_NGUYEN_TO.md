# Thư viện 216 biến thể nguyên tố

Phòng **Chung** có [49 chiêu trên sáu trang](DANH_SACH_VFX_CHIEU.md), trong đó 16 chiêu ở trang 05–06. Gọi Hồn xuất hiện trên nhiều trang và chỉ được tính một lần. [Tám phòng nguyên tố](THU_VIEN_NGUYEN_TO.md) có 216 biến thể từ 27 dạng chiêu chung. Mỗi hệ có ba trang, lần lượt là Tốc kích, Khống chế và Tuyệt kỹ.

1. Nhấn **P** ở menu để vào phòng **Chung**. Dùng **[** và **]** để lùi hoặc tiến một phòng, hoặc nhấp vào tên phòng. Đổi phòng sẽ đặt lại sân tập và mở trang đầu của phòng đó.
2. Nhấn **Tab** để đổi trang trong phòng hiện tại. Thử từng ô từ trái sang phải bằng **1–9** hoặc phím chữ tương ứng. Mỗi cặp dưới đây chỉ cùng một ô, chỉ cần bấm một phím.

   **1–Q / 2–E / 3–R / 4–T / 5–Y / 6–C / 7–X / 8–B / 9–N**

3. Rê chuột lên ô để xem tên, mô tả, nhịp trúng và từ khóa. Nhấp vào ô để tung chiêu. **F** bật hoặc tắt quái tấn công, **Backspace** đặt lại sân và **Esc** rời phòng.

**Tổ hợp tùy chọn.** Chỉ trang **06 · Hợp thể** của phòng **Chung** nhận tổ hợp. **1+2** gọi Vân Long (Steam Dragon) và **3+4** gọi Đại Phá Lăng Kính (Prism Catastrophe). Nhấn phím thứ hai trong 90 ms khi vẫn giữ phím thứ nhất. Cả hai chiêu đều có ô đơn trên trang này. Trong tám phòng nguyên tố, mọi chiêu đều dùng phím đơn.

## Chọn phòng và xem ảnh

Mỗi liên kết mở ảnh chín ô trên một trang. Số 07–30 là số thứ tự ảnh trong bộ sưu tập. Trong game, chọn đúng phòng rồi nhấn Tab để chuyển giữa ba trang.

| Phòng | Tác động | Tốc kích | Khống chế | Tuyệt kỹ |
|---|---|---|---|---|
| Hỏa / Fire | Nổ hất văng | [Ảnh 07](review/skills-07-fire-1.png) | [Ảnh 08](review/skills-08-fire-2.png) | [Ảnh 09](review/skills-09-fire-3.png) |
| Băng / Ice | Đóng băng | [Ảnh 10](review/skills-10-ice-1.png) | [Ảnh 11](review/skills-11-ice-2.png) | [Ảnh 12](review/skills-12-ice-3.png) |
| Lôi / Lightning | Giật tê | [Ảnh 13](review/skills-13-storm-1.png) | [Ảnh 14](review/skills-14-storm-2.png) | [Ảnh 15](review/skills-15-storm-3.png) |
| Thủy / Water | Đẩy theo dòng | [Ảnh 16](review/skills-16-water-1.png) | [Ảnh 17](review/skills-17-water-2.png) | [Ảnh 18](review/skills-18-water-3.png) |
| Phong / Wind | Cuốn vào tâm | [Ảnh 19](review/skills-19-wind-1.png) | [Ảnh 20](review/skills-20-wind-2.png) | [Ảnh 21](review/skills-21-wind-3.png) |
| Thổ / Earth | Làm choáng | [Ảnh 22](review/skills-22-earth-1.png) | [Ảnh 23](review/skills-23-earth-2.png) | [Ảnh 24](review/skills-24-earth-3.png) |
| Quang / Radiant | Phá giáp | [Ảnh 25](review/skills-25-light-1.png) | [Ảnh 26](review/skills-26-light-2.png) | [Ảnh 27](review/skills-27-light-3.png) |
| Ám / Shadow | Hút rồi khóa | [Ảnh 28](review/skills-28-dark-1.png) | [Ảnh 29](review/skills-29-dark-2.png) | [Ảnh 30](review/skills-30-dark-3.png) |

## Đọc nhịp và thay âm thanh

Các mốc tính bằng giây từ lúc bắt đầu tung chiêu. **Trúng** liệt kê lần lượt từng nhịp sát thương. **Hết** là lúc phần hình kết thúc. Với chiêu nhiều nhịp, tiếng trúng phát ở các nhịp trước và tiếng kết phát ở nhịp cuối. Chiêu một nhịp chỉ dùng tiếng mở và tiếng kết.

Cột âm ghi tên tệp trong `assets/audio/`, lược bỏ đuôi `.wav`. Dấu “—” là phần không phát. Tám hệ dùng chung ngân hàng 72 tệp. Thay một tệp sẽ đổi âm của mọi biến thể dùng tên đó. Có thể tìm nhanh tên tệp hoặc tên tiếng Anh bằng **Ctrl+F**.

## 07 · HỎA  /  Tốc kích

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Hỏa Xuyên — **Fire Lance** | Lao thẳng xuyên tâm · nổ hất văng | 0,34 | 0,82 | Fire Lance, fire impact, pixel art | `room-fire-cast-1` / — / `room-fire-finish-1` |
| 2 / E | Hỏa Nguyệt — **Fire Crescent** | Trăng khuyết lướt đi rồi quay về · nổ hất văng | 0,40 / 0,76 | 1,24 | Fire Crescent, fire impact, pixel art | `room-fire-cast-1` / `room-fire-hit-2` / `room-fire-finish-2` |
| 3 / R | Hỏa Tam Trảo — **Fire Triple Claw** | Ba vết cào quét ngang · nổ hất văng | 0,32 / 0,50 / 0,68 | 1,16 | Fire Triple Claw, fire impact, pixel art | `room-fire-cast-1` / `room-fire-hit-3` / `room-fire-finish-3` |
| 4 / T | Hỏa Thiên Trụ — **Fire Sky Pillar** | Cột năng lượng giáng từ trời · nổ hất văng | 0,50 | 0,98 | Fire Sky Pillar, fire impact, pixel art | `room-fire-cast-1` / — / `room-fire-finish-1` |
| 5 / Y | Hỏa Liên Kích — **Fire Ricochet** | Bật qua hai cánh rồi dội về tâm · nổ hất văng | 0,36 / 0,62 / 0,88 | 1,36 | Fire Ricochet, fire impact, pixel art | `room-fire-cast-1` / `room-fire-hit-3` / `room-fire-finish-2` |
| 6 / C | Hỏa Bạo Chủng — **Fire Burst Seed** | Gieo hạt rồi phát nổ lần hai · nổ hất văng | 0,46 / 0,92 | 1,40 | Fire Burst Seed, fire impact, pixel art | `room-fire-cast-1` / `room-fire-hit-1` / `room-fire-finish-3` |
| 7 / X | Hỏa Toàn Phá — **Fire Spiral Drill** | Mũi xoắn khoan qua bốn điểm · nổ hất văng | 0,40 / 0,58 / 0,76 / 0,94 | 1,42 | Fire Spiral Drill, fire impact, pixel art | `room-fire-cast-1` / `room-fire-hit-3` / `room-fire-finish-1` |
| 8 / B | Hỏa Phượng Hoàng — **Phoenix** | Phượng xòe cánh lửa rồi bổ xuống · nổ hất văng | 0,54 | 1,02 | Phoenix, fire phoenix dive, pixel art | `room-fire-cast-1` / — / `room-fire-finish-2` |
| 9 / N | Hỏa Song Trảm — **Fire Twin Slash** | Hai nhát cắt giao nhau · nổ hất văng | 0,44 / 0,72 | 1,20 | Fire Twin Slash, fire impact, pixel art | `room-fire-cast-1` / `room-fire-hit-2` / `room-fire-finish-3` |

## 08 · HỎA  /  Khống chế

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Hỏa Lốc — **Fire Vortex** | Xoáy siết bốn lần · nổ hất văng | 0,52 / 0,78 / 1,04 / 1,30 | 1,91 | Fire Vortex, fire impact, pixel art | `room-fire-cast-2` / `room-fire-hit-2` / `room-fire-finish-2` |
| 2 / E | Hỏa Ngục — **Fire Prison** | Lồng khép rồi vỡ tung · nổ hất văng | 0,64 / 1,18 | 1,79 | Fire Prison, fire impact, pixel art | `room-fire-cast-2` / `room-fire-hit-3` / `room-fire-finish-3` |
| 3 / R | Hỏa Triều — **Fire Advancing Wall** | Tường tràn qua bốn vị trí · nổ hất văng | 0,48 / 0,70 / 0,92 / 1,14 | 1,75 | Fire Advancing Wall, fire impact, pixel art | `room-fire-cast-2` / `room-fire-hit-1` / `room-fire-finish-1` |
| 4 / T | Hỏa Tinh Vệ — **Fire Satellites** | Ba vệ tinh lần lượt đánh xuống · nổ hất văng | 0,56 / 0,84 / 1,12 | 1,73 | Fire Satellites, fire impact, pixel art | `room-fire-cast-2` / `room-fire-hit-3` / `room-fire-finish-2` |
| 5 / Y | Hỏa Xiềng — **Fire Chains** | Xiềng chéo siết chặt hai lần · nổ hất văng | 0,55 / 0,98 | 1,59 | Fire Chains, fire impact, pixel art | `room-fire-cast-2` / `room-fire-hit-1` / `room-fire-finish-3` |
| 6 / C | Hỏa Song Môn — **Fire Twin Gates** | Hai cổng dồn lực về giữa · nổ hất văng | 0,50 / 0,86 / 1,22 | 1,83 | Fire Twin Gates, fire impact, pixel art | `room-fire-cast-2` / `room-fire-hit-2` / `room-fire-finish-1` |
| 7 / X | Hỏa Đại Chung — **Fire Resonant Bell** | Ba hồi chuông chấn động · nổ hất văng | 0,68 / 1,12 / 1,56 | 2,17 | Fire Resonant Bell, fire impact, pixel art | `room-fire-cast-2` / `room-fire-hit-1` / `room-fire-finish-2` |
| 8 / B | Hỏa Nanh — **Fire Fang Trap** | Bẫy răng cắn từ hai phía · nổ hất văng | 0,56 / 1,02 | 1,63 | Fire Fang Trap, fire impact, pixel art | `room-fire-cast-2` / `room-fire-hit-2` / `room-fire-finish-3` |
| 9 / N | Hỏa Tam Xà — **Fire Hydra** | Ba đầu rắn tấn công nối tiếp · nổ hất văng | 0,66 / 0,96 / 1,26 | 1,87 | Fire Hydra, fire impact, pixel art | `room-fire-cast-2` / `room-fire-hit-3` / `room-fire-finish-1` |

## 09 · HỎA  /  Tuyệt kỹ

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Hỏa Thần Chùy — **Fire Sky Hammer** | Búa khổng lồ nện vỡ đất · nổ hất văng | 0,78 | 1,60 | Fire Sky Hammer, fire impact, pixel art | `room-fire-cast-3` / — / `room-fire-finish-3` |
| 2 / E | Hỏa Song Long — **Fire Twin Dragons** | Hai rồng trồi lên, lần lượt phun năng lượng · nổ hất văng | 0,72 / 1,16 | 1,98 | Fire Twin Dragons, fire impact, pixel art | `room-fire-cast-3` / `room-fire-hit-1` / `room-fire-finish-1` |
| 3 / R | Hỏa Vạn Kiếm — **Fire Blade Rain** | Năm đợt kiếm quét dọc chiến tuyến · nổ hất văng | 0,62 / 0,80 / 0,98 / 1,16 / 1,34 | 2,16 | Fire Blade Rain, fire impact, pixel art | `room-fire-cast-3` / `room-fire-hit-2` / `room-fire-finish-2` |
| 4 / T | Hỏa Thần Mộc — **Fire World Tree** | Cây thần bùng lên hai nhịp · nổ hất văng | 0,74 / 1,18 | 2,00 | Fire World Tree, fire impact, pixel art | `room-fire-cast-3` / `room-fire-hit-1` / `room-fire-finish-3` |
| 5 / Y | Hỏa Nhật Thực — **Fire Eclipse** | Thiên thể co sập trong một đòn · nổ hất văng | 0,88 | 1,70 | Fire Eclipse, fire impact, pixel art | `room-fire-cast-3` / — / `room-fire-finish-1` |
| 6 / C | Hỏa Tinh Vũ — **Fire Starfall** | Bốn sao rơi xen kẽ hai cánh · nổ hất văng | 0,68 / 0,91 / 1,14 / 1,37 | 2,19 | Fire Starfall, fire impact, pixel art | `room-fire-cast-3` / `room-fire-hit-3` / `room-fire-finish-2` |
| 7 / X | Hỏa Cự Hàm — **Fire Titan Jaws** | Hàm khổng lồ nghiền hai lần · nổ hất văng | 0,80 / 1,25 | 2,07 | Fire Titan Jaws, fire impact, pixel art | `room-fire-cast-3` / `room-fire-hit-2` / `room-fire-finish-3` |
| 8 / B | Hỏa Thánh Điện — **Fire Cathedral** | Hai trụ mở đường cho đòn ở giữa · nổ hất văng | 0,70 / 1,00 / 1,30 | 2,12 | Fire Cathedral, fire impact, pixel art | `room-fire-cast-3` / `room-fire-hit-3` / `room-fire-finish-1` |
| 9 / N | Hỏa Tận Thế — **Fire Apocalypse** | Hai cánh khép lại rồi tâm nổ kép · nổ hất văng | 0,70 / 0,94 / 1,18 / 1,64 | 2,46 | Fire Apocalypse, fire impact, pixel art | `room-fire-cast-3` / `room-fire-hit-1` / `room-fire-finish-2` |

## 10 · BĂNG  /  Tốc kích

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Băng Xuyên — **Ice Lance** | Lao thẳng xuyên tâm · đóng băng | 0,36 | 0,84 | Ice Lance, ice impact, pixel art | `room-ice-cast-1` / — / `room-ice-finish-1` |
| 2 / E | Băng Nguyệt — **Ice Crescent** | Trăng khuyết lướt đi rồi quay về · đóng băng | 0,43 / 0,81 | 1,29 | Ice Crescent, ice impact, pixel art | `room-ice-cast-1` / `room-ice-hit-2` / `room-ice-finish-2` |
| 3 / R | Băng Tam Trảo — **Ice Triple Claw** | Ba vết cào quét ngang · đóng băng | 0,34 / 0,54 / 0,73 | 1,21 | Ice Triple Claw, ice impact, pixel art | `room-ice-cast-1` / `room-ice-hit-3` / `room-ice-finish-3` |
| 4 / T | Băng Thiên Trụ — **Ice Sky Pillar** | Cột năng lượng giáng từ trời · đóng băng | 0,54 | 1,02 | Ice Sky Pillar, ice impact, pixel art | `room-ice-cast-1` / — / `room-ice-finish-1` |
| 5 / Y | Băng Liên Kích — **Ice Ricochet** | Bật qua hai cánh rồi dội về tâm · đóng băng | 0,39 / 0,66 / 0,94 | 1,42 | Ice Ricochet, ice impact, pixel art | `room-ice-cast-1` / `room-ice-hit-3` / `room-ice-finish-2` |
| 6 / C | Băng Bạo Chủng — **Ice Burst Seed** | Gieo hạt rồi phát nổ lần hai · đóng băng | 0,49 / 0,98 | 1,46 | Ice Burst Seed, ice impact, pixel art | `room-ice-cast-1` / `room-ice-hit-1` / `room-ice-finish-3` |
| 7 / X | Băng Toàn Phá — **Ice Spiral Drill** | Mũi xoắn khoan qua bốn điểm · đóng băng | 0,43 / 0,62 / 0,81 / 1,01 | 1,49 | Ice Spiral Drill, ice impact, pixel art | `room-ice-cast-1` / `room-ice-hit-3` / `room-ice-finish-1` |
| 8 / B | Băng Sói Tuyết — **Snow Wolf** | Sói tuyết nhảy vồ bằng hai chân trước · đóng băng | 0,58 | 1,06 | Snow Wolf, frost wolf leap, pixel art | `room-ice-cast-1` / — / `room-ice-finish-2` |
| 9 / N | Băng Song Trảm — **Ice Twin Slash** | Hai nhát cắt giao nhau · đóng băng | 0,47 / 0,77 | 1,25 | Ice Twin Slash, ice impact, pixel art | `room-ice-cast-1` / `room-ice-hit-2` / `room-ice-finish-3` |

## 11 · BĂNG  /  Khống chế

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Băng Lốc — **Ice Vortex** | Xoáy siết bốn lần · đóng băng | 0,56 / 0,83 / 1,11 / 1,39 | 2,00 | Ice Vortex, ice impact, pixel art | `room-ice-cast-2` / `room-ice-hit-2` / `room-ice-finish-2` |
| 2 / E | Băng Ngục — **Ice Prison** | Lồng khép rồi vỡ tung · đóng băng | 0,68 / 1,26 | 1,87 | Ice Prison, ice impact, pixel art | `room-ice-cast-2` / `room-ice-hit-3` / `room-ice-finish-3` |
| 3 / R | Băng Triều — **Ice Advancing Wall** | Tường tràn qua bốn vị trí · đóng băng | 0,51 / 0,75 / 0,98 / 1,22 | 1,83 | Ice Advancing Wall, ice impact, pixel art | `room-ice-cast-2` / `room-ice-hit-1` / `room-ice-finish-1` |
| 4 / T | Băng Tinh Vệ — **Ice Satellites** | Ba vệ tinh lần lượt đánh xuống · đóng băng | 0,60 / 0,90 / 1,20 | 1,81 | Ice Satellites, ice impact, pixel art | `room-ice-cast-2` / `room-ice-hit-3` / `room-ice-finish-2` |
| 5 / Y | Băng Xiềng — **Ice Chains** | Xiềng chéo siết chặt hai lần · đóng băng | 0,59 / 1,05 | 1,66 | Ice Chains, ice impact, pixel art | `room-ice-cast-2` / `room-ice-hit-1` / `room-ice-finish-3` |
| 6 / C | Băng Song Môn — **Ice Twin Gates** | Hai cổng dồn lực về giữa · đóng băng | 0,54 / 0,92 / 1,31 | 1,92 | Ice Twin Gates, ice impact, pixel art | `room-ice-cast-2` / `room-ice-hit-2` / `room-ice-finish-1` |
| 7 / X | Băng Đại Chung — **Ice Resonant Bell** | Ba hồi chuông chấn động · đóng băng | 0,73 / 1,20 / 1,67 | 2,28 | Ice Resonant Bell, ice impact, pixel art | `room-ice-cast-2` / `room-ice-hit-1` / `room-ice-finish-2` |
| 8 / B | Băng Nanh — **Ice Fang Trap** | Bẫy răng cắn từ hai phía · đóng băng | 0,60 / 1,09 | 1,70 | Ice Fang Trap, ice impact, pixel art | `room-ice-cast-2` / `room-ice-hit-2` / `room-ice-finish-3` |
| 9 / N | Băng Tam Xà — **Ice Hydra** | Ba đầu rắn tấn công nối tiếp · đóng băng | 0,71 / 1,03 / 1,35 | 1,96 | Ice Hydra, ice impact, pixel art | `room-ice-cast-2` / `room-ice-hit-3` / `room-ice-finish-1` |

## 12 · BĂNG  /  Tuyệt kỹ

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Băng Thần Chùy — **Ice Sky Hammer** | Búa khổng lồ nện vỡ đất · đóng băng | 0,83 | 1,65 | Ice Sky Hammer, ice impact, pixel art | `room-ice-cast-3` / — / `room-ice-finish-3` |
| 2 / E | Băng Song Long — **Ice Twin Dragons** | Hai rồng trồi lên, lần lượt phun năng lượng · đóng băng | 0,77 / 1,24 | 2,06 | Ice Twin Dragons, ice impact, pixel art | `room-ice-cast-3` / `room-ice-hit-1` / `room-ice-finish-1` |
| 3 / R | Băng Vạn Kiếm — **Ice Blade Rain** | Năm đợt kiếm quét dọc chiến tuyến · đóng băng | 0,66 / 0,86 / 1,05 / 1,24 / 1,43 | 2,25 | Ice Blade Rain, ice impact, pixel art | `room-ice-cast-3` / `room-ice-hit-2` / `room-ice-finish-2` |
| 4 / T | Băng Thần Mộc — **Ice World Tree** | Cây thần bùng lên hai nhịp · đóng băng | 0,79 / 1,26 | 2,08 | Ice World Tree, ice impact, pixel art | `room-ice-cast-3` / `room-ice-hit-1` / `room-ice-finish-3` |
| 5 / Y | Băng Nhật Thực — **Ice Eclipse** | Thiên thể co sập trong một đòn · đóng băng | 0,94 | 1,76 | Ice Eclipse, ice impact, pixel art | `room-ice-cast-3` / — / `room-ice-finish-1` |
| 6 / C | Băng Tinh Vũ — **Ice Starfall** | Bốn sao rơi xen kẽ hai cánh · đóng băng | 0,73 / 0,97 / 1,22 / 1,47 | 2,29 | Ice Starfall, ice impact, pixel art | `room-ice-cast-3` / `room-ice-hit-3` / `room-ice-finish-2` |
| 7 / X | Băng Cự Hàm — **Ice Titan Jaws** | Hàm khổng lồ nghiền hai lần · đóng băng | 0,86 / 1,34 | 2,16 | Ice Titan Jaws, ice impact, pixel art | `room-ice-cast-3` / `room-ice-hit-2` / `room-ice-finish-3` |
| 8 / B | Băng Thánh Điện — **Ice Cathedral** | Hai trụ mở đường cho đòn ở giữa · đóng băng | 0,75 / 1,07 / 1,39 | 2,21 | Ice Cathedral, ice impact, pixel art | `room-ice-cast-3` / `room-ice-hit-3` / `room-ice-finish-1` |
| 9 / N | Băng Tận Thế — **Ice Apocalypse** | Hai cánh khép lại rồi tâm nổ kép · đóng băng | 0,75 / 1,01 / 1,26 / 1,75 | 2,57 | Ice Apocalypse, ice impact, pixel art | `room-ice-cast-3` / `room-ice-hit-1` / `room-ice-finish-2` |

## 13 · LÔI  /  Tốc kích

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Lôi Xuyên — **Lightning Lance** | Lao thẳng xuyên tâm · giật tê | 0,31 | 0,79 | Lightning Lance, lightning impact, pixel art | `room-storm-cast-1` / — / `room-storm-finish-1` |
| 2 / E | Lôi Nguyệt — **Lightning Crescent** | Trăng khuyết lướt đi rồi quay về · giật tê | 0,36 / 0,68 | 1,16 | Lightning Crescent, lightning impact, pixel art | `room-storm-cast-1` / `room-storm-hit-2` / `room-storm-finish-2` |
| 3 / R | Lôi Tam Trảo — **Lightning Triple Claw** | Ba vết cào quét ngang · giật tê | 0,29 / 0,45 / 0,61 | 1,09 | Lightning Triple Claw, lightning impact, pixel art | `room-storm-cast-1` / `room-storm-hit-3` / `room-storm-finish-3` |
| 4 / T | Lôi Thiên Trụ — **Lightning Sky Pillar** | Cột năng lượng giáng từ trời · giật tê | 0,45 | 0,93 | Lightning Sky Pillar, lightning impact, pixel art | `room-storm-cast-1` / — / `room-storm-finish-1` |
| 5 / Y | Lôi Liên Kích — **Lightning Ricochet** | Bật qua hai cánh rồi dội về tâm · giật tê | 0,32 / 0,56 / 0,79 | 1,27 | Lightning Ricochet, lightning impact, pixel art | `room-storm-cast-1` / `room-storm-hit-3` / `room-storm-finish-2` |
| 6 / C | Lôi Bạo Chủng — **Lightning Burst Seed** | Gieo hạt rồi phát nổ lần hai · giật tê | 0,41 / 0,83 | 1,31 | Lightning Burst Seed, lightning impact, pixel art | `room-storm-cast-1` / `room-storm-hit-1` / `room-storm-finish-3` |
| 7 / X | Lôi Toàn Phá — **Lightning Spiral Drill** | Mũi xoắn khoan qua bốn điểm · giật tê | 0,36 / 0,52 / 0,68 / 0,85 | 1,33 | Lightning Spiral Drill, lightning impact, pixel art | `room-storm-cast-1` / `room-storm-hit-3` / `room-storm-finish-1` |
| 8 / B | Lôi Bạch Hổ — **White Tiger** | Bạch hổ vồ xuống giữa hai tia sét · giật tê | 0,49 | 0,97 | White Tiger, thunder tiger pounce, pixel art | `room-storm-cast-1` / — / `room-storm-finish-2` |
| 9 / N | Lôi Song Trảm — **Lightning Twin Slash** | Hai nhát cắt giao nhau · giật tê | 0,40 / 0,65 | 1,13 | Lightning Twin Slash, lightning impact, pixel art | `room-storm-cast-1` / `room-storm-hit-2` / `room-storm-finish-3` |

## 14 · LÔI  /  Khống chế

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Lôi Lốc — **Lightning Vortex** | Xoáy siết bốn lần · giật tê | 0,47 / 0,70 / 0,94 / 1,17 | 1,78 | Lightning Vortex, lightning impact, pixel art | `room-storm-cast-2` / `room-storm-hit-2` / `room-storm-finish-2` |
| 2 / E | Lôi Ngục — **Lightning Prison** | Lồng khép rồi vỡ tung · giật tê | 0,58 / 1,06 | 1,67 | Lightning Prison, lightning impact, pixel art | `room-storm-cast-2` / `room-storm-hit-3` / `room-storm-finish-3` |
| 3 / R | Lôi Triều — **Lightning Advancing Wall** | Tường tràn qua bốn vị trí · giật tê | 0,43 / 0,63 / 0,83 / 1,03 | 1,64 | Lightning Advancing Wall, lightning impact, pixel art | `room-storm-cast-2` / `room-storm-hit-1` / `room-storm-finish-1` |
| 4 / T | Lôi Tinh Vệ — **Lightning Satellites** | Ba vệ tinh lần lượt đánh xuống · giật tê | 0,50 / 0,76 / 1,01 | 1,62 | Lightning Satellites, lightning impact, pixel art | `room-storm-cast-2` / `room-storm-hit-3` / `room-storm-finish-2` |
| 5 / Y | Lôi Xiềng — **Lightning Chains** | Xiềng chéo siết chặt hai lần · giật tê | 0,50 / 0,88 | 1,49 | Lightning Chains, lightning impact, pixel art | `room-storm-cast-2` / `room-storm-hit-1` / `room-storm-finish-3` |
| 6 / C | Lôi Song Môn — **Lightning Twin Gates** | Hai cổng dồn lực về giữa · giật tê | 0,45 / 0,77 / 1,10 | 1,71 | Lightning Twin Gates, lightning impact, pixel art | `room-storm-cast-2` / `room-storm-hit-2` / `room-storm-finish-1` |
| 7 / X | Lôi Đại Chung — **Lightning Resonant Bell** | Ba hồi chuông chấn động · giật tê | 0,61 / 1,01 / 1,40 | 2,01 | Lightning Resonant Bell, lightning impact, pixel art | `room-storm-cast-2` / `room-storm-hit-1` / `room-storm-finish-2` |
| 8 / B | Lôi Nanh — **Lightning Fang Trap** | Bẫy răng cắn từ hai phía · giật tê | 0,50 / 0,92 | 1,53 | Lightning Fang Trap, lightning impact, pixel art | `room-storm-cast-2` / `room-storm-hit-2` / `room-storm-finish-3` |
| 9 / N | Lôi Tam Xà — **Lightning Hydra** | Ba đầu rắn tấn công nối tiếp · giật tê | 0,59 / 0,86 / 1,13 | 1,74 | Lightning Hydra, lightning impact, pixel art | `room-storm-cast-2` / `room-storm-hit-3` / `room-storm-finish-1` |

## 15 · LÔI  /  Tuyệt kỹ

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Lôi Thần Chùy — **Lightning Sky Hammer** | Búa khổng lồ nện vỡ đất · giật tê | 0,70 | 1,52 | Lightning Sky Hammer, lightning impact, pixel art | `room-storm-cast-3` / — / `room-storm-finish-3` |
| 2 / E | Lôi Song Long — **Lightning Twin Dragons** | Hai rồng trồi lên, lần lượt phun năng lượng · giật tê | 0,65 / 1,04 | 1,86 | Lightning Twin Dragons, lightning impact, pixel art | `room-storm-cast-3` / `room-storm-hit-1` / `room-storm-finish-1` |
| 3 / R | Lôi Vạn Kiếm — **Lightning Blade Rain** | Năm đợt kiếm quét dọc chiến tuyến · giật tê | 0,56 / 0,72 / 0,88 / 1,04 / 1,21 | 2,03 | Lightning Blade Rain, lightning impact, pixel art | `room-storm-cast-3` / `room-storm-hit-2` / `room-storm-finish-2` |
| 4 / T | Lôi Thần Mộc — **Lightning World Tree** | Cây thần bùng lên hai nhịp · giật tê | 0,67 / 1,06 | 1,88 | Lightning World Tree, lightning impact, pixel art | `room-storm-cast-3` / `room-storm-hit-1` / `room-storm-finish-3` |
| 5 / Y | Lôi Nhật Thực — **Lightning Eclipse** | Thiên thể co sập trong một đòn · giật tê | 0,79 | 1,61 | Lightning Eclipse, lightning impact, pixel art | `room-storm-cast-3` / — / `room-storm-finish-1` |
| 6 / C | Lôi Tinh Vũ — **Lightning Starfall** | Bốn sao rơi xen kẽ hai cánh · giật tê | 0,61 / 0,82 / 1,03 / 1,23 | 2,05 | Lightning Starfall, lightning impact, pixel art | `room-storm-cast-3` / `room-storm-hit-3` / `room-storm-finish-2` |
| 7 / X | Lôi Cự Hàm — **Lightning Titan Jaws** | Hàm khổng lồ nghiền hai lần · giật tê | 0,72 / 1,12 | 1,94 | Lightning Titan Jaws, lightning impact, pixel art | `room-storm-cast-3` / `room-storm-hit-2` / `room-storm-finish-3` |
| 8 / B | Lôi Thánh Điện — **Lightning Cathedral** | Hai trụ mở đường cho đòn ở giữa · giật tê | 0,63 / 0,90 / 1,17 | 1,99 | Lightning Cathedral, lightning impact, pixel art | `room-storm-cast-3` / `room-storm-hit-3` / `room-storm-finish-1` |
| 9 / N | Lôi Tận Thế — **Lightning Apocalypse** | Hai cánh khép lại rồi tâm nổ kép · giật tê | 0,63 / 0,85 / 1,06 / 1,48 | 2,30 | Lightning Apocalypse, lightning impact, pixel art | `room-storm-cast-3` / `room-storm-hit-1` / `room-storm-finish-2` |

## 16 · THỦY  /  Tốc kích

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Thủy Xuyên — **Water Lance** | Lao thẳng xuyên tâm · đẩy theo dòng | 0,35 | 0,83 | Water Lance, water impact, pixel art | `room-water-cast-1` / — / `room-water-finish-1` |
| 2 / E | Thủy Nguyệt — **Water Crescent** | Trăng khuyết lướt đi rồi quay về · đẩy theo dòng | 0,42 / 0,79 | 1,27 | Water Crescent, water impact, pixel art | `room-water-cast-1` / `room-water-hit-2` / `room-water-finish-2` |
| 3 / R | Thủy Tam Trảo — **Water Triple Claw** | Ba vết cào quét ngang · đẩy theo dòng | 0,33 / 0,52 / 0,71 | 1,19 | Water Triple Claw, water impact, pixel art | `room-water-cast-1` / `room-water-hit-3` / `room-water-finish-3` |
| 4 / T | Thủy Thiên Trụ — **Water Sky Pillar** | Cột năng lượng giáng từ trời · đẩy theo dòng | 0,52 | 1,00 | Water Sky Pillar, water impact, pixel art | `room-water-cast-1` / — / `room-water-finish-1` |
| 5 / Y | Thủy Liên Kích — **Water Ricochet** | Bật qua hai cánh rồi dội về tâm · đẩy theo dòng | 0,37 / 0,64 / 0,92 | 1,40 | Water Ricochet, water impact, pixel art | `room-water-cast-1` / `room-water-hit-3` / `room-water-finish-2` |
| 6 / C | Thủy Bạo Chủng — **Water Burst Seed** | Gieo hạt rồi phát nổ lần hai · đẩy theo dòng | 0,48 / 0,96 | 1,44 | Water Burst Seed, water impact, pixel art | `room-water-cast-1` / `room-water-hit-1` / `room-water-finish-3` |
| 7 / X | Thủy Toàn Phá — **Water Spiral Drill** | Mũi xoắn khoan qua bốn điểm · đẩy theo dòng | 0,42 / 0,60 / 0,79 / 0,98 | 1,46 | Water Spiral Drill, water impact, pixel art | `room-water-cast-1` / `room-water-hit-3` / `room-water-finish-1` |
| 8 / B | Thủy Cá Voi Thần — **Divine Whale** | Cá voi trồi lên rồi giáng xuống · đẩy theo dòng | 0,56 | 1,04 | Divine Whale, whale breach splash, pixel art | `room-water-cast-1` / — / `room-water-finish-2` |
| 9 / N | Thủy Song Trảm — **Water Twin Slash** | Hai nhát cắt giao nhau · đẩy theo dòng | 0,46 / 0,75 | 1,23 | Water Twin Slash, water impact, pixel art | `room-water-cast-1` / `room-water-hit-2` / `room-water-finish-3` |

## 17 · THỦY  /  Khống chế

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Thủy Lốc — **Water Vortex** | Xoáy siết bốn lần · đẩy theo dòng | 0,54 / 0,81 / 1,08 / 1,35 | 1,96 | Water Vortex, water impact, pixel art | `room-water-cast-2` / `room-water-hit-2` / `room-water-finish-2` |
| 2 / E | Thủy Ngục — **Water Prison** | Lồng khép rồi vỡ tung · đẩy theo dòng | 0,67 / 1,23 | 1,84 | Water Prison, water impact, pixel art | `room-water-cast-2` / `room-water-hit-3` / `room-water-finish-3` |
| 3 / R | Thủy Triều — **Water Advancing Wall** | Tường tràn qua bốn vị trí · đẩy theo dòng | 0,50 / 0,73 / 0,96 / 1,19 | 1,80 | Water Advancing Wall, water impact, pixel art | `room-water-cast-2` / `room-water-hit-1` / `room-water-finish-1` |
| 4 / T | Thủy Tinh Vệ — **Water Satellites** | Ba vệ tinh lần lượt đánh xuống · đẩy theo dòng | 0,58 / 0,87 / 1,16 | 1,77 | Water Satellites, water impact, pixel art | `room-water-cast-2` / `room-water-hit-3` / `room-water-finish-2` |
| 5 / Y | Thủy Xiềng — **Water Chains** | Xiềng chéo siết chặt hai lần · đẩy theo dòng | 0,57 / 1,02 | 1,63 | Water Chains, water impact, pixel art | `room-water-cast-2` / `room-water-hit-1` / `room-water-finish-3` |
| 6 / C | Thủy Song Môn — **Water Twin Gates** | Hai cổng dồn lực về giữa · đẩy theo dòng | 0,52 / 0,89 / 1,27 | 1,88 | Water Twin Gates, water impact, pixel art | `room-water-cast-2` / `room-water-hit-2` / `room-water-finish-1` |
| 7 / X | Thủy Đại Chung — **Water Resonant Bell** | Ba hồi chuông chấn động · đẩy theo dòng | 0,71 / 1,16 / 1,62 | 2,23 | Water Resonant Bell, water impact, pixel art | `room-water-cast-2` / `room-water-hit-1` / `room-water-finish-2` |
| 8 / B | Thủy Nanh — **Water Fang Trap** | Bẫy răng cắn từ hai phía · đẩy theo dòng | 0,58 / 1,06 | 1,67 | Water Fang Trap, water impact, pixel art | `room-water-cast-2` / `room-water-hit-2` / `room-water-finish-3` |
| 9 / N | Thủy Tam Xà — **Water Hydra** | Ba đầu rắn tấn công nối tiếp · đẩy theo dòng | 0,69 / 1,00 / 1,31 | 1,92 | Water Hydra, water impact, pixel art | `room-water-cast-2` / `room-water-hit-3` / `room-water-finish-1` |

## 18 · THỦY  /  Tuyệt kỹ

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Thủy Thần Chùy — **Water Sky Hammer** | Búa khổng lồ nện vỡ đất · đẩy theo dòng | 0,81 | 1,63 | Water Sky Hammer, water impact, pixel art | `room-water-cast-3` / — / `room-water-finish-3` |
| 2 / E | Thủy Song Long — **Water Twin Dragons** | Hai rồng trồi lên, lần lượt phun năng lượng · đẩy theo dòng | 0,75 / 1,21 | 2,03 | Water Twin Dragons, water impact, pixel art | `room-water-cast-3` / `room-water-hit-1` / `room-water-finish-1` |
| 3 / R | Thủy Vạn Kiếm — **Water Blade Rain** | Năm đợt kiếm quét dọc chiến tuyến · đẩy theo dòng | 0,64 / 0,83 / 1,02 / 1,21 / 1,39 | 2,21 | Water Blade Rain, water impact, pixel art | `room-water-cast-3` / `room-water-hit-2` / `room-water-finish-2` |
| 4 / T | Thủy Thần Mộc — **Water World Tree** | Cây thần bùng lên hai nhịp · đẩy theo dòng | 0,77 / 1,23 | 2,05 | Water World Tree, water impact, pixel art | `room-water-cast-3` / `room-water-hit-1` / `room-water-finish-3` |
| 5 / Y | Thủy Nhật Thực — **Water Eclipse** | Thiên thể co sập trong một đòn · đẩy theo dòng | 0,92 | 1,74 | Water Eclipse, water impact, pixel art | `room-water-cast-3` / — / `room-water-finish-1` |
| 6 / C | Thủy Tinh Vũ — **Water Starfall** | Bốn sao rơi xen kẽ hai cánh · đẩy theo dòng | 0,71 / 0,95 / 1,19 / 1,42 | 2,24 | Water Starfall, water impact, pixel art | `room-water-cast-3` / `room-water-hit-3` / `room-water-finish-2` |
| 7 / X | Thủy Cự Hàm — **Water Titan Jaws** | Hàm khổng lồ nghiền hai lần · đẩy theo dòng | 0,83 / 1,30 | 2,12 | Water Titan Jaws, water impact, pixel art | `room-water-cast-3` / `room-water-hit-2` / `room-water-finish-3` |
| 8 / B | Thủy Thánh Điện — **Water Cathedral** | Hai trụ mở đường cho đòn ở giữa · đẩy theo dòng | 0,73 / 1,04 / 1,35 | 2,17 | Water Cathedral, water impact, pixel art | `room-water-cast-3` / `room-water-hit-3` / `room-water-finish-1` |
| 9 / N | Thủy Tận Thế — **Water Apocalypse** | Hai cánh khép lại rồi tâm nổ kép · đẩy theo dòng | 0,73 / 0,98 / 1,23 / 1,71 | 2,53 | Water Apocalypse, water impact, pixel art | `room-water-cast-3` / `room-water-hit-1` / `room-water-finish-2` |

## 19 · PHONG  /  Tốc kích

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Phong Xuyên — **Wind Lance** | Lao thẳng xuyên tâm · cuốn vào tâm | 0,32 | 0,80 | Wind Lance, wind impact, pixel art | `room-wind-cast-1` / — / `room-wind-finish-1` |
| 2 / E | Phong Nguyệt — **Wind Crescent** | Trăng khuyết lướt đi rồi quay về · cuốn vào tâm | 0,38 / 0,71 | 1,19 | Wind Crescent, wind impact, pixel art | `room-wind-cast-1` / `room-wind-hit-2` / `room-wind-finish-2` |
| 3 / R | Phong Tam Trảo — **Wind Triple Claw** | Ba vết cào quét ngang · cuốn vào tâm | 0,30 / 0,47 / 0,64 | 1,12 | Wind Triple Claw, wind impact, pixel art | `room-wind-cast-1` / `room-wind-hit-3` / `room-wind-finish-3` |
| 4 / T | Phong Thiên Trụ — **Wind Sky Pillar** | Cột năng lượng giáng từ trời · cuốn vào tâm | 0,47 | 0,95 | Wind Sky Pillar, wind impact, pixel art | `room-wind-cast-1` / — / `room-wind-finish-1` |
| 5 / Y | Phong Liên Kích — **Wind Ricochet** | Bật qua hai cánh rồi dội về tâm · cuốn vào tâm | 0,34 / 0,58 / 0,83 | 1,31 | Wind Ricochet, wind impact, pixel art | `room-wind-cast-1` / `room-wind-hit-3` / `room-wind-finish-2` |
| 6 / C | Phong Bạo Chủng — **Wind Burst Seed** | Gieo hạt rồi phát nổ lần hai · cuốn vào tâm | 0,43 / 0,86 | 1,34 | Wind Burst Seed, wind impact, pixel art | `room-wind-cast-1` / `room-wind-hit-1` / `room-wind-finish-3` |
| 7 / X | Phong Toàn Phá — **Wind Spiral Drill** | Mũi xoắn khoan qua bốn điểm · cuốn vào tâm | 0,38 / 0,55 / 0,71 / 0,88 | 1,36 | Wind Spiral Drill, wind impact, pixel art | `room-wind-cast-1` / `room-wind-hit-3` / `room-wind-finish-1` |
| 8 / B | Phong Đại Bàng — **Eagle** | Đại bàng sải cánh, bổ nhào xuống · cuốn vào tâm | 0,51 | 0,99 | Eagle, wind eagle dive, pixel art | `room-wind-cast-1` / — / `room-wind-finish-2` |
| 9 / N | Phong Song Trảm — **Wind Twin Slash** | Hai nhát cắt giao nhau · cuốn vào tâm | 0,41 / 0,68 | 1,16 | Wind Twin Slash, wind impact, pixel art | `room-wind-cast-1` / `room-wind-hit-2` / `room-wind-finish-3` |

## 20 · PHONG  /  Khống chế

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Phong Lốc — **Wind Vortex** | Xoáy siết bốn lần · cuốn vào tâm | 0,49 / 0,73 / 0,98 / 1,22 | 1,83 | Wind Vortex, wind impact, pixel art | `room-wind-cast-2` / `room-wind-hit-2` / `room-wind-finish-2` |
| 2 / E | Phong Ngục — **Wind Prison** | Lồng khép rồi vỡ tung · cuốn vào tâm | 0,60 / 1,11 | 1,72 | Wind Prison, wind impact, pixel art | `room-wind-cast-2` / `room-wind-hit-3` / `room-wind-finish-3` |
| 3 / R | Phong Triều — **Wind Advancing Wall** | Tường tràn qua bốn vị trí · cuốn vào tâm | 0,45 / 0,66 / 0,86 / 1,07 | 1,68 | Wind Advancing Wall, wind impact, pixel art | `room-wind-cast-2` / `room-wind-hit-1` / `room-wind-finish-1` |
| 4 / T | Phong Tinh Vệ — **Wind Satellites** | Ba vệ tinh lần lượt đánh xuống · cuốn vào tâm | 0,53 / 0,79 / 1,05 | 1,66 | Wind Satellites, wind impact, pixel art | `room-wind-cast-2` / `room-wind-hit-3` / `room-wind-finish-2` |
| 5 / Y | Phong Xiềng — **Wind Chains** | Xiềng chéo siết chặt hai lần · cuốn vào tâm | 0,52 / 0,92 | 1,53 | Wind Chains, wind impact, pixel art | `room-wind-cast-2` / `room-wind-hit-1` / `room-wind-finish-3` |
| 6 / C | Phong Song Môn — **Wind Twin Gates** | Hai cổng dồn lực về giữa · cuốn vào tâm | 0,47 / 0,81 / 1,15 | 1,76 | Wind Twin Gates, wind impact, pixel art | `room-wind-cast-2` / `room-wind-hit-2` / `room-wind-finish-1` |
| 7 / X | Phong Đại Chung — **Wind Resonant Bell** | Ba hồi chuông chấn động · cuốn vào tâm | 0,64 / 1,05 / 1,47 | 2,08 | Wind Resonant Bell, wind impact, pixel art | `room-wind-cast-2` / `room-wind-hit-1` / `room-wind-finish-2` |
| 8 / B | Phong Nanh — **Wind Fang Trap** | Bẫy răng cắn từ hai phía · cuốn vào tâm | 0,53 / 0,96 | 1,57 | Wind Fang Trap, wind impact, pixel art | `room-wind-cast-2` / `room-wind-hit-2` / `room-wind-finish-3` |
| 9 / N | Phong Tam Xà — **Wind Hydra** | Ba đầu rắn tấn công nối tiếp · cuốn vào tâm | 0,62 / 0,90 / 1,18 | 1,79 | Wind Hydra, wind impact, pixel art | `room-wind-cast-2` / `room-wind-hit-3` / `room-wind-finish-1` |

## 21 · PHONG  /  Tuyệt kỹ

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Phong Thần Chùy — **Wind Sky Hammer** | Búa khổng lồ nện vỡ đất · cuốn vào tâm | 0,73 | 1,55 | Wind Sky Hammer, wind impact, pixel art | `room-wind-cast-3` / — / `room-wind-finish-3` |
| 2 / E | Phong Song Long — **Wind Twin Dragons** | Hai rồng trồi lên, lần lượt phun năng lượng · cuốn vào tâm | 0,68 / 1,09 | 1,91 | Wind Twin Dragons, wind impact, pixel art | `room-wind-cast-3` / `room-wind-hit-1` / `room-wind-finish-1` |
| 3 / R | Phong Vạn Kiếm — **Wind Blade Rain** | Năm đợt kiếm quét dọc chiến tuyến · cuốn vào tâm | 0,58 / 0,75 / 0,92 / 1,09 / 1,26 | 2,08 | Wind Blade Rain, wind impact, pixel art | `room-wind-cast-3` / `room-wind-hit-2` / `room-wind-finish-2` |
| 4 / T | Phong Thần Mộc — **Wind World Tree** | Cây thần bùng lên hai nhịp · cuốn vào tâm | 0,70 / 1,11 | 1,93 | Wind World Tree, wind impact, pixel art | `room-wind-cast-3` / `room-wind-hit-1` / `room-wind-finish-3` |
| 5 / Y | Phong Nhật Thực — **Wind Eclipse** | Thiên thể co sập trong một đòn · cuốn vào tâm | 0,83 | 1,65 | Wind Eclipse, wind impact, pixel art | `room-wind-cast-3` / — / `room-wind-finish-1` |
| 6 / C | Phong Tinh Vũ — **Wind Starfall** | Bốn sao rơi xen kẽ hai cánh · cuốn vào tâm | 0,64 / 0,86 / 1,07 / 1,29 | 2,11 | Wind Starfall, wind impact, pixel art | `room-wind-cast-3` / `room-wind-hit-3` / `room-wind-finish-2` |
| 7 / X | Phong Cự Hàm — **Wind Titan Jaws** | Hàm khổng lồ nghiền hai lần · cuốn vào tâm | 0,75 / 1,17 | 1,99 | Wind Titan Jaws, wind impact, pixel art | `room-wind-cast-3` / `room-wind-hit-2` / `room-wind-finish-3` |
| 8 / B | Phong Thánh Điện — **Wind Cathedral** | Hai trụ mở đường cho đòn ở giữa · cuốn vào tâm | 0,66 / 0,94 / 1,22 | 2,04 | Wind Cathedral, wind impact, pixel art | `room-wind-cast-3` / `room-wind-hit-3` / `room-wind-finish-1` |
| 9 / N | Phong Tận Thế — **Wind Apocalypse** | Hai cánh khép lại rồi tâm nổ kép · cuốn vào tâm | 0,66 / 0,88 / 1,11 / 1,54 | 2,36 | Wind Apocalypse, wind impact, pixel art | `room-wind-cast-3` / `room-wind-hit-1` / `room-wind-finish-2` |

## 22 · THỔ  /  Tốc kích

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Thổ Xuyên — **Earth Lance** | Lao thẳng xuyên tâm · làm choáng | 0,38 | 0,86 | Earth Lance, earth impact, pixel art | `room-earth-cast-1` / — / `room-earth-finish-1` |
| 2 / E | Thổ Nguyệt — **Earth Crescent** | Trăng khuyết lướt đi rồi quay về · làm choáng | 0,45 / 0,85 | 1,33 | Earth Crescent, earth impact, pixel art | `room-earth-cast-1` / `room-earth-hit-2` / `room-earth-finish-2` |
| 3 / R | Thổ Tam Trảo — **Earth Triple Claw** | Ba vết cào quét ngang · làm choáng | 0,36 / 0,56 / 0,76 | 1,24 | Earth Triple Claw, earth impact, pixel art | `room-earth-cast-1` / `room-earth-hit-3` / `room-earth-finish-3` |
| 4 / T | Thổ Thiên Trụ — **Earth Sky Pillar** | Cột năng lượng giáng từ trời · làm choáng | 0,56 | 1,04 | Earth Sky Pillar, earth impact, pixel art | `room-earth-cast-1` / — / `room-earth-finish-1` |
| 5 / Y | Thổ Liên Kích — **Earth Ricochet** | Bật qua hai cánh rồi dội về tâm · làm choáng | 0,40 / 0,69 / 0,99 | 1,47 | Earth Ricochet, earth impact, pixel art | `room-earth-cast-1` / `room-earth-hit-3` / `room-earth-finish-2` |
| 6 / C | Thổ Bạo Chủng — **Earth Burst Seed** | Gieo hạt rồi phát nổ lần hai · làm choáng | 0,52 / 1,03 | 1,51 | Earth Burst Seed, earth impact, pixel art | `room-earth-cast-1` / `room-earth-hit-1` / `room-earth-finish-3` |
| 7 / X | Thổ Toàn Phá — **Earth Spiral Drill** | Mũi xoắn khoan qua bốn điểm · làm choáng | 0,45 / 0,65 / 0,85 / 1,05 | 1,53 | Earth Spiral Drill, earth impact, pixel art | `room-earth-cast-1` / `room-earth-hit-3` / `room-earth-finish-1` |
| 8 / B | Thổ Tê Giác Cổ Đại — **Ancient Rhino** | Tê giác cúi sừng húc thẳng · làm choáng | 0,60 | 1,08 | Ancient Rhino, earth rhino charge, pixel art | `room-earth-cast-1` / — / `room-earth-finish-2` |
| 9 / N | Thổ Song Trảm — **Earth Twin Slash** | Hai nhát cắt giao nhau · làm choáng | 0,49 / 0,81 | 1,29 | Earth Twin Slash, earth impact, pixel art | `room-earth-cast-1` / `room-earth-hit-2` / `room-earth-finish-3` |

## 23 · THỔ  /  Khống chế

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Thổ Lốc — **Earth Vortex** | Xoáy siết bốn lần · làm choáng | 0,58 / 0,87 / 1,16 / 1,46 | 2,07 | Earth Vortex, earth impact, pixel art | `room-earth-cast-2` / `room-earth-hit-2` / `room-earth-finish-2` |
| 2 / E | Thổ Ngục — **Earth Prison** | Lồng khép rồi vỡ tung · làm choáng | 0,72 / 1,32 | 1,93 | Earth Prison, earth impact, pixel art | `room-earth-cast-2` / `room-earth-hit-3` / `room-earth-finish-3` |
| 3 / R | Thổ Triều — **Earth Advancing Wall** | Tường tràn qua bốn vị trí · làm choáng | 0,54 / 0,78 / 1,03 / 1,28 | 1,89 | Earth Advancing Wall, earth impact, pixel art | `room-earth-cast-2` / `room-earth-hit-1` / `room-earth-finish-1` |
| 4 / T | Thổ Tinh Vệ — **Earth Satellites** | Ba vệ tinh lần lượt đánh xuống · làm choáng | 0,63 / 0,94 / 1,25 | 1,86 | Earth Satellites, earth impact, pixel art | `room-earth-cast-2` / `room-earth-hit-3` / `room-earth-finish-2` |
| 5 / Y | Thổ Xiềng — **Earth Chains** | Xiềng chéo siết chặt hai lần · làm choáng | 0,62 / 1,10 | 1,71 | Earth Chains, earth impact, pixel art | `room-earth-cast-2` / `room-earth-hit-1` / `room-earth-finish-3` |
| 6 / C | Thổ Song Môn — **Earth Twin Gates** | Hai cổng dồn lực về giữa · làm choáng | 0,56 / 0,96 / 1,37 | 1,98 | Earth Twin Gates, earth impact, pixel art | `room-earth-cast-2` / `room-earth-hit-2` / `room-earth-finish-1` |
| 7 / X | Thổ Đại Chung — **Earth Resonant Bell** | Ba hồi chuông chấn động · làm choáng | 0,76 / 1,25 / 1,75 | 2,36 | Earth Resonant Bell, earth impact, pixel art | `room-earth-cast-2` / `room-earth-hit-1` / `room-earth-finish-2` |
| 8 / B | Thổ Nanh — **Earth Fang Trap** | Bẫy răng cắn từ hai phía · làm choáng | 0,63 / 1,14 | 1,75 | Earth Fang Trap, earth impact, pixel art | `room-earth-cast-2` / `room-earth-hit-2` / `room-earth-finish-3` |
| 9 / N | Thổ Tam Xà — **Earth Hydra** | Ba đầu rắn tấn công nối tiếp · làm choáng | 0,74 / 1,08 / 1,41 | 2,02 | Earth Hydra, earth impact, pixel art | `room-earth-cast-2` / `room-earth-hit-3` / `room-earth-finish-1` |

## 24 · THỔ  /  Tuyệt kỹ

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Thổ Thần Chùy — **Earth Sky Hammer** | Búa khổng lồ nện vỡ đất · làm choáng | 0,87 | 1,69 | Earth Sky Hammer, earth impact, pixel art | `room-earth-cast-3` / — / `room-earth-finish-3` |
| 2 / E | Thổ Song Long — **Earth Twin Dragons** | Hai rồng trồi lên, lần lượt phun năng lượng · làm choáng | 0,81 / 1,30 | 2,12 | Earth Twin Dragons, earth impact, pixel art | `room-earth-cast-3` / `room-earth-hit-1` / `room-earth-finish-1` |
| 3 / R | Thổ Vạn Kiếm — **Earth Blade Rain** | Năm đợt kiếm quét dọc chiến tuyến · làm choáng | 0,69 / 0,90 / 1,10 / 1,30 / 1,50 | 2,32 | Earth Blade Rain, earth impact, pixel art | `room-earth-cast-3` / `room-earth-hit-2` / `room-earth-finish-2` |
| 4 / T | Thổ Thần Mộc — **Earth World Tree** | Cây thần bùng lên hai nhịp · làm choáng | 0,83 / 1,32 | 2,14 | Earth World Tree, earth impact, pixel art | `room-earth-cast-3` / `room-earth-hit-1` / `room-earth-finish-3` |
| 5 / Y | Thổ Nhật Thực — **Earth Eclipse** | Thiên thể co sập trong một đòn · làm choáng | 0,99 | 1,81 | Earth Eclipse, earth impact, pixel art | `room-earth-cast-3` / — / `room-earth-finish-1` |
| 6 / C | Thổ Tinh Vũ — **Earth Starfall** | Bốn sao rơi xen kẽ hai cánh · làm choáng | 0,76 / 1,02 / 1,28 / 1,53 | 2,35 | Earth Starfall, earth impact, pixel art | `room-earth-cast-3` / `room-earth-hit-3` / `room-earth-finish-2` |
| 7 / X | Thổ Cự Hàm — **Earth Titan Jaws** | Hàm khổng lồ nghiền hai lần · làm choáng | 0,90 / 1,40 | 2,22 | Earth Titan Jaws, earth impact, pixel art | `room-earth-cast-3` / `room-earth-hit-2` / `room-earth-finish-3` |
| 8 / B | Thổ Thánh Điện — **Earth Cathedral** | Hai trụ mở đường cho đòn ở giữa · làm choáng | 0,78 / 1,12 / 1,46 | 2,28 | Earth Cathedral, earth impact, pixel art | `room-earth-cast-3` / `room-earth-hit-3` / `room-earth-finish-1` |
| 9 / N | Thổ Tận Thế — **Earth Apocalypse** | Hai cánh khép lại rồi tâm nổ kép · làm choáng | 0,78 / 1,05 / 1,32 / 1,84 | 2,66 | Earth Apocalypse, earth impact, pixel art | `room-earth-cast-3` / `room-earth-hit-1` / `room-earth-finish-2` |

## 25 · QUANG  /  Tốc kích

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Quang Xuyên — **Radiant Lance** | Lao thẳng xuyên tâm · phá giáp | 0,33 | 0,81 | Radiant Lance, radiant impact, pixel art | `room-light-cast-1` / — / `room-light-finish-1` |
| 2 / E | Quang Nguyệt — **Radiant Crescent** | Trăng khuyết lướt đi rồi quay về · phá giáp | 0,39 / 0,74 | 1,22 | Radiant Crescent, radiant impact, pixel art | `room-light-cast-1` / `room-light-hit-2` / `room-light-finish-2` |
| 3 / R | Quang Tam Trảo — **Radiant Triple Claw** | Ba vết cào quét ngang · phá giáp | 0,31 / 0,49 / 0,67 | 1,15 | Radiant Triple Claw, radiant impact, pixel art | `room-light-cast-1` / `room-light-hit-3` / `room-light-finish-3` |
| 4 / T | Quang Thiên Trụ — **Radiant Sky Pillar** | Cột năng lượng giáng từ trời · phá giáp | 0,49 | 0,97 | Radiant Sky Pillar, radiant impact, pixel art | `room-light-cast-1` / — / `room-light-finish-1` |
| 5 / Y | Quang Liên Kích — **Radiant Ricochet** | Bật qua hai cánh rồi dội về tâm · phá giáp | 0,35 / 0,61 / 0,86 | 1,34 | Radiant Ricochet, radiant impact, pixel art | `room-light-cast-1` / `room-light-hit-3` / `room-light-finish-2` |
| 6 / C | Quang Bạo Chủng — **Radiant Burst Seed** | Gieo hạt rồi phát nổ lần hai · phá giáp | 0,45 / 0,90 | 1,38 | Radiant Burst Seed, radiant impact, pixel art | `room-light-cast-1` / `room-light-hit-1` / `room-light-finish-3` |
| 7 / X | Quang Toàn Phá — **Radiant Spiral Drill** | Mũi xoắn khoan qua bốn điểm · phá giáp | 0,39 / 0,57 / 0,74 / 0,92 | 1,40 | Radiant Spiral Drill, radiant impact, pixel art | `room-light-cast-1` / `room-light-hit-3` / `room-light-finish-1` |
| 8 / B | Quang Hươu Thần — **Celestial Stag** | Hươu thần lao tới với gạc sáng · phá giáp | 0,53 | 1,01 | Celestial Stag, radiant stag charge, pixel art | `room-light-cast-1` / — / `room-light-finish-2` |
| 9 / N | Quang Song Trảm — **Radiant Twin Slash** | Hai nhát cắt giao nhau · phá giáp | 0,43 / 0,71 | 1,19 | Radiant Twin Slash, radiant impact, pixel art | `room-light-cast-1` / `room-light-hit-2` / `room-light-finish-3` |

## 26 · QUANG  /  Khống chế

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Quang Lốc — **Radiant Vortex** | Xoáy siết bốn lần · phá giáp | 0,51 / 0,76 / 1,02 / 1,27 | 1,88 | Radiant Vortex, radiant impact, pixel art | `room-light-cast-2` / `room-light-hit-2` / `room-light-finish-2` |
| 2 / E | Quang Ngục — **Radiant Prison** | Lồng khép rồi vỡ tung · phá giáp | 0,63 / 1,16 | 1,77 | Radiant Prison, radiant impact, pixel art | `room-light-cast-2` / `room-light-hit-3` / `room-light-finish-3` |
| 3 / R | Quang Triều — **Radiant Advancing Wall** | Tường tràn qua bốn vị trí · phá giáp | 0,47 / 0,69 / 0,90 / 1,12 | 1,73 | Radiant Advancing Wall, radiant impact, pixel art | `room-light-cast-2` / `room-light-hit-1` / `room-light-finish-1` |
| 4 / T | Quang Tinh Vệ — **Radiant Satellites** | Ba vệ tinh lần lượt đánh xuống · phá giáp | 0,55 / 0,82 / 1,10 | 1,71 | Radiant Satellites, radiant impact, pixel art | `room-light-cast-2` / `room-light-hit-3` / `room-light-finish-2` |
| 5 / Y | Quang Xiềng — **Radiant Chains** | Xiềng chéo siết chặt hai lần · phá giáp | 0,54 / 0,96 | 1,57 | Radiant Chains, radiant impact, pixel art | `room-light-cast-2` / `room-light-hit-1` / `room-light-finish-3` |
| 6 / C | Quang Song Môn — **Radiant Twin Gates** | Hai cổng dồn lực về giữa · phá giáp | 0,49 / 0,84 / 1,20 | 1,81 | Radiant Twin Gates, radiant impact, pixel art | `room-light-cast-2` / `room-light-hit-2` / `room-light-finish-1` |
| 7 / X | Quang Đại Chung — **Radiant Resonant Bell** | Ba hồi chuông chấn động · phá giáp | 0,67 / 1,10 / 1,53 | 2,14 | Radiant Resonant Bell, radiant impact, pixel art | `room-light-cast-2` / `room-light-hit-1` / `room-light-finish-2` |
| 8 / B | Quang Nanh — **Radiant Fang Trap** | Bẫy răng cắn từ hai phía · phá giáp | 0,55 / 1,00 | 1,61 | Radiant Fang Trap, radiant impact, pixel art | `room-light-cast-2` / `room-light-hit-2` / `room-light-finish-3` |
| 9 / N | Quang Tam Xà — **Radiant Hydra** | Ba đầu rắn tấn công nối tiếp · phá giáp | 0,65 / 0,94 / 1,23 | 1,84 | Radiant Hydra, radiant impact, pixel art | `room-light-cast-2` / `room-light-hit-3` / `room-light-finish-1` |

## 27 · QUANG  /  Tuyệt kỹ

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Quang Thần Chùy — **Radiant Sky Hammer** | Búa khổng lồ nện vỡ đất · phá giáp | 0,76 | 1,58 | Radiant Sky Hammer, radiant impact, pixel art | `room-light-cast-3` / — / `room-light-finish-3` |
| 2 / E | Quang Song Long — **Radiant Twin Dragons** | Hai rồng trồi lên, lần lượt phun năng lượng · phá giáp | 0,71 / 1,14 | 1,96 | Radiant Twin Dragons, radiant impact, pixel art | `room-light-cast-3` / `room-light-hit-1` / `room-light-finish-1` |
| 3 / R | Quang Vạn Kiếm — **Radiant Blade Rain** | Năm đợt kiếm quét dọc chiến tuyến · phá giáp | 0,61 / 0,78 / 0,96 / 1,14 / 1,31 | 2,13 | Radiant Blade Rain, radiant impact, pixel art | `room-light-cast-3` / `room-light-hit-2` / `room-light-finish-2` |
| 4 / T | Quang Thần Mộc — **Radiant World Tree** | Cây thần bùng lên hai nhịp · phá giáp | 0,73 / 1,16 | 1,98 | Radiant World Tree, radiant impact, pixel art | `room-light-cast-3` / `room-light-hit-1` / `room-light-finish-3` |
| 5 / Y | Quang Nhật Thực — **Radiant Eclipse** | Thiên thể co sập trong một đòn · phá giáp | 0,86 | 1,68 | Radiant Eclipse, radiant impact, pixel art | `room-light-cast-3` / — / `room-light-finish-1` |
| 6 / C | Quang Tinh Vũ — **Radiant Starfall** | Bốn sao rơi xen kẽ hai cánh · phá giáp | 0,67 / 0,89 / 1,12 / 1,34 | 2,16 | Radiant Starfall, radiant impact, pixel art | `room-light-cast-3` / `room-light-hit-3` / `room-light-finish-2` |
| 7 / X | Quang Cự Hàm — **Radiant Titan Jaws** | Hàm khổng lồ nghiền hai lần · phá giáp | 0,78 / 1,23 | 2,05 | Radiant Titan Jaws, radiant impact, pixel art | `room-light-cast-3` / `room-light-hit-2` / `room-light-finish-3` |
| 8 / B | Quang Thánh Điện — **Radiant Cathedral** | Hai trụ mở đường cho đòn ở giữa · phá giáp | 0,69 / 0,98 / 1,27 | 2,09 | Radiant Cathedral, radiant impact, pixel art | `room-light-cast-3` / `room-light-hit-3` / `room-light-finish-1` |
| 9 / N | Quang Tận Thế — **Radiant Apocalypse** | Hai cánh khép lại rồi tâm nổ kép · phá giáp | 0,69 / 0,92 / 1,16 / 1,61 | 2,43 | Radiant Apocalypse, radiant impact, pixel art | `room-light-cast-3` / `room-light-hit-1` / `room-light-finish-2` |

## 28 · ÁM  /  Tốc kích

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Ám Xuyên — **Shadow Lance** | Lao thẳng xuyên tâm · hút rồi khóa | 0,37 | 0,85 | Shadow Lance, shadow impact, pixel art | `room-dark-cast-1` / — / `room-dark-finish-1` |
| 2 / E | Ám Nguyệt — **Shadow Crescent** | Trăng khuyết lướt đi rồi quay về · hút rồi khóa | 0,44 / 0,83 | 1,31 | Shadow Crescent, shadow impact, pixel art | `room-dark-cast-1` / `room-dark-hit-2` / `room-dark-finish-2` |
| 3 / R | Ám Tam Trảo — **Shadow Triple Claw** | Ba vết cào quét ngang · hút rồi khóa | 0,35 / 0,55 / 0,74 | 1,22 | Shadow Triple Claw, shadow impact, pixel art | `room-dark-cast-1` / `room-dark-hit-3` / `room-dark-finish-3` |
| 4 / T | Ám Thiên Trụ — **Shadow Sky Pillar** | Cột năng lượng giáng từ trời · hút rồi khóa | 0,55 | 1,03 | Shadow Sky Pillar, shadow impact, pixel art | `room-dark-cast-1` / — / `room-dark-finish-1` |
| 5 / Y | Ám Liên Kích — **Shadow Ricochet** | Bật qua hai cánh rồi dội về tâm · hút rồi khóa | 0,39 / 0,68 / 0,96 | 1,44 | Shadow Ricochet, shadow impact, pixel art | `room-dark-cast-1` / `room-dark-hit-3` / `room-dark-finish-2` |
| 6 / C | Ám Bạo Chủng — **Shadow Burst Seed** | Gieo hạt rồi phát nổ lần hai · hút rồi khóa | 0,50 / 1,00 | 1,48 | Shadow Burst Seed, shadow impact, pixel art | `room-dark-cast-1` / `room-dark-hit-1` / `room-dark-finish-3` |
| 7 / X | Ám Toàn Phá — **Shadow Spiral Drill** | Mũi xoắn khoan qua bốn điểm · hút rồi khóa | 0,44 / 0,63 / 0,83 / 1,02 | 1,50 | Shadow Spiral Drill, shadow impact, pixel art | `room-dark-cast-1` / `room-dark-hit-3` / `room-dark-finish-1` |
| 8 / B | Ám Quạ Bóng Tối — **Shadow Raven** | Quạ thu cánh rồi lao vào mục tiêu · hút rồi khóa | 0,59 | 1,07 | Shadow Raven, dark raven swoop, pixel art | `room-dark-cast-1` / — / `room-dark-finish-2` |
| 9 / N | Ám Song Trảm — **Shadow Twin Slash** | Hai nhát cắt giao nhau · hút rồi khóa | 0,48 / 0,78 | 1,26 | Shadow Twin Slash, shadow impact, pixel art | `room-dark-cast-1` / `room-dark-hit-2` / `room-dark-finish-3` |

## 29 · ÁM  /  Khống chế

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Ám Lốc — **Shadow Vortex** | Xoáy siết bốn lần · hút rồi khóa | 0,57 / 0,85 / 1,13 / 1,42 | 2,03 | Shadow Vortex, shadow impact, pixel art | `room-dark-cast-2` / `room-dark-hit-2` / `room-dark-finish-2` |
| 2 / E | Ám Ngục — **Shadow Prison** | Lồng khép rồi vỡ tung · hút rồi khóa | 0,70 / 1,29 | 1,90 | Shadow Prison, shadow impact, pixel art | `room-dark-cast-2` / `room-dark-hit-3` / `room-dark-finish-3` |
| 3 / R | Ám Triều — **Shadow Advancing Wall** | Tường tràn qua bốn vị trí · hút rồi khóa | 0,52 / 0,76 / 1,00 / 1,24 | 1,85 | Shadow Advancing Wall, shadow impact, pixel art | `room-dark-cast-2` / `room-dark-hit-1` / `room-dark-finish-1` |
| 4 / T | Ám Tinh Vệ — **Shadow Satellites** | Ba vệ tinh lần lượt đánh xuống · hút rồi khóa | 0,61 / 0,92 / 1,22 | 1,83 | Shadow Satellites, shadow impact, pixel art | `room-dark-cast-2` / `room-dark-hit-3` / `room-dark-finish-2` |
| 5 / Y | Ám Xiềng — **Shadow Chains** | Xiềng chéo siết chặt hai lần · hút rồi khóa | 0,60 / 1,07 | 1,68 | Shadow Chains, shadow impact, pixel art | `room-dark-cast-2` / `room-dark-hit-1` / `room-dark-finish-3` |
| 6 / C | Ám Song Môn — **Shadow Twin Gates** | Hai cổng dồn lực về giữa · hút rồi khóa | 0,55 / 0,94 / 1,33 | 1,94 | Shadow Twin Gates, shadow impact, pixel art | `room-dark-cast-2` / `room-dark-hit-2` / `room-dark-finish-1` |
| 7 / X | Ám Đại Chung — **Shadow Resonant Bell** | Ba hồi chuông chấn động · hút rồi khóa | 0,74 / 1,22 / 1,70 | 2,31 | Shadow Resonant Bell, shadow impact, pixel art | `room-dark-cast-2` / `room-dark-hit-1` / `room-dark-finish-2` |
| 8 / B | Ám Nanh — **Shadow Fang Trap** | Bẫy răng cắn từ hai phía · hút rồi khóa | 0,61 / 1,11 | 1,72 | Shadow Fang Trap, shadow impact, pixel art | `room-dark-cast-2` / `room-dark-hit-2` / `room-dark-finish-3` |
| 9 / N | Ám Tam Xà — **Shadow Hydra** | Ba đầu rắn tấn công nối tiếp · hút rồi khóa | 0,72 / 1,05 / 1,37 | 1,98 | Shadow Hydra, shadow impact, pixel art | `room-dark-cast-2` / `room-dark-hit-3` / `room-dark-finish-1` |

## 30 · ÁM  /  Tuyệt kỹ

| Ô / phím | Tên Việt — English | Động tác | Trúng | Hết | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|
| 1 / Q | Ám Thần Chùy — **Shadow Sky Hammer** | Búa khổng lồ nện vỡ đất · hút rồi khóa | 0,85 | 1,67 | Shadow Sky Hammer, shadow impact, pixel art | `room-dark-cast-3` / — / `room-dark-finish-3` |
| 2 / E | Ám Song Long — **Shadow Twin Dragons** | Hai rồng trồi lên, lần lượt phun năng lượng · hút rồi khóa | 0,78 / 1,26 | 2,08 | Shadow Twin Dragons, shadow impact, pixel art | `room-dark-cast-3` / `room-dark-hit-1` / `room-dark-finish-1` |
| 3 / R | Ám Vạn Kiếm — **Shadow Blade Rain** | Năm đợt kiếm quét dọc chiến tuyến · hút rồi khóa | 0,68 / 0,87 / 1,07 / 1,26 / 1,46 | 2,28 | Shadow Blade Rain, shadow impact, pixel art | `room-dark-cast-3` / `room-dark-hit-2` / `room-dark-finish-2` |
| 4 / T | Ám Thần Mộc — **Shadow World Tree** | Cây thần bùng lên hai nhịp · hút rồi khóa | 0,81 / 1,29 | 2,11 | Shadow World Tree, shadow impact, pixel art | `room-dark-cast-3` / `room-dark-hit-1` / `room-dark-finish-3` |
| 5 / Y | Ám Nhật Thực — **Shadow Eclipse** | Thiên thể co sập trong một đòn · hút rồi khóa | 0,96 | 1,78 | Shadow Eclipse, shadow impact, pixel art | `room-dark-cast-3` / — / `room-dark-finish-1` |
| 6 / C | Ám Tinh Vũ — **Shadow Starfall** | Bốn sao rơi xen kẽ hai cánh · hút rồi khóa | 0,74 / 0,99 / 1,24 / 1,49 | 2,31 | Shadow Starfall, shadow impact, pixel art | `room-dark-cast-3` / `room-dark-hit-3` / `room-dark-finish-2` |
| 7 / X | Ám Cự Hàm — **Shadow Titan Jaws** | Hàm khổng lồ nghiền hai lần · hút rồi khóa | 0,87 / 1,36 | 2,18 | Shadow Titan Jaws, shadow impact, pixel art | `room-dark-cast-3` / `room-dark-hit-2` / `room-dark-finish-3` |
| 8 / B | Ám Thánh Điện — **Shadow Cathedral** | Hai trụ mở đường cho đòn ở giữa · hút rồi khóa | 0,76 / 1,09 / 1,42 | 2,24 | Shadow Cathedral, shadow impact, pixel art | `room-dark-cast-3` / `room-dark-hit-3` / `room-dark-finish-1` |
| 9 / N | Ám Tận Thế — **Shadow Apocalypse** | Hai cánh khép lại rồi tâm nổ kép · hút rồi khóa | 0,76 / 1,02 / 1,29 / 1,79 | 2,61 | Shadow Apocalypse, shadow impact, pixel art | `room-dark-cast-3` / `room-dark-hit-1` / `room-dark-finish-2` |
