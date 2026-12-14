# Thư viện 232 chiêu nguyên tố

Phòng **Chung** có [49 chiêu trên sáu trang](DANH_SACH_VFX_CHIEU.md). Tám hệ có 29 chiêu riêng mỗi hệ, tổng cộng 232. Ba trang đầu giữ toàn bộ bộ sưu tập. Trang **Hành trình** chọn 8 chiêu hệ và ghép với hai chiêu chung, tổng cộng 10 ô. Trang **Chiêu đặc biệt** cất hai chiêu ký hiệu 28–29. Phần chưa chọn nằm trong Dự bị hoặc các trang Kho cũ, không bị xóa.

## Phím và điều hướng

Trong trang Hành trình, thứ tự là **Q, E, R, X, Y, T, C, B, N, Z**. Ba chiêu hệ đầu cùng Gọi Hồn và Vạn Kiếm mở ở cấp 1. Năm chiêu hệ còn lại mở lần lượt ở cấp 2, 3, 4, 5 và 7. Trong phòng tập, hàng số **1–0** thử ô tương ứng theo thứ tự trên. Chiến dịch dùng các phím chữ, còn **1/2** vẫn dùng bình HP/MP. Chiêu chung giữ cách hoạt động và yêu cầu tài nguyên của chúng.

Nhấn **P** trên thẻ nguyên tố để thử bộ Hành trình trước khi chốt. Mỗi phòng nguyên tố vào thẳng trang Hành trình. **Tab** bật/tắt Dự bị nếu hệ có chiêu dự bị; **F2** mở các trang Kho cũ, tiếp tục bấm F2 để quay lại. **V** so sánh chiêu hệ cùng vị trí giữa tám hệ. **[ / ]** đổi phòng. Rê chuột lên ô để xem mô tả và nhịp trúng.

| Hệ | Tác động | Bộ sưu tập | Chiêu đặc biệt |
|---|---|---|---|
| Hỏa / Fire | Nổ hất văng | [01–27](#fire-1) | [28–29](#fire-4) |
| Băng / Ice | Đóng băng | [01–27](#ice-1) | [28–29](#ice-4) |
| Lôi / Lightning | Giật tê | [01–27](#storm-1) | [28–29](#storm-4) |
| Thủy / Water | Đẩy theo dòng | [01–27](#water-1) | [28–29](#water-4) |
| Phong / Wind | Cuốn vào tâm | [01–27](#wind-1) | [28–29](#wind-4) |
| Thổ / Earth | Làm choáng | [01–27](#earth-1) | [28–29](#earth-4) |
| Quang / Radiant | Phá giáp | [01–27](#light-1) | [28–29](#light-4) |
| Ám / Shadow | Hút rồi khóa | [01–27](#dark-1) | [28–29](#dark-4) |

## Bộ chiêu Hành trình

Cấu hình chiêu hệ nằm trong balance_config.py. Các ID trong từng hệ có thể khác nhau, nhưng vị trí và phím luôn giống nhau. Hai chiêu chung không bị đổi theo nguyên tố.

| Phím | Nội dung ô | Mở ở cấp | Mana / hồn | Hồi (giây) |
|---|---|---:|---:|---:|
| Q | Chiêu hệ 1 | 1 | 7 | 0,68 |
| E | Chiêu hệ 2 | 1 | 10 | 1,2 |
| R | Chiêu hệ 3 | 1 | 12 | 1,5 |
| X | Gọi Hồn | 1 | 3 hồn | 12 |
| Y | Vạn Kiếm | 1 | 34 | 6 |
| T | Chiêu hệ 4 | 2 | 20 | 4 |
| C | Chiêu hệ 5 | 3 | 23 | 4,5 |
| B | Chiêu hệ 6 | 4 | 26 | 5 |
| N | Chiêu hệ 7 | 5 | 32 | 6,5 |
| Z | Chiêu hệ 8 | 7 | 38 | 8 |


### Chiêu hệ đã chọn và phần dự bị

Ba phím Q/E/R là ba tên đầu danh sách của bạn. X và Y luôn là hai chiêu chung. T/C/B/N/Z mở ở cấp 2/3/4/5/7. Tên hiển thị dùng dạng đầy đủ đã có trong thư viện.

| Hệ | Chiêu hệ theo thứ tự phím | Cất trong Dự bị |
|---|---|---|
| Hỏa | **Q** Quạ Tàn Tro · **E** Pháo Hạt Than · **R** Niết Bàn Vũ · **T** Long Du Xích Diệm (Cấp 2) · **C** Tâm Nổ Đỏ (Cấp 3) · **B** Mặt Trời Non (Cấp 4) · **N** Dây Than Sống (Cấp 5) · **Z** Trận Mưa Xỉ (Cấp 7) | Cháy Lan, Lốc Tro Trời, Búa Đúc Sao, Hỏa Táng, Vầng Dương Đỏ |
| Băng | **Q** Tâm Tuyết Kết · **E** Sen Nở Mùa Đông · **R** Sói Gọi Mùa Đông · **T** Tuyết Đổ Đèo Cao (Cấp 2) · **C** Đinh Băng Bắc Cực (Cấp 3) · **B** Tuyết Sáu Cánh (Cấp 4) · **N** Rìu Phá Núi (Cấp 5) · **Z** Mặt Hồ Đóng Băng (Cấp 7) | Cưa Vĩnh Cửu |
| Lôi | **Q** Chớp Bậc Thang · **E** Sét Đánh Ngược · **R** Mạng Dẫn Sét · **T** Bản Án Trời (Cấp 2) · **C** Hổ Xé Tầng Mây (Cấp 3) · **B** Thiên Lôi Đứt Mạch (Cấp 4) · **N** Mắt Bão Tích Điện (Cấp 5) · **Z** Trống Mây Đen (Cấp 7) | Mưa Đinh Sét, Ba Cực Đánh Lửa, Con Thoi Bão Tố |
| Thủy | **Q** Cá Bay Vượt Thác · **E** Bánh Xe Nước · **R** Ngục Bong Bóng · **T** Sóng Vỗ Bờ (Cấp 2) · **C** Kình Ngư Lật Biển (Cấp 3) · **B** Ngọc Trai Nảy Sóng (Cấp 4) · **N** Tiếng Vọng Đáy Hồ (Cấp 5) · **Z** Thuồng Luồng Ba Đầu (Cấp 7) | Mưa Xiên, Rạn San Hô, Hàm Cá Dữ, Ba Ngọn Sóng, Mũi Khoan Hải Lưu |
| Phong | **Q** Lá Lượn Lưng Trời · **E** Ưng Bắt Mây · **R** Vòi Rồng Hút Lá · **T** Lưỡi Cắt Xé Mây (Cấp 2) · **C** Lông Vũ Vút Bay (Cấp 3) · **B** Quạt Chuối Thần (Cấp 4) · **N** Rừng Lá Cuối Thu (Cấp 5) · **Z** Hạt Bay Trong Gió (Cấp 7) | Chuông Gió Xa, Đuôi Công Xòe Bão |
| Thổ | **Q** Đá Lở Sườn Dốc · **E** Nắm Đấm Đất Đỏ · **R** Răng Núi Trồi · **T** Núi Đè (Cấp 2) · **C** Tê Giác Phá Thành (Cấp 3) · **B** Hẻm Núi Khép (Cấp 4) · **N** Dư Chấn Lòng Đất (Cấp 5) · **Z** Bước Chân Khổng Lồ (Cấp 7) | Rễ Cây Trăm Tuổi, Cối Nghiền Núi, Bia Đá Trấn Yểm, Chùy Gai Phá Lũy |
| Quang | **Q** Mũi Giáo Bình Minh · **E** Đôi Cánh Rạng Đông · **R** Bướm Mặt Trời · **T** Dấu Thập Vàng (Cấp 2) · **C** Hươu Gõ Cửa Trời (Cấp 3) · **B** Gương Soi Tâm (Cấp 4) · **N** Thiên Sứ Hạ Phàm (Cấp 5) · **Z** Cân Công Lý (Cấp 7) | Sư Tử Giữ Đền, Vầng Hào Quang, Ấn Kim Cương |
| Ám | **Q** Bàn Tay Mồ Sâu · **E** Vết Rách Màn Đêm · **R** Mặt Trời Tắt · **T** Dơi Đói (Cấp 2) · **C** Quạ Báo Tử (Cấp 3) · **B** Cổng Bên Kia (Cấp 4) · **N** Đồng Tử Vực Sâu (Cấp 5) · **Z** Đàn Dơi Rời Hang (Cấp 7) | Lời Nguyền Ba Mắt, Bàn Tay Đòi Hồn, Hai Bờ Âm Giới, Liềm Gặt Hồn, Mắt Nuốt Hồn, Miệng Đói Vô Đáy, Nghĩa Địa Câm, Kén Rối Đoạt Hồn, Chó Trời Ăn Trăng |

<a id="fire-1"></a>

## 07 · HỎA / Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| FIRE_01 | 1 / Q | Quạ Tàn Tro — **Fire Crow** | Quạ lửa lao tới, tung lông cháy · nổ hất văng | 0,34 | 0,82 | Fire Crow, fire impact, pixel art | `fire-01-cast` / — / `fire-01-finish` |
| FIRE_02 | 2 / E | Gót Than Hồng — **Flame Kick** | Bàn chân lửa đá móc thành vòng · nổ hất văng | 0,40 / 0,76 | 1,24 | Flame Kick, fire impact, pixel art | `fire-02-cast` / `fire-02-hit` / `fire-02-finish` |
| FIRE_03 | 3 / R | Dấu Vuốt Phượng — **Phoenix Talons** | Móng phượng cào chéo ba nhịp · nổ hất văng | 0,32 / 0,50 / 0,68 | 1,16 | Phoenix Talons, fire impact, pixel art | `fire-03-cast` / `fire-03-hit` / `fire-03-finish` |
| FIRE_04 | 4 / T | Miệng Núi Lửa — **Lava Column** | Dung nham trút xuống thành vũng · nổ hất văng | 0,50 | 0,98 | Lava Column, fire impact, pixel art | `fire-04-cast` / — / `fire-04-finish` |
| FIRE_05 | 5 / Y | Pháo Hạt Than — **Cinder Bomb** | Bom than lăn vòng rồi nổ chùm · nổ hất văng | 0,36 / 0,62 / 0,88 | 1,36 | Cinder Bomb, fire impact, pixel art | `fire-05-cast` / `fire-05-hit` / `fire-05-finish` |
| FIRE_06 | 6 / C | Mạch Lửa Ngầm — **Flame Geysers** | Lửa phun so le từ khe đất · nổ hất văng | 0,46 / 0,92 | 1,40 | Flame Geysers, fire impact, pixel art | `fire-06-cast` / `fire-06-hit` / `fire-06-finish` |
| FIRE_07 | 7 / X | Tâm Nổ Đỏ — **Fireburst** | Lửa co lại rồi nổ tung, khói cuộn · nổ hất văng | 0,40 / 0,58 / 0,76 / 0,94 | 1,42 | Fireburst, fire impact, pixel art | `fire-07-cast` / `fire-07-hit` / `fire-07-finish` |
| FIRE_08 | 8 / B | Niết Bàn Vũ — **Phoenix** | Phượng trỗi dậy, bung quạt lửa · nổ hất văng | 0,52 | 1,08 | Phoenix, phoenix rising flame wings, pixel art | `fire-08-cast` / — / `beast-fire-impact` |
| FIRE_09 | 9 / N | Long Du Xích Diệm — **Rising Fire Dragon** | Rồng lửa vọt lên rồi cắm xuống · nổ hất văng | 0,44 / 0,72 | 1,20 | Rising Fire Dragon, fire impact, pixel art | `fire-09-cast` / `fire-09-hit` / `fire-09-finish` |

<a id="fire-2"></a>

## 08 · HỎA / Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| FIRE_10 | 1 / Q | Lốc Tro Trời — **Twin Flame Helix** | Hai dải lửa xoắn ngược lên trời · nổ hất văng | 0,52 / 0,78 / 1,04 / 1,30 | 1,91 | Twin Flame Helix, fire impact, pixel art | `fire-10-cast` / `fire-10-hit` / `fire-10-finish` |
| FIRE_11 | 2 / E | Lò Nung Địa Tâm — **Volcanic Furnace** | Sáu vòi lửa khép quanh lõi dung nham · nổ hất văng | 0,64 / 1,18 | 1,79 | Volcanic Furnace, fire impact, pixel art | `fire-11-cast` / `fire-11-hit` / `fire-11-finish` |
| FIRE_12 | 3 / R | Cháy Lan — **Wildfire Stampede** | Sóng lửa đuổi nhau dọc mặt đất · nổ hất văng | 0,48 / 0,70 / 0,92 / 1,14 | 1,75 | Wildfire Stampede, fire impact, pixel art | `fire-12-cast` / `fire-12-hit` / `fire-12-finish` |
| FIRE_13 | 4 / T | Trận Mưa Xỉ — **Molten Star Barrage** | Ba lõi dung nham lao xuống theo vòng cung · nổ hất văng | 0,56 / 0,84 / 1,12 | 1,73 | Molten Star Barrage, fire impact, pixel art | `fire-13-cast` / `fire-13-hit` / `fire-13-finish` |
| FIRE_14 | 5 / Y | Dây Than Sống — **Ember Shackles** | Hai chuỗi than đỏ quấn chéo mục tiêu · nổ hất văng | 0,55 / 0,98 | 1,59 | Ember Shackles, fire impact, pixel art | `fire-14-cast` / `fire-14-hit` / `fire-14-finish` |
| FIRE_15 | 6 / C | Cửa Lò Kép — **Twin Furnace Jets** | Hai lò phóng lửa từ hai bên vào giữa · nổ hất văng | 0,50 / 0,86 / 1,22 | 1,83 | Twin Furnace Jets, fire impact, pixel art | `fire-15-cast` / `fire-15-hit` / `fire-15-finish` |
| FIRE_16 | 7 / X | Mặt Trời Non — **Solar Flare Engine** | Mặt trời mọc gai, phun lửa xuống đất · nổ hất văng | 0,68 / 1,12 / 1,56 | 2,17 | Solar Flare Engine, fire impact, pixel art | `fire-16-cast` / `fire-16-hit` / `fire-16-finish` |
| FIRE_17 | 8 / B | Móng Vuốt Lò Rèn — **Infernal Claw Trap** | Hai vuốt lửa trồi lên rồi quặp vào · nổ hất văng | 0,56 / 1,02 | 1,63 | Infernal Claw Trap, fire impact, pixel art | `fire-17-cast` / `fire-17-hit` / `fire-17-finish` |
| FIRE_18 | 9 / N | Đàn Chim Tàn Lửa — **Blazing Bird Descent** | Ba chim lửa lần lượt bổ nhào · nổ hất văng | 0,66 / 0,96 / 1,26 | 1,87 | Blazing Bird Descent, fire impact, pixel art | `fire-18-cast` / `fire-18-hit` / `fire-18-finish` |

<a id="fire-3"></a>

## 09 · HỎA / Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| FIRE_19 | 1 / Q | Búa Đúc Sao — **Forge Hammer** | Búa nung nện tung tia lửa hình quạt · nổ hất văng | 0,78 | 1,60 | Forge Hammer, fire impact, pixel art | `fire-19-cast` / — / `fire-19-finish` |
| FIRE_20 | 2 / E | Phượng Vũ Trùng Sinh — **Twin Phoenix Dive** | Đôi phượng lao chéo, rải lông lửa · nổ hất văng | 0,72 / 1,16 | 1,98 | Twin Phoenix Dive, fire impact, pixel art | `fire-20-cast` / `fire-20-hit` / `fire-20-finish` |
| FIRE_21 | 3 / R | Đêm Pháo Lửa — **Firestar Rain** | Sao lửa lớn nhỏ rơi lệch nhịp · nổ hất văng | 0,62 / 0,80 / 0,98 / 1,16 / 1,34 | 2,16 | Firestar Rain, fire impact, pixel art | `fire-21-cast` / `fire-21-hit` / `fire-21-finish` |
| FIRE_22 | 4 / T | Cây Đèn Trời — **Sunfruit Tree** | Cây lửa mọc, từng quả mặt trời nổ · nổ hất văng | 0,74 / 1,18 | 2,00 | Sunfruit Tree, fire impact, pixel art | `fire-22-cast` / `fire-22-hit` / `fire-22-finish` |
| FIRE_23 | 5 / Y | Vầng Dương Đỏ — **Solar Wheel** | Bánh xe lửa xoay nhanh rồi dập xuống · nổ hất văng | 0,88 | 1,70 | Solar Wheel, fire impact, pixel art | `fire-23-cast` / — / `fire-23-finish` |
| FIRE_24 | 6 / C | Lửa Từ Sao Rơi — **Burning Meteor** | Đá cháy rơi chéo, khoét hố lửa · nổ hất văng | 0,68 / 0,91 / 1,14 / 1,37 | 2,19 | Burning Meteor, fire impact, pixel art | `fire-24-cast` / `fire-24-hit` / `fire-24-finish` |
| FIRE_25 | 7 / X | Hỏa Táng — **Furnace Gate** | Cửa lò hút vào rồi đóng sầm · nổ hất văng | 0,80 / 1,25 | 2,07 | Furnace Gate, fire impact, pixel art | `fire-25-cast` / `fire-25-hit` / `fire-25-finish` |
| FIRE_26 | 8 / B | Đêm Hội Đuốc — **Torch Wall** | Ba đuốc nối lửa thành tường · nổ hất văng | 0,70 / 1,00 / 1,30 | 2,12 | Torch Wall, fire impact, pixel art | `fire-26-cast` / `fire-26-hit` / `fire-26-finish` |
| FIRE_27 | 9 / N | Xích Thái Dương — **Chained Fireball** | Cầu lửa xoay theo xích, quăng chéo · nổ hất văng | 0,70 / 0,94 / 1,18 / 1,64 | 2,46 | Chained Fireball, fire impact, pixel art | `fire-27-cast` / `fire-27-hit` / `fire-27-finish` |

<a id="fire-4"></a>

## 10 · HỎA / Chiêu đặc biệt

Hai chiêu 28–29 nằm ở trang Chiêu đặc biệt của Kho. Nhấn **F2**, sau đó **Tab** ba lần để mở cặp này.

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| FIRE_28 | 1 / Q | Đèn Lồng Ăn Lửa — **Flame Eater Lantern** | Đèn hút lửa rồi phun hai đợt lửa cuộn · nổ hất văng | 0,42 / 0,74 | 1,28 | Flame Eater Lantern, fire impact, pixel art | `room-fire-cast-2` / `room-fire-hit-2` / `room-fire-finish-2` |
| FIRE_29 | 2 / E | Kim Long Giáng Thế — **Golden Dragon Descent** | Rồng vàng uốn mình, phun lửa rồi bổ xuống · nổ hất văng | 0,58 / 0,94 | 1,56 | Golden Dragon Descent, fire impact, pixel art | `room-fire-cast-3` / `room-fire-hit-1` / `room-fire-finish-1` |

<a id="ice-1"></a>

## 11 · BĂNG / Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| ICE_01 | 1 / Q | Tâm Tuyết Kết — **Frost Arrow** | Tên băng bay thẳng, cắm rồi nứt đôi · đóng băng | 0,36 | 0,84 | Frost Arrow, ice impact, pixel art | `ice-01-cast` / — / `ice-01-finish` |
| ICE_02 | 2 / E | Mảnh Trăng Giá — **Ice Sickle** | Liềm băng bật ngược lên rồi gãy · đóng băng | 0,43 / 0,81 | 1,29 | Ice Sickle, ice impact, pixel art | `ice-02-cast` / `ice-02-hit` / `ice-02-finish` |
| ICE_03 | 3 / R | Hoa Sương Ba Cánh — **Triple Icicles** | Ba trụ băng cắm xiên rồi cùng vỡ · đóng băng | 0,34 / 0,54 / 0,73 | 1,21 | Triple Icicles, ice impact, pixel art | `ice-03-cast` / `ice-03-hit` / `ice-03-finish` |
| ICE_04 | 4 / T | Ấn Vĩnh Đông — **Glacial Seal** | Khối băng sáu cạnh nện xuống, nứt vỡ · đóng băng | 0,54 | 1,02 | Glacial Seal, ice impact, pixel art | `ice-04-cast` / — / `ice-04-finish` |
| ICE_05 | 5 / Y | Quả Cầu Sương Muối — **Spiked Snowball** | Cầu tuyết mọc gai rồi bung ra · đóng băng | 0,39 / 0,66 / 0,94 | 1,42 | Spiked Snowball, ice impact, pixel art | `ice-05-cast` / `ice-05-hit` / `ice-05-finish` |
| ICE_06 | 6 / C | Sen Nở Mùa Đông — **Ice Lotus** | Sen băng bung cánh nhọn rồi rụng · đóng băng | 0,49 / 0,98 | 1,46 | Ice Lotus, ice impact, pixel art | `ice-06-cast` / `ice-06-hit` / `ice-06-finish` |
| ICE_07 | 7 / X | Vết Nứt Hồ Băng — **Frost Wave** | Sương tỏa ngang, băng rạn trên đất · đóng băng | 0,43 / 0,62 / 0,81 / 1,01 | 1,49 | Frost Wave, ice impact, pixel art | `ice-07-cast` / `ice-07-hit` / `ice-07-finish` |
| ICE_08 | 8 / B | Sói Gọi Mùa Đông — **Snow Wolf** | Sói vồ thấp, khép hai hàm băng · đóng băng | 0,43 | 0,96 | Snow Wolf, frost wolf ice fangs, pixel art | `ice-08-cast` / — / `beast-ice-impact` |
| ICE_09 | 9 / N | Đường Qua Sông Giá — **Ice Bridge** | Cầu băng vươn dài rồi vỡ từng đoạn · đóng băng | 0,47 / 0,77 | 1,25 | Ice Bridge, ice impact, pixel art | `ice-09-cast` / `ice-09-hit` / `ice-09-finish` |

<a id="ice-2"></a>

## 12 · BĂNG / Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| ICE_10 | 1 / Q | Tuyết Đổ Đèo Cao — **Snowdrift Pass** | Hoa tuyết cuốn xuống đèo rồi vỡ vụn · đóng băng | 0,56 / 0,83 / 1,11 / 1,39 | 2,00 | Snowdrift Pass, ice impact, pixel art | `ice-10-cast` / `ice-10-hit` / `ice-10-finish` |
| ICE_11 | 2 / E | Mộ Pha Lê — **Crystal Coffin** | Sáu tinh thể dựng lên rồi khép chặt · đóng băng | 0,68 / 1,26 | 1,87 | Crystal Coffin, ice impact, pixel art | `ice-11-cast` / `ice-11-hit` / `ice-11-finish` |
| ICE_12 | 3 / R | Đồi Gai Trắng — **Glacial Spike Surge** | Gai băng mọc xiên nối tiếp dưới chân · đóng băng | 0,51 / 0,75 / 0,98 / 1,22 | 1,83 | Glacial Spike Surge, ice impact, pixel art | `ice-12-cast` / `ice-12-hit` / `ice-12-finish` |
| ICE_13 | 4 / T | Đinh Băng Bắc Cực — **Icicle Guillotine** | Ba mũi băng dựng đứng rồi rơi thẳng · đóng băng | 0,60 / 0,90 / 1,20 | 1,81 | Icicle Guillotine, ice impact, pixel art | `ice-13-cast` / `ice-13-hit` / `ice-13-finish` |
| ICE_14 | 5 / Y | Vòm Sương Muối — **Rime Arch** | Tinh thể ghép vòm, khóa kín mặt đất · đóng băng | 0,59 / 1,05 | 1,66 | Rime Arch, ice impact, pixel art | `ice-14-cast` / `ice-14-hit` / `ice-14-finish` |
| ICE_15 | 6 / C | Gương Lạnh — **Prismatic Ice Crossfire** | Hai vách pha lê bắn mũi băng giao nhau · đóng băng | 0,54 / 0,92 / 1,31 | 1,92 | Prismatic Ice Crossfire, ice impact, pixel art | `ice-15-cast` / `ice-15-hit` / `ice-15-finish` |
| ICE_16 | 7 / X | Tuyết Sáu Cánh — **Snowflake Resonance** | Hoa tuyết sáu cánh thả tinh thể xuống · đóng băng | 0,73 / 1,20 / 1,67 | 2,28 | Snowflake Resonance, ice impact, pixel art | `ice-16-cast` / `ice-16-hit` / `ice-16-finish` |
| ICE_17 | 8 / B | Bẫy Răng Tuyết — **Frozen Pincer** | Hai hàng răng băng ép ngang mục tiêu · đóng băng | 0,60 / 1,09 | 1,70 | Frozen Pincer, ice impact, pixel art | `ice-17-cast` / `ice-17-hit` / `ice-17-finish` |
| ICE_18 | 9 / N | Rắn Ngọc Lạnh — **Crystal Hydra** | Ba đầu rắn kết tinh lần lượt mổ xuống · đóng băng | 0,71 / 1,03 / 1,35 | 1,96 | Crystal Hydra, ice impact, pixel art | `ice-18-cast` / `ice-18-hit` / `ice-18-finish` |

<a id="ice-3"></a>

## 13 · BĂNG / Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| ICE_19 | 1 / Q | Rìu Phá Núi — **Glacier Axe** | Rìu băng bổ dọc, rạch rãnh lạnh · đóng băng | 0,83 | 1,65 | Glacier Axe, ice impact, pixel art | `ice-19-cast` / — / `ice-19-finish` |
| ICE_20 | 2 / E | Dấu Chân Ma Mút — **Twin Mammoths** | Hai voi băng húc vào giữa, vỡ vụn · đóng băng | 0,77 / 1,24 | 2,06 | Twin Mammoths, ice impact, pixel art | `ice-20-cast` / `ice-20-hit` / `ice-20-finish` |
| ICE_21 | 3 / R | Mưa Băng Vụn — **Blizzard Shards** | Phiến băng xoay, trút xiên xuống · đóng băng | 0,66 / 0,86 / 1,05 / 1,24 / 1,43 | 2,25 | Blizzard Shards, ice impact, pixel art | `ice-21-cast` / `ice-21-hit` / `ice-21-finish` |
| ICE_22 | 4 / T | Tùng Trên Đỉnh Tuyết — **Frost Pine** | Thông băng mọc tầng, phóng lá kim · đóng băng | 0,79 / 1,26 | 2,08 | Frost Pine, ice impact, pixel art | `ice-22-cast` / `ice-22-hit` / `ice-22-finish` |
| ICE_23 | 5 / Y | Mặt Hồ Đóng Băng — **Frost Mirror** | Gương phản tia lạnh rồi vỡ · đóng băng | 0,94 | 1,76 | Frost Mirror, ice impact, pixel art | `ice-23-cast` / — / `ice-23-finish` |
| ICE_24 | 6 / C | Sao Chổi Trắng — **Ice Comet** | Sao chổi tăng tốc, rải mảnh băng · đóng băng | 0,73 / 0,97 / 1,22 / 1,47 | 2,29 | Ice Comet, ice impact, pixel art | `ice-24-cast` / `ice-24-hit` / `ice-24-finish` |
| ICE_25 | 7 / X | Quan Tài Đông Cứng — **Ice Coffin** | Hai nửa quan tài băng kẹp lại rồi vỡ · đóng băng | 0,86 / 1,34 | 2,16 | Ice Coffin, ice impact, pixel art | `ice-25-cast` / `ice-25-hit` / `ice-25-finish` |
| ICE_26 | 8 / B | Vách Băng Trôi — **Glacial Walls** | Ba vách băng trồi so le rồi đổ · đóng băng | 0,75 / 1,07 / 1,39 | 2,21 | Glacial Walls, ice impact, pixel art | `ice-26-cast` / `ice-26-hit` / `ice-26-finish` |
| ICE_27 | 9 / N | Cưa Vĩnh Cửu — **Ice Saw** | Đĩa băng cưa chéo, văng răng cưa · đóng băng | 0,75 / 1,01 / 1,26 / 1,75 | 2,57 | Ice Saw, ice impact, pixel art | `ice-27-cast` / `ice-27-hit` / `ice-27-finish` |

<a id="ice-4"></a>

## 14 · BĂNG / Chiêu đặc biệt

Hai chiêu 28–29 nằm ở trang Chiêu đặc biệt của Kho. Nhấn **F2**, sau đó **Tab** ba lần để mở cặp này.

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| ICE_28 | 1 / Q | Đàn Hạc Pha Lê — **Crystal Harp** | Bốn dây đàn rung, thả bốn tinh thể xuống · đóng băng | 0,26 / 0,40 / 0,54 / 0,68 | 1,12 | Crystal Harp, ice impact, pixel art | `room-ice-cast-2` / `room-ice-hit-2` / `room-ice-finish-2` |
| ICE_29 | 2 / E | Ngự Giá Băng Hà — **Glacial Sleigh** | Xe trượt chở tượng băng lướt tới rồi vỡ · đóng băng | 0,35 / 0,59 / 0,83 | 1,42 | Glacial Sleigh, ice impact, pixel art | `room-ice-cast-3` / `room-ice-hit-1` / `room-ice-finish-1` |

<a id="storm-1"></a>

## 15 · LÔI / Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| STORM_01 | 1 / Q | Chớp Bậc Thang — **Bouncing Ball Lightning** | Cầu điện nảy ba lần, tỏa tia ngang · giật tê | 0,31 | 0,79 | Bouncing Ball Lightning, lightning impact, pixel art | `storm-01-cast` / — / `storm-01-finish` |
| STORM_02 | 2 / E | Sét Đánh Ngược — **Upward Lightning** | Sét từ đất phóng ngược lên trời · giật tê | 0,36 / 0,68 | 1,16 | Upward Lightning, lightning impact, pixel art | `storm-02-cast` / `storm-02-hit` / `storm-02-finish` |
| STORM_03 | 3 / R | Mạng Dẫn Sét — **Lightning Triangle** | Sét nối ba điểm thành tam giác · giật tê | 0,29 / 0,45 / 0,61 | 1,09 | Lightning Triangle, lightning impact, pixel art | `storm-03-cast` / `storm-03-hit` / `storm-03-finish` |
| STORM_04 | 4 / T | Bản Án Trời — **Thunderbolt** | Sét giáng từ mây, bò sang hai bên · giật tê | 0,45 | 0,93 | Thunderbolt, lightning impact, pixel art | `storm-04-cast` / — / `storm-04-finish` |
| STORM_05 | 5 / Y | Nhện Phóng Điện — **Spark Spider** | Nhện điện nhảy hai lần rồi bám giật · giật tê | 0,32 / 0,56 / 0,79 | 1,27 | Spark Spider, lightning impact, pixel art | `storm-05-cast` / `storm-05-hit` / `storm-05-finish` |
| STORM_06 | 6 / C | Bẫy Hồ Quang — **Electric Net** | Lưới điện giăng ngang, đứt từng mắt · giật tê | 0,41 / 0,83 | 1,31 | Electric Net, lightning impact, pixel art | `storm-06-cast` / `storm-06-hit` / `storm-06-finish` |
| STORM_07 | 7 / X | Lửa Điện Tầm Thấp — **Electric Burst** | Cầu điện hút tia rồi nổ lóe sáng · giật tê | 0,36 / 0,52 / 0,68 / 0,85 | 1,33 | Electric Burst, lightning impact, pixel art | `storm-07-cast` / `storm-07-hit` / `storm-07-finish` |
| STORM_08 | 8 / B | Hổ Xé Tầng Mây — **White Tiger** | Hổ bổ chéo, xé ba vệt sét · giật tê | 0,34 | 0,82 | White Tiger, thunder tiger triple claw, pixel art | `storm-08-cast` / — / `beast-storm-impact` |
| STORM_09 | 9 / N | Chớp Nối Đuôi — **Lightning Leap** | Sét nhảy qua ba điểm rồi giáng · giật tê | 0,40 / 0,65 | 1,13 | Lightning Leap, lightning impact, pixel art | `storm-09-cast` / `storm-09-hit` / `storm-09-finish` |

<a id="storm-2"></a>

## 16 · LÔI / Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| STORM_10 | 1 / Q | Thiên Lôi Đứt Mạch — **Cloud Circuit** | Mây tích điện, sét phân nhánh giáng xuống · giật tê | 0,47 / 0,70 / 0,94 / 1,17 | 1,78 | Cloud Circuit, lightning impact, pixel art | `storm-10-cast` / `storm-10-hit` / `storm-10-finish` |
| STORM_11 | 2 / E | Cực Điện Trái Dấu — **Voltaic Pylon Trap** | Hai cột điện phóng sét chéo vào tâm · giật tê | 0,58 / 1,06 | 1,67 | Voltaic Pylon Trap, lightning impact, pixel art | `storm-11-cast` / `storm-11-hit` / `storm-11-finish` |
| STORM_12 | 3 / R | Tia Nhảy Mặt Đất — **Lightning Front** | Ba tia ngang dẫn sét quét dọc đất · giật tê | 0,43 / 0,63 / 0,83 / 1,03 | 1,64 | Lightning Front, lightning impact, pixel art | `storm-12-cast` / `storm-12-hit` / `storm-12-finish` |
| STORM_13 | 4 / T | Mắt Bão Tích Điện — **Storm Eye Battery** | Ba mắt điện nhấp nhô rồi giáng sét · giật tê | 0,50 / 0,76 / 1,01 | 1,62 | Storm Eye Battery, lightning impact, pixel art | `storm-13-cast` / `storm-13-hit` / `storm-13-finish` |
| STORM_14 | 5 / Y | Móc Câu Giông — **Thunder Hooks** | Hai móc điện nối nhau bằng hồ quang · giật tê | 0,50 / 0,88 | 1,49 | Thunder Hooks, lightning impact, pixel art | `storm-14-cast` / `storm-14-hit` / `storm-14-finish` |
| STORM_15 | 6 / C | Từ Trường Đảo Cực — **Magnetic Crossfire** | Hai rôto điện lần lượt phóng hồ quang · giật tê | 0,45 / 0,77 / 1,10 | 1,71 | Magnetic Crossfire, lightning impact, pixel art | `storm-15-cast` / `storm-15-hit` / `storm-15-finish` |
| STORM_16 | 7 / X | Trống Mây Đen — **Thundercloud Chorus** | Năm cầu điện tạo mây rồi giáng sét · giật tê | 0,61 / 1,01 / 1,40 | 2,01 | Thundercloud Chorus, lightning impact, pixel art | `storm-16-cast` / `storm-16-hit` / `storm-16-finish` |
| STORM_17 | 8 / B | Kìm Chập Điện — **Short Circuit Pincer** | Hai kìm điện kẹp chặt rồi phóng điện · giật tê | 0,50 / 0,92 | 1,53 | Short Circuit Pincer, lightning impact, pixel art | `storm-17-cast` / `storm-17-hit` / `storm-17-finish` |
| STORM_18 | 9 / N | Thú Săn Giông — **Thunder Horn Trinity** | Ba đầu thú sừng điện đánh xuống · giật tê | 0,59 / 0,86 / 1,13 | 1,74 | Thunder Horn Trinity, lightning impact, pixel art | `storm-18-cast` / `storm-18-hit` / `storm-18-finish` |

<a id="storm-3"></a>

## 17 · LÔI / Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| STORM_19 | 1 / Q | Nhịp Sấm Rền — **Thunder Drum** | Trống trời dội sóng sét một hồi · giật tê | 0,70 | 1,52 | Thunder Drum, lightning impact, pixel art | `storm-19-cast` / — / `storm-19-finish` |
| STORM_20 | 2 / E | Báo Săn Tia Chớp — **Twin Storm Cats** | Hai báo lướt zíc zắc, chạm tóe điện · giật tê | 0,65 / 1,04 | 1,86 | Twin Storm Cats, lightning impact, pixel art | `storm-20-cast` / `storm-20-hit` / `storm-20-finish` |
| STORM_21 | 3 / R | Mưa Đinh Sét — **Lightning Spikes** | Đinh sét cắm xuống, nối dòng điện · giật tê | 0,56 / 0,72 / 0,88 / 1,04 / 1,21 | 2,03 | Lightning Spikes, lightning impact, pixel art | `storm-21-cast` / `storm-21-hit` / `storm-21-finish` |
| STORM_22 | 4 / T | Tháp Hứng Giông — **Lightning Tower** | Tháp hút sét rồi phóng ra nhiều phía · giật tê | 0,67 / 1,06 | 1,88 | Lightning Tower, lightning impact, pixel art | `storm-22-cast` / `storm-22-hit` / `storm-22-finish` |
| STORM_23 | 5 / Y | Vòng Từ Cảm — **Magnetic Rings** | Ba vòng điện xoay lệch rồi kẹp lại · giật tê | 0,79 | 1,61 | Magnetic Rings, lightning impact, pixel art | `storm-23-cast` / — / `storm-23-finish` |
| STORM_24 | 6 / C | Búa Tụ Lôi — **Thunder Core** | Lõi điện rơi giật khúc, tỏa sét · giật tê | 0,61 / 0,82 / 1,03 / 1,23 | 2,05 | Thunder Core, lightning impact, pixel art | `storm-24-cast` / `storm-24-hit` / `storm-24-finish` |
| STORM_25 | 7 / X | Gọng Kìm Sấm — **Volt Pincers** | Đôi càng kẹp rồi phóng điện · giật tê | 0,72 / 1,12 | 1,94 | Volt Pincers, lightning impact, pixel art | `storm-25-cast` / `storm-25-hit` / `storm-25-finish` |
| STORM_26 | 8 / B | Ba Cực Đánh Lửa — **Arc Coils** | Hồ quang nhảy giữa ba cuộn điện · giật tê | 0,63 / 0,90 / 1,17 | 1,99 | Arc Coils, lightning impact, pixel art | `storm-26-cast` / `storm-26-hit` / `storm-26-finish` |
| STORM_27 | 9 / N | Con Thoi Bão Tố — **Volt Shuttle** | Thoi điện xoáy tới, kéo đứt dây · giật tê | 0,63 / 0,85 / 1,06 / 1,48 | 2,30 | Volt Shuttle, lightning impact, pixel art | `storm-27-cast` / `storm-27-hit` / `storm-27-finish` |

<a id="storm-4"></a>

## 18 · LÔI / Chiêu đặc biệt

Hai chiêu 28–29 nằm ở trang Chiêu đặc biệt của Kho. Nhấn **F2**, sau đó **Tab** ba lần để mở cặp này.

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| STORM_28 | 1 / Q | Sứa Dông — **Storm Jellyfish** | Sứa co nhịp, xúc tu phóng điện xuống đất · giật tê | 0,29 / 0,51 / 0,72 | 1,18 | Storm Jellyfish, lightning impact, pixel art | `room-storm-cast-2` / `room-storm-hit-2` / `room-storm-finish-2` |
| STORM_29 | 2 / E | Máy Phát Sấm — **Thunder Dynamo** | Máy tích điện rồi phóng ba nhịp sấm · giật tê | 0,40 / 0,61 / 0,93 | 1,36 | Thunder Dynamo, lightning impact, pixel art | `room-storm-cast-3` / `room-storm-hit-1` / `room-storm-finish-1` |

<a id="water-1"></a>

## 19 · THỦY / Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WATER_01 | 1 / Q | Cá Bay Vượt Thác — **Koi Arrow** | Cá chép lượn sóng, vỡ thành vòng nước · đẩy theo dòng | 0,35 | 0,83 | Koi Arrow, water impact, pixel art | `water-01-cast` / — / `water-01-finish` |
| WATER_02 | 2 / E | Bánh Xe Nước — **Waterwheel** | Guồng nước lăn lên, đổ thành màn · đẩy theo dòng | 0,42 / 0,79 | 1,27 | Waterwheel, water impact, pixel art | `water-02-cast` / `water-02-hit` / `water-02-finish` |
| WATER_03 | 3 / R | Roi Bạch Tuộc — **Triple Water Whip** | Ba roi nước quất nối nhau từ trên · đẩy theo dòng | 0,33 / 0,52 / 0,71 | 1,19 | Triple Water Whip, water impact, pixel art | `water-03-cast` / `water-03-hit` / `water-03-finish` |
| WATER_04 | 4 / T | Thác Lưng Trời — **Sky Waterfall** | Thác đổ thẳng, bọt tung thành sóng · đẩy theo dòng | 0,52 | 1,00 | Sky Waterfall, water impact, pixel art | `water-04-cast` / — / `water-04-finish` |
| WATER_05 | 5 / Y | Ngục Bong Bóng — **Bubble Trap** | Bóng nước nhấp nhô, bọc đích rồi nổ · đẩy theo dòng | 0,37 / 0,64 / 0,92 | 1,40 | Bubble Trap, water impact, pixel art | `water-05-cast` / `water-05-hit` / `water-05-finish` |
| WATER_06 | 6 / C | Vương Miện Biển — **Crown Fountain** | Suối phun thành vương miện rồi đổ mưa · đẩy theo dòng | 0,48 / 0,96 | 1,44 | Crown Fountain, water impact, pixel art | `water-06-cast` / `water-06-hit` / `water-06-finish` |
| WATER_07 | 7 / X | Sóng Vỗ Bờ — **Breaker Wave** | Sóng cuộn cao, úp xuống rồi lan rộng · đẩy theo dòng | 0,42 / 0,60 / 0,79 / 0,98 | 1,46 | Breaker Wave, water impact, pixel art | `water-07-cast` / `water-07-hit` / `water-07-finish` |
| WATER_08 | 8 / B | Kình Ngư Lật Biển — **Divine Whale** | Cá voi vượt sóng, đập triều về trước · đẩy theo dòng | 0,76 | 1,37 | Divine Whale, whale breach tidal wave, pixel art | `water-08-cast` / — / `beast-water-impact` |
| WATER_09 | 9 / N | Cú Nhảy Đại Dương — **Whale Breach** | Cá voi phóng lên rồi đập tung nước · đẩy theo dòng | 0,46 / 0,75 | 1,23 | Whale Breach, water impact, pixel art | `water-09-cast` / `water-09-hit` / `water-09-finish` |

<a id="water-2"></a>

## 20 · THỦY / Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WATER_10 | 1 / Q | Miệng Vực Xoáy — **Undertow** | Sóng cuộn vào mắt nước rồi vỡ bọt · đẩy theo dòng | 0,54 / 0,81 / 1,08 / 1,35 | 1,96 | Undertow, water impact, pixel art | `water-10-cast` / `water-10-hit` / `water-10-finish` |
| WATER_11 | 2 / E | Bọc Nước Sâu — **Bubble Prison** | Bong bóng khổng lồ co lại quanh quái · đẩy theo dòng | 0,67 / 1,23 | 1,84 | Bubble Prison, water impact, pixel art | `water-11-cast` / `water-11-hit` / `water-11-finish` |
| WATER_12 | 3 / R | Sóng Bạc Đuổi Bờ — **Twin Breaker Tsunami** | Hai ngọn sóng cuộn tràn về phía trước · đẩy theo dòng | 0,50 / 0,73 / 0,96 / 1,19 | 1,80 | Twin Breaker Tsunami, water impact, pixel art | `water-12-cast` / `water-12-hit` / `water-12-finish` |
| WATER_13 | 4 / T | Ngọc Trai Nảy Sóng — **Tidal Pearl Volley** | Ba ngọc nước bật thành vòng cung · đẩy theo dòng | 0,58 / 0,87 / 1,16 | 1,77 | Tidal Pearl Volley, water impact, pixel art | `water-13-cast` / `water-13-hit` / `water-13-finish` |
| WATER_14 | 5 / Y | Triều Rút Ngược — **Rip Current** | Dòng ngầm cuộn ngược kéo theo bọt sóng · đẩy theo dòng | 0,57 / 1,02 | 1,63 | Rip Current, water impact, pixel art | `water-14-cast` / `water-14-hit` / `water-14-finish` |
| WATER_15 | 6 / C | Nước Lớn Giao Dòng — **Converging Breakers** | Hai đầu sóng ép vào rồi phóng nước · đẩy theo dòng | 0,52 / 0,89 / 1,27 | 1,88 | Converging Breakers, water impact, pixel art | `water-15-cast` / `water-15-hit` / `water-15-finish` |
| WATER_16 | 7 / X | Tiếng Vọng Đáy Hồ — **Tidal Resonance** | Gợn nước dâng lên thành từng hồi · đẩy theo dòng | 0,71 / 1,16 / 1,62 | 2,23 | Tidal Resonance, water impact, pixel art | `water-16-cast` / `water-16-hit` / `water-16-finish` |
| WATER_17 | 8 / B | Sóng Vỗ Ghềnh — **Whirlpool Pincer** | Hai xoáy nước đối chiều kẹp vào · đẩy theo dòng | 0,58 / 1,06 | 1,67 | Whirlpool Pincer, water impact, pixel art | `water-17-cast` / `water-17-hit` / `water-17-finish` |
| WATER_18 | 9 / N | Thuồng Luồng Ba Đầu — **Sea Serpent Trio** | Ba cổ rắn nước uốn mình rồi quật xuống · đẩy theo dòng | 0,69 / 1,00 / 1,31 | 1,92 | Sea Serpent Trio, water impact, pixel art | `water-18-cast` / `water-18-hit` / `water-18-finish` |

<a id="water-3"></a>

## 21 · THỦY / Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WATER_19 | 1 / Q | Neo Tàu Đắm — **Anchor Drop** | Neo rơi, xích giật tung nước · đẩy theo dòng | 0,81 | 1,63 | Anchor Drop, water impact, pixel art | `water-19-cast` / — / `water-19-finish` |
| WATER_20 | 2 / E | Vũ Điệu Cá Chép — **Twin Koi Spiral** | Đôi cá xoay quanh đích, xoáy sập · đẩy theo dòng | 0,75 / 1,21 | 2,03 | Twin Koi Spiral, water impact, pixel art | `water-20-cast` / `water-20-hit` / `water-20-finish` |
| WATER_21 | 3 / R | Mưa Xiên — **Needle Rain** | Mưa kim nước dày, gợn khắp mặt đất · đẩy theo dòng | 0,64 / 0,83 / 1,02 / 1,21 / 1,39 | 2,21 | Needle Rain, water impact, pixel art | `water-21-cast` / `water-21-hit` / `water-21-finish` |
| WATER_22 | 4 / T | Rạn San Hô — **Coral Lash** | Xúc tu san hô quất rồi rút vào xoáy · đẩy theo dòng | 0,77 / 1,23 | 2,05 | Coral Lash, water impact, pixel art | `water-22-cast` / `water-22-hit` / `water-22-finish` |
| WATER_23 | 5 / Y | Bóng Trăng Đáy Nước — **Moon Pool** | Giọt lớn rơi vào hồ, sóng tròn lan · đẩy theo dòng | 0,92 | 1,74 | Moon Pool, water impact, pixel art | `water-23-cast` / — / `water-23-finish` |
| WATER_24 | 6 / C | Giọt Biển Trời — **Celestial Drop** | Giọt khổng lồ rơi, bắn thành vành · đẩy theo dòng | 0,71 / 0,95 / 1,19 / 1,42 | 2,24 | Celestial Drop, water impact, pixel art | `water-24-cast` / `water-24-hit` / `water-24-finish` |
| WATER_25 | 7 / X | Hàm Cá Dữ — **Whale Maw** | Miệng cá voi ngoạm từ dưới lên · đẩy theo dòng | 0,83 / 1,30 | 2,12 | Whale Maw, water impact, pixel art | `water-25-cast` / `water-25-hit` / `water-25-finish` |
| WATER_26 | 8 / B | Ba Ngọn Sóng — **Triple Tide** | Ba lớp sóng dâng nối nhau rồi đổ · đẩy theo dòng | 0,73 / 1,04 / 1,35 | 2,17 | Triple Tide, water impact, pixel art | `water-26-cast` / `water-26-hit` / `water-26-finish` |
| WATER_27 | 9 / N | Mũi Khoan Hải Lưu — **Water Drill** | Xoáy nước khoan xiên, bắn tia ra · đẩy theo dòng | 0,73 / 0,98 / 1,23 / 1,71 | 2,53 | Water Drill, water impact, pixel art | `water-27-cast` / `water-27-hit` / `water-27-finish` |

<a id="water-4"></a>

## 22 · THỦY / Chiêu đặc biệt

Hai chiêu 28–29 nằm ở trang Chiêu đặc biệt của Kho. Nhấn **F2**, sau đó **Tab** ba lần để mở cặp này.

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WATER_28 | 1 / Q | Chai Nhốt Biển — **Bottled Sea** | Chai vỡ tung, cá lao ra cùng hai ngọn sóng · đẩy theo dòng | 0,48 | 1,10 | Bottled Sea, water impact, pixel art | `room-water-cast-2` / — / `room-water-finish-2` |
| WATER_29 | 2 / E | Tàu Ma Mắc Cạn — **Ghost Ship Wreck** | Tàu ma mắc cạn, thân tàu vỡ giữa bọt sóng · đẩy theo dòng | 0,62 / 0,87 | 1,48 | Ghost Ship Wreck, water impact, pixel art | `room-water-cast-3` / `room-water-hit-1` / `room-water-finish-1` |

<a id="wind-1"></a>

## 23 · PHONG / Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WIND_01 | 1 / Q | Lá Lượn Lưng Trời — **Wind Shuriken** | Phi tiêu xoay tít, tách ba vệt gió · cuốn vào tâm | 0,32 | 0,80 | Wind Shuriken, wind impact, pixel art | `wind-01-cast` / — / `wind-01-finish` |
| WIND_02 | 2 / E | Lốc Ngược — **Rising Tornado** | Lốc cuốn lá từ đất vươn cao · cuốn vào tâm | 0,38 / 0,71 | 1,19 | Rising Tornado, wind impact, pixel art | `wind-02-cast` / `wind-02-hit` / `wind-02-finish` |
| WIND_03 | 3 / R | Lá Liễu Xé Gió — **Willow Slash** | Ba nét chém lóe, lá đứt đôi · cuốn vào tâm | 0,30 / 0,47 / 0,64 | 1,12 | Willow Slash, wind impact, pixel art | `wind-03-cast` / `wind-03-hit` / `wind-03-finish` |
| WIND_04 | 4 / T | Mắt Cuồng Phong — **Sky Funnel** | Vòi rồng chạm đất rồi rút ngược · cuốn vào tâm | 0,47 | 0,95 | Sky Funnel, wind impact, pixel art | `wind-04-cast` / — / `wind-04-finish` |
| WIND_05 | 5 / Y | Phi Tiêu Trở Gió — **Wind Boomerang** | Phi tiêu bay cong rồi lượn về · cuốn vào tâm | 0,34 / 0,58 / 0,83 | 1,31 | Wind Boomerang, wind impact, pixel art | `wind-05-cast` / `wind-05-hit` / `wind-05-finish` |
| WIND_06 | 6 / C | Khí Nén Vỡ Bờ — **Air Rings** | Ba vòng khí nổ lan từ tâm · cuốn vào tâm | 0,43 / 0,86 | 1,34 | Air Rings, wind impact, pixel art | `wind-06-cast` / `wind-06-hit` / `wind-06-finish` |
| WIND_07 | 7 / X | Quất Gió — **Air Burst** | Khí nén bật tung, đẩy bụi ra ngoài · cuốn vào tâm | 0,38 / 0,55 / 0,71 / 0,88 | 1,36 | Air Burst, wind impact, pixel art | `wind-07-cast` / `wind-07-hit` / `wind-07-finish` |
| WIND_08 | 8 / B | Ưng Bắt Mây — **Eagle** | Bổ nhào, cuốn quái lên cao rồi quật xuống · cuốn vào tâm | 0,39 | 1,06 | Eagle, eagle talon dive cyclone slam, pixel art | `wind-08-cast` / — / `beast-wind-impact` |
| WIND_09 | 9 / N | Cánh Ưng Lướt — **Hawk Dive** | Chim ưng vút cao rồi bổ nhào · cuốn vào tâm | 0,41 / 0,68 | 1,16 | Hawk Dive, wind impact, pixel art | `wind-09-cast` / `wind-09-hit` / `wind-09-finish` |

<a id="wind-2"></a>

## 24 · PHONG / Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WIND_10 | 1 / Q | Vòi Rồng Hút Lá — **Leaf Funnel** | Lá cuốn từ chân lốc lên cao · cuốn vào tâm | 0,49 / 0,73 / 0,98 / 1,22 | 1,83 | Leaf Funnel, wind impact, pixel art | `wind-10-cast` / `wind-10-hit` / `wind-10-finish` |
| WIND_11 | 2 / E | Vành Đai Bão — **Cyclone Blade Ring** | Hai lưỡi gió quay thành vòng khép kín · cuốn vào tâm | 0,60 / 1,11 | 1,72 | Cyclone Blade Ring, wind impact, pixel art | `wind-11-cast` / `wind-11-hit` / `wind-11-finish` |
| WIND_12 | 3 / R | Lưỡi Cắt Xé Mây — **Gale Crescent Front** | Ba lưỡi gió cong quét ngang chiến tuyến · cuốn vào tâm | 0,45 / 0,66 / 0,86 / 1,07 | 1,68 | Gale Crescent Front, wind impact, pixel art | `wind-12-cast` / `wind-12-hit` / `wind-12-finish` |
| WIND_13 | 4 / T | Liềm Đuổi Bóng — **Orbiting Wind Scythes** | Ba lưỡi liềm quay rồi lao vào đích · cuốn vào tâm | 0,53 / 0,79 / 1,05 | 1,66 | Orbiting Wind Scythes, wind impact, pixel art | `wind-13-cast` / `wind-13-hit` / `wind-13-finish` |
| WIND_14 | 5 / Y | Dải Lụa Không Trung — **Silkstream** | Luồng gió thắt nút rồi bung như lụa · cuốn vào tâm | 0,52 / 0,92 | 1,53 | Silkstream, wind impact, pixel art | `wind-14-cast` / `wind-14-hit` / `wind-14-finish` |
| WIND_15 | 6 / C | Cánh Chim Rẽ Mây — **Gale Wing Crossfire** | Hai cánh lông vũ phóng luồng gió · cuốn vào tâm | 0,47 / 0,81 / 1,15 | 1,76 | Gale Wing Crossfire, wind impact, pixel art | `wind-15-cast` / `wind-15-hit` / `wind-15-finish` |
| WIND_16 | 7 / X | Dội Khí Ba Tầng — **Air Pressure Pulse** | Ba tầng khí xoáy dồn áp suất xuống · cuốn vào tâm | 0,64 / 1,05 / 1,47 | 2,08 | Air Pressure Pulse, wind impact, pixel art | `wind-16-cast` / `wind-16-hit` / `wind-16-finish` |
| WIND_17 | 8 / B | Liềm Gió Ngược — **Reaping Wind Trap** | Hai lưỡi cong móc từ dưới lên · cuốn vào tâm | 0,53 / 0,96 | 1,57 | Reaping Wind Trap, wind impact, pixel art | `wind-17-cast` / `wind-17-hit` / `wind-17-finish` |
| WIND_18 | 9 / N | Lông Vũ Vút Bay — **Falcon Feather Dive** | Ba chùm lông vũ bổ chéo theo nhịp · cuốn vào tâm | 0,62 / 0,90 / 1,18 | 1,79 | Falcon Feather Dive, wind impact, pixel art | `wind-18-cast` / `wind-18-hit` / `wind-18-finish` |

<a id="wind-3"></a>

## 25 · PHONG / Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WIND_19 | 1 / Q | Quạt Chuối Thần — **Giant Leaf Fan** | Quạt lá đập xuống, đẩy gió tràn · cuốn vào tâm | 0,73 | 1,55 | Giant Leaf Fan, wind impact, pixel art | `wind-19-cast` / — / `wind-19-finish` |
| WIND_20 | 2 / E | Hạc Đón Gió — **Twin Cranes** | Đôi hạc quạt cánh, lông bay tỏa · cuốn vào tâm | 0,68 / 1,09 | 1,91 | Twin Cranes, wind impact, pixel art | `wind-20-cast` / `wind-20-hit` / `wind-20-finish` |
| WIND_21 | 3 / R | Rừng Lá Cuối Thu — **Leaf Storm** | Đàn lá xoáy chém nhiều lượt · cuốn vào tâm | 0,58 / 0,75 / 0,92 / 1,09 / 1,26 | 2,08 | Leaf Storm, wind impact, pixel art | `wind-21-cast` / `wind-21-hit` / `wind-21-finish` |
| WIND_22 | 4 / T | Hạt Bay Trong Gió — **Dandelion Blast** | Bông hoa tung hạt nổ li ti · cuốn vào tâm | 0,70 / 1,11 | 1,93 | Dandelion Blast, wind impact, pixel art | `wind-22-cast` / `wind-22-hit` / `wind-22-finish` |
| WIND_23 | 5 / Y | Chuông Gió Xa — **Wind Chime** | Chuông ngân, sóng âm ép xuống · cuốn vào tâm | 0,83 | 1,65 | Wind Chime, wind impact, pixel art | `wind-23-cast` / — / `wind-23-finish` |
| WIND_24 | 6 / C | Gió Xuyên Đèo — **Vortex Drill** | Gió xoáy khoan xuống, thổi dạt bụi · cuốn vào tâm | 0,64 / 0,86 / 1,07 / 1,29 | 2,11 | Vortex Drill, wind impact, pixel art | `wind-24-cast` / `wind-24-hit` / `wind-24-finish` |
| WIND_25 | 7 / X | Mắt Chân Không — **Vacuum Dome** | Vòm khí khép, hút bụi rồi nổ · cuốn vào tâm | 0,75 / 1,17 | 1,99 | Vacuum Dome, wind impact, pixel art | `wind-25-cast` / `wind-25-hit` / `wind-25-finish` |
| WIND_26 | 8 / B | Lốc Cuốn Đồng Hoang — **Triple Twister** | Ba lốc đan nhau, nhập một rồi tan · cuốn vào tâm | 0,66 / 0,94 / 1,22 | 2,04 | Triple Twister, wind impact, pixel art | `wind-26-cast` / `wind-26-hit` / `wind-26-finish` |
| WIND_27 | 9 / N | Đuôi Công Xòe Bão — **Peacock Wheel** | Lông công xòe vòng, lia chéo rồi rơi · cuốn vào tâm | 0,66 / 0,88 / 1,11 / 1,54 | 2,36 | Peacock Wheel, wind impact, pixel art | `wind-27-cast` / `wind-27-hit` / `wind-27-finish` |

<a id="wind-4"></a>

## 26 · PHONG / Chiêu đặc biệt

Hai chiêu 28–29 nằm ở trang Chiêu đặc biệt của Kho. Nhấn **F2**, sau đó **Tab** ba lần để mở cặp này.

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| WIND_28 | 1 / Q | Diều Đứt Dây — **Breakaway Kite** | Diều đứt dây, đảo hướng bổ xuống hai lần · cuốn vào tâm | 0,36 / 0,67 | 1,26 | Breakaway Kite, wind impact, pixel art | `room-wind-cast-2` / `room-wind-hit-2` / `room-wind-finish-2` |
| WIND_29 | 2 / E | Tứ Dực Phi Luân — **Four Sail Vane** | Bốn cánh căng gió xoay vút vào mục tiêu · cuốn vào tâm | 0,76 | 1,24 | Four Sail Vane, wind impact, pixel art | `room-wind-cast-3` / — / `room-wind-finish-1` |

<a id="earth-1"></a>

## 27 · THỔ / Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| EARTH_01 | 1 / Q | Đá Lở Sườn Dốc — **Rolling Boulder** | Đá lăn nảy, để rãnh rồi vỡ bốn mảnh · làm choáng | 0,38 | 0,86 | Rolling Boulder, earth impact, pixel art | `earth-01-cast` / — / `earth-01-finish` |
| EARTH_02 | 2 / E | Nắm Đấm Đất Đỏ — **Rock Uppercut** | Nắm đấm đá trồi lên rồi rút xuống · làm choáng | 0,45 / 0,85 | 1,33 | Rock Uppercut, earth impact, pixel art | `earth-02-cast` / `earth-02-hit` / `earth-02-finish` |
| EARTH_03 | 3 / R | Răng Núi Trồi — **Stone Stakes** | Ba cọc đá nện nối nhau, đất văng · làm choáng | 0,36 / 0,56 / 0,76 | 1,24 | Stone Stakes, earth impact, pixel art | `earth-03-cast` / `earth-03-hit` / `earth-03-finish` |
| EARTH_04 | 4 / T | Núi Đè — **Mountain Drop** | Núi đổ bóng rồi rơi vỡ thành tảng · làm choáng | 0,56 | 1,04 | Mountain Drop, earth impact, pixel art | `earth-04-cast` / — / `earth-04-finish` |
| EARTH_05 | 5 / Y | Đạn Bùn Nặng — **Mud Shot** | Cục bùn rơi nặng, bẹp trên đất · làm choáng | 0,40 / 0,69 / 0,99 | 1,47 | Mud Shot, earth impact, pixel art | `earth-05-cast` / `earth-05-hit` / `earth-05-finish` |
| EARTH_06 | 6 / C | Rừng Thạch Nhũ — **Stone Spires** | Gai đá trồi từ tâm rồi sụt xuống · làm choáng | 0,52 / 1,03 | 1,51 | Stone Spires, earth impact, pixel art | `earth-06-cast` / `earth-06-hit` / `earth-06-finish` |
| EARTH_07 | 7 / X | Nứt Tầng Sâu — **Earthquake** | Đất nứt, từng tấm dựng lên rồi sập · làm choáng | 0,45 / 0,65 / 0,85 / 1,05 | 1,53 | Earthquake, earth impact, pixel art | `earth-07-cast` / `earth-07-hit` / `earth-07-finish` |
| EARTH_08 | 8 / B | Tê Giác Phá Thành — **Ancient Rhino** | Tê giác húc bật từng phiến đá · làm choáng | 0,59 | 1,14 | Ancient Rhino, earth rhino charge fissure, pixel art | `earth-08-cast` / — / `beast-earth-impact` |
| EARTH_09 | 9 / N | Trăn Đá Cuộn — **Rock Python** | Trăn đá uốn mình rồi khoan xuống · làm choáng | 0,49 / 0,81 | 1,29 | Rock Python, earth impact, pixel art | `earth-09-cast` / `earth-09-hit` / `earth-09-finish` |

<a id="earth-2"></a>

## 28 · THỔ / Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| EARTH_10 | 1 / Q | Đảo Đá Lơ Lửng — **Floating Mesa** | Đảo đá bật lên, rơi vỡ thành đá vụn · làm choáng | 0,58 / 0,87 / 1,16 / 1,46 | 2,07 | Floating Mesa, earth impact, pixel art | `earth-10-cast` / `earth-10-hit` / `earth-10-finish` |
| EARTH_11 | 2 / E | Hầm Mộ Đá — **Stone Sarcophagus** | Hai vách đá gai cùng nắp đá khép lại · làm choáng | 0,72 / 1,32 | 1,93 | Stone Sarcophagus, earth impact, pixel art | `earth-11-cast` / `earth-11-hit` / `earth-11-finish` |
| EARTH_12 | 3 / R | Sống Núi Trồi — **Tectonic March** | Năm cột đá trồi lên như sóng địa chấn · làm choáng | 0,54 / 0,78 / 1,03 / 1,28 | 1,89 | Tectonic March, earth impact, pixel art | `earth-12-cast` / `earth-12-hit` / `earth-12-finish` |
| EARTH_13 | 4 / T | Đá Tảng Đè Vai — **Falling Boulder Trio** | Ba khối đá nặng lần lượt rơi xuống · làm choáng | 0,63 / 0,94 / 1,25 | 1,86 | Falling Boulder Trio, earth impact, pixel art | `earth-13-cast` / `earth-13-hit` / `earth-13-finish` |
| EARTH_14 | 5 / Y | Hẻm Núi Khép — **Closing Gorge** | Vách núi hai bên trượt vào nghiền địch · làm choáng | 0,62 / 1,10 | 1,71 | Closing Gorge, earth impact, pixel art | `earth-14-cast` / `earth-14-hit` / `earth-14-finish` |
| EARTH_15 | 6 / C | Thành Bắn Đá — **Fortress Stone Volley** | Hai tháp đá ném đá theo quỹ đạo cong · làm choáng | 0,56 / 0,96 / 1,37 | 1,98 | Fortress Stone Volley, earth impact, pixel art | `earth-15-cast` / `earth-15-hit` / `earth-15-finish` |
| EARTH_16 | 7 / X | Dư Chấn Lòng Đất — **Seismic Totem** | Tháp ba tầng nện xuống dựng gai đất · làm choáng | 0,76 / 1,25 / 1,75 | 2,36 | Seismic Totem, earth impact, pixel art | `earth-16-cast` / `earth-16-hit` / `earth-16-finish` |
| EARTH_17 | 8 / B | Quyền Nham Thạch — **Bedrock Fist Trap** | Hai nắm đấm đá trồi lên kẹp mục tiêu · làm choáng | 0,63 / 1,14 | 1,75 | Bedrock Fist Trap, earth impact, pixel art | `earth-17-cast` / `earth-17-hit` / `earth-17-finish` |
| EARTH_18 | 9 / N | Thú Đá Thức Giấc — **Stone Beast Ambush** | Ba đầu thú đá trồi lên rồi nện xuống · làm choáng | 0,74 / 1,08 / 1,41 | 2,02 | Stone Beast Ambush, earth impact, pixel art | `earth-18-cast` / `earth-18-hit` / `earth-18-finish` |

<a id="earth-3"></a>

## 29 · THỔ / Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| EARTH_19 | 1 / Q | Bước Chân Khổng Lồ — **Giant Stomp** | Chân đá giẫm sâu, để lại hố · làm choáng | 0,87 | 1,69 | Giant Stomp, earth impact, pixel art | `earth-19-cast` / — / `earth-19-finish` |
| EARTH_20 | 2 / E | Mai Rùa Lăn Dốc — **Twin Turtles** | Hai rùa thu mai, lăn ép từ hai bên · làm choáng | 0,81 / 1,30 | 2,12 | Twin Turtles, earth impact, pixel art | `earth-20-cast` / `earth-20-hit` / `earth-20-finish` |
| EARTH_21 | 3 / R | Mưa Đá Tảng — **Rockfall** | Đá tảng rơi nảy rồi chất đống · làm choáng | 0,69 / 0,90 / 1,10 / 1,30 / 1,50 | 2,32 | Rockfall, earth impact, pixel art | `earth-21-cast` / `earth-21-hit` / `earth-21-finish` |
| EARTH_22 | 4 / T | Rễ Cây Trăm Tuổi — **Ancient Roots** | Rễ cây đội đá, tỏa ra rồi lặn · làm choáng | 0,83 / 1,32 | 2,14 | Ancient Roots, earth impact, pixel art | `earth-22-cast` / `earth-22-hit` / `earth-22-finish` |
| EARTH_23 | 5 / Y | Cối Nghiền Núi — **Sky Millstone** | Hai thớt đá xoay nghiền, văng mảnh · làm choáng | 0,99 | 1,81 | Sky Millstone, earth impact, pixel art | `earth-23-cast` / — / `earth-23-finish` |
| EARTH_24 | 6 / C | Bia Đá Trấn Yểm — **Stone Tablet** | Bia đá rơi thẳng, cắm sâu rồi lún · làm choáng | 0,76 / 1,02 / 1,28 / 1,53 | 2,35 | Stone Tablet, earth impact, pixel art | `earth-24-cast` / `earth-24-hit` / `earth-24-finish` |
| EARTH_25 | 7 / X | Miệng Hang Nuốt — **Crushing Cliffs** | Đất tách, hai vách núi đập vào nhau · làm choáng | 0,90 / 1,40 | 2,22 | Crushing Cliffs, earth impact, pixel art | `earth-25-cast` / `earth-25-hit` / `earth-25-finish` |
| EARTH_26 | 8 / B | Cổng Đèo Cổ — **Stone Gates** | Ba cửa đá đội đất, đóng rồi sập · làm choáng | 0,78 / 1,12 / 1,46 | 2,28 | Stone Gates, earth impact, pixel art | `earth-26-cast` / `earth-26-hit` / `earth-26-finish` |
| EARTH_27 | 9 / N | Chùy Gai Phá Lũy — **Spiked Stone Mace** | Chùy đá vung chéo, rụng gai · làm choáng | 0,78 / 1,05 / 1,32 / 1,84 | 2,66 | Spiked Stone Mace, earth impact, pixel art | `earth-27-cast` / `earth-27-hit` / `earth-27-finish` |

<a id="earth-4"></a>

## 30 · THỔ / Chiêu đặc biệt

Hai chiêu 28–29 nằm ở trang Chiêu đặc biệt của Kho. Nhấn **F2**, sau đó **Tab** ba lần để mở cặp này.

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| EARTH_28 | 1 / Q | Bọ Hung Đội Núi — **Mountain Scarab** | Bọ hung đội đất, hất tung từng phiến đá · làm choáng | 0,56 | 1,28 | Mountain Scarab, earth impact, pixel art | `room-earth-cast-2` / — / `room-earth-finish-2` |
| EARTH_29 | 2 / E | Đứt Gãy Lục Địa — **Continental Rupture** | Hai tầng đất gãy, trồi lên rồi sụp xuống · làm choáng | 0,62 | 1,48 | Continental Rupture, earth impact, pixel art | `room-earth-cast-3` / — / `room-earth-finish-1` |

<a id="light-1"></a>

## 31 · QUANG / Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| LIGHT_01 | 1 / Q | Mũi Giáo Bình Minh — **Holy Spear** | Thương xuyên ba ấn, in vệt chữ thập · phá giáp | 0,33 | 0,81 | Holy Spear, radiant impact, pixel art | `light-01-cast` / — / `light-01-finish` |
| LIGHT_02 | 2 / E | Đôi Cánh Rạng Đông — **Radiant Wings** | Cánh mở mạnh, rụng lông sáng · phá giáp | 0,39 / 0,74 | 1,22 | Radiant Wings, radiant impact, pixel art | `light-02-cast` / `light-02-hit` / `light-02-finish` |
| LIGHT_03 | 3 / R | Kiếm Sao Dẫn Lối — **Star Swords** | Ba kiếm xòe quạt rồi đâm nối nhau · phá giáp | 0,31 / 0,49 / 0,67 | 1,15 | Star Swords, radiant impact, pixel art | `light-03-cast` / `light-03-hit` / `light-03-finish` |
| LIGHT_04 | 4 / T | Vầng Sáng Phán Tội — **Judgment Beam** | Ba ấn khớp lại, cột sáng giáng xuyên · phá giáp | 0,49 | 0,97 | Judgment Beam, radiant impact, pixel art | `light-04-cast` / — / `light-04-finish` |
| LIGHT_05 | 5 / Y | Bướm Mặt Trời — **Spirit Butterfly** | Bướm sáng lượn rồi đậu, lóe lên · phá giáp | 0,35 / 0,61 / 0,86 | 1,34 | Spirit Butterfly, radiant impact, pixel art | `light-05-cast` / `light-05-hit` / `light-05-finish` |
| LIGHT_06 | 6 / C | Đàn Tế Nắng — **Radiant Sigil** | Trận đồ hiện, kim sáng dựng cùng lúc · phá giáp | 0,45 / 0,90 | 1,38 | Radiant Sigil, radiant impact, pixel art | `light-06-cast` / `light-06-hit` / `light-06-finish` |
| LIGHT_07 | 7 / X | Dấu Thập Vàng — **Light Cross** | Bốn tia bung chữ thập rồi thu lại · phá giáp | 0,39 / 0,57 / 0,74 / 0,92 | 1,40 | Light Cross, radiant impact, pixel art | `light-07-cast` / `light-07-hit` / `light-07-finish` |
| LIGHT_08 | 8 / B | Hươu Gõ Cửa Trời — **Celestial Stag** | Hươu giậm vó, gọi cột nắng · phá giáp | 0,67 | 1,26 | Celestial Stag, radiant stag antler sunbeam, pixel art | `light-08-cast` / — / `beast-light-impact` |
| LIGHT_09 | 9 / N | Cầu Vồng Sau Mưa — **Rainbow Bridge** | Dải sáng nối hai ấn rồi gập xuống · phá giáp | 0,43 / 0,71 | 1,19 | Rainbow Bridge, radiant impact, pixel art | `light-09-cast` / `light-09-hit` / `light-09-finish` |

<a id="light-2"></a>

## 32 · QUANG / Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| LIGHT_10 | 1 / Q | Chòm Sao Bắc Đẩu — **Seven Star Plough** | Bảy vì sao nối thành chòm Bắc Đẩu · phá giáp | 0,51 / 0,76 / 1,02 / 1,27 | 1,88 | Seven Star Plough, radiant impact, pixel art | `light-10-cast` / `light-10-hit` / `light-10-finish` |
| LIGHT_11 | 2 / E | Điện Thờ Vàng — **Radiant Arch Prison** | Vòm sáng dựng từ hai trụ quanh địch · phá giáp | 0,63 / 1,16 | 1,77 | Radiant Arch Prison, radiant impact, pixel art | `light-11-cast` / `light-11-hit` / `light-11-finish` |
| LIGHT_12 | 3 / R | Mưa Lông Thiên Sứ — **Radiant Feather Sweep** | Năm phiến sáng tiến theo hình cánh · phá giáp | 0,47 / 0,69 / 0,90 / 1,12 | 1,73 | Radiant Feather Sweep, radiant impact, pixel art | `light-12-cast` / `light-12-hit` / `light-12-finish` |
| LIGHT_13 | 4 / T | Sao Chiếu Mệnh — **Starlight Verdict** | Ba ngôi sao chiếu tia xuống từng đích · phá giáp | 0,55 / 0,82 / 1,10 | 1,71 | Starlight Verdict, radiant impact, pixel art | `light-13-cast` / `light-13-hit` / `light-13-finish` |
| LIGHT_14 | 5 / Y | Kính Vạn Sắc — **Prism Fan** | Lăng kính tách nắng thành quạt bảy sắc · phá giáp | 0,54 / 0,96 | 1,57 | Prism Fan, radiant impact, pixel art | `light-14-cast` / `light-14-hit` / `light-14-finish` |
| LIGHT_15 | 6 / C | Gương Soi Tâm — **Twin Prism Rays** | Hai lăng kính chiếu tia sáng hội tụ · phá giáp | 0,49 / 0,84 / 1,20 | 1,81 | Twin Prism Rays, radiant impact, pixel art | `light-15-cast` / `light-15-hit` / `light-15-finish` |
| LIGHT_16 | 7 / X | Tiếng Chuông Trời — **Sacred Bell Toll** | Chuông vàng rung và giáng ba nhịp · phá giáp | 0,67 / 1,10 / 1,53 | 2,14 | Sacred Bell Toll, radiant impact, pixel art | `light-16-cast` / `light-16-hit` / `light-16-finish` |
| LIGHT_17 | 8 / B | Kiếm Hành Quyết — **Judgment Sword Trap** | Hai thanh kiếm sáng ép từ hai bên · phá giáp | 0,55 / 1,00 | 1,61 | Judgment Sword Trap, radiant impact, pixel art | `light-17-cast` / `light-17-hit` / `light-17-finish` |
| LIGHT_18 | 9 / N | Thiên Sứ Hạ Phàm — **Seraphic Descent** | Ba ngôi sao có cánh lần lượt giáng xuống · phá giáp | 0,65 / 0,94 / 1,23 | 1,84 | Seraphic Descent, radiant impact, pixel art | `light-18-cast` / `light-18-hit` / `light-18-finish` |

<a id="light-3"></a>

## 33 · QUANG / Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| LIGHT_19 | 1 / Q | Cân Công Lý — **Celestial Scales** | Cân nghiêng, quả cân rơi in dấu ấn · phá giáp | 0,76 | 1,58 | Celestial Scales, radiant impact, pixel art | `light-19-cast` / — / `light-19-finish` |
| LIGHT_20 | 2 / E | Sư Tử Giữ Đền — **Twin Lions** | Đôi sư tử gầm ra sóng rồi hóa đá · phá giáp | 0,71 / 1,14 | 1,96 | Twin Lions, radiant impact, pixel art | `light-20-cast` / `light-20-hit` / `light-20-finish` |
| LIGHT_21 | 3 / R | Kiếm Về Nguồn — **Sword Halo** | Kiếm xòe vòng, đâm theo chiều kim · phá giáp | 0,61 / 0,78 / 0,96 / 1,14 / 1,31 | 2,13 | Sword Halo, radiant impact, pixel art | `light-21-cast` / `light-21-hit` / `light-21-finish` |
| LIGHT_22 | 4 / T | Đèn Bồ Đề — **Bodhi Lanterns** | Đèn trên cây lần lượt thắp, bắn tia · phá giáp | 0,73 / 1,16 | 1,98 | Bodhi Lanterns, radiant impact, pixel art | `light-22-cast` / `light-22-hit` / `light-22-finish` |
| LIGHT_23 | 5 / Y | Vầng Hào Quang — **Solar Lens** | Thấu kính gom sáng, quét tia ngắn · phá giáp | 0,86 | 1,68 | Solar Lens, radiant impact, pixel art | `light-23-cast` / — / `light-23-finish` |
| LIGHT_24 | 6 / C | Sao Mai Thức Giấc — **Starburst** | Sao tám cánh hạ, nổ thành chòm · phá giáp | 0,67 / 0,89 / 1,12 / 1,34 | 2,16 | Starburst, radiant impact, pixel art | `light-24-cast` / `light-24-hit` / `light-24-finish` |
| LIGHT_25 | 7 / X | Chuông Vàng Úp Bóng — **Golden Bell** | Chuông vàng úp xuống, ngân rồi nhấc · phá giáp | 0,78 / 1,23 | 2,05 | Golden Bell, radiant impact, pixel art | `light-25-cast` / `light-25-hit` / `light-25-finish` |
| LIGHT_26 | 8 / B | Cổng Thiên Giới — **Radiant Gates** | Ánh sáng quét qua ba cửa vừa hiện · phá giáp | 0,69 / 0,98 / 1,27 | 2,09 | Radiant Gates, radiant impact, pixel art | `light-26-cast` / `light-26-hit` / `light-26-finish` |
| LIGHT_27 | 9 / N | Ấn Kim Cương — **Vajra Strike** | Chày xoay thành đĩa, đâm chéo hóa ấn · phá giáp | 0,69 / 0,92 / 1,16 / 1,61 | 2,43 | Vajra Strike, radiant impact, pixel art | `light-27-cast` / `light-27-hit` / `light-27-finish` |

<a id="light-4"></a>

## 34 · QUANG / Chiêu đặc biệt

Hai chiêu 28–29 nằm ở trang Chiêu đặc biệt của Kho. Nhấn **F2**, sau đó **Tab** ba lần để mở cặp này.

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| LIGHT_28 | 1 / Q | Đồng Hồ Mặt Trời — **Solar Dial** | Bóng kim quét ba mốc sáng trên mặt đất · phá giáp | 0,28 / 0,48 / 0,71 | 1,27 | Solar Dial, radiant impact, pixel art | `room-light-cast-2` / `room-light-hit-2` / `room-light-finish-2` |
| LIGHT_29 | 2 / E | Thánh Thư Khai Minh — **Illuminated Codex** | Sách mở bung, chữ vàng trút xuống tâm đích · phá giáp | 0,42 | 1,06 | Illuminated Codex, radiant impact, pixel art | `room-light-cast-3` / — / `room-light-finish-1` |

<a id="dark-1"></a>

## 35 · ÁM / Tốc kích

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| DARK_01 | 1 / Q | Rắn Trườn Dưới Bóng — **Shadow Serpent** | Rắn trườn, ngóc lên đớp rồi lặn · hút rồi khóa | 0,37 | 0,85 | Shadow Serpent, shadow impact, pixel art | `dark-01-cast` / — / `dark-01-finish` |
| DARK_02 | 2 / E | Bàn Tay Mồ Sâu — **Spectral Hand** | Tay xương chộp lên rồi kéo xuống · hút rồi khóa | 0,44 / 0,83 | 1,31 | Spectral Hand, shadow impact, pixel art | `dark-02-cast` / `dark-02-hit` / `dark-02-finish` |
| DARK_03 | 3 / R | Vết Rách Màn Đêm — **Rift Eyes** | Ba khe tối rách toạc, mắt khép dần · hút rồi khóa | 0,35 / 0,55 / 0,74 | 1,22 | Rift Eyes, shadow impact, pixel art | `dark-03-cast` / `dark-03-hit` / `dark-03-finish` |
| DARK_04 | 4 / T | Mặt Trời Tắt — **Black Sun** | Mặt trời đen ép xuống rồi co sập · hút rồi khóa | 0,55 | 1,03 | Black Sun, shadow impact, pixel art | `dark-04-cast` / — / `dark-04-finish` |
| DARK_05 | 5 / Y | Dơi Đói — **Bat Swarm** | Ba dơi lượn tách rồi chụm lại cắn · hút rồi khóa | 0,39 / 0,68 / 0,96 | 1,44 | Bat Swarm, shadow impact, pixel art | `dark-05-cast` / `dark-05-hit` / `dark-05-finish` |
| DARK_06 | 6 / C | Dây Leo Ma — **Shadow Vines** | Dây gai vọt lên siết rồi héo rút · hút rồi khóa | 0,50 / 1,00 | 1,48 | Shadow Vines, shadow impact, pixel art | `dark-06-cast` / `dark-06-hit` / `dark-06-finish` |
| DARK_07 | 7 / X | Bước Qua Hư Ảnh — **Void Maw** | Miệng đen nuốt đất, nhả khói tím · hút rồi khóa | 0,44 / 0,63 / 0,83 / 1,02 | 1,50 | Void Maw, shadow impact, pixel art | `dark-07-cast` / `dark-07-hit` / `dark-07-finish` |
| DARK_08 | 8 / B | Quạ Báo Tử — **Shadow Raven** | Quạ lượn vòng, thu sập hố đen · hút rồi khóa | 0,72 | 1,22 | Shadow Raven, shadow raven implosion, pixel art | `dark-08-cast` / — / `beast-dark-impact` |
| DARK_09 | 9 / N | Cổng Bên Kia — **Shadow Portals** | Bóng vào một cổng, rơi từ cổng kia · hút rồi khóa | 0,48 / 0,78 | 1,26 | Shadow Portals, shadow impact, pixel art | `dark-09-cast` / `dark-09-hit` / `dark-09-finish` |

<a id="dark-2"></a>

## 36 · ÁM / Khống chế

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| DARK_10 | 1 / Q | Đồng Tử Vực Sâu — **Watching Abyss** | Mắt vực mở ra hút bóng đêm vào tâm · hút rồi khóa | 0,57 / 0,85 / 1,13 / 1,42 | 2,03 | Watching Abyss, shadow impact, pixel art | `dark-10-cast` / `dark-10-hit` / `dark-10-finish` |
| DARK_11 | 2 / E | Gai Mắt Quỷ — **Thorn Eye Prison** | Dây gai trồi lên dưới con mắt ma · hút rồi khóa | 0,70 / 1,29 | 1,90 | Thorn Eye Prison, shadow impact, pixel art | `dark-11-cast` / `dark-11-hit` / `dark-11-finish` |
| DARK_12 | 3 / R | Đàn Dơi Rời Hang — **Bat Swarm Rush** | Đàn dơi lao qua theo đường vòng cung · hút rồi khóa | 0,52 / 0,76 / 1,00 / 1,24 | 1,85 | Bat Swarm Rush, shadow impact, pixel art | `dark-12-cast` / `dark-12-hit` / `dark-12-finish` |
| DARK_13 | 4 / T | Lời Nguyền Ba Mắt — **Cursed Eye Barrage** | Ba mắt tím phóng lõi tối xuống đất · hút rồi khóa | 0,61 / 0,92 / 1,22 | 1,83 | Cursed Eye Barrage, shadow impact, pixel art | `dark-13-cast` / `dark-13-hit` / `dark-13-finish` |
| DARK_14 | 5 / Y | Bàn Tay Đòi Hồn — **Soul Snatcher** | Bàn tay trồi từ bóng đất, khép vuốt · hút rồi khóa | 0,60 / 1,07 | 1,68 | Soul Snatcher, shadow impact, pixel art | `dark-14-cast` / `dark-14-hit` / `dark-14-finish` |
| DARK_15 | 6 / C | Hai Bờ Âm Giới — **Abyssal Twin Gates** | Hai cổng xoáy phóng dơi vào mục tiêu · hút rồi khóa | 0,55 / 0,94 / 1,33 | 1,94 | Abyssal Twin Gates, shadow impact, pixel art | `dark-15-cast` / `dark-15-hit` / `dark-15-finish` |
| DARK_16 | 7 / X | Vương Miện Mất Ngủ — **Nightmare Crown** | Mắt trên vương miện giáng ba đợt tối · hút rồi khóa | 0,74 / 1,22 / 1,70 | 2,31 | Nightmare Crown, shadow impact, pixel art | `dark-16-cast` / `dark-16-hit` / `dark-16-finish` |
| DARK_17 | 8 / B | Hàm Răng Bóng Đêm — **Shadow Jaw Trap** | Hai hàm răng khép xuống từ trên dưới · hút rồi khóa | 0,61 / 1,11 | 1,72 | Shadow Jaw Trap, shadow impact, pixel art | `dark-17-cast` / `dark-17-hit` / `dark-17-finish` |
| DARK_18 | 9 / N | Rắn Độc Địa Phủ — **Abyssal Hydra** | Ba đầu rắn mắt tím trườn xuống cắn · hút rồi khóa | 0,72 / 1,05 / 1,37 | 1,98 | Abyssal Hydra, shadow impact, pixel art | `dark-18-cast` / `dark-18-hit` / `dark-18-finish` |

<a id="dark-3"></a>

## 37 · ÁM / Tuyệt kỹ

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| DARK_19 | 1 / Q | Liềm Gặt Hồn — **Reaper Scythe** | Liềm quét từ sau lưng, kéo vệt đen · hút rồi khóa | 0,85 | 1,67 | Reaper Scythe, shadow impact, pixel art | `dark-19-cast` / — / `dark-19-finish` |
| DARK_20 | 2 / E | Sói Săn Trăng — **Twin Shadow Wolves** | Hai sói vồ chéo, tan vào bóng nhau · hút rồi khóa | 0,78 / 1,26 | 2,08 | Twin Shadow Wolves, shadow impact, pixel art | `dark-20-cast` / `dark-20-hit` / `dark-20-finish` |
| DARK_21 | 3 / R | Trăng Khóc Máu — **Weeping Moon** | Trăng nhỏ mực, từng giọt hóa gai · hút rồi khóa | 0,68 / 0,87 / 1,07 / 1,26 / 1,46 | 2,28 | Weeping Moon, shadow impact, pixel art | `dark-21-cast` / `dark-21-hit` / `dark-21-finish` |
| DARK_22 | 4 / T | Cây Nghìn Mắt — **Watcher Tree** | Mắt trên thân cây mở, phóng tia · hút rồi khóa | 0,81 / 1,29 | 2,11 | Watcher Tree, shadow impact, pixel art | `dark-22-cast` / `dark-22-hit` / `dark-22-finish` |
| DARK_23 | 5 / Y | Mắt Nuốt Hồn — **Soul Eater Eye** | Mắt lớn hút khói từ địch rồi khép · hút rồi khóa | 0,96 | 1,78 | Soul Eater Eye, shadow impact, pixel art | `dark-23-cast` / — / `dark-23-finish` |
| DARK_24 | 6 / C | Chó Trời Ăn Trăng — **Star Eater** | Chó đen há miệng, lao xuống nuốt sao · hút rồi khóa | 0,74 / 0,99 / 1,24 / 1,49 | 2,31 | Star Eater, shadow impact, pixel art | `dark-24-cast` / `dark-24-hit` / `dark-24-finish` |
| DARK_25 | 7 / X | Miệng Đói Vô Đáy — **Devouring Maw** | Hàm quỷ ngoạm rồi tự nuốt mình · hút rồi khóa | 0,87 / 1,36 | 2,18 | Devouring Maw, shadow impact, pixel art | `dark-25-cast` / `dark-25-hit` / `dark-25-finish` |
| DARK_26 | 8 / B | Nghĩa Địa Câm — **Haunted Graves** | Tay ma vươn từ ba bia mộ rồi chìm · hút rồi khóa | 0,76 / 1,09 / 1,42 | 2,24 | Haunted Graves, shadow impact, pixel art | `dark-26-cast` / `dark-26-hit` / `dark-26-finish` |
| DARK_27 | 9 / N | Kén Rối Đoạt Hồn — **Puppet Cocoon** | Kén chỉ lắc giật, văng đi rồi tuột · hút rồi khóa | 0,76 / 1,02 / 1,29 / 1,79 | 2,61 | Puppet Cocoon, shadow impact, pixel art | `dark-27-cast` / `dark-27-hit` / `dark-27-finish` |

<a id="dark-4"></a>

## 38 · ÁM / Chiêu đặc biệt

Hai chiêu 28–29 nằm ở trang Chiêu đặc biệt của Kho. Nhấn **F2**, sau đó **Tab** ba lần để mở cặp này.

| ID | Ô / phím | Tên Việt — English | Động tác | Trúng (s) | Hết (s) | Tìm VFX | Âm mở / trúng / kết |
|---|---|---|---|---|---|---|---|
| DARK_28 | 1 / Q | Nhà Hát Bóng — **Puppet Theatre** | Rối bóng giật mình, dây đứt hai nhịp · hút rồi khóa | 0,24 / 0,63 | 1,22 | Puppet Theatre, shadow impact, pixel art | `room-dark-cast-2` / `room-dark-hit-2` / `room-dark-finish-2` |
| DARK_29 | 2 / E | Cối Nghiền Ác Mộng — **Nightmare Mill** | Bánh răng xoay ngược chiều nuốt bóng địch · hút rồi khóa | 0,32 / 0,51 / 0,75 | 1,35 | Nightmare Mill, shadow impact, pixel art | `room-dark-cast-3` / `room-dark-hit-1` / `room-dark-finish-1` |
