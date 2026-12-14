# Bộ chiêu chốt cho tám hệ

Tài liệu này ghi bộ mặc định trong chiến dịch theo danh sách chiêu đã chọn tại THU_VIEN_NGUYEN_TO.md và cấu hình hiện hành. Mỗi hệ có đúng 10 ô. Hàng phím giống nhau giữa tám hệ.

## Quy tắc chung

- Thứ tự ô là Q, E, R, X, Y, T, C, B, N, Z.
- X luôn là Gọi Hồn (SOUL), Y luôn là Vạn Kiếm (SWORDS). Đây là cùng hai chiêu chung với cùng ID, cấp mở và cách dùng trong cả tám hệ.
- Ở cấp 1, mỗi hệ có đúng ba chiêu riêng ở Q, E, R và hai chiêu chung ở X, Y. Tổng cộng có đúng năm ô mở ở cấp 1.
- Các vị trí chiêu riêng trong SLOT_IDS được khai báo theo Q, E, R, T, C, B, N, Z. Cấp mở tương ứng là 1, 1, 1, 2, 3, 4, 5, 7.
- Các chiêu dự bị không nằm trong hàng 10 ô. Chiêu 28 và 29 giữ ở trang Chiêu đặc biệt, tách khỏi Dự bị.

## Hỏa

| Vị trí | Phím | ID | Tên chiêu | Mở cấp | Loại |
|---:|:---:|---|---|---:|---|
| 1 | Q | FIRE_01 | Quạ Tàn Tro | 1 | Hệ |
| 2 | E | FIRE_05 | Pháo Hạt Than | 1 | Hệ |
| 3 | R | FIRE_08 | Niết Bàn Vũ | 1 | Hệ |
| 4 | X | SOUL | Gọi Hồn | 1 | Chung |
| 5 | Y | SWORDS | Vạn Kiếm | 1 | Chung |
| 6 | T | FIRE_09 | Long Du Xích Diệm | 2 | Hệ |
| 7 | C | FIRE_07 | Tâm Nổ Đỏ | 3 | Hệ |
| 8 | B | FIRE_16 | Mặt Trời Non | 4 | Hệ |
| 9 | N | FIRE_14 | Dây Than Sống | 5 | Hệ |
| 10 | Z | FIRE_13 | Trận Mưa Xỉ | 7 | Hệ |

Dự bị · FIRE_12 Cháy Lan, FIRE_10 Lốc Tro Trời, FIRE_19 Búa Đúc Sao, FIRE_25 Hỏa Táng, FIRE_23 Vầng Dương Đỏ.

## Băng

| Vị trí | Phím | ID | Tên chiêu | Mở cấp | Loại |
|---:|:---:|---|---|---:|---|
| 1 | Q | ICE_01 | Tâm Tuyết Kết | 1 | Hệ |
| 2 | E | ICE_06 | Sen Nở Mùa Đông | 1 | Hệ |
| 3 | R | ICE_08 | Sói Gọi Mùa Đông | 1 | Hệ |
| 4 | X | SOUL | Gọi Hồn | 1 | Chung |
| 5 | Y | SWORDS | Vạn Kiếm | 1 | Chung |
| 6 | T | ICE_10 | Tuyết Đổ Đèo Cao | 2 | Hệ |
| 7 | C | ICE_13 | Đinh Băng Bắc Cực | 3 | Hệ |
| 8 | B | ICE_16 | Tuyết Sáu Cánh | 4 | Hệ |
| 9 | N | ICE_19 | Rìu Phá Núi | 5 | Hệ |
| 10 | Z | ICE_23 | Mặt Hồ Đóng Băng | 7 | Hệ |

Dự bị · ICE_27 Cưa Vĩnh Cửu. ICE_29 Ngự Giá Băng Hà nằm ở trang Chiêu đặc biệt, không nằm trong 10 ô hoặc Dự bị.

## Lôi

| Vị trí | Phím | ID | Tên chiêu | Mở cấp | Loại |
|---:|:---:|---|---|---:|---|
| 1 | Q | STORM_01 | Chớp Bậc Thang | 1 | Hệ |
| 2 | E | STORM_02 | Sét Đánh Ngược | 1 | Hệ |
| 3 | R | STORM_03 | Mạng Dẫn Sét | 1 | Hệ |
| 4 | X | SOUL | Gọi Hồn | 1 | Chung |
| 5 | Y | SWORDS | Vạn Kiếm | 1 | Chung |
| 6 | T | STORM_04 | Bản Án Trời | 2 | Hệ |
| 7 | C | STORM_08 | Hổ Xé Tầng Mây | 3 | Hệ |
| 8 | B | STORM_10 | Thiên Lôi Đứt Mạch | 4 | Hệ |
| 9 | N | STORM_13 | Mắt Bão Tích Điện | 5 | Hệ |
| 10 | Z | STORM_16 | Trống Mây Đen | 7 | Hệ |

Dự bị · STORM_21 Mưa Đinh Sét, STORM_26 Ba Cực Đánh Lửa, STORM_27 Con Thoi Bão Tố.

## Thủy

| Vị trí | Phím | ID | Tên chiêu | Mở cấp | Loại |
|---:|:---:|---|---|---:|---|
| 1 | Q | WATER_01 | Cá Bay Vượt Thác | 1 | Hệ |
| 2 | E | WATER_02 | Bánh Xe Nước | 1 | Hệ |
| 3 | R | WATER_05 | Ngục Bong Bóng | 1 | Hệ |
| 4 | X | SOUL | Gọi Hồn | 1 | Chung |
| 5 | Y | SWORDS | Vạn Kiếm | 1 | Chung |
| 6 | T | WATER_07 | Sóng Vỗ Bờ | 2 | Hệ |
| 7 | C | WATER_08 | Kình Ngư Lật Biển | 3 | Hệ |
| 8 | B | WATER_13 | Ngọc Trai Nảy Sóng | 4 | Hệ |
| 9 | N | WATER_16 | Tiếng Vọng Đáy Hồ | 5 | Hệ |
| 10 | Z | WATER_18 | Thuồng Luồng Ba Đầu | 7 | Hệ |

Dự bị · WATER_21 Mưa Xiên, WATER_22 Rạn San Hô, WATER_25 Hàm Cá Dữ, WATER_26 Ba Ngọn Sóng, WATER_27 Mũi Khoan Hải Lưu.

## Phong

| Vị trí | Phím | ID | Tên chiêu | Mở cấp | Loại |
|---:|:---:|---|---|---:|---|
| 1 | Q | WIND_01 | Lá Lượn Lưng Trời | 1 | Hệ |
| 2 | E | WIND_08 | Ưng Bắt Mây | 1 | Hệ |
| 3 | R | WIND_10 | Vòi Rồng Hút Lá | 1 | Hệ |
| 4 | X | SOUL | Gọi Hồn | 1 | Chung |
| 5 | Y | SWORDS | Vạn Kiếm | 1 | Chung |
| 6 | T | WIND_12 | Lưỡi Cắt Xé Mây | 2 | Hệ |
| 7 | C | WIND_18 | Lông Vũ Vút Bay | 3 | Hệ |
| 8 | B | WIND_19 | Quạt Chuối Thần | 4 | Hệ |
| 9 | N | WIND_21 | Rừng Lá Cuối Thu | 5 | Hệ |
| 10 | Z | WIND_22 | Hạt Bay Trong Gió | 7 | Hệ |

Dự bị · WIND_23 Chuông Gió Xa, WIND_27 Đuôi Công Xòe Bão.

## Thổ

| Vị trí | Phím | ID | Tên chiêu | Mở cấp | Loại |
|---:|:---:|---|---|---:|---|
| 1 | Q | EARTH_01 | Đá Lở Sườn Dốc | 1 | Hệ |
| 2 | E | EARTH_02 | Nắm Đấm Đất Đỏ | 1 | Hệ |
| 3 | R | EARTH_03 | Răng Núi Trồi | 1 | Hệ |
| 4 | X | SOUL | Gọi Hồn | 1 | Chung |
| 5 | Y | SWORDS | Vạn Kiếm | 1 | Chung |
| 6 | T | EARTH_04 | Núi Đè | 2 | Hệ |
| 7 | C | EARTH_08 | Tê Giác Phá Thành | 3 | Hệ |
| 8 | B | EARTH_14 | Hẻm Núi Khép | 4 | Hệ |
| 9 | N | EARTH_16 | Dư Chấn Lòng Đất | 5 | Hệ |
| 10 | Z | EARTH_19 | Bước Chân Khổng Lồ | 7 | Hệ |

Dự bị · EARTH_22 Rễ Cây Trăm Tuổi, EARTH_23 Cối Nghiền Núi, EARTH_24 Bia Đá Trấn Yểm, EARTH_27 Chùy Gai Phá Lũy.

## Quang

| Vị trí | Phím | ID | Tên chiêu | Mở cấp | Loại |
|---:|:---:|---|---|---:|---|
| 1 | Q | LIGHT_01 | Mũi Giáo Bình Minh | 1 | Hệ |
| 2 | E | LIGHT_02 | Đôi Cánh Rạng Đông | 1 | Hệ |
| 3 | R | LIGHT_05 | Bướm Mặt Trời | 1 | Hệ |
| 4 | X | SOUL | Gọi Hồn | 1 | Chung |
| 5 | Y | SWORDS | Vạn Kiếm | 1 | Chung |
| 6 | T | LIGHT_07 | Dấu Thập Vàng | 2 | Hệ |
| 7 | C | LIGHT_08 | Hươu Gõ Cửa Trời | 3 | Hệ |
| 8 | B | LIGHT_15 | Gương Soi Tâm | 4 | Hệ |
| 9 | N | LIGHT_18 | Thiên Sứ Hạ Phàm | 5 | Hệ |
| 10 | Z | LIGHT_19 | Cân Công Lý | 7 | Hệ |

Dự bị · LIGHT_20 Sư Tử Giữ Đền, LIGHT_23 Vầng Hào Quang, LIGHT_27 Ấn Kim Cương.

## Ám

| Vị trí | Phím | ID | Tên chiêu | Mở cấp | Loại |
|---:|:---:|---|---|---:|---|
| 1 | Q | DARK_02 | Bàn Tay Mồ Sâu | 1 | Hệ |
| 2 | E | DARK_03 | Vết Rách Màn Đêm | 1 | Hệ |
| 3 | R | DARK_04 | Mặt Trời Tắt | 1 | Hệ |
| 4 | X | SOUL | Gọi Hồn | 1 | Chung |
| 5 | Y | SWORDS | Vạn Kiếm | 1 | Chung |
| 6 | T | DARK_05 | Dơi Đói | 2 | Hệ |
| 7 | C | DARK_08 | Quạ Báo Tử | 3 | Hệ |
| 8 | B | DARK_09 | Cổng Bên Kia | 4 | Hệ |
| 9 | N | DARK_10 | Đồng Tử Vực Sâu | 5 | Hệ |
| 10 | Z | DARK_12 | Đàn Dơi Rời Hang | 7 | Hệ |

Dự bị · DARK_13 Lời Nguyền Ba Mắt, DARK_14 Bàn Tay Đòi Hồn, DARK_15 Hai Bờ Âm Giới, DARK_19 Liềm Gặt Hồn, DARK_23 Mắt Nuốt Hồn, DARK_25 Miệng Đói Vô Đáy, DARK_26 Nghĩa Địa Câm, DARK_27 Kén Rối Đoạt Hồn, DARK_24 Chó Trời Ăn Trăng.

## Trang Chiêu đặc biệt

Các cặp này không thay thế ô hệ đã chọn hoặc chiêu dự bị. Chúng được giữ riêng trên trang Chiêu đặc biệt trong phòng tập.

| Hệ | ID và tên |
|---|---|
| Hỏa | FIRE_28 Đèn Lồng Ăn Lửa · FIRE_29 Kim Long Giáng Thế |
| Băng | ICE_28 Đàn Hạc Pha Lê · ICE_29 Ngự Giá Băng Hà |
| Lôi | STORM_28 Sứa Dông · STORM_29 Máy Phát Sấm |
| Thủy | WATER_28 Chai Nhốt Biển · WATER_29 Tàu Ma Mắc Cạn |
| Phong | WIND_28 Diều Đứt Dây · WIND_29 Tứ Dực Phi Luân |
| Thổ | EARTH_28 Bọ Hung Đội Núi · EARTH_29 Đứt Gãy Lục Địa |
| Quang | LIGHT_28 Đồng Hồ Mặt Trời · LIGHT_29 Thánh Thư Khai Minh |
| Ám | DARK_28 Nhà Hát Bóng · DARK_29 Cối Nghiền Ác Mộng |

## Nguồn đối chiếu

Danh sách tên và thứ tự chọn lấy từ bảng “Chiêu hệ đã chọn và phần dự bị” trong THU_VIEN_NGUYEN_TO.md. ID, phím, cấp và cách ghép hai chiêu chung đối chiếu với SLOT_IDS, RESERVE_IDS, SLOT_LEVELS trong balance_config.py, cùng SLOTS, SLOT_KEYS, ACTIONS, HOTKEYS, rows trong journey_spells.py và trang Hành trình trong room_book.py. Bộ kiểm tra cấu hình tĩnh nằm ở tests/test_journey_spells.py.
