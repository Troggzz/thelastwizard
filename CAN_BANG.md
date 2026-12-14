# Cân bằng hành trình nguyên tố

Mỗi cấu hình có 57,600 lượt mô phỏng. Mỗi ô gồm 200 lượt cùng hệ, màn, trình độ và cách mua. Độ lệch lớn nhất giữa tám hệ sau chỉnh là 5.5 điểm phần trăm. Bộ đồ có lợi nhất tăng 19.0 điểm so với không mua trong cùng tình huống.

Dữ liệu gốc nằm trong [balance_cells.csv](tools/balance_cells.csv), gồm số trận thắng và thời gian hạ boss ước lượng cho 576 ô trước và sau. Chạy lại trong thư mục game bằng **.venv\Scripts\python.exe -X utf8 tools/simulate_balance.py**. Cần NumPy và môi trường Pygame của dự án. Thêm **--quick** để chỉ chạy ba cách mua và phép đo thưởng, không ghi đè báo cáo.

## Các thay đổi đo được

Mốc trước là phương án thử nghiệm với hệ số sát thương bằng 1, chưa giới hạn sát thương lên boss, bình máu 55 xu và bình mana 52 xu. Mốc sau lấy trực tiếp từ balance_config.py với cùng hạt giống. Các điều kiện khác giữ nguyên. Bình máu và mana hiện có giá 125 và 114 xu. Boss nhận tối đa 11.5% máu mỗi giây với dự trữ ban đầu bằng một giây.

| Màn | Chênh hệ trước → sau (điểm %) | Tăng tối đa của 1 món sau | Tăng tối đa của bộ đồ trước → sau | Bộ đã quét trước → sau | Boss trước (s) | Boss sau (s) |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 6.0 → 4.5 | 0.0 | 0.0 → 0.0 | 1 → 1 | 9.02–57.92 | 8.34–59.28 |
| 2 | 8.5 → 5.5 | 11.0 | 14.0 → 13.0 | 36 → 17 | 4.86–44.42 | 8.21–45.63 |
| 3 | 12.0 → 3.5 | 13.0 | 24.5 → 17.5 | 872 → 352 | 4.18–38.52 | 8.22–39.55 |
| 4 | 12.5 → 4.5 | 8.0 | 31.0 → 19.0 | 12830 → 4264 | 3.11–25.45 | 8.22–26.06 |

Khi giữ nguyên từng bộ đồ trong toàn bộ 4,634 trường hợp sau chỉnh, chênh lệch lớn nhất giữa các hệ là 7.5 điểm phần trăm.

Độ chênh trong bảng là giá trị lớn nhất khi giữ nguyên màn, trình độ và chiến lược mua. Khoảng thời gian tính cả trường hợp giả định người chơi đánh tiếp sau khi cạn máu để phát hiện boss quá lâu.

Khi thử trực tiếp trong game với mỗi đòn bằng toàn bộ máu tối đa của boss và cách nhau 0,1 giây, thời gian hạ boss ở bốn màn lần lượt là 7.7, 7.7, 7.7, 7.7 giây.

## Tỉ lệ thắng theo hệ (%)

Mỗi ô là trung bình có trọng số bằng nhau của ba trình độ và ba cách mua, theo thứ tự trước → sau.

| Hệ | Hệ số sau | Màn 1 | Màn 2 | Màn 3 | Màn 4 |
|---|---:|---:|---:|---:|---:|
| Hỏa | 1 | 72.8 → 72.8 | 65.2 → 64.8 | 61.3 → 60.9 | 70.4 → 69.9 |
| Băng | 1.07 | 72.3 → 74.7 | 62.6 → 65.1 | 59.2 → 61.1 | 67.6 → 70.1 |
| Lôi | 0.94 | 74.3 → 72.7 | 66.6 → 62.9 | 62.4 → 60.1 | 72.3 → 69.3 |
| Thủy | 0.945 | 74.7 → 73.5 | 67.2 → 63.7 | 62.7 → 60.6 | 71.8 → 68.9 |
| Phong | 0.9 | 75.2 → 72.7 | 69.1 → 63.1 | 65.4 → 60.3 | 73.9 → 69.6 |
| Thổ | 1.065 | 72.3 → 74.8 | 62.6 → 64.7 | 59.5 → 61.1 | 67.4 → 69.6 |
| Quang | 0.98 | 73.7 → 72.8 | 66.0 → 64.3 | 61.8 → 60.8 | 71.8 → 70.4 |
| Ám | 1.09 | 72.0 → 74.8 | 62.6 → 66.4 | 59.4 → 61.6 | 67.2 → 70.6 |

## Tỉ lệ thắng theo cách mua (%)

Trung bình tám hệ. Ba cách mua giống hệt nhau ở màn 1 vì quầy chỉ mở sau boss. Dồn trượng là dành tiền cho Trượng Nhật Thực, sau đó ưu tiên Áo Vỏ Cây và Nhẫn Mầm Non. Ba cách mua đi thẳng qua các màn. Sau hai màn còn thiếu 8 xu để mua trượng. Nếu thắng lại màn đầu, có thể mua sớm hơn một màn.

| Màn | Trình độ | Không mua trước → sau | Ngẫu nhiên trước → sau | Dồn trượng trước → sau |
|---|---|---:|---:|---:|
| 1 | Yếu | 29.0 → 29.4 | 29.0 → 29.4 | 29.0 → 29.4 |
| 1 | Trung bình | 91.4 → 91.4 | 91.4 → 91.4 | 91.4 → 91.4 |
| 1 | Giỏi | 99.8 → 100.0 | 99.8 → 100.0 | 99.8 → 100.0 |
| 2 | Yếu | 22.4 → 22.6 | 28.8 → 26.9 | 22.4 → 22.6 |
| 2 | Trung bình | 71.8 → 69.9 | 78.5 → 76.6 | 71.8 → 69.9 |
| 2 | Giỏi | 96.6 → 96.6 | 98.4 → 97.8 | 96.6 → 96.6 |
| 3 | Yếu | 13.8 → 13.4 | 18.5 → 17.0 | 13.8 → 13.4 |
| 3 | Trung bình | 67.0 → 66.3 | 77.6 → 75.3 | 67.0 → 66.3 |
| 3 | Giỏi | 98.3 → 98.5 | 98.8 → 98.5 | 98.3 → 98.5 |
| 4 | Yếu | 20.1 → 18.9 | 29.8 → 27.7 | 27.5 → 28.2 |
| 4 | Trung bình | 82.0 → 82.5 | 90.8 → 88.8 | 89.1 → 88.9 |
| 4 | Giỏi | 96.8 → 96.5 | 98.8 → 98.5 | 98.0 → 98.2 |

## Thu nhập và bộ đồ mạnh nhất

Đo trực tiếp bằng cách khởi tạo màn và gọi cơ chế hạ từng quái, boss, nhận thưởng và nhặt di vật trong game. Phép đo này tách khỏi tệp lưu. Bảng ghi mức dọn sạch, không tính quái hồi sinh. Lượt đi bằng chuột của nhóm tích hợp thu được đúng bốn mức này.

| Màn | Cấp cuối | Quái | Boss | Hoàn thành | Tổng xu | Quỹ chơi lại | Bộ tăng nhiều nhất so với tay không |
|---|---:|---:|---:|---:|---:|---:|---|
| 1 | 4 | 72 | 46 | 34 | 152 | 8 | Chưa có shop |
| 2 | 6 | 72 | 60 | 46 | 178 | 10 | Bùa Mai Rùa + Hài Buồm Nâu (Phong, trung bình, +13.0 điểm) |
| 3 | 7 | 108 | 72 | 52 | 232 | 12 | Bùa Tro Hồng + Bình Lam Tinh + Bình Lam Tinh (Ám, trung bình, +17.5 điểm) |
| 4 | 8 | 108 | 88 | 64 | 260 | 15 | Bùa Mai Rùa + Bình Hồng Lộ + Bình Hồng Lộ + Bình Hồng Lộ + Bình Lam Tinh (Thủy, yếu, +19.0 điểm) |

Tổng thu 822 xu cho bốn màn, mua mỗi món một lần cần 4260 xu. Sau màn 1 có thể mua Bùa Mai Rùa và Mũ Cỏ Lau, hoặc một bình. Quỹ chơi lại được kiểm tra trên sổ thưởng của game. Sau khi tiêu hết quỹ và đọc lại dữ liệu, 100 vòng nhận lại mỗi màn đều cho 0 xu. Cả 24 món đều từ chối nếu thiếu 1 xu. Ba lần xác nhận lặp sau 1, 10 và 100 ms không trừ tiền lần hai.

## Giả định và giới hạn

- Hạt giống 731912, NumPy 2.5.5. Mỗi hệ và cách mua dùng cùng bộ lần né, nhịp giao tranh, rơi bình và pha ngày đêm cho từng mẫu. Kết quả là xác suất qua từng màn khi đã đến đó, không nhân thành xác suất hoàn thành chiến dịch.
- Mô phỏng 12 nhóm ba quái với HP, tốc độ, sát thương, cấp mở chiêu và số xu đo trong game. Ưu tiên hai điểm phòng thủ đầu, sau đó tăng sức mạnh. Thời gian tung chiêu dựa trên hồi chiêu và trung bình mốc trúng có trọng số sát thương. Bán kính quyết định số mục tiêu phụ ước tính. Khi hết mana, dùng đòn J kết hợp chiêu hồi đủ 3 mana/giây. Gọi Hồn được ước lượng theo sức mạnh và số ô đầu màn.
- Ba trình độ có độ chính xác cơ sở 61/76/88%, nhịp tung 1/1,42/1,85 chiêu mỗi giây, xác suất trúng đòn cơ sở 56/39/24%. Biến thiên kỹ năng chung tác động cả né và ngắm. Hiệu suất dùng bình máu 62/83/95%, mana 65/83/95%. Nội suy sát thương theo đêm và hai pha boss, giản lược thiêu đốt, độc, khống chế và vị trí thật của quái.
- Màn đầu dùng túi khởi điểm. Các màn sau giả định còn một bình mỗi loại trước khi tính bình mua. Phép quét thử mọi tổ hợp theo số xu dọn sạch các màn trước, giới hạn cấp, một món mỗi loại và sức chứa còn lại, gồm cả không mua. Mỗi tổ hợp được so với không mua ở cùng hệ, màn, trình độ và mẫu. Quét cả ngân sách tối đa khi thắng lại các màn trước. Không tính trang phục hoặc đổi đồ giữa chừng. Nhánh ngẫu nhiên mua tối đa hai món hợp lệ mỗi lần ghé quầy.
- Cần người chơi thử riêng khả năng né đạn ở hầm ngục, hiệu quả đóng băng và hút địch, độ dễ đọc các chiêu nhiều nhịp, cảm giác giá bình so với trang bị và các lượt bỏ qua nhiều quái. Mẫu 200 trận có độ phân giải 0,5 điểm phần trăm. Mốc 20 điểm là kết quả của mô hình và bộ mẫu trên, chưa phải bảo đảm cho mọi kiểu chơi.
