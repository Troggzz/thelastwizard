# Pháp Sư Cuối Cùng · Bản chơi xuyên bốn màn

Bấm đúp [CHAY_GAME.bat](CHAY_GAME.bat). Chọn **Bắt đầu chơi → Chơi mới** để xem mở đầu hoặc **Tiếp tục** để dùng bản lưu. Trong PowerShell tại thư mục chứa main.py, có thể chạy `.venv\Scripts\python.exe main.py`. Để dùng camera, bật **G** hoặc mở [CHAY_GAME_CU_CHI.bat](CHAY_GAME_CU_CHI.bat).

## Chiến dịch

- Đã kiểm tra từ menu qua ký ức, giới thiệu Elandor, bốn màn, bốn trùm và bốn thương nhân trước cổng đến cảnh kết, chiến thắng, xem lại và chơi mới. Mỗi đoạn mở đầu và kết kéo dài 2,5 giây. Nhấn phím để bỏ qua mở đầu, Enter để qua từng lời thoại trong trận, Enter hoặc Esc để qua cảnh kết. Tại màn thắng, R xem lại, Enter về menu.
- Dùng A/D để đi, Space để nhảy, Shift để lướt và J để đánh trượng. Các phím Q E R T Y C X B N dùng bộ chiêu chiến dịch. Gọi Hồn cần hạ ba quái. Bấm F ở gần thương nhân, chọn ô bằng 1–4, Esc đóng quầy. Bấm F5 để lưu hoặc Esc rồi Q để lưu và về menu.
- Chu kỳ ngày đêm kéo dài 180 giây chơi. Đêm sâu tăng tối đa 25% sát thương và 15% tốc độ đuổi của quái thường. Độ tối, sức mạnh và đồng hồ thay đổi cùng nhau. Lưu và tải giữ được thời gian.
- Nhạc thay đổi theo menu, hành trình và trận trùm. Dùng thanh âm lượng ở menu hoặc khi tạm dừng, phím +/− hoặc M. Mức âm lượng dùng chung cho cả phiên. Xem [cấu hình](audio_config.py) và [nguồn âm](credits.txt). Một số hiệu ứng dùng chung mẫu âm. Ba bản nhạc nền và tiếng giao diện được tạo tại máy.

## Duyệt chiêu

Nhấn **P** ở menu. Chọn hệ bằng chuột hoặc phím ngoặc vuông, Tab để đổi trang, 1–9 để thử. Tất cả 265 chiêu trong 30 trang đều miễn mana, không hồi chiêu. Chọn **O** để đổi một hoặc bốn bia, **F** để bật di chuyển và phản công. **Backspace** dọn sân và đồng minh. **Esc** trở về menu, giữ tiến trình thật.

Để soi chiêu 03, chọn Hỏa, nhấn **3**, **V**, **L**, rồi **K** hai lần để xem tám hệ ở tốc độ ¼. Nhấn **P** để dừng, dấu chấm tiến từng khung, **I** bật vùng va chạm. Mốc vàng là nhịp gây sát thương. Về sân bằng **V**. Khi so sánh, chỉ hệ đang chọn phát tiếng và tác động lên bia.

- [Ảnh động tám chiêu](review/pack136.gif) · [Đối chiếu riêng chiêu 03](review/pilot03.gif) · [Ảnh phòng tập](review/lab_cast.png) · [Chế độ so sánh](review/lab_compare.png)
- [Sổ tay 216 chiêu nguyên tố](THU_VIEN_NGUYEN_TO.md) · [49 chiêu phòng Chung](DANH_SACH_VFX_CHIEU.md) · [Từng tệp và điểm căn hình](VFX_DOI_CHIEU.md)
- Đã chạy thử riêng 03 trên tám hệ trước khi mở rộng. Đối chiếu 136 tên và 1.088 ô ảnh trong ZIP. Toàn bộ 136 ảnh hợp lệ, không có chiêu nào trong gói phải dùng hình cũ. Ảnh gốc ở assets/vfx/elemental. Các mã ngoài ZIP dùng hiệu ứng có sẵn. Đòn kết dùng phản ứng theo hệ khi trúng. Giữ hitbox và sát thương. Bộ chiêu chiến dịch được giữ riêng để bạn duyệt trước khi thay.

## Bằng chứng chạy thử

| Kiểm tra | Kết quả |
|---|---|
| Chiến dịch qua tools/play_campaign.py | Bốn cổng ở giây 68,0 · 117,1 · 179,6 · 230,3. Thắng sau 239,1 giây mô phỏng, cấp 8, hạ 143 quái. Đã đi qua ban đêm, xem lại kết, tải bản thắng và bắt đầu lượt mới. |
| Thử chiêu trên bốn bia | 265/265 chiêu gây sát thương, có mốc trúng, có tiếng chiêu trên bộ trộn và vẽ được lúc trúng đầu tiên. |
| Kiểm thử tự động | 89/89 qua. Đã kiểm tra mốc trúng, giới hạn tầm, lưu/tải, điều khiển, cử chỉ mô phỏng, nhạc, hình và phòng tập. |
| Biên dịch | 90 tệp Python của dự án biên dịch thành công. Dự án chạy bằng Python và Pygame, chưa có quy trình đóng gói EXE. |

Có thể chạy lại bằng `.venv\Scripts\python.exe tools\play_campaign.py` và `.venv\Scripts\python.exe -m unittest discover -s tests`. Công cụ kiểm ảnh là `tools/import_vfx_136.py --active all`. Tạo lại ảnh duyệt bằng `tools/capture_pack_136.py`, thêm `--pilot` để chỉ xem 03.

Một lần chạy thử ban đầu đã ghi vào save.json. Tệp được phục hồi đúng từng byte, đối chiếu bằng SHA-256 `E1D5CA1F194EA1ADF2D87AB153FD68C28FD650842CE1688D31CD23C6A974F18E`. Các lượt kiểm chứng sau dùng đường dẫn lưu riêng.

## Phần cần xem trên máy thật

- Đã thử bằng màn hình và bộ trộn âm thanh mô phỏng. Cần nghe trên loa để duyệt âm lượng tương đối giữa nhạc, đòn đánh và tiếng chiêu. Cần dùng camera thật để đánh giá độ trễ điều khiển hai tay trong ánh sáng phòng.
- Quét cả môi trường Python phát hiện ký tự sai cú pháp trong tệp kiểm thử đi kèm thư viện MediaPipe, text_embedder_test.py. Thư viện vẫn nạp được. Không chỉnh tệp của thư viện.
- Bản chạy thử tự động kiểm chứng đường đi và chức năng. Độ khó khi chơi bằng tay và độ mạnh hình ảnh từng chiêu vẫn cần bạn duyệt.

Mã đã lưu cục bộ trên nhánh **finish/playable-campaign**. Xem thêm [quyết định](QUYET_DINH.md), [tiến độ](TIEN_DO.md) và [hướng dẫn](README.md).
