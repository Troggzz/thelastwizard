# Thư viện 216 biến thể nguyên tố

Phòng **Chung** có [49 chiêu trên sáu trang](DANH_SACH_VFX_CHIEU.md), trong đó 16 chiêu ở trang 05–06. Gọi Hồn xuất hiện trên nhiều trang và chỉ được tính một lần. Tám phòng nguyên tố có 216 chiêu, mỗi phòng có 27 chiêu. Mỗi hệ có ba trang, lần lượt là Tốc kích, Khống chế và Tuyệt kỹ.

1. Nhấn **P** ở menu để vào phòng **Chung**. Dùng **[** và **]** để lùi hoặc tiến một phòng, hoặc nhấp vào tên phòng. Đổi phòng sẽ đặt lại sân tập và mở trang đầu của phòng đó.
2. Nhấn **Tab** để đổi trang trong phòng hiện tại. Thử từng ô từ trái sang phải bằng **1–9** hoặc phím chữ tương ứng. Mỗi cặp dưới đây chỉ cùng một ô, chỉ cần bấm một phím.

   **1–Q / 2–E / 3–R / 4–T / 5–Y / 6–C / 7–X / 8–B / 9–N**

3. Rê chuột lên ô để xem tên, mô tả, nhịp trúng và từ khóa. Nhấp vào ô để tung chiêu. **F** bật hoặc tắt quái tấn công, **Backspace** đặt lại sân và **Esc** rời phòng.

**Tổ hợp tùy chọn.** Chỉ trang **06 · Hợp thể** của phòng **Chung** nhận tổ hợp. **1+2** gọi Vân Long (Steam Dragon) và **3+4** gọi Đại Phá Lăng Kính (Prism Catastrophe). Nhấn phím thứ hai trong 90 ms khi vẫn giữ phím thứ nhất. Cả hai chiêu đều có ô đơn trên trang này. Trong tám phòng nguyên tố, mọi chiêu đều dùng phím đơn.

## Chọn phòng và tra mã chiêu

Chọn hệ rồi nhấn **Tab** để chuyển qua ba trang. Hai chữ số cuối của ID cho biết chiêu nằm ở trang nào. Ví dụ, **FIRE_03** là Phượng Trảo, thuộc trang Tốc kích của Hỏa. Nhấn **3** hoặc **R** để thử.

Xem [bảng đối chiếu 136 ảnh mới](VFX_DOI_CHIEU.md) cho các mã 01–07, 09 và 19–27. Ô 08 của mỗi hệ là linh thú. Các mã 10–18 thuộc trang Khống chế.

| Hệ | Tác động | Tốc kích | Khống chế | Tuyệt kỹ |
|---|---|---|---|---|
| Hỏa / Fire | Nổ hất văng | [FIRE_01–09](#fire-1) | [FIRE_10–18](#fire-2) | [FIRE_19–27](#fire-3) |
| Băng / Ice | Đóng băng | [ICE_01–09](#ice-1) | [ICE_10–18](#ice-2) | [ICE_19–27](#ice-3) |
| Lôi / Lightning | Giật tê | [STORM_01–09](#storm-1) | [STORM_10–18](#storm-2) | [STORM_19–27](#storm-3) |
| Thủy / Water | Đẩy theo dòng | [WATER_01–09](#water-1) | [WATER_10–18](#water-2) | [WATER_19–27](#water-3) |
| Phong / Wind | Cuốn vào tâm | [WIND_01–09](#wind-1) | [WIND_10–18](#wind-2) | [WIND_19–27](#wind-3) |
| Thổ / Earth | Làm choáng | [EARTH_01–09](#earth-1) | [EARTH_10–18](#earth-2) | [EARTH_19–27](#earth-3) |
| Quang / Radiant | Phá giáp | [LIGHT_01–09](#light-1) | [LIGHT_10–18](#light-2) | [LIGHT_19–27](#light-3) |
| Ám / Shadow | Hút rồi khóa | [DARK_01–09](#dark-1) | [DARK_10–18](#dark-2) | [DARK_19–27](#dark-3) |

## Đọc nhịp và thay âm thanh

Các mốc tính bằng giây trong game kể từ lúc tung chiêu. **Trúng** ghi từng thời điểm có thể gây sát thương nếu mục tiêu nằm trong vùng đánh. **Hết** ghi thời điểm kết thúc hiệu ứng. Khi đánh trúng, tiếng va chạm phát ở các nhịp đầu và tiếng kết phát ở nhịp cuối. Dấu “—” dành cho chiêu chỉ có một nhịp.

Cột cuối ghi tên tệp trong `assets/audio/mix/`, lược bỏ đuôi `.wav`. Muốn thay một âm riêng, dùng tên đó làm khóa trong `OVERRIDES` của [audio_config.py](audio_config.py). Nhấn **Ctrl+F** để tìm theo mã chiêu, tên Việt, tên Anh hoặc tên âm thanh.

<a id="fire-1"></a>

## 07 · HỎA  /  Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| FIRE_01 | 1 / Q | Hỏa Nha — **Fire Crow** | Quạ lửa lao tới, tung lông cháy · nổ hất văng | 0,34 | 0,82 | Fire Crow, fire impact, pixel art | `fire-01-cast` / — / `fire-01-finish` |
| FIRE_02 | 2 / E | Viêm Cước — **Flame Kick** | Bàn chân lửa đá móc thành vòng · nổ hất văng | 0,40 / 0,76 | 1,24 | Flame Kick, fire impact, pixel art | `fire-02-cast` / `fire-02-hit` / `fire-02-finish` |
| FIRE_03 | 3 / R | Phượng Trảo — **Phoenix Talons** | Móng phượng cào chéo ba nhịp · nổ hất văng | 0,32 / 0,50 / 0,68 | 1,16 | Phoenix Talons, fire impact, pixel art | `fire-03-cast` / `fire-03-hit` / `fire-03-finish` |
| FIRE_04 | 4 / T | Thiên Hỏa Trụ — **Lava Column** | Dung nham trút xuống thành vũng · nổ hất văng | 0,50 | 0,98 | Lava Column, fire impact, pixel art | `fire-04-cast` / — / `fire-04-finish` |
| FIRE_05 | 5 / Y | Hỏa Lôi Tử — **Cinder Bomb** | Bom than lăn vòng rồi nổ chùm · nổ hất văng | 0,36 / 0,62 / 0,88 | 1,36 | Cinder Bomb, fire impact, pixel art | `fire-05-cast` / `fire-05-hit` / `fire-05-finish` |
| FIRE_06 | 6 / C | Địa Hỏa Phun — **Flame Geysers** | Lửa phun so le từ khe đất · nổ hất văng | 0,46 / 0,92 | 1,40 | Flame Geysers, fire impact, pixel art | `fire-06-cast` / `fire-06-hit` / `fire-06-finish` |
| FIRE_07 | 7 / X | Bạo Viêm — **Fireburst** | Lửa co lại rồi nổ tung, khói cuộn · nổ hất văng | 0,40 / 0,58 / 0,76 / 0,94 | 1,42 | Fireburst, fire impact, pixel art | `fire-07-cast` / `fire-07-hit` / `fire-07-finish` |
| FIRE_08 | 8 / B | Hỏa Phượng Hoàng — **Phoenix** | Phượng trỗi dậy, bung quạt lửa · nổ hất văng | 0,52 | 1,08 | Phoenix, phoenix rising flame wings, pixel art | `fire-08-cast` / — / `beast-fire-impact` |
| FIRE_09 | 9 / N | Hỏa Long Thăng — **Rising Fire Dragon** | Rồng lửa vọt lên rồi cắm xuống · nổ hất văng | 0,44 / 0,72 | 1,20 | Rising Fire Dragon, fire impact, pixel art | `fire-09-cast` / `fire-09-hit` / `fire-09-finish` |

<a id="fire-2"></a>

## 08 · HỎA  /  Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| FIRE_10 | 1 / Q | Song Diệm Thăng Thiên — **Twin Flame Helix** | Hai dải lửa xoắn ngược lên trời · nổ hất văng | 0,52 / 0,78 / 1,04 / 1,30 | 1,91 | Twin Flame Helix, fire impact, pixel art | `fire-10-cast` / `fire-10-hit` / `fire-10-finish` |
| FIRE_11 | 2 / E | Dung Nham Hỏa Ngục — **Volcanic Furnace** | Sáu vòi lửa khép quanh lõi dung nham · nổ hất văng | 0,64 / 1,18 | 1,79 | Volcanic Furnace, fire impact, pixel art | `fire-11-cast` / `fire-11-hit` / `fire-11-finish` |
| FIRE_12 | 3 / R | Liệt Diệm Truy Kích — **Wildfire Stampede** | Sóng lửa đuổi nhau dọc mặt đất · nổ hất văng | 0,48 / 0,70 / 0,92 / 1,14 | 1,75 | Wildfire Stampede, fire impact, pixel art | `fire-12-cast` / `fire-12-hit` / `fire-12-finish` |
| FIRE_13 | 4 / T | Tam Tinh Phần Thế — **Molten Star Barrage** | Ba lõi dung nham lao xuống theo vòng cung · nổ hất văng | 0,56 / 0,84 / 1,12 | 1,73 | Molten Star Barrage, fire impact, pixel art | `fire-13-cast` / `fire-13-hit` / `fire-13-finish` |
| FIRE_14 | 5 / Y | Xích Than Thiêu Hồn — **Ember Shackles** | Hai chuỗi than đỏ quấn chéo mục tiêu · nổ hất văng | 0,55 / 0,98 | 1,59 | Ember Shackles, fire impact, pixel art | `fire-14-cast` / `fire-14-hit` / `fire-14-finish` |
| FIRE_15 | 6 / C | Song Lò Phun Lửa — **Twin Furnace Jets** | Hai lò phóng lửa từ hai bên vào giữa · nổ hất văng | 0,50 / 0,86 / 1,22 | 1,83 | Twin Furnace Jets, fire impact, pixel art | `fire-15-cast` / `fire-15-hit` / `fire-15-finish` |
| FIRE_16 | 7 / X | Thái Dương Bạo Phát — **Solar Flare Engine** | Mặt trời mọc gai, phun lửa xuống đất · nổ hất văng | 0,68 / 1,12 / 1,56 | 2,17 | Solar Flare Engine, fire impact, pixel art | `fire-16-cast` / `fire-16-hit` / `fire-16-finish` |
| FIRE_17 | 8 / B | Liệt Trảo Phần Thân — **Infernal Claw Trap** | Hai vuốt lửa trồi lên rồi quặp vào · nổ hất văng | 0,56 / 1,02 | 1,63 | Infernal Claw Trap, fire impact, pixel art | `fire-17-cast` / `fire-17-hit` / `fire-17-finish` |
| FIRE_18 | 9 / N | Tam Điểu Liệt Diệm — **Blazing Bird Descent** | Ba chim lửa lần lượt bổ nhào · nổ hất văng | 0,66 / 0,96 / 1,26 | 1,87 | Blazing Bird Descent, fire impact, pixel art | `fire-18-cast` / `fire-18-hit` / `fire-18-finish` |

<a id="fire-3"></a>

## 09 · HỎA  /  Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| FIRE_19 | 1 / Q | Lò Rèn Chùy — **Forge Hammer** | Búa nung nện tung tia lửa hình quạt · nổ hất văng | 0,78 | 1,60 | Forge Hammer, fire impact, pixel art | `fire-19-cast` / — / `fire-19-finish` |
| FIRE_20 | 2 / E | Song Phượng — **Twin Phoenix Dive** | Đôi phượng lao chéo, rải lông lửa · nổ hất văng | 0,72 / 1,16 | 1,98 | Twin Phoenix Dive, fire impact, pixel art | `fire-20-cast` / `fire-20-hit` / `fire-20-finish` |
| FIRE_21 | 3 / R | Lưu Hỏa Vũ — **Firestar Rain** | Sao lửa lớn nhỏ rơi lệch nhịp · nổ hất văng | 0,62 / 0,80 / 0,98 / 1,16 / 1,34 | 2,16 | Firestar Rain, fire impact, pixel art | `fire-21-cast` / `fire-21-hit` / `fire-21-finish` |
| FIRE_22 | 4 / T | Phù Tang Hỏa Thụ — **Sunfruit Tree** | Cây lửa mọc, từng quả mặt trời nổ · nổ hất văng | 0,74 / 1,18 | 2,00 | Sunfruit Tree, fire impact, pixel art | `fire-22-cast` / `fire-22-hit` / `fire-22-finish` |
| FIRE_23 | 5 / Y | Nhật Luân — **Solar Wheel** | Bánh xe lửa xoay nhanh rồi dập xuống · nổ hất văng | 0,88 | 1,70 | Solar Wheel, fire impact, pixel art | `fire-23-cast` / — / `fire-23-finish` |
| FIRE_24 | 6 / C | Vẫn Thạch — **Burning Meteor** | Đá cháy rơi chéo, khoét hố lửa · nổ hất văng | 0,68 / 0,91 / 1,14 / 1,37 | 2,19 | Burning Meteor, fire impact, pixel art | `fire-24-cast` / `fire-24-hit` / `fire-24-finish` |
| FIRE_25 | 7 / X | Lò Thiêu — **Furnace Gate** | Cửa lò hút vào rồi đóng sầm · nổ hất văng | 0,80 / 1,25 | 2,07 | Furnace Gate, fire impact, pixel art | `fire-25-cast` / `fire-25-hit` / `fire-25-finish` |
| FIRE_26 | 8 / B | Tam Hỏa Đăng — **Torch Wall** | Ba đuốc nối lửa thành tường · nổ hất văng | 0,70 / 1,00 / 1,30 | 2,12 | Torch Wall, fire impact, pixel art | `fire-26-cast` / `fire-26-hit` / `fire-26-finish` |
| FIRE_27 | 9 / N | Hỏa Tiên Cầu — **Chained Fireball** | Cầu lửa xoay theo xích, quăng chéo · nổ hất văng | 0,70 / 0,94 / 1,18 / 1,64 | 2,46 | Chained Fireball, fire impact, pixel art | `fire-27-cast` / `fire-27-hit` / `fire-27-finish` |

<a id="ice-1"></a>

## 10 · BĂNG  /  Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| ICE_01 | 1 / Q | Hàn Tiễn — **Frost Arrow** | Tên băng bay thẳng, cắm rồi nứt đôi · đóng băng | 0,36 | 0,84 | Frost Arrow, ice impact, pixel art | `ice-01-cast` / — / `ice-01-finish` |
| ICE_02 | 2 / E | Băng Liềm — **Ice Sickle** | Liềm băng bật ngược lên rồi gãy · đóng băng | 0,43 / 0,81 | 1,29 | Ice Sickle, ice impact, pixel art | `ice-02-cast` / `ice-02-hit` / `ice-02-finish` |
| ICE_03 | 3 / R | Tam Lăng — **Triple Icicles** | Ba trụ băng cắm xiên rồi cùng vỡ · đóng băng | 0,34 / 0,54 / 0,73 | 1,21 | Triple Icicles, ice impact, pixel art | `ice-03-cast` / `ice-03-hit` / `ice-03-finish` |
| ICE_04 | 4 / T | Băng Ấn — **Glacial Seal** | Khối băng sáu cạnh nện xuống, nứt vỡ · đóng băng | 0,54 | 1,02 | Glacial Seal, ice impact, pixel art | `ice-04-cast` / — / `ice-04-finish` |
| ICE_05 | 5 / Y | Tuyết Cầu Gai — **Spiked Snowball** | Cầu tuyết mọc gai rồi bung ra · đóng băng | 0,39 / 0,66 / 0,94 | 1,42 | Spiked Snowball, ice impact, pixel art | `ice-05-cast` / `ice-05-hit` / `ice-05-finish` |
| ICE_06 | 6 / C | Băng Liên — **Ice Lotus** | Sen băng bung cánh nhọn rồi rụng · đóng băng | 0,49 / 0,98 | 1,46 | Ice Lotus, ice impact, pixel art | `ice-06-cast` / `ice-06-hit` / `ice-06-finish` |
| ICE_07 | 7 / X | Sương Chấn — **Frost Wave** | Sương tỏa ngang, băng rạn trên đất · đóng băng | 0,43 / 0,62 / 0,81 / 1,01 | 1,49 | Frost Wave, ice impact, pixel art | `ice-07-cast` / `ice-07-hit` / `ice-07-finish` |
| ICE_08 | 8 / B | Băng Sói Tuyết — **Snow Wolf** | Sói vồ thấp, khép hai hàm băng · đóng băng | 0,43 | 0,96 | Snow Wolf, frost wolf ice fangs, pixel art | `ice-08-cast` / — / `beast-ice-impact` |
| ICE_09 | 9 / N | Băng Kiều — **Ice Bridge** | Cầu băng vươn dài rồi vỡ từng đoạn · đóng băng | 0,47 / 0,77 | 1,25 | Ice Bridge, ice impact, pixel art | `ice-09-cast` / `ice-09-hit` / `ice-09-finish` |

<a id="ice-2"></a>

## 11 · BĂNG  /  Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| ICE_10 | 1 / Q | Bão Đao Sương Giá — **Blizzard Knife Spiral** | Đao băng xoắn thành mưa từ trên cao · đóng băng | 0,56 / 0,83 / 1,11 / 1,39 | 2,00 | Blizzard Knife Spiral, ice impact, pixel art | `ice-10-cast` / `ice-10-hit` / `ice-10-finish` |
| ICE_11 | 2 / E | Tinh Thể Phong Quan — **Crystal Coffin** | Sáu tinh thể dựng lên rồi khép chặt · đóng băng | 0,68 / 1,26 | 1,87 | Crystal Coffin, ice impact, pixel art | `ice-11-cast` / `ice-11-hit` / `ice-11-finish` |
| ICE_12 | 3 / R | Địa Chấn Băng Gai — **Glacial Spike Surge** | Gai băng mọc xiên nối tiếp dưới chân · đóng băng | 0,51 / 0,75 / 0,98 / 1,22 | 1,83 | Glacial Spike Surge, ice impact, pixel art | `ice-12-cast` / `ice-12-hit` / `ice-12-finish` |
| ICE_13 | 4 / T | Tam Đinh Tuyết Lạc — **Icicle Guillotine** | Ba mũi băng dựng đứng rồi rơi thẳng · đóng băng | 0,60 / 0,90 / 1,20 | 1,81 | Icicle Guillotine, ice impact, pixel art | `ice-13-cast` / `ice-13-hit` / `ice-13-finish` |
| ICE_14 | 5 / Y | Song Kiều Đóng Băng — **Frost Arch Bind** | Hai cầu gai băng khóa từ hai bên · đóng băng | 0,59 / 1,05 | 1,66 | Frost Arch Bind, ice impact, pixel art | `ice-14-cast` / `ice-14-hit` / `ice-14-finish` |
| ICE_15 | 6 / C | Lăng Kính Song Kích — **Prismatic Ice Crossfire** | Hai vách pha lê bắn mũi băng giao nhau · đóng băng | 0,54 / 0,92 / 1,31 | 1,92 | Prismatic Ice Crossfire, ice impact, pixel art | `ice-15-cast` / `ice-15-hit` / `ice-15-finish` |
| ICE_16 | 7 / X | Lục Giác Tuyết Hoa — **Snowflake Resonance** | Hoa tuyết sáu cánh thả tinh thể xuống · đóng băng | 0,73 / 1,20 / 1,67 | 2,28 | Snowflake Resonance, ice impact, pixel art | `ice-16-cast` / `ice-16-hit` / `ice-16-finish` |
| ICE_17 | 8 / B | Hàn Nha Đoạn Mạch — **Frozen Pincer** | Hai hàng răng băng ép ngang mục tiêu · đóng băng | 0,60 / 1,09 | 1,70 | Frozen Pincer, ice impact, pixel art | `ice-17-cast` / `ice-17-hit` / `ice-17-finish` |
| ICE_18 | 9 / N | Tam Xà Hàn Ngọc — **Crystal Hydra** | Ba đầu rắn kết tinh lần lượt mổ xuống · đóng băng | 0,71 / 1,03 / 1,35 | 1,96 | Crystal Hydra, ice impact, pixel art | `ice-18-cast` / `ice-18-hit` / `ice-18-finish` |

<a id="ice-3"></a>

## 12 · BĂNG  /  Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| ICE_19 | 1 / Q | Sơn Băng Phủ — **Glacier Axe** | Rìu băng bổ dọc, rạch rãnh lạnh · đóng băng | 0,83 | 1,65 | Glacier Axe, ice impact, pixel art | `ice-19-cast` / — / `ice-19-finish` |
| ICE_20 | 2 / E | Song Tượng — **Twin Mammoths** | Hai voi băng húc vào giữa, vỡ vụn · đóng băng | 0,77 / 1,24 | 2,06 | Twin Mammoths, ice impact, pixel art | `ice-20-cast` / `ice-20-hit` / `ice-20-finish` |
| ICE_21 | 3 / R | Bạo Tuyết — **Blizzard Shards** | Phiến băng xoay, trút xiên xuống · đóng băng | 0,66 / 0,86 / 1,05 / 1,24 / 1,43 | 2,25 | Blizzard Shards, ice impact, pixel art | `ice-21-cast` / `ice-21-hit` / `ice-21-finish` |
| ICE_22 | 4 / T | Tuyết Tùng — **Frost Pine** | Thông băng mọc tầng, phóng lá kim · đóng băng | 0,79 / 1,26 | 2,08 | Frost Pine, ice impact, pixel art | `ice-22-cast` / `ice-22-hit` / `ice-22-finish` |
| ICE_23 | 5 / Y | Hàn Kính — **Frost Mirror** | Gương phản tia lạnh rồi vỡ · đóng băng | 0,94 | 1,76 | Frost Mirror, ice impact, pixel art | `ice-23-cast` / — / `ice-23-finish` |
| ICE_24 | 6 / C | Tuệ Tinh Băng — **Ice Comet** | Sao chổi tăng tốc, rải mảnh băng · đóng băng | 0,73 / 0,97 / 1,22 / 1,47 | 2,29 | Ice Comet, ice impact, pixel art | `ice-24-cast` / `ice-24-hit` / `ice-24-finish` |
| ICE_25 | 7 / X | Băng Quan — **Ice Coffin** | Hai nửa quan tài băng kẹp lại rồi vỡ · đóng băng | 0,86 / 1,34 | 2,16 | Ice Coffin, ice impact, pixel art | `ice-25-cast` / `ice-25-hit` / `ice-25-finish` |
| ICE_26 | 8 / B | Băng Bích — **Glacial Walls** | Ba vách băng trồi so le rồi đổ · đóng băng | 0,75 / 1,07 / 1,39 | 2,21 | Glacial Walls, ice impact, pixel art | `ice-26-cast` / `ice-26-hit` / `ice-26-finish` |
| ICE_27 | 9 / N | Băng Luân — **Ice Saw** | Đĩa băng cưa chéo, văng răng cưa · đóng băng | 0,75 / 1,01 / 1,26 / 1,75 | 2,57 | Ice Saw, ice impact, pixel art | `ice-27-cast` / `ice-27-hit` / `ice-27-finish` |

<a id="storm-1"></a>

## 13 · LÔI  /  Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| STORM_01 | 1 / Q | Lôi Cầu Nhảy — **Bouncing Ball Lightning** | Cầu điện nảy ba lần, tỏa tia ngang · giật tê | 0,31 | 0,79 | Bouncing Ball Lightning, lightning impact, pixel art | `storm-01-cast` / — / `storm-01-finish` |
| STORM_02 | 2 / E | Nghịch Lôi — **Upward Lightning** | Sét từ đất phóng ngược lên trời · giật tê | 0,36 / 0,68 | 1,16 | Upward Lightning, lightning impact, pixel art | `storm-02-cast` / `storm-02-hit` / `storm-02-finish` |
| STORM_03 | 3 / R | Tam Liên Điểm — **Lightning Triangle** | Sét nối ba điểm thành tam giác · giật tê | 0,29 / 0,45 / 0,61 | 1,09 | Lightning Triangle, lightning impact, pixel art | `storm-03-cast` / `storm-03-hit` / `storm-03-finish` |
| STORM_04 | 4 / T | Lôi Phạt — **Thunderbolt** | Sét giáng từ mây, bò sang hai bên · giật tê | 0,45 | 0,93 | Thunderbolt, lightning impact, pixel art | `storm-04-cast` / — / `storm-04-finish` |
| STORM_05 | 5 / Y | Điện Nhện — **Spark Spider** | Nhện điện nhảy hai lần rồi bám giật · giật tê | 0,32 / 0,56 / 0,79 | 1,27 | Spark Spider, lightning impact, pixel art | `storm-05-cast` / `storm-05-hit` / `storm-05-finish` |
| STORM_06 | 6 / C | Lôi Võng — **Electric Net** | Lưới điện giăng ngang, đứt từng mắt · giật tê | 0,41 / 0,83 | 1,31 | Electric Net, lightning impact, pixel art | `storm-06-cast` / `storm-06-hit` / `storm-06-finish` |
| STORM_07 | 7 / X | Điện Bạo — **Electric Burst** | Cầu điện hút tia rồi nổ lóe sáng · giật tê | 0,36 / 0,52 / 0,68 / 0,85 | 1,33 | Electric Burst, lightning impact, pixel art | `storm-07-cast` / `storm-07-hit` / `storm-07-finish` |
| STORM_08 | 8 / B | Lôi Bạch Hổ — **White Tiger** | Hổ bổ chéo, xé ba vệt sét · giật tê | 0,34 | 0,82 | White Tiger, thunder tiger triple claw, pixel art | `storm-08-cast` / — / `beast-storm-impact` |
| STORM_09 | 9 / N | Lôi Khiêu — **Lightning Leap** | Sét nhảy qua ba điểm rồi giáng · giật tê | 0,40 / 0,65 | 1,13 | Lightning Leap, lightning impact, pixel art | `storm-09-cast` / `storm-09-hit` / `storm-09-finish` |

<a id="storm-2"></a>

## 14 · LÔI  /  Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| STORM_10 | 1 / Q | Tam Luân Tụ Điện — **Thunder Dynamo** | Ba bánh sét quay rồi đánh điện xuống · giật tê | 0,47 / 0,70 / 0,94 / 1,17 | 1,78 | Thunder Dynamo, lightning impact, pixel art | `storm-10-cast` / `storm-10-hit` / `storm-10-finish` |
| STORM_11 | 2 / E | Song Cực Lôi Đình — **Voltaic Pylon Trap** | Hai cột điện phóng sét chéo vào tâm · giật tê | 0,58 / 1,06 | 1,67 | Voltaic Pylon Trap, lightning impact, pixel art | `storm-11-cast` / `storm-11-hit` / `storm-11-finish` |
| STORM_12 | 3 / R | Thiểm Điện Càn Quét — **Lightning Front** | Ba tia ngang dẫn sét quét dọc đất · giật tê | 0,43 / 0,63 / 0,83 / 1,03 | 1,64 | Lightning Front, lightning impact, pixel art | `storm-12-cast` / `storm-12-hit` / `storm-12-finish` |
| STORM_13 | 4 / T | Tam Nhãn Thiên Lôi — **Storm Eye Battery** | Ba mắt điện nhấp nhô rồi giáng sét · giật tê | 0,50 / 0,76 / 1,01 | 1,62 | Storm Eye Battery, lightning impact, pixel art | `storm-13-cast` / `storm-13-hit` / `storm-13-finish` |
| STORM_14 | 5 / Y | Song Câu Dẫn Lôi — **Arc Hook Bind** | Hai móc điện nối tia sét gấp khúc · giật tê | 0,50 / 0,88 | 1,49 | Arc Hook Bind, lightning impact, pixel art | `storm-14-cast` / `storm-14-hit` / `storm-14-finish` |
| STORM_15 | 6 / C | Lưỡng Cực Từ Trường — **Magnetic Crossfire** | Hai rôto điện lần lượt phóng hồ quang · giật tê | 0,45 / 0,77 / 1,10 | 1,71 | Magnetic Crossfire, lightning impact, pixel art | `storm-15-cast` / `storm-15-hit` / `storm-15-finish` |
| STORM_16 | 7 / X | Ngũ Vân Chấn Thiên — **Thundercloud Chorus** | Năm cầu điện tạo mây rồi giáng sét · giật tê | 0,61 / 1,01 / 1,40 | 2,01 | Thundercloud Chorus, lightning impact, pixel art | `storm-16-cast` / `storm-16-hit` / `storm-16-finish` |
| STORM_17 | 8 / B | Đoản Mạch Song Kìm — **Short Circuit Pincer** | Hai kìm điện kẹp chặt rồi phóng điện · giật tê | 0,50 / 0,92 | 1,53 | Short Circuit Pincer, lightning impact, pixel art | `storm-17-cast` / `storm-17-hit` / `storm-17-finish` |
| STORM_18 | 9 / N | Tam Giác Lôi Thú — **Thunder Horn Trinity** | Ba đầu thú sừng điện đánh xuống · giật tê | 0,59 / 0,86 / 1,13 | 1,74 | Thunder Horn Trinity, lightning impact, pixel art | `storm-18-cast` / `storm-18-hit` / `storm-18-finish` |

<a id="storm-3"></a>

## 15 · LÔI  /  Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| STORM_19 | 1 / Q | Lôi Cổ — **Thunder Drum** | Trống trời dội sóng sét một hồi · giật tê | 0,70 | 1,52 | Thunder Drum, lightning impact, pixel art | `storm-19-cast` / — / `storm-19-finish` |
| STORM_20 | 2 / E | Song Lôi Báo — **Twin Storm Cats** | Hai báo lướt zíc zắc, chạm tóe điện · giật tê | 0,65 / 1,04 | 1,86 | Twin Storm Cats, lightning impact, pixel art | `storm-20-cast` / `storm-20-hit` / `storm-20-finish` |
| STORM_21 | 3 / R | Vạn Đinh Lôi — **Lightning Spikes** | Đinh sét cắm xuống, nối dòng điện · giật tê | 0,56 / 0,72 / 0,88 / 1,04 / 1,21 | 2,03 | Lightning Spikes, lightning impact, pixel art | `storm-21-cast` / `storm-21-hit` / `storm-21-finish` |
| STORM_22 | 4 / T | Dẫn Lôi Tháp — **Lightning Tower** | Tháp hút sét rồi phóng ra nhiều phía · giật tê | 0,67 / 1,06 | 1,88 | Lightning Tower, lightning impact, pixel art | `storm-22-cast` / `storm-22-hit` / `storm-22-finish` |
| STORM_23 | 5 / Y | Từ Trường Hoàn — **Magnetic Rings** | Ba vòng điện xoay lệch rồi kẹp lại · giật tê | 0,79 | 1,61 | Magnetic Rings, lightning impact, pixel art | `storm-23-cast` / — / `storm-23-finish` |
| STORM_24 | 6 / C | Lôi Chùy Tử — **Thunder Core** | Lõi điện rơi giật khúc, tỏa sét · giật tê | 0,61 / 0,82 / 1,03 / 1,23 | 2,05 | Thunder Core, lightning impact, pixel art | `storm-24-cast` / `storm-24-hit` / `storm-24-finish` |
| STORM_25 | 7 / X | Lôi Kìm — **Volt Pincers** | Đôi càng kẹp rồi phóng điện · giật tê | 0,72 / 1,12 | 1,94 | Volt Pincers, lightning impact, pixel art | `storm-25-cast` / `storm-25-hit` / `storm-25-finish` |
| STORM_26 | 8 / B | Tam Cực — **Arc Coils** | Hồ quang nhảy giữa ba cuộn điện · giật tê | 0,63 / 0,90 / 1,17 | 1,99 | Arc Coils, lightning impact, pixel art | `storm-26-cast` / `storm-26-hit` / `storm-26-finish` |
| STORM_27 | 9 / N | Lôi Toa — **Volt Shuttle** | Thoi điện xoáy tới, kéo đứt dây · giật tê | 0,63 / 0,85 / 1,06 / 1,48 | 2,30 | Volt Shuttle, lightning impact, pixel art | `storm-27-cast` / `storm-27-hit` / `storm-27-finish` |

<a id="water-1"></a>

## 16 · THỦY  /  Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WATER_01 | 1 / Q | Ngư Tiễn — **Koi Arrow** | Cá chép lượn sóng, vỡ thành vòng nước · đẩy theo dòng | 0,35 | 0,83 | Koi Arrow, water impact, pixel art | `water-01-cast` / — / `water-01-finish` |
| WATER_02 | 2 / E | Thủy Luân — **Waterwheel** | Guồng nước lăn lên, đổ thành màn · đẩy theo dòng | 0,42 / 0,79 | 1,27 | Waterwheel, water impact, pixel art | `water-02-cast` / `water-02-hit` / `water-02-finish` |
| WATER_03 | 3 / R | Tam Tiên — **Triple Water Whip** | Ba roi nước quất nối nhau từ trên · đẩy theo dòng | 0,33 / 0,52 / 0,71 | 1,19 | Triple Water Whip, water impact, pixel art | `water-03-cast` / `water-03-hit` / `water-03-finish` |
| WATER_04 | 4 / T | Thác Trời — **Sky Waterfall** | Thác đổ thẳng, bọt tung thành sóng · đẩy theo dòng | 0,52 | 1,00 | Sky Waterfall, water impact, pixel art | `water-04-cast` / — / `water-04-finish` |
| WATER_05 | 5 / Y | Bong Bóng Trói — **Bubble Trap** | Bóng nước nhấp nhô, bọc đích rồi nổ · đẩy theo dòng | 0,37 / 0,64 / 0,92 | 1,40 | Bubble Trap, water impact, pixel art | `water-05-cast` / `water-05-hit` / `water-05-finish` |
| WATER_06 | 6 / C | Dũng Tuyền — **Crown Fountain** | Suối phun thành vương miện rồi đổ mưa · đẩy theo dòng | 0,48 / 0,96 | 1,44 | Crown Fountain, water impact, pixel art | `water-06-cast` / `water-06-hit` / `water-06-finish` |
| WATER_07 | 7 / X | Sóng Vỗ — **Breaker Wave** | Sóng cuộn cao, úp xuống rồi lan rộng · đẩy theo dòng | 0,42 / 0,60 / 0,79 / 0,98 | 1,46 | Breaker Wave, water impact, pixel art | `water-07-cast` / `water-07-hit` / `water-07-finish` |
| WATER_08 | 8 / B | Thủy Cá Voi Thần — **Divine Whale** | Cá voi vượt sóng, đập triều về trước · đẩy theo dòng | 0,76 | 1,37 | Divine Whale, whale breach tidal wave, pixel art | `water-08-cast` / — / `beast-water-impact` |
| WATER_09 | 9 / N | Kình Dược — **Whale Breach** | Cá voi phóng lên rồi đập tung nước · đẩy theo dòng | 0,46 / 0,75 | 1,23 | Whale Breach, water impact, pixel art | `water-09-cast` / `water-09-hit` / `water-09-finish` |

<a id="water-2"></a>

## 17 · THỦY  /  Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WATER_10 | 1 / Q | Hải Nhãn Thôn Phệ — **Maelstrom Sinkhole** | Ba dòng nước xoáy sát đất hút vào tâm · đẩy theo dòng | 0,54 / 0,81 / 1,08 / 1,35 | 1,96 | Maelstrom Sinkhole, water impact, pixel art | `water-10-cast` / `water-10-hit` / `water-10-finish` |
| WATER_11 | 2 / E | Thủy Cầu Giam Giữ — **Bubble Prison** | Bong bóng khổng lồ co lại quanh quái · đẩy theo dòng | 0,67 / 1,23 | 1,84 | Bubble Prison, water impact, pixel art | `water-11-cast` / `water-11-hit` / `water-11-finish` |
| WATER_12 | 3 / R | Trùng Dương Sóng Thần — **Twin Breaker Tsunami** | Hai ngọn sóng cuộn tràn về phía trước · đẩy theo dòng | 0,50 / 0,73 / 0,96 / 1,19 | 1,80 | Twin Breaker Tsunami, water impact, pixel art | `water-12-cast` / `water-12-hit` / `water-12-finish` |
| WATER_13 | 4 / T | Tam Châu Vượt Sóng — **Tidal Pearl Volley** | Ba ngọc nước bật thành vòng cung · đẩy theo dòng | 0,58 / 0,87 / 1,16 | 1,77 | Tidal Pearl Volley, water impact, pixel art | `water-13-cast` / `water-13-hit` / `water-13-finish` |
| WATER_14 | 5 / Y | Song Đái Hồi Lưu — **Undertow Ribbons** | Hai dải nước uốn vòng cuốn lấy địch · đẩy theo dòng | 0,57 / 1,02 | 1,63 | Undertow Ribbons, water impact, pixel art | `water-14-cast` / `water-14-hit` / `water-14-finish` |
| WATER_15 | 6 / C | Song Triều Hợp Kích — **Converging Breakers** | Hai đầu sóng ép vào rồi phóng nước · đẩy theo dòng | 0,52 / 0,89 / 1,27 | 1,88 | Converging Breakers, water impact, pixel art | `water-15-cast` / `water-15-hit` / `water-15-finish` |
| WATER_16 | 7 / X | Hải Triều Cộng Hưởng — **Tidal Resonance** | Gợn nước dâng lên thành từng hồi · đẩy theo dòng | 0,71 / 1,16 / 1,62 | 2,23 | Tidal Resonance, water impact, pixel art | `water-16-cast` / `water-16-hit` / `water-16-finish` |
| WATER_17 | 8 / B | Song Toàn Kích Lãng — **Whirlpool Pincer** | Hai xoáy nước đối chiều kẹp vào · đẩy theo dòng | 0,58 / 1,06 | 1,67 | Whirlpool Pincer, water impact, pixel art | `water-17-cast` / `water-17-hit` / `water-17-finish` |
| WATER_18 | 9 / N | Tam Đầu Hải Xà — **Sea Serpent Trio** | Ba cổ rắn nước uốn mình rồi quật xuống · đẩy theo dòng | 0,69 / 1,00 / 1,31 | 1,92 | Sea Serpent Trio, water impact, pixel art | `water-18-cast` / `water-18-hit` / `water-18-finish` |

<a id="water-3"></a>

## 18 · THỦY  /  Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WATER_19 | 1 / Q | Hải Miêu — **Anchor Drop** | Neo rơi, xích giật tung nước · đẩy theo dòng | 0,81 | 1,63 | Anchor Drop, water impact, pixel art | `water-19-cast` / — / `water-19-finish` |
| WATER_20 | 2 / E | Song Ngư — **Twin Koi Spiral** | Đôi cá xoay quanh đích, xoáy sập · đẩy theo dòng | 0,75 / 1,21 | 2,03 | Twin Koi Spiral, water impact, pixel art | `water-20-cast` / `water-20-hit` / `water-20-finish` |
| WATER_21 | 3 / R | Châm Vũ — **Needle Rain** | Mưa kim nước dày, gợn khắp mặt đất · đẩy theo dòng | 0,64 / 0,83 / 1,02 / 1,21 / 1,39 | 2,21 | Needle Rain, water impact, pixel art | `water-21-cast` / `water-21-hit` / `water-21-finish` |
| WATER_22 | 4 / T | San Hô — **Coral Lash** | Xúc tu san hô quất rồi rút vào xoáy · đẩy theo dòng | 0,77 / 1,23 | 2,05 | Coral Lash, water impact, pixel art | `water-22-cast` / `water-22-hit` / `water-22-finish` |
| WATER_23 | 5 / Y | Nguyệt Đàm — **Moon Pool** | Giọt lớn rơi vào hồ, sóng tròn lan · đẩy theo dòng | 0,92 | 1,74 | Moon Pool, water impact, pixel art | `water-23-cast` / — / `water-23-finish` |
| WATER_24 | 6 / C | Giọt Thiên Hà — **Celestial Drop** | Giọt khổng lồ rơi, bắn thành vành · đẩy theo dòng | 0,71 / 0,95 / 1,19 / 1,42 | 2,24 | Celestial Drop, water impact, pixel art | `water-24-cast` / `water-24-hit` / `water-24-finish` |
| WATER_25 | 7 / X | Kình Khẩu — **Whale Maw** | Miệng cá voi ngoạm từ dưới lên · đẩy theo dòng | 0,83 / 1,30 | 2,12 | Whale Maw, water impact, pixel art | `water-25-cast` / `water-25-hit` / `water-25-finish` |
| WATER_26 | 8 / B | Tam Trùng Lãng — **Triple Tide** | Ba lớp sóng dâng nối nhau rồi đổ · đẩy theo dòng | 0,73 / 1,04 / 1,35 | 2,17 | Triple Tide, water impact, pixel art | `water-26-cast` / `water-26-hit` / `water-26-finish` |
| WATER_27 | 9 / N | Qua Lưu — **Water Drill** | Xoáy nước khoan xiên, bắn tia ra · đẩy theo dòng | 0,73 / 0,98 / 1,23 / 1,71 | 2,53 | Water Drill, water impact, pixel art | `water-27-cast` / `water-27-hit` / `water-27-finish` |

<a id="wind-1"></a>

## 19 · PHONG  /  Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WIND_01 | 1 / Q | Phong Nhẫn — **Wind Shuriken** | Phi tiêu xoay tít, tách ba vệt gió · cuốn vào tâm | 0,32 | 0,80 | Wind Shuriken, wind impact, pixel art | `wind-01-cast` / — / `wind-01-finish` |
| WIND_02 | 2 / E | Toàn Phong — **Rising Tornado** | Lốc cuốn lá từ đất vươn cao · cuốn vào tâm | 0,38 / 0,71 | 1,19 | Rising Tornado, wind impact, pixel art | `wind-02-cast` / `wind-02-hit` / `wind-02-finish` |
| WIND_03 | 3 / R | Liễu Diệp Trảm — **Willow Slash** | Ba nét chém lóe, lá đứt đôi · cuốn vào tâm | 0,30 / 0,47 / 0,64 | 1,12 | Willow Slash, wind impact, pixel art | `wind-03-cast` / `wind-03-hit` / `wind-03-finish` |
| WIND_04 | 4 / T | Thiên Nhãn Phong — **Sky Funnel** | Vòi rồng chạm đất rồi rút ngược · cuốn vào tâm | 0,47 | 0,95 | Sky Funnel, wind impact, pixel art | `wind-04-cast` / — / `wind-04-finish` |
| WIND_05 | 5 / Y | Hồi Phong Tiêu — **Wind Boomerang** | Phi tiêu bay cong rồi lượn về · cuốn vào tâm | 0,34 / 0,58 / 0,83 | 1,31 | Wind Boomerang, wind impact, pixel art | `wind-05-cast` / `wind-05-hit` / `wind-05-finish` |
| WIND_06 | 6 / C | Liên Hoàn Khí — **Air Rings** | Ba vòng khí nổ lan từ tâm · cuốn vào tâm | 0,43 / 0,86 | 1,34 | Air Rings, wind impact, pixel art | `wind-06-cast` / `wind-06-hit` / `wind-06-finish` |
| WIND_07 | 7 / X | Khí Bạo — **Air Burst** | Khí nén bật tung, đẩy bụi ra ngoài · cuốn vào tâm | 0,38 / 0,55 / 0,71 / 0,88 | 1,36 | Air Burst, wind impact, pixel art | `wind-07-cast` / `wind-07-hit` / `wind-07-finish` |
| WIND_08 | 8 / B | Phong Đại Bàng — **Eagle** | Bổ nhào, cuốn quái lên cao rồi quật xuống · cuốn vào tâm | 0,39 | 1,06 | Eagle, eagle talon dive cyclone slam, pixel art | `wind-08-cast` / — / `beast-wind-impact` |
| WIND_09 | 9 / N | Ưng Kích — **Hawk Dive** | Chim ưng vút cao rồi bổ nhào · cuốn vào tâm | 0,41 / 0,68 | 1,16 | Hawk Dive, wind impact, pixel art | `wind-09-cast` / `wind-09-hit` / `wind-09-finish` |

<a id="wind-2"></a>

## 20 · PHONG  /  Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WIND_10 | 1 / Q | Cuồng Phong Thăng Thiên — **Rising Tornado** | Ba luồng gió xoắn thành vòi rồng · cuốn vào tâm | 0,49 / 0,73 / 0,98 / 1,22 | 1,83 | Rising Tornado, wind impact, pixel art | `wind-10-cast` / `wind-10-hit` / `wind-10-finish` |
| WIND_11 | 2 / E | Song Hoàn Phong Tỏa — **Cyclone Blade Ring** | Hai lưỡi gió quay thành vòng khép kín · cuốn vào tâm | 0,60 / 1,11 | 1,72 | Cyclone Blade Ring, wind impact, pixel art | `wind-11-cast` / `wind-11-hit` / `wind-11-finish` |
| WIND_12 | 3 / R | Tam Nhận Phá Không — **Gale Crescent Front** | Ba lưỡi gió cong quét ngang chiến tuyến · cuốn vào tâm | 0,45 / 0,66 / 0,86 / 1,07 | 1,68 | Gale Crescent Front, wind impact, pixel art | `wind-12-cast` / `wind-12-hit` / `wind-12-finish` |
| WIND_13 | 4 / T | Tam Liêm Truy Ảnh — **Orbiting Wind Scythes** | Ba lưỡi liềm quay rồi lao vào đích · cuốn vào tâm | 0,53 / 0,79 / 1,05 | 1,66 | Orbiting Wind Scythes, wind impact, pixel art | `wind-13-cast` / `wind-13-hit` / `wind-13-finish` |
| WIND_14 | 5 / Y | Tơ Gió Triền Thân — **Wind Thread Bind** | Hai dải gió lượn sóng siết từ hai phía · cuốn vào tâm | 0,52 / 0,92 | 1,53 | Wind Thread Bind, wind impact, pixel art | `wind-14-cast` / `wind-14-hit` / `wind-14-finish` |
| WIND_15 | 6 / C | Song Dực Phá Vân — **Gale Wing Crossfire** | Hai cánh lông vũ phóng luồng gió · cuốn vào tâm | 0,47 / 0,81 / 1,15 | 1,76 | Gale Wing Crossfire, wind impact, pixel art | `wind-15-cast` / `wind-15-hit` / `wind-15-finish` |
| WIND_16 | 7 / X | Tam Tầng Không Chấn — **Air Pressure Pulse** | Ba tầng khí xoáy dồn áp suất xuống · cuốn vào tâm | 0,64 / 1,05 / 1,47 | 2,08 | Air Pressure Pulse, wind impact, pixel art | `wind-16-cast` / `wind-16-hit` / `wind-16-finish` |
| WIND_17 | 8 / B | Hồi Liêm Đoạn Phong — **Reaping Wind Trap** | Hai lưỡi cong móc từ dưới lên · cuốn vào tâm | 0,53 / 0,96 | 1,57 | Reaping Wind Trap, wind impact, pixel art | `wind-17-cast` / `wind-17-hit` / `wind-17-finish` |
| WIND_18 | 9 / N | Tam Vũ Xuyên Vân — **Falcon Feather Dive** | Ba chùm lông vũ bổ chéo theo nhịp · cuốn vào tâm | 0,62 / 0,90 / 1,18 | 1,79 | Falcon Feather Dive, wind impact, pixel art | `wind-18-cast` / `wind-18-hit` / `wind-18-finish` |

<a id="wind-3"></a>

## 21 · PHONG  /  Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WIND_19 | 1 / Q | Ba Tiêu Phiến — **Giant Leaf Fan** | Quạt lá đập xuống, đẩy gió tràn · cuốn vào tâm | 0,73 | 1,55 | Giant Leaf Fan, wind impact, pixel art | `wind-19-cast` / — / `wind-19-finish` |
| WIND_20 | 2 / E | Song Hạc — **Twin Cranes** | Đôi hạc quạt cánh, lông bay tỏa · cuốn vào tâm | 0,68 / 1,09 | 1,91 | Twin Cranes, wind impact, pixel art | `wind-20-cast` / `wind-20-hit` / `wind-20-finish` |
| WIND_21 | 3 / R | Vạn Diệp — **Leaf Storm** | Đàn lá xoáy chém nhiều lượt · cuốn vào tâm | 0,58 / 0,75 / 0,92 / 1,09 / 1,26 | 2,08 | Leaf Storm, wind impact, pixel art | `wind-21-cast` / `wind-21-hit` / `wind-21-finish` |
| WIND_22 | 4 / T | Bồ Công Anh — **Dandelion Blast** | Bông hoa tung hạt nổ li ti · cuốn vào tâm | 0,70 / 1,11 | 1,93 | Dandelion Blast, wind impact, pixel art | `wind-22-cast` / `wind-22-hit` / `wind-22-finish` |
| WIND_23 | 5 / Y | Phong Linh — **Wind Chime** | Chuông ngân, sóng âm ép xuống · cuốn vào tâm | 0,83 | 1,65 | Wind Chime, wind impact, pixel art | `wind-23-cast` / — / `wind-23-finish` |
| WIND_24 | 6 / C | Lưu Phong — **Vortex Drill** | Gió xoáy khoan xuống, thổi dạt bụi · cuốn vào tâm | 0,64 / 0,86 / 1,07 / 1,29 | 2,11 | Vortex Drill, wind impact, pixel art | `wind-24-cast` / `wind-24-hit` / `wind-24-finish` |
| WIND_25 | 7 / X | Chân Không — **Vacuum Dome** | Vòm khí khép, hút bụi rồi nổ · cuốn vào tâm | 0,75 / 1,17 | 1,99 | Vacuum Dome, wind impact, pixel art | `wind-25-cast` / `wind-25-hit` / `wind-25-finish` |
| WIND_26 | 8 / B | Tam Long Quyển — **Triple Twister** | Ba lốc đan nhau, nhập một rồi tan · cuốn vào tâm | 0,66 / 0,94 / 1,22 | 2,04 | Triple Twister, wind impact, pixel art | `wind-26-cast` / `wind-26-hit` / `wind-26-finish` |
| WIND_27 | 9 / N | Khổng Tước Luân — **Peacock Wheel** | Lông công xòe vòng, lia chéo rồi rơi · cuốn vào tâm | 0,66 / 0,88 / 1,11 / 1,54 | 2,36 | Peacock Wheel, wind impact, pixel art | `wind-27-cast` / `wind-27-hit` / `wind-27-finish` |

<a id="earth-1"></a>

## 22 · THỔ  /  Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| EARTH_01 | 1 / Q | Lăn Thạch — **Rolling Boulder** | Đá lăn nảy, để rãnh rồi vỡ bốn mảnh · làm choáng | 0,38 | 0,86 | Rolling Boulder, earth impact, pixel art | `earth-01-cast` / — / `earth-01-finish` |
| EARTH_02 | 2 / E | Thạch Quyền — **Rock Uppercut** | Nắm đấm đá trồi lên rồi rút xuống · làm choáng | 0,45 / 0,85 | 1,33 | Rock Uppercut, earth impact, pixel art | `earth-02-cast` / `earth-02-hit` / `earth-02-finish` |
| EARTH_03 | 3 / R | Tam Nham Đinh — **Stone Stakes** | Ba cọc đá nện nối nhau, đất văng · làm choáng | 0,36 / 0,56 / 0,76 | 1,24 | Stone Stakes, earth impact, pixel art | `earth-03-cast` / `earth-03-hit` / `earth-03-finish` |
| EARTH_04 | 4 / T | Trấn Sơn — **Mountain Drop** | Núi đổ bóng rồi rơi vỡ thành tảng · làm choáng | 0,56 | 1,04 | Mountain Drop, earth impact, pixel art | `earth-04-cast` / — / `earth-04-finish` |
| EARTH_05 | 5 / Y | Nê Đạn — **Mud Shot** | Cục bùn rơi nặng, bẹp trên đất · làm choáng | 0,40 / 0,69 / 0,99 | 1,47 | Mud Shot, earth impact, pixel art | `earth-05-cast` / `earth-05-hit` / `earth-05-finish` |
| EARTH_06 | 6 / C | Thạch Lâm — **Stone Spires** | Gai đá trồi từ tâm rồi sụt xuống · làm choáng | 0,52 / 1,03 | 1,51 | Stone Spires, earth impact, pixel art | `earth-06-cast` / `earth-06-hit` / `earth-06-finish` |
| EARTH_07 | 7 / X | Địa Chấn — **Earthquake** | Đất nứt, từng tấm dựng lên rồi sập · làm choáng | 0,45 / 0,65 / 0,85 / 1,05 | 1,53 | Earthquake, earth impact, pixel art | `earth-07-cast` / `earth-07-hit` / `earth-07-finish` |
| EARTH_08 | 8 / B | Thổ Tê Giác Cổ Đại — **Ancient Rhino** | Tê giác húc bật từng phiến đá · làm choáng | 0,59 | 1,14 | Ancient Rhino, earth rhino charge fissure, pixel art | `earth-08-cast` / — / `beast-earth-impact` |
| EARTH_09 | 9 / N | Thạch Mãng — **Rock Python** | Trăn đá uốn mình rồi khoan xuống · làm choáng | 0,49 / 0,81 | 1,29 | Rock Python, earth impact, pixel art | `earth-09-cast` / `earth-09-hit` / `earth-09-finish` |

<a id="earth-2"></a>

## 23 · THỔ  /  Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| EARTH_10 | 1 / Q | Cửu Thạch Quỹ Đạo — **Boulder Orbit** | Chín tảng đá xoay vòng rồi co vào tâm · làm choáng | 0,58 / 0,87 / 1,16 / 1,46 | 2,07 | Boulder Orbit, earth impact, pixel art | `earth-10-cast` / `earth-10-hit` / `earth-10-finish` |
| EARTH_11 | 2 / E | Thạch Mộ Phong Ấn — **Stone Sarcophagus** | Hai vách đá gai cùng nắp đá khép lại · làm choáng | 0,72 / 1,32 | 1,93 | Stone Sarcophagus, earth impact, pixel art | `earth-11-cast` / `earth-11-hit` / `earth-11-finish` |
| EARTH_12 | 3 / R | Địa Liệt Trùng Sơn — **Tectonic March** | Năm cột đá trồi lên như sóng địa chấn · làm choáng | 0,54 / 0,78 / 1,03 / 1,28 | 1,89 | Tectonic March, earth impact, pixel art | `earth-12-cast` / `earth-12-hit` / `earth-12-finish` |
| EARTH_13 | 4 / T | Tam Nham Trấn Địa — **Falling Boulder Trio** | Ba khối đá nặng lần lượt rơi xuống · làm choáng | 0,63 / 0,94 / 1,25 | 1,86 | Falling Boulder Trio, earth impact, pixel art | `earth-13-cast` / `earth-13-hit` / `earth-13-finish` |
| EARTH_14 | 5 / Y | Song Kiều Trấn Áp — **Seismic Arch Bind** | Hai cầu đá mọc vòng về giữa mục tiêu · làm choáng | 0,62 / 1,10 | 1,71 | Seismic Arch Bind, earth impact, pixel art | `earth-14-cast` / `earth-14-hit` / `earth-14-finish` |
| EARTH_15 | 6 / C | Song Thành Pháo Thạch — **Fortress Stone Volley** | Hai tháp đá ném đá theo quỹ đạo cong · làm choáng | 0,56 / 0,96 / 1,37 | 1,98 | Fortress Stone Volley, earth impact, pixel art | `earth-15-cast` / `earth-15-hit` / `earth-15-finish` |
| EARTH_16 | 7 / X | Tam Tầng Địa Chấn — **Seismic Totem** | Tháp ba tầng nện xuống dựng gai đất · làm choáng | 0,76 / 1,25 / 1,75 | 2,36 | Seismic Totem, earth impact, pixel art | `earth-16-cast` / `earth-16-hit` / `earth-16-finish` |
| EARTH_17 | 8 / B | Song Quyền Nham Thạch — **Bedrock Fist Trap** | Hai nắm đấm đá trồi lên kẹp mục tiêu · làm choáng | 0,63 / 1,14 | 1,75 | Bedrock Fist Trap, earth impact, pixel art | `earth-17-cast` / `earth-17-hit` / `earth-17-finish` |
| EARTH_18 | 9 / N | Tam Thú Nham Sơn — **Stone Beast Ambush** | Ba đầu thú đá trồi lên rồi nện xuống · làm choáng | 0,74 / 1,08 / 1,41 | 2,02 | Stone Beast Ambush, earth impact, pixel art | `earth-18-cast` / `earth-18-hit` / `earth-18-finish` |

<a id="earth-3"></a>

## 24 · THỔ  /  Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| EARTH_19 | 1 / Q | Cự Nhân Cước — **Giant Stomp** | Chân đá giẫm sâu, để lại hố · làm choáng | 0,87 | 1,69 | Giant Stomp, earth impact, pixel art | `earth-19-cast` / — / `earth-19-finish` |
| EARTH_20 | 2 / E | Song Quy — **Twin Turtles** | Hai rùa thu mai, lăn ép từ hai bên · làm choáng | 0,81 / 1,30 | 2,12 | Twin Turtles, earth impact, pixel art | `earth-20-cast` / `earth-20-hit` / `earth-20-finish` |
| EARTH_21 | 3 / R | Lạc Thạch — **Rockfall** | Đá tảng rơi nảy rồi chất đống · làm choáng | 0,69 / 0,90 / 1,10 / 1,30 / 1,50 | 2,32 | Rockfall, earth impact, pixel art | `earth-21-cast` / `earth-21-hit` / `earth-21-finish` |
| EARTH_22 | 4 / T | Cổ Thụ Căn — **Ancient Roots** | Rễ cây đội đá, tỏa ra rồi lặn · làm choáng | 0,83 / 1,32 | 2,14 | Ancient Roots, earth impact, pixel art | `earth-22-cast` / `earth-22-hit` / `earth-22-finish` |
| EARTH_23 | 5 / Y | Cối Xay Trời — **Sky Millstone** | Hai thớt đá xoay nghiền, văng mảnh · làm choáng | 0,99 | 1,81 | Sky Millstone, earth impact, pixel art | `earth-23-cast` / — / `earth-23-finish` |
| EARTH_24 | 6 / C | Bia Trấn — **Stone Tablet** | Bia đá rơi thẳng, cắm sâu rồi lún · làm choáng | 0,76 / 1,02 / 1,28 / 1,53 | 2,35 | Stone Tablet, earth impact, pixel art | `earth-24-cast` / `earth-24-hit` / `earth-24-finish` |
| EARTH_25 | 7 / X | Sơn Khẩu — **Crushing Cliffs** | Đất tách, hai vách núi đập vào nhau · làm choáng | 0,90 / 1,40 | 2,22 | Crushing Cliffs, earth impact, pixel art | `earth-25-cast` / `earth-25-hit` / `earth-25-finish` |
| EARTH_26 | 8 / B | Tam Sơn Môn — **Stone Gates** | Ba cửa đá đội đất, đóng rồi sập · làm choáng | 0,78 / 1,12 / 1,46 | 2,28 | Stone Gates, earth impact, pixel art | `earth-26-cast` / `earth-26-hit` / `earth-26-finish` |
| EARTH_27 | 9 / N | Lang Nha Chùy — **Spiked Stone Mace** | Chùy đá vung chéo, rụng gai · làm choáng | 0,78 / 1,05 / 1,32 / 1,84 | 2,66 | Spiked Stone Mace, earth impact, pixel art | `earth-27-cast` / `earth-27-hit` / `earth-27-finish` |

<a id="light-1"></a>

## 25 · QUANG  /  Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| LIGHT_01 | 1 / Q | Thánh Thương — **Holy Spear** | Thương xuyên ba ấn, in vệt chữ thập · phá giáp | 0,33 | 0,81 | Holy Spear, radiant impact, pixel art | `light-01-cast` / — / `light-01-finish` |
| LIGHT_02 | 2 / E | Thăng Quang — **Radiant Wings** | Cánh mở mạnh, rụng lông sáng · phá giáp | 0,39 / 0,74 | 1,22 | Radiant Wings, radiant impact, pixel art | `light-02-cast` / `light-02-hit` / `light-02-finish` |
| LIGHT_03 | 3 / R | Tam Tinh Kiếm — **Star Swords** | Ba kiếm xòe quạt rồi đâm nối nhau · phá giáp | 0,31 / 0,49 / 0,67 | 1,15 | Star Swords, radiant impact, pixel art | `light-03-cast` / `light-03-hit` / `light-03-finish` |
| LIGHT_04 | 4 / T | Phán Quyết — **Judgment Beam** | Ba ấn khớp lại, cột sáng giáng xuyên · phá giáp | 0,49 | 0,97 | Judgment Beam, radiant impact, pixel art | `light-04-cast` / — / `light-04-finish` |
| LIGHT_05 | 5 / Y | Linh Điệp — **Spirit Butterfly** | Bướm sáng lượn rồi đậu, lóe lên · phá giáp | 0,35 / 0,61 / 0,86 | 1,34 | Spirit Butterfly, radiant impact, pixel art | `light-05-cast` / `light-05-hit` / `light-05-finish` |
| LIGHT_06 | 6 / C | Quang Trận — **Radiant Sigil** | Trận đồ hiện, kim sáng dựng cùng lúc · phá giáp | 0,45 / 0,90 | 1,38 | Radiant Sigil, radiant impact, pixel art | `light-06-cast` / `light-06-hit` / `light-06-finish` |
| LIGHT_07 | 7 / X | Thập Tự Quang — **Light Cross** | Bốn tia bung chữ thập rồi thu lại · phá giáp | 0,39 / 0,57 / 0,74 / 0,92 | 1,40 | Light Cross, radiant impact, pixel art | `light-07-cast` / `light-07-hit` / `light-07-finish` |
| LIGHT_08 | 8 / B | Quang Hươu Thần — **Celestial Stag** | Hươu giậm vó, gọi cột nắng · phá giáp | 0,67 | 1,26 | Celestial Stag, radiant stag antler sunbeam, pixel art | `light-08-cast` / — / `beast-light-impact` |
| LIGHT_09 | 9 / N | Hồng Kiều — **Rainbow Bridge** | Dải sáng nối hai ấn rồi gập xuống · phá giáp | 0,43 / 0,71 | 1,19 | Rainbow Bridge, radiant impact, pixel art | `light-09-cast` / `light-09-hit` / `light-09-finish` |

<a id="light-2"></a>

## 26 · QUANG  /  Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| LIGHT_10 | 1 / Q | Thất Tinh Quang Luân — **Seven Ray Halo** | Bảy cánh sáng xoay rồi phát tia giữa · phá giáp | 0,51 / 0,76 / 1,02 / 1,27 | 1,88 | Seven Ray Halo, radiant impact, pixel art | `light-10-cast` / `light-10-hit` / `light-10-finish` |
| LIGHT_11 | 2 / E | Thánh Đường Phong Tỏa — **Radiant Arch Prison** | Vòm sáng dựng từ hai trụ quanh địch · phá giáp | 0,63 / 1,16 | 1,77 | Radiant Arch Prison, radiant impact, pixel art | `light-11-cast` / `light-11-hit` / `light-11-finish` |
| LIGHT_12 | 3 / R | Ngũ Vũ Quang Minh — **Radiant Feather Sweep** | Năm phiến sáng tiến theo hình cánh · phá giáp | 0,47 / 0,69 / 0,90 / 1,12 | 1,73 | Radiant Feather Sweep, radiant impact, pixel art | `light-12-cast` / `light-12-hit` / `light-12-finish` |
| LIGHT_13 | 4 / T | Tam Tinh Phán Quyết — **Starlight Verdict** | Ba ngôi sao chiếu tia xuống từng đích · phá giáp | 0,55 / 0,82 / 1,10 | 1,71 | Starlight Verdict, radiant impact, pixel art | `light-13-cast` / `light-13-hit` / `light-13-finish` |
| LIGHT_14 | 5 / Y | Kim Hoàn Trói Buộc — **Golden Link Bind** | Hai dải vòng vàng giao chéo siết chặt · phá giáp | 0,54 / 0,96 | 1,57 | Golden Link Bind, radiant impact, pixel art | `light-14-cast` / `light-14-hit` / `light-14-finish` |
| LIGHT_15 | 6 / C | Song Kính Chiếu Tâm — **Twin Prism Rays** | Hai lăng kính chiếu tia sáng hội tụ · phá giáp | 0,49 / 0,84 / 1,20 | 1,81 | Twin Prism Rays, radiant impact, pixel art | `light-15-cast` / `light-15-hit` / `light-15-finish` |
| LIGHT_16 | 7 / X | Thánh Chung Ngân Vang — **Sacred Bell Toll** | Chuông vàng rung và giáng ba nhịp · phá giáp | 0,67 / 1,10 / 1,53 | 2,14 | Sacred Bell Toll, radiant impact, pixel art | `light-16-cast` / `light-16-hit` / `light-16-finish` |
| LIGHT_17 | 8 / B | Song Kiếm Thẩm Phán — **Judgment Sword Trap** | Hai thanh kiếm sáng ép từ hai bên · phá giáp | 0,55 / 1,00 | 1,61 | Judgment Sword Trap, radiant impact, pixel art | `light-17-cast` / `light-17-hit` / `light-17-finish` |
| LIGHT_18 | 9 / N | Tam Sứ Giáng Lâm — **Seraphic Descent** | Ba ngôi sao có cánh lần lượt giáng xuống · phá giáp | 0,65 / 0,94 / 1,23 | 1,84 | Seraphic Descent, radiant impact, pixel art | `light-18-cast` / `light-18-hit` / `light-18-finish` |

<a id="light-3"></a>

## 27 · QUANG  /  Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| LIGHT_19 | 1 / Q | Thiên Cân — **Celestial Scales** | Cân nghiêng, quả cân rơi in dấu ấn · phá giáp | 0,76 | 1,58 | Celestial Scales, radiant impact, pixel art | `light-19-cast` / — / `light-19-finish` |
| LIGHT_20 | 2 / E | Song Sư — **Twin Lions** | Đôi sư tử gầm ra sóng rồi hóa đá · phá giáp | 0,71 / 1,14 | 1,96 | Twin Lions, radiant impact, pixel art | `light-20-cast` / `light-20-hit` / `light-20-finish` |
| LIGHT_21 | 3 / R | Vạn Kiếm Quy Tông — **Sword Halo** | Kiếm xòe vòng, đâm theo chiều kim · phá giáp | 0,61 / 0,78 / 0,96 / 1,14 / 1,31 | 2,13 | Sword Halo, radiant impact, pixel art | `light-21-cast` / `light-21-hit` / `light-21-finish` |
| LIGHT_22 | 4 / T | Bồ Đề Đăng — **Bodhi Lanterns** | Đèn trên cây lần lượt thắp, bắn tia · phá giáp | 0,73 / 1,16 | 1,98 | Bodhi Lanterns, radiant impact, pixel art | `light-22-cast` / `light-22-hit` / `light-22-finish` |
| LIGHT_23 | 5 / Y | Kính Thiên Luân — **Solar Lens** | Thấu kính gom sáng, quét tia ngắn · phá giáp | 0,86 | 1,68 | Solar Lens, radiant impact, pixel art | `light-23-cast` / — / `light-23-finish` |
| LIGHT_24 | 6 / C | Khải Tinh — **Starburst** | Sao tám cánh hạ, nổ thành chòm · phá giáp | 0,67 / 0,89 / 1,12 / 1,34 | 2,16 | Starburst, radiant impact, pixel art | `light-24-cast` / `light-24-hit` / `light-24-finish` |
| LIGHT_25 | 7 / X | Kim Chung — **Golden Bell** | Chuông vàng úp xuống, ngân rồi nhấc · phá giáp | 0,78 / 1,23 | 2,05 | Golden Bell, radiant impact, pixel art | `light-25-cast` / `light-25-hit` / `light-25-finish` |
| LIGHT_26 | 8 / B | Tam Quan — **Radiant Gates** | Ánh sáng quét qua ba cửa vừa hiện · phá giáp | 0,69 / 0,98 / 1,27 | 2,09 | Radiant Gates, radiant impact, pixel art | `light-26-cast` / `light-26-hit` / `light-26-finish` |
| LIGHT_27 | 9 / N | Kim Cang Xử — **Vajra Strike** | Chày xoay thành đĩa, đâm chéo hóa ấn · phá giáp | 0,69 / 0,92 / 1,16 / 1,61 | 2,43 | Vajra Strike, radiant impact, pixel art | `light-27-cast` / `light-27-hit` / `light-27-finish` |

<a id="dark-1"></a>

## 28 · ÁM  /  Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| DARK_01 | 1 / Q | Ảnh Xà — **Shadow Serpent** | Rắn trườn, ngóc lên đớp rồi lặn · hút rồi khóa | 0,37 | 0,85 | Shadow Serpent, shadow impact, pixel art | `dark-01-cast` / — / `dark-01-finish` |
| DARK_02 | 2 / E | Minh Thủ — **Spectral Hand** | Tay xương chộp lên rồi kéo xuống · hút rồi khóa | 0,44 / 0,83 | 1,31 | Spectral Hand, shadow impact, pixel art | `dark-02-cast` / `dark-02-hit` / `dark-02-finish` |
| DARK_03 | 3 / R | Liệt Ảnh — **Rift Eyes** | Ba khe tối rách toạc, mắt khép dần · hút rồi khóa | 0,35 / 0,55 / 0,74 | 1,22 | Rift Eyes, shadow impact, pixel art | `dark-03-cast` / `dark-03-hit` / `dark-03-finish` |
| DARK_04 | 4 / T | Hắc Nhật — **Black Sun** | Mặt trời đen ép xuống rồi co sập · hút rồi khóa | 0,55 | 1,03 | Black Sun, shadow impact, pixel art | `dark-04-cast` / — / `dark-04-finish` |
| DARK_05 | 5 / Y | Phệ Dơi — **Bat Swarm** | Ba dơi lượn tách rồi chụm lại cắn · hút rồi khóa | 0,39 / 0,68 / 0,96 | 1,44 | Bat Swarm, shadow impact, pixel art | `dark-05-cast` / `dark-05-hit` / `dark-05-finish` |
| DARK_06 | 6 / C | U Đằng — **Shadow Vines** | Dây gai vọt lên siết rồi héo rút · hút rồi khóa | 0,50 / 1,00 | 1,48 | Shadow Vines, shadow impact, pixel art | `dark-06-cast` / `dark-06-hit` / `dark-06-finish` |
| DARK_07 | 7 / X | Hư Thực — **Void Maw** | Miệng đen nuốt đất, nhả khói tím · hút rồi khóa | 0,44 / 0,63 / 0,83 / 1,02 | 1,50 | Void Maw, shadow impact, pixel art | `dark-07-cast` / `dark-07-hit` / `dark-07-finish` |
| DARK_08 | 8 / B | Ám Quạ Bóng Tối — **Shadow Raven** | Quạ lượn vòng, thu sập hố đen · hút rồi khóa | 0,72 | 1,22 | Shadow Raven, shadow raven implosion, pixel art | `dark-08-cast` / — / `beast-dark-impact` |
| DARK_09 | 9 / N | Ảnh Độ — **Shadow Portals** | Bóng vào một cổng, rơi từ cổng kia · hút rồi khóa | 0,48 / 0,78 | 1,26 | Shadow Portals, shadow impact, pixel art | `dark-09-cast` / `dark-09-hit` / `dark-09-finish` |

<a id="dark-2"></a>

## 29 · ÁM  /  Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| DARK_10 | 1 / Q | Hắc Nhật Thôn Quang — **Devouring Black Sun** | Bầy dơi xoáy quanh mặt trời đen · hút rồi khóa | 0,57 / 0,85 / 1,13 / 1,42 | 2,03 | Devouring Black Sun, shadow impact, pixel art | `dark-10-cast` / `dark-10-hit` / `dark-10-finish` |
| DARK_11 | 2 / E | Ma Nhãn Gai Độc — **Thorn Eye Prison** | Dây gai trồi lên dưới con mắt ma · hút rồi khóa | 0,70 / 1,29 | 1,90 | Thorn Eye Prison, shadow impact, pixel art | `dark-11-cast` / `dark-11-hit` / `dark-11-finish` |
| DARK_12 | 3 / R | Dạ Bức Càn Quét — **Bat Swarm Rush** | Đàn dơi lao qua theo đường vòng cung · hút rồi khóa | 0,52 / 0,76 / 1,00 / 1,24 | 1,85 | Bat Swarm Rush, shadow impact, pixel art | `dark-12-cast` / `dark-12-hit` / `dark-12-finish` |
| DARK_13 | 4 / T | Tam Nhãn Nguyền Rủa — **Cursed Eye Barrage** | Ba mắt tím phóng lõi tối xuống đất · hút rồi khóa | 0,61 / 0,92 / 1,22 | 1,83 | Cursed Eye Barrage, shadow impact, pixel art | `dark-13-cast` / `dark-13-hit` / `dark-13-finish` |
| DARK_14 | 5 / Y | Song Xích Đoạt Hồn — **Soul Chain Bind** | Hai sợi xích ma kéo chéo về đích · hút rồi khóa | 0,60 / 1,07 | 1,68 | Soul Chain Bind, shadow impact, pixel art | `dark-14-cast` / `dark-14-hit` / `dark-14-finish` |
| DARK_15 | 6 / C | Song Môn Vực Thẳm — **Abyssal Twin Gates** | Hai cổng xoáy phóng dơi vào mục tiêu · hút rồi khóa | 0,55 / 0,94 / 1,33 | 1,94 | Abyssal Twin Gates, shadow impact, pixel art | `dark-15-cast` / `dark-15-hit` / `dark-15-finish` |
| DARK_16 | 7 / X | Vương Miện Ác Mộng — **Nightmare Crown** | Mắt trên vương miện giáng ba đợt tối · hút rồi khóa | 0,74 / 1,22 / 1,70 | 2,31 | Nightmare Crown, shadow impact, pixel art | `dark-16-cast` / `dark-16-hit` / `dark-16-finish` |
| DARK_17 | 8 / B | Ma Hàm Đoạt Mệnh — **Shadow Jaw Trap** | Hai hàm răng khép xuống từ trên dưới · hút rồi khóa | 0,61 / 1,11 | 1,72 | Shadow Jaw Trap, shadow impact, pixel art | `dark-17-cast` / `dark-17-hit` / `dark-17-finish` |
| DARK_18 | 9 / N | Tam Xà Vực Sâu — **Abyssal Hydra** | Ba đầu rắn mắt tím trườn xuống cắn · hút rồi khóa | 0,72 / 1,05 / 1,37 | 1,98 | Abyssal Hydra, shadow impact, pixel art | `dark-18-cast` / `dark-18-hit` / `dark-18-finish` |

<a id="dark-3"></a>

## 30 · ÁM  /  Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| DARK_19 | 1 / Q | Đoạn Đầu Liềm — **Reaper Scythe** | Liềm quét từ sau lưng, kéo vệt đen · hút rồi khóa | 0,85 | 1,67 | Reaper Scythe, shadow impact, pixel art | `dark-19-cast` / — / `dark-19-finish` |
| DARK_20 | 2 / E | Song Lang — **Twin Shadow Wolves** | Hai sói vồ chéo, tan vào bóng nhau · hút rồi khóa | 0,78 / 1,26 | 2,08 | Twin Shadow Wolves, shadow impact, pixel art | `dark-20-cast` / `dark-20-hit` / `dark-20-finish` |
| DARK_21 | 3 / R | Lệ Nguyệt — **Weeping Moon** | Trăng nhỏ mực, từng giọt hóa gai · hút rồi khóa | 0,68 / 0,87 / 1,07 / 1,26 / 1,46 | 2,28 | Weeping Moon, shadow impact, pixel art | `dark-21-cast` / `dark-21-hit` / `dark-21-finish` |
| DARK_22 | 4 / T | Nhãn Thụ — **Watcher Tree** | Mắt trên thân cây mở, phóng tia · hút rồi khóa | 0,81 / 1,29 | 2,11 | Watcher Tree, shadow impact, pixel art | `dark-22-cast` / `dark-22-hit` / `dark-22-finish` |
| DARK_23 | 5 / Y | Phệ Hồn Nhãn — **Soul Eater Eye** | Mắt lớn hút khói từ địch rồi khép · hút rồi khóa | 0,96 | 1,78 | Soul Eater Eye, shadow impact, pixel art | `dark-23-cast` / — / `dark-23-finish` |
| DARK_24 | 6 / C | Thiên Cẩu — **Star Eater** | Chó đen há miệng, lao xuống nuốt sao · hút rồi khóa | 0,74 / 0,99 / 1,24 / 1,49 | 2,31 | Star Eater, shadow impact, pixel art | `dark-24-cast` / `dark-24-hit` / `dark-24-finish` |
| DARK_25 | 7 / X | Thao Thiết — **Devouring Maw** | Hàm quỷ ngoạm rồi tự nuốt mình · hút rồi khóa | 0,87 / 1,36 | 2,18 | Devouring Maw, shadow impact, pixel art | `dark-25-cast` / `dark-25-hit` / `dark-25-finish` |
| DARK_26 | 8 / B | Tam Bia Mộ — **Haunted Graves** | Tay ma vươn từ ba bia mộ rồi chìm · hút rồi khóa | 0,76 / 1,09 / 1,42 | 2,24 | Haunted Graves, shadow impact, pixel art | `dark-26-cast` / `dark-26-hit` / `dark-26-finish` |
| DARK_27 | 9 / N | Khôi Lỗi Cầu — **Puppet Cocoon** | Kén chỉ lắc giật, văng đi rồi tuột · hút rồi khóa | 0,76 / 1,02 / 1,29 / 1,79 | 2,61 | Puppet Cocoon, shadow impact, pixel art | `dark-27-cast` / `dark-27-hit` / `dark-27-finish` |
