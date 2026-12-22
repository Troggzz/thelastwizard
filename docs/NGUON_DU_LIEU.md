# Nguồn dữ liệu phòng thử · 14/12/2026

[Mục lục tài liệu](README.md)

| Nguồn | Nội dung và đơn vị đếm | Điều kiện sử dụng |
|---|---|---|
| gesture-kit/gesture_kit/lab_poses.py, lab_actions.py, lab_objects.py, lab_pairs.py | 53 đoạn minh họa tổng hợp, mỗi khung có 21 điểm mỗi tay. Theo nhóm lần lượt 18, 14, 9, 12 | Tự dựng trong dự án. Không có bộ dữ liệu bên ngoài hoặc giấy phép riêng cho mẫu |
| paths_lab.py, shapes_lab.py, strokes.py | 59 thẻ có quỹ đạo tuần tự, mỗi thẻ 65 điểm. 26 chữ, 10 số, 23 hình. Dùng lại O, Z, V, W và ∧. O và 0 dùng chung đường mẫu ở hai chế độ | Hình học do dự án tạo bằng mã, không lấy từ ảnh |
| web/src/game/rune_library.js của bản web trong E:/CodeGame/the-last-wizard | 30 mã nét và 38 quy tắc gồm 26 cặp và 12 bộ ba. Đối chiếu danh sách và thứ tự, không nhập mẫu người dùng | Tham chiếu nội bộ cùng dự án, không gán giấy phép bên ngoài |
| sequence_lab.py và mixed_lab.py | 38 quy tắc cũ, 5 cặp mới và 3 chuỗi hỗn hợp. Không tính các bước thành mẫu mới | Khai báo nội bộ |
| Mẫu webcam cài sẵn hoặc nhập từ kho ngoài | 0 | Chưa dùng tập dữ liệu bên ngoài. Người dùng giữ mẫu tự thu trên máy, chỉ chia sẻ khi có quyền |

Tổng cộng 158 thẻ, gồm 53 thẻ tay, 59 thẻ nét và 46 chuỗi. Các lần phát lại tổng hợp dùng kiểm tra chức năng, không phải phép đo người thật. Mỗi thẻ có nguồn kiểm chứng riêng trong bảng Tổng hợp và CSV. JSON trao đổi theo gesture-kit.samples.v1 lưu các khung theo thời gian, tín hiệu mắt ba trạng thái và tùy chọn đường vẽ. Không thu ảnh, video, mốc mặt hay tên người dùng.

## Thành phần chạy webcam

MediaPipe trên máy ghi Apache 2.0 trong METADATA của gói Python. Hai tệp dưới đây là mô hình chạy cục bộ có sẵn, đóng góp 0 mẫu cử chỉ. Không suy giấy phép trọng số từ giấy phép mã nguồn. Chưa xác minh được điều khoản phân phối lại cho hai tệp trọng số, không đưa thêm tệp mô hình vào commit phòng thử.

| Tệp cục bộ | SHA-256 |
|---|---|
| assets/hand_landmarker.task | FBC2A30080C3C557093B5DDFC334698132EB341044CCEE322CCF8BCF3607CDE1 |
| assets/face_landmarker.task | 64184E229B263107BC2B804C6625DB1341FF2BB731874B0BCC2FE6544E0BC9FF |
