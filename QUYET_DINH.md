# Quyết định triển khai

- Thư mục chứa main.py là gốc dự án. Ban đầu chưa có Git nên đã lưu mốc cục bộ trên main và tạo nhánh finish/playable-campaign. Bỏ qua môi trường Python, bộ nhớ đệm, bản lưu cá nhân và các ảnh kiểm tra cũ. Không đẩy lên mạng.
- Giữ chiến dịch Pygame và bộ chiêu chính. Phòng tập dùng tám hệ trong room_book, giữ nguyên thời gian, sát thương và vùng trúng. Tệp ZIP và thiết kế nằm ở D:/download, chỉ đọc. Chọn các sheet chứa đủ tám khung, tránh nhân đôi dung lượng bằng các ảnh lẻ trùng khớp. Không chạy mã trong ZIP.
- Không phụ thuộc mạng. Chạy game tự động với màn hình và âm thanh giả lập, tách đường dẫn lưu khỏi save.json. Chỉ kiểm tra webcam bằng dữ liệu mô phỏng.
