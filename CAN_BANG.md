# Cân bằng hành trình nguyên tố

Mỗi hệ có 8 chiêu riêng và 2 chiêu chung. Cấp 1 có 3 chiêu hệ, Gọi Hồn (X) và Vạn Kiếm (Y). Các cấp 2, 3, 4, 5, 7 mở thêm một chiêu hệ mỗi cấp. Bot chỉ dùng các chiêu đã mở ở đầu từng nhóm quái và khi gặp boss. Cả hai lần đo đều dùng cùng danh sách chiêu mới.

Mỗi cấu hình có 57,600 lượt mô phỏng. Mỗi ô gồm 200 lượt cùng hệ, màn, trình độ và cách mua. Độ lệch lớn nhất giữa tám hệ sau chỉnh là 5.5 điểm phần trăm. Bộ đồ có lợi nhất tăng 19.5 điểm so với không mua trong cùng tình huống.

Dữ liệu gốc nằm trong [balance_cells.csv](tools/balance_cells.csv), gồm số trận thắng và thời gian hạ boss ước lượng cho 576 ô trước và sau. Chạy lại trong thư mục game bằng **.venv\Scripts\python.exe -X utf8 tools/simulate_balance.py**. Cần NumPy và môi trường Pygame của dự án. Thêm **--quick** để chỉ chạy ba cách mua và phép đo thưởng, không ghi đè báo cáo.

## Các thay đổi đo được

Mốc trước là phương án thử nghiệm với hệ số sát thương bằng 1, chưa giới hạn sát thương lên boss, bình máu 55 xu và bình mana 52 xu. Mốc sau lấy trực tiếp từ balance_config.py với cùng hạt giống. Các điều kiện khác giữ nguyên. Bình máu và mana hiện có giá 125 và 114 xu. Boss nhận tối đa 11.5% máu mỗi giây với dự trữ ban đầu bằng một giây.

| Màn | Chênh hệ trước → sau (điểm %) | Tăng tối đa của 1 món sau | Tăng tối đa của bộ đồ trước → sau | Bộ đã quét trước → sau | Boss trước (s) | Boss sau (s) |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 20.0 → 5.5 | 0.0 | 0.0 → 0.0 | 1 → 1 | 8.29–60.45 | 11.76–63.25 |
| 2 | 12.5 → 3.0 | 9.0 | 14.5 → 11.0 | 36 → 17 | 4.97–45.84 | 8.22–48.17 |
| 3 | 14.5 → 3.0 | 13.5 | 24.5 → 17.5 | 872 → 352 | 4.33–39.66 | 8.25–41.52 |
| 4 | 19.0 → 5.0 | 10.0 | 32.0 → 19.5 | 12830 → 4264 | 3.22–26.21 | 8.25–27.36 |

Khi giữ nguyên từng bộ đồ trong toàn bộ 4,634 trường hợp sau chỉnh, chênh lệch lớn nhất giữa các hệ là 9.0 điểm phần trăm.

Độ chênh trong bảng là giá trị lớn nhất khi giữ nguyên màn, trình độ và chiến lược mua. Khoảng thời gian tính cả trường hợp giả định người chơi đánh tiếp sau khi cạn máu để phát hiện boss quá lâu.

Probe không đồ họa gọi cơ chế sát thương boss mỗi 0,1 giây với đòn bằng toàn bộ máu boss để xác nhận chặn sát thương cực đại. Bốn mốc thời gian kiểm tra lần lượt là 7.7, 7.7, 7.7, 7.7 giây. Đây không phải thời gian hạ boss trong một lượt chơi thực tế.

## Tỉ lệ thắng theo hệ (%)

Mỗi ô là trung bình có trọng số bằng nhau của ba trình độ và ba cách mua, theo thứ tự trước → sau.

| Hệ | Hệ số sau | Màn 1 | Màn 2 | Màn 3 | Màn 4 |
|---|---:|---:|---:|---:|---:|
| Hỏa | 0.93 | 78.0 → 75.8 | 65.1 → 62.1 | 61.2 → 58.6 | 69.3 → 65.8 |
| Băng | 0.86 | 79.2 → 75.5 | 67.7 → 61.8 | 63.6 → 58.3 | 71.8 → 65.8 |
| Lôi | 0.8 | 79.2 → 74.7 | 69.8 → 61.7 | 65.8 → 57.9 | 74.8 → 66.7 |
| Thủy | 0.94 | 75.7 → 75.0 | 63.9 → 61.8 | 60.8 → 58.3 | 68.2 → 65.3 |
| Phong | 0.8 | 83.3 → 76.7 | 70.9 → 61.7 | 65.1 → 57.4 | 73.4 → 65.1 |
| Thổ | 0.89 | 77.2 → 75.5 | 66.3 → 61.8 | 62.1 → 58.4 | 71.4 → 66.8 |
| Quang | 0.96 | 75.0 → 74.3 | 62.6 → 61.6 | 59.8 → 57.9 | 69.1 → 66.8 |
| Ám | 1.03 | 75.3 → 76.2 | 62.7 → 63.2 | 58.7 → 58.9 | 64.5 → 64.7 |

## Tỉ lệ thắng theo cách mua (%)

Trung bình tám hệ. Ba cách mua giống hệt nhau ở màn 1 vì quầy chỉ mở sau boss. Dồn trượng là dành tiền cho Trượng Nhật Thực, sau đó ưu tiên Áo Vỏ Cây và Nhẫn Mầm Non. Ba cách mua đi thẳng qua các màn. Sau hai màn còn thiếu 8 xu để mua trượng. Nếu thắng lại màn đầu, có thể mua sớm hơn một màn.

| Màn | Trình độ | Không mua trước → sau | Ngẫu nhiên trước → sau | Dồn trượng trước → sau |
|---|---|---:|---:|---:|
| 1 | Yếu | 39.2 → 33.7 | 39.2 → 33.7 | 39.2 → 33.7 |
| 1 | Trung bình | 94.4 → 92.7 | 94.4 → 92.7 | 94.4 → 92.7 |
| 1 | Giỏi | 100.0 → 100.0 | 100.0 → 100.0 | 100.0 → 100.0 |
| 2 | Yếu | 24.0 → 18.8 | 30.7 → 24.2 | 24.0 → 18.8 |
| 2 | Trung bình | 72.6 → 68.4 | 79.7 → 72.8 | 72.6 → 68.4 |
| 2 | Giỏi | 96.6 → 94.7 | 98.6 → 96.6 | 96.6 → 94.7 |
| 3 | Yếu | 14.4 → 10.5 | 19.8 → 14.2 | 14.4 → 10.5 |
| 3 | Trung bình | 68.4 → 62.1 | 78.2 → 70.5 | 68.4 → 62.1 |
| 3 | Giỏi | 98.4 → 98.0 | 98.8 → 98.3 | 98.4 → 98.0 |
| 4 | Yếu | 20.8 → 15.2 | 31.1 → 21.1 | 27.9 → 21.8 |
| 4 | Trung bình | 81.2 → 74.1 | 90.2 → 84.1 | 88.3 → 85.2 |
| 4 | Giỏi | 96.7 → 96.1 | 98.7 → 98.2 | 97.8 → 97.0 |

## Thu nhập và bộ đồ mạnh nhất

Đo trực tiếp bằng cách khởi tạo màn và gọi cơ chế hạ từng quái, boss, nhận thưởng và nhặt di vật trong game. Phép đo này tách khỏi tệp lưu. Bảng ghi mức dọn sạch, không tính quái hồi sinh.

| Màn | Cấp cuối | Quái | Boss | Hoàn thành | Tổng xu | Quỹ chơi lại | Bộ tăng nhiều nhất so với tay không |
|---|---:|---:|---:|---:|---:|---:|---|
| 1 | 4 | 72 | 46 | 34 | 152 | 8 | Chưa có shop |
| 2 | 6 | 72 | 60 | 46 | 178 | 10 | Bùa Mai Rùa + Hài Buồm Nâu (Ám, trung bình, +11.0 điểm) |
| 3 | 7 | 108 | 72 | 52 | 232 | 12 | Bùa Tro Hồng + Áo Vỏ Cây + Bình Hồng Lộ (Thủy, trung bình, +17.5 điểm) |
| 4 | 8 | 108 | 88 | 64 | 260 | 15 | Bùa Mai Rùa + Bình Hồng Lộ + Bình Hồng Lộ + Bình Hồng Lộ + Bình Lam Tinh (Ám, trung bình, +19.5 điểm) |

Tổng thu 822 xu cho bốn màn, mua mỗi món một lần cần 4260 xu. Sau màn 1 có thể mua Bùa Mai Rùa và Mũ Cỏ Lau, hoặc một bình. Quỹ chơi lại được kiểm tra trên sổ thưởng của game. Sau khi tiêu hết quỹ và đọc lại dữ liệu, 100 vòng nhận lại mỗi màn đều cho 0 xu. Cả 24 món đều từ chối nếu thiếu 1 xu. Ba lần xác nhận lặp sau 1, 10 và 100 ms không trừ tiền lần hai.

## Giả định và giới hạn

- Hạt giống 731912, NumPy 2.5.5. Mỗi hệ và cách mua dùng cùng bộ lần né, nhịp giao tranh, rơi bình và pha ngày đêm cho từng mẫu. Kết quả là xác suất qua từng màn khi đã đến đó, không nhân thành xác suất hoàn thành chiến dịch.
- Mô phỏng 12 nhóm ba quái với HP, tốc độ, sát thương, cấp mở chiêu và số xu đo trong game. Ưu tiên hai điểm phòng thủ đầu, sau đó tăng sức mạnh. Thời gian tung chiêu dựa trên hồi chiêu và trung bình mốc trúng có trọng số sát thương. Khi hết mana, dùng đòn J xen kẽ chiêu nhờ hồi 3 mana/giây.
- Gọi Hồn chỉ góp sát thương sau khi thu 3 hồn đầu tiên. Sức mạnh và số ô đầu màn quyết định sát thương ước tính. Vạn Kiếm có 8 nhịp, tốn 34 mana, hồi sau 6 giây. Hệ số nguyên tố và sách chỉ tăng sát thương chiêu riêng.
- Mỗi nhóm đứng thẳng hàng, quái đầu cách 80 px, khoảng cách giữa hai quái kế tiếp phân bố đều từ 15 đến 100 px. Bot tính số mục tiêu trúng từng nhịp theo độ lệch tâm, bán kính chiêu và tầm đánh 190 px. Với boss đứng yên, tâm lệch dọc 1 px và bán kính trúng tăng 12 px. Nhịp nào vượt ra ngoài vùng trúng không đóng góp sát thương. Mô hình dùng tỉ trọng sát thương từng nhịp và bỏ qua sai số làm tròn giữa các nhịp.
- Ba trình độ có độ chính xác cơ sở 61/76/88%, nhịp tung 1/1,42/1,85 chiêu mỗi giây, xác suất trúng đòn cơ sở 56/39/24%. Biến thiên kỹ năng chung tác động cả né và ngắm. Hiệu suất dùng bình máu 62/83/95%, mana 65/83/95%. Nội suy sát thương theo đêm và hai pha boss, giản lược thiêu đốt, độc, khống chế và vị trí thật của quái.
- Màn đầu dùng túi khởi điểm. Các màn sau giả định còn một bình mỗi loại trước khi tính bình mua. Phép quét thử mọi tổ hợp theo số xu dọn sạch các màn trước, giới hạn cấp, một món mỗi loại và sức chứa còn lại, gồm cả không mua. Mỗi tổ hợp được so với không mua ở cùng hệ, màn, trình độ và mẫu. Quét cả ngân sách tối đa khi thắng lại các màn trước. Không tính trang phục hoặc đổi đồ giữa chừng. Nhánh ngẫu nhiên mua tối đa hai món hợp lệ mỗi lần ghé quầy.
- Cần người chơi thử riêng khả năng né đạn ở hầm ngục, hiệu quả đóng băng và hút địch, độ dễ đọc các chiêu nhiều nhịp, cảm giác giá bình so với trang bị và các lượt bỏ qua nhiều quái. Mẫu 200 trận có độ phân giải 0,5 điểm phần trăm. Mốc 20 điểm là kết quả của mô hình và bộ mẫu trên, chưa phải bảo đảm cho mọi kiểu chơi.
