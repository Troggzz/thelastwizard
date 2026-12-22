# PHÁP SƯ CUỐI CÙNG · Hành trình tám nguyên tố

**Webcam trong game chỉ nhận tay phải.** Giữ riêng trỏ phải để vẽ, rồi bấm `F` hoặc nắm tay phải để chốt. Khi không vẽ, `F` vẫn tương tác với NPC/cổng. Giơ riêng ngón cái, giữa, áp út hoặc út để gọi chiêu; bình máu dùng phím `1`. Các thế tay gọi chiêu có thể đổi hoặc tắt trong `F6 → Thế tay`; `F6 → Nét vẽ` liệt kê nét đơn giản trước. Di chuyển, nhảy và tương tác vẫn dùng bàn phím. `G` bật/tắt camera, `P` tại menu vào Phòng tập, `H` ẩn/hiện hướng dẫn (ô camera vẫn hiện). Xem [bảng điều khiển và lệnh chạy](BANGIAO.md). `--solo` mở chế độ thử nghiệm cũ, không phải chế độ mặc định.

[Chạy game](CHAY_GAME.bat) · [Thư viện 232 chiêu nguyên tố](THU_VIEN_NGUYEN_TO.md) · [Phiếu chọn cử chỉ cho lần gán sau](CHON_CU_CHI.md)

**F2** mở Kho chiêu lưu trữ, gồm 16 chiêu riêng 28–29 để xem lại. Chọn hệ ở đầu mỗi màn; cấp, xu và đồ vẫn dùng chung. Bộ 10 ô gồm 3 chiêu hệ mở sẵn, **X · Gọi Hồn**, **Y · Vạn Kiếm**, rồi 5 chiêu hệ mở ở cấp 2, 3, 4, 5 và 7. **V** so sánh cùng chiêu hệ giữa tám nguyên tố.

[Mở phòng thử 158 cử chỉ](PHONG_THU_CU_CHI.bat) · [Hướng dẫn 8 nhóm và chấm webcam](gesture-kit/README.md) · [Nguồn dữ liệu](docs/NGUON_DU_LIEU.md) · [Mục lục tài liệu](docs/README.md)

[Gesture Kit độc lập · Cài đặt, demo webcam, giả lập và thêm cử chỉ](gesture-kit/README.md)

[Tài liệu âm thanh các chiêu chung: mô tả, mốc thời gian và thời lượng](docs/AM_THAN_CHIEU_THUC.md).
[Sổ tay VFX phòng Chung, pha hoạt ảnh, thời điểm trúng và từ khóa tiếng Anh](DANH_SACH_VFX_CHIEU.md).

### Tên tiếng Anh và từ khóa tìm âm thanh, VFX trong phòng Chung

Đây là tên mô tả để tìm tư liệu, không phải tên gói âm thanh đã tải:

| Phím | Tên chiêu tiếng Anh | Từ khóa tìm VFX / âm thanh |
|---|---|---|
| Q | Chain Lightning | lightning strike, electric arc, thunder impact |
| E | Fireball | fireball charge, flame projectile, fire explosion |
| R | Void Nova | void eruption, dark nova, arcane explosion |
| T | Gravity Well / Black Hole Implosion | black hole suction, gravity charge, vortex pull, implosion impact |
| Y | Thousand Swords / Sword Rain / Spectral Blade Barrage | spectral sword summon, blade launch whoosh, sword impact, blade barrage |
| C | Meteor Strike | meteor charge rumble, meteor falling whoosh, meteor impact explosion |
| Shift + hướng / cần kéo hết | Arcane Dash | magic dash, speed trail, dash burst |

Chiêu hút địch tách tiếng tích tụ (charge), hút (suction) và co nổ (implosion). Kiếm tách triệu hồi (summon), lao kiếm (launch/whoosh) và đâm trúng (hit/impact); mốc phát tiếng đâm và va chạm thiên thạch bám theo cùng đồng hồ với sát thương.


## Chạy game
Bấm đúp **CHAY_GAME.bat** để dùng môi trường Python sẵn có. Xem [báo cáo chạy thử](BAO_CAO_SANG.md). Có thể kéo thanh âm lượng ở menu và khi tạm dừng, dùng **− / +** để chỉnh hoặc **M** để tắt và bật tiếng.

Nếu cần tự cài môi trường mới, làm theo các bước sau.

1. Cài Python 3.10 trở lên.
2. Mở thư mục bằng VS Code.
3. Mở Terminal và chạy:
   ```bash
   python -m pip install -r requirements.txt
   python main.py
   ```
   Hoặc bấm đúp `CHAY_GAME_CU_CHI.bat` để tự cài thư viện và bật sẵn webcam.

## Hành trình nguyên tố

Chọn **Bắt đầu → Chơi mới**. Sau truyện mở màn và mỗi đoạn nối chương, dùng **← / →** hoặc nhấp thẻ để xem tám hệ. Màn chọn liệt kê điểm mạnh/yếu và cả chiêu khóa cùng cấp mở. **P** vào phòng tập với bộ 10 ô của hệ, kể cả chiêu khóa. **Enter** chốt hệ. Đầu mỗi màn có thể đổi hệ; cấp, xu và đồ đã mua theo nhân vật.

Khi xem truyện, bấm một phím bất kỳ ngoài Esc, nhấp chuột hoặc giơ ngón trỏ để sang một trang. Giữ **Esc một giây** để bỏ qua. Nếu không thao tác, truyện tự chạy.

Bắt đầu với 0 xu. Diệt quái, hạ trùm và hoàn tất màn để nhận xu. Gặp thương nhân trước cổng, bấm **F** hoặc nhấp vào NPC. Chọn nhóm hàng hoặc dùng **← / →**, rồi **Enter** để mua hoặc trang bị. **Esc** rời quầy. Có 24 món, tối đa tám bình mỗi loại và một bùa tạm cho màn kế. Trang bị cùng loại thay thế nhau. Xem [kết quả cân bằng](CAN_BANG.md).

## Điều khiển
- A / D hoặc phím mũi tên: di chuyển
- Space / Up: nhảy
- Nhấn Shift để lướt 110 px trong 0,24 giây. Với tay, nắm ở nửa trái, kéo hết cần ngang và giữ 0,18 giây để dịch chuyển tức thời 110 px. Đưa cần về dưới 75% trước lần tiếp theo. Hai cách dùng chung hồi chiêu 0,85 giây, bảo vệ 0,30 giây và miễn mana.
- J: đánh thường bằng trượng (không tốn mana)
- Chiêu chiến dịch dùng **Q, E, R, X (Gọi Hồn), Y (Vạn Kiếm), T, C, B, N, Z**. T, C, B, N, Z lần lượt mở ở cấp 2, 3, 4, 5, 7. Trong phòng tập, bấm 1–0 để thử nhanh ô tương ứng.
- 1 trong chiến dịch dùng bình HP
- 2 trong chiến dịch dùng bình MP
- U: nâng cấp
- F5: lưu
- Esc: tạm dừng
- F11: toàn màn hình
- G: bật/tắt điều khiển cử chỉ tay (webcam)
- H Ẩn hoặc hiện khung camera trong trận và phòng tập. Cử chỉ vẫn hoạt động khi ẩn khung.
- P ở menu mở [phòng tập VFX](#phòng-tập-vfx). Dùng [ hoặc ] để đổi phòng. Tab mở/đóng Dự bị của hệ; F2 chuyển qua các trang Kho chiêu cũ. Bấm 1–0 để thử ô, rê chuột để đọc mô tả.

## Điều khiển bằng cử chỉ tay (webcam)
Bật bằng phím **G** (trong menu, khi chơi hoặc khi tạm dừng), hoặc chạy `python main.py --gesture`.
Dùng **tay ở nửa trái ảnh webcam** để di chuyển/tương tác, **tay ở nửa phải** để ra phép. Vai tay cố định theo nửa ảnh gương, không dựa vào nhãn tay trái/phải của MediaPipe.

- Tay điều khiển: nắm tay để đặt tâm cần; dịch cổ tay trái/phải để đi, về tâm để đứng, nâng lên để nhảy (hạ về tâm trước lần nhảy tiếp). Mất tay thì dừng; đưa tay lại để đặt tâm mới.
- Đến gần NPC trước cổng sau boss: giữ **1 ngón trỏ khoảng 0,7 giây** để mở shop (hoặc F).
- Trong menu, màn chọn hệ và quầy, nắm tay để nghỉ. Lướt ngang một lần để chuyển một mục rồi đưa tay về giữa. Giơ trỏ để chọn, hạ ngón rồi giơ lại trong ba giây để xác nhận. Lướt đi để hủy lựa chọn. Xòe bàn tay liên tục một giây để quay lại. Vòng tròn báo thời gian giữ.
- M: bật/tắt tiếng. Âm Kenney CC0 và giấy phép nằm trong `assets/audio/`.

### Chiến dịch và hình ảnh

Khi chọn **Chơi mới**, bạn sẽ thấy ba ký ức và phần giới thiệu Elandor. Mỗi cảnh dài **2,5 giây**, tổng cộng 10 giây. Giữ **Esc** một giây để bỏ qua. Trong [bốn màn](docs/COT_TRUYEN.md), suy nghĩ và lời thoại hiện trên đầu nhân vật lúc vào vùng, giữa đường, khi gặp trùm và sau trận. Thương nhân chờ trước cổng, có thể đi tiếp mà không mua đồ.

Một [vòng ngày đêm](review/environment-depth.png) dài **180 giây chơi**, bắt đầu lúc 06:00. Từ 18:00, quái thường mạnh dần theo độ tối. Từ 20:24 đến 03:36, sát thương tăng 25% và tốc độ đuổi tăng 15%. Sau đó mức tăng giảm dần về 0 lúc 06:00. Cạnh đồng hồ có năm vạch báo mức tăng. Đồng hồ dừng trong phần mở đầu, khi mở quầy hoặc tạm dừng và được lưu cùng tiến trình. Phòng tập giữ ánh trăng cố định. Sau cổng thứ tư, [ba cảnh kết](review/campaign-finale.png) kéo dài 2,5 giây mỗi cảnh, tổng cộng 7,5 giây. Giữ **Esc** một giây để bỏ qua và **R** ở màn hình chiến thắng để xem lại.

Mỗi màn có 36 quái với [ba tạo hình khác nhau](review/area-enemy-lineup.png). Xem [chuyển động của quái cả bốn màn](review/monsters-four.gif).

| Màn | Quái thường |
|---|---|
| Rừng Tinh Linh | Quái cây, slime sét, nấm đỏ |
| Hầm Ngục Vọng Âm | Bộ xương, dơi, pháp sư |
| Vương Quốc Băng Giá | Bộ xương băng, slime băng, kỵ sĩ băng |
| Pháo Đài Ma Vương | Kỵ sĩ bóng tối, bộ xương lửa, slime lửa |

Quái cây, slime, bộ xương và hiệp sĩ dùng khung hình tham khảo từ bản `the-last-wizard`. Dơi giữ hình hiện có.

### Tầm đánh và cách né

Trong chiến dịch, phép của Elandor có tầm ngang tối đa **190 px** tính từ tâm nhân vật lúc niệm. Di chuyển sau khi tung chiêu không kéo dài tầm sét lan, lực hút hay sát thương vùng. Hồn đồng minh chọn mục tiêu trong vòng 190 px quanh Elandor. Tâm Vạn Kiếm cách tối đa 122 px, Thiên Thạch 100 px và Lôi Long 125 px. Khi trùm ở gần hơn phía trước, tâm chiêu dừng tại trùm.

Trùm có tầm ngang **210 px** từ vị trí ra đòn. Hãy rời [vùng cảnh báo màu cam](review/boss-hazards.png) trước khi thanh dưới chân đầy. Vùng đã khóa sẽ đứng yên khi bạn né. Đạn lửa và độc nổ khi chạm người. Sau khi trúng đòn, bạn được miễn sát thương 0,72 giây. Hai cung xanh lam quanh người thu ngắn theo thời gian bảo vệ còn lại.

Hiệu ứng bổ sung vòng ra chiêu, vệt va chạm, số sát thương, dừng hình ngắn và rung nhẹ, cùng tiếng ra chiêu/đánh trúng/mua đồ. Ảnh kiểm tra ở `review/`. Kiểm tra tự động bằng `.venv\Scripts\python.exe -m unittest discover -s tests -v`; tái tạo ảnh kiểm tra bằng `.venv\Scripts\python.exe tools/capture_review.py`. Webcam tay thật và chất lượng âm qua loa/tai nghe cần người chơi thử.

### Sáu động tác dùng trong mọi phòng và chiến dịch

Chạy CHAY_GAME_CU_CHI.bat. Nhấn P ở menu để vào phòng tập, H để ẩn hoặc hiện hướng dẫn. Giữ thế đầu khoảng 0,25 giây ở nửa phải ảnh gương, hoàn thành trong 1,5 giây. Sau mỗi phép, hạ tay khỏi khung ít nhất 0,25 giây.

| Động tác | Phép | MP | Hồi (giây) | Kiểm chứng |
|---|---|---|---|---|
| Xòe rồi nắm | Trọng lực | 29 | 5.5 | Test giả lập |
| Nắm rồi xòe | Cầu lửa | 24 | 1.7 | Test giả lập |
| Tay súng nhấc lên | Thương sét | 12 | 1.5 | Test giả lập |
| Xòe đẩy tới | Gió | 16 | 2.6 | Test giả lập |
| Vẫy ngang qua lại | Mưa kiếm | 34 | 6.0 | Test giả lập |
| Giơ ngón cái | Hồi máu | 20 | 5 | Test giả lập |

Đẩy lòng bàn tay về phía webcam. Vẫy ngang cần đổi chiều. Tay súng duỗi trỏ và mở cái rồi nhấc cổ tay. Giữ ngón cái hướng lên ít nhất 0,42 giây. Hồi máu cộng tối đa 35 HP, không dùng bình. Phòng tập miễn MP và hồi chiêu. Chiến dịch từ chối hồi khi đầy máu.

Thứ tự ưu tiên từ cao xuống thấp

1. Menu, truyện, quầy và tạm dừng khóa phép và di chuyển.
2. Xòe trái và trỏ phải để vẽ. Chốt bằng cách nhắm cả hai mắt 0,4 giây hoặc giơ ngón cái trái 0,15 giây. Nắm tay trái trong khi vẽ chỉ tạm giữ nét.
3. Nắm trái để đi hoặc giữ trỏ trái để tương tác. Hạ tay trái trước khi thử phép.
4. Nửa phải nhận động tác. Các phím tắt cũ vẫn theo hệ và trang đang chọn. Hai ngón gọi hồn, trỏ và út dùng bình mana.

Khung camera nằm dưới thông tin màn chơi ở góc trên phải. Vòng sáng nhẹ bám lòng bàn tay và đầu nét vẽ. Nhấn F7 hoặc vào Esc → Hiệu ứng tay để chọn Tắt, Nhẹ (mặc định), Vừa hay Rõ. Mức đã chọn được lưu trong settings.json. Tắt vòng sáng vẫn thấy cần và nét vẽ. Nét tự xóa khi chốt hoặc hủy. Xem [cách dùng cử chỉ](BANG_CU_CHI.md) hoặc [ảnh trong trận](review/hud/compact-camera.png). Hand Landmarker cung cấp 21 mốc, game tự suy tư thế. Xem [khai báo](hand_actions.py). Không lưu ảnh webcam.

### Cài đặt
```bash
python -m pip install -r requirements.txt
```
- Lần đầu bật cử chỉ, game tự tải mô hình bàn tay của Google (~8 MB) vào `assets/hand_landmarker.task`. Nếu mạng chặn, tải thủ công file này từ
  `https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task`
  rồi chép vào thư mục `assets`.
- Chọn webcam khác: `python main.py --gesture --cam 1`.
- Nếu `pip install mediapipe` báo không có bản phù hợp, hãy nâng cấp pip (`python -m pip install -U pip`) hoặc dùng Python 3.10–3.12. Các bản MediaPipe cũ chưa có gói cho Python 3.13.
- Thiếu thư viện hoặc không có webcam thì game vẫn chơi bình thường bằng bàn phím.

### Mẹo để nhận diện chính xác
- Ngồi trước nền sáng, đủ ánh sáng, bàn tay cách webcam khoảng 40–70 cm và nằm trọn trong khung.
- Quay lòng bàn tay hoặc mu bàn tay về phía camera đều được; giữ cổ tay hướng lên trên.
- Muốn đổi cử chỉ, đổi dứt khoát rồi giữ yên một chút.

## Cập nhật trong bản này
- **Rừng Tinh Linh:** rừng cổ thụ, tán cây phát sáng, dây leo và nấm ma thuật.
- **Hầm Ngục Vọng Âm:** tường đá cổ, hành lang vòm, xích treo và đuốc; quái xương có thể bắn đạn xương từ xa.
- **Vương Quốc Băng Giá:** núi tuyết, cung điện băng và tinh thể băng.
- **Pháo Đài Ma Vương:** thành trì đen, tháp nhọn, dung nham và tàn lửa.
- Có sảnh chuẩn bị trước khi vào game: xem pháp sư, cấp độ, tinh thạch, khu vực/boss hiện tại; chọn bắt đầu mới hoặc tiếp tục tiến trình đã lưu bằng bàn phím hay chuột.
- Màn hình chính có nút bắt đầu để chọn game mới/tiếp tục và cửa hàng dùng vàng mua, trang bị skin; skin và số vàng được lưu riêng mà không tự bật lựa chọn tiếp tục nếu chưa có tiến trình game.
- Trong phòng Chung, hoạt ảnh phép được phân biệt rõ: Q là tia sét xanh ngoằn ngoèo và các tia lan; E có đạn lửa và vụ nổ khi trúng mục tiêu; R tạo hố xoáy tím đậm với các quỹ đạo năng lượng. Các chiêu mới có giai đoạn chuẩn bị, ra đòn và tan biến; sát thương xảy ra ở thời điểm va chạm, với vùng tác dụng theo vị trí đã chọn khi tung chiêu.
- Cốt truyện diễn ra tại Aetheria: Elandor, học trò cuối cùng của Hội Pháp Sư Cổ Đại, thu thập bốn mảnh phong ấn để khôi phục Trái Tim Nguyên Sơ và ngăn Ma Vương Varkhan. Mỗi màn có thêm manh mối trên đường, cao trào riêng khi chạm trán trùm, lời sau trận và hội thoại ở cổng.
- Khi qua ba cổng đầu, xem bốn cảnh truyện nối màn; mỗi cảnh 2,5 giây. Enter, Space và chuột chuyển từng cảnh. Chọn **T → 2/3/4 → Enter** từ menu để thử nhanh màn II–IV cùng phần truyện đến màn đó. Cảnh đang xem được lưu cùng checkpoint.
- Ba mạch truyện nối tiếp nhau: tiếng gõ dưới rễ dẫn vào hầm, khăn đỏ và ngọn đèn dẫn qua đèo, chìa khóa lớp học hé lộ Varkhan là học trò của người thầy. Lựa chọn của Varkhan làm màn cuối xung đột với lời thề bảo vệ ngôi làng.
- Mỗi map có một nhiệm vụ hạ quái: lần lượt 8, 10, 12 và 14 quái. Hoàn thành nhận kinh nghiệm, một bình máu và một bình mana. Thông báo hiển thị số bình nhận được. Tiến độ đã nhận thưởng được lưu. Quái thường vẫn có 12% cơ hội rơi bình máu hoặc mana.
- XP cần từ cấp trước để lên cấp 2/3/4/5 lần lượt là **90/135/190/260**. Mốc cấp 6 trở đi và XP thưởng từ quái, boss, nhiệm vụ giữ nguyên.
- Mỗi màn có **24 quái thường**, hai con mỗi cụm. Quái cần ít nhất **25 giây chơi** để hồi sinh, và chỉ trở lại khi điểm xuất hiện cách người chơi ít nhất **320 px** và nằm ngoài khung nhìn. Quái không hồi sinh sau khi hạ boss của màn.
- Chiến dịch: sát thương phép tăng khoảng **40%**; đồng minh **Gọi Hồn (`X`)** tăng khoảng **75% máu** và **50% sát thương**. Không đổi mana tiêu hao, hồi chiêu hay tầm đánh.
- Mana tự hồi **6 điểm/giây** khi đang chơi, không vượt quá mana tối đa.
- Mỗi màn dài 2.800 đơn vị với 36 quái. Các chỉ số chiến dịch nằm trong [balance_config.py](balance_config.py).
- Khi qua map mới, nhân vật được hồi đầy máu và mana. Vào map 2–3 nhận thêm 1 sức mạnh; vào map 4 nhận thêm 6 sức mạnh và 30 máu tối đa để cân bằng độ khó cuối game. Quái thường có 12% cơ hội rơi bình máu hoặc mana; bình được tự động dùng khi HP dưới 45% hoặc MP dưới 20%, nếu chưa cần hồi thì cất vào túi đồ (phím 1/2 để dùng sau).
- Tên khu vực trên minimap đã đồng bộ với tên chương.
- Bản đồ được vẽ trực tiếp bằng Pygame, không cần bốn file background riêng.
- Đòn J đánh gần theo hướng nhân vật và không tiêu hao mana.
- Quái trúng đòn bị đẩy lùi nhẹ.
- Nếu thiếu ảnh nhân vật/quái trong thư mục `assets`, game dùng sprite pixel-art dự phòng để vẫn có thể khởi động.

## Lưu ý kiểm thử
Phần cử chỉ đã được kiểm thử tự động: bộ phân loại 7 cử chỉ trên bàn tay giả lập (xoay, lật gương, nhiều kích thước), logic chống nhiễu, và vòng chơi Pygame chạy không màn hình với sự kiện cử chỉ giả. Việc nhận diện bàn tay thật qua MediaPipe cần webcam nên chưa thử được trong môi trường tạo bản cập nhật; nếu nhận diện chưa ưng ý, chỉnh ngưỡng trong `classify_hand`.
# Bản chỉnh tiếp ngày 13/12/2026

Chọn **Chơi mới** để xem lại đêm Hội Pháp Sư sụp đổ. Chọn **Tiếp tục** để trở về hành trình đang lưu. Vào phòng tập bằng **P** sẽ bỏ qua phần kể chuyện.

Thương nhân dùng hình riêng có mũ tròn, râu, tạp dề, ba lô và đèn. Phép dùng hoạt ảnh PixelFX nhiều khung; giấy phép MIT ở assets/magic. Âm phép mới được tạo cục bộ, mỗi hệ có tiếng riêng.

Các ghi chú dưới đây thuộc bản 13/12; xem [bảng hiện tại](BANGIAO.md) để biết ánh xạ mới. Ở bản 13/12, hai tay được phân theo hai nửa khung hình webcam đã lật gương:
- Tay trái điều khiển di chuyển và nhảy. Gần NPC, giữ ngón trỏ để vào quầy rồi dùng cử chỉ menu như trên.
- Phải: tư thế 1–4 ngón dùng phép cũ. Muốn vẽ: trỏ tay phải và xòe tay trái 0,2 giây; vẽ bằng đầu ngón trỏ phải, giữ trỏ phải và nhắm cả hai mắt 0,4 giây hoặc giơ ngón cái trái 0,15 giây. Khi đổi thế tay trái, nét được giữ tối đa 1,2 giây. Mất tay phải quá 0,2 giây sẽ hủy nét. Hạ tay phải sau khi chốt.
- Ký hiệu: O lửa, Z sét, V hút địch, W ngàn kiếm, ^ thiên thạch. Kéo hết cần ngang và giữ 0,18 giây để dịch chuyển. Không dừng bút để xác nhận.
- Phím mới: T Hắc Động Tụ Địch (hút địch rồi nổ co), Y Vạn Kiếm Quy Tông (triệu hồi kiếm và đâm liên tiếp), C Thiên Thạch (báo vùng rơi rồi va chạm). Kéo hết cần ngang để dịch chuyển. Shift vẫn dùng để lướt.

Nhận nét đã kiểm tra với dữ liệu mô phỏng; webcam thật và cảm giác âm thanh cần thử trực tiếp trên máy.


### Bộ chiêu nâng cấp

| Phím / nét vẽ | Chiêu | Cách hoạt động |
|---|---|---|
| T / V | Hắc Động Tụ Địch | Hố trọng lực kéo quái vào tâm, sau đó co sập gây sát thương. |
| Y / W | Vạn Kiếm Quy Tông | Kiếm hiện trên không, lần lượt lao vào vùng mục tiêu. |
| C / ^ | Thiên Thạch | Vòng báo vùng rơi xuất hiện trước khi thiên thạch chạm đất. |
| Shift + hướng | Lướt Ma Thuật | Lướt theo hướng, có thời gian bảo vệ ngắn. |
| Giữ hết cần ngang 0,18 giây | Dịch chuyển | Đưa cần về dưới 75% để mở lượt tiếp theo. |

O và Z vẫn gọi lửa và sét. Cơ chế hai tay giữ nguyên: mở tay điều khiển để bắt đầu vẽ bằng tay phép, nhắm hai mắt hoặc giơ ngón cái tay điều khiển để xác nhận. Việc đổi chiêu không đổi hình học nhận dạng hay ngưỡng; nhận diện webcam thật vẫn cần thử trực tiếp.

PixelFX dùng bản mã nguồn cục bộ tại E:/AI-Tools/Repos/pixelfx (gói 0.3.1), từ [patch-gg/pixelfx trên GitHub](https://github.com/patch-gg/pixelfx). Game Pygame đọc các sprite sheet PNG/JSON xuất ngoại tuyến, giữ giấy phép MIT trong assets/magic/PixelFX-LICENSE.txt; các lớp kiếm và điều khiển thời gian được tích hợp cho game này. Không cần mạng khi chơi.

## Phòng tập VFX

Phòng **Chung** có [49 chiêu trên sáu trang](DANH_SACH_VFX_CHIEU.md). Gọi Hồn xuất hiện trên nhiều trang và chỉ được tính một lần. [Tám phòng nguyên tố](THU_VIEN_NGUYEN_TO.md) có 232 chiêu. Từ trang Tốc kích, bấm Tab ba lần để qua Khống chế, Tuyệt kỹ rồi tới Hành trình. Xem [bảng gắn 136 hiệu ứng](VFX_DOI_CHIEU.md). Cả 281 chiêu đều dùng được ngay khi vào phòng tập, kể cả Gọi Hồn.

1. Nhấn **P** ở menu để vào phòng **Chung**. Dùng **[** và **]** để lùi hoặc tiến một phòng, hoặc nhấp vào tên phòng. Đổi phòng sẽ đặt lại sân tập và mở trang đầu của phòng đó.
2. Nhấn **Tab** để đổi trang trong phòng hiện tại. Thử từng ô từ trái sang phải bằng **1–9** hoặc phím chữ tương ứng. Mỗi cặp dưới đây chỉ cùng một ô, chỉ cần bấm một phím.

   **1–Q / 2–E / 3–R / 4–T / 5–Y / 6–C / 7–X / 8–B / 9–N**

3. Rê chuột lên ô để xem tên, mô tả, nhịp trúng và từ khóa. Nhấp vào ô để tung chiêu. **F** bật hoặc tắt quái tấn công, **Backspace** đặt lại sân và **Esc** rời phòng.

| Phím trong phòng tập | Thao tác |
|---|---|
| P và dấu chấm | Dừng hoặc tiếp tục. Dấu chấm tiến một khung 1/60 giây rồi dừng. |
| K và L | Đổi tốc độ 1×, ½×, ¼×. L lặp lại chiêu vừa chọn. |
| O và F | Đổi một hoặc bốn bia. F đổi giữa đứng yên và di chuyển có phản công. |
| I và M | Bật vùng va chạm và tắt hoặc mở âm thanh. Vạch vàng đánh dấu nhịp sát thương. |
| V | So sánh cùng số chiêu của tám hệ. Từ phòng Chung sẽ mở Hỏa 01. Chọn ô mới để xem chiêu khác, bấm V lần nữa để về sân. |

**Tổ hợp tùy chọn.** Chỉ trang **06 · Hợp thể** của phòng **Chung** nhận tổ hợp. **1+2** gọi Vân Long (Steam Dragon) và **3+4** gọi Đại Phá Lăng Kính (Prism Catastrophe). Nhấn phím thứ hai trong 90 ms khi vẫn giữ phím thứ nhất. Cả hai chiêu đều có ô đơn trên trang này.

Trong chiến dịch, **1** và **2** vẫn dùng bình máu và bình năng lượng. Các chiêu thử nghiệm chỉ có trong phòng tập.

Xem [sổ tay phòng Chung](DANH_SACH_VFX_CHIEU.md), [32 trang nguyên tố kèm mốc âm thanh](THU_VIEN_NGUYEN_TO.md) và [ảnh động tám chiêu](review/pack136.gif).

### Thử linh thú và Song Long

Chọn phòng nguyên tố rồi bấm **8** hoặc **B** trên trang **Tốc kích**. Xem [tám linh thú khi trúng đòn](review/beast-impacts.png) hoặc [hoạt ảnh Bạch Hổ](review/tiger-strike.gif). Trong mỗi phòng, nhấn **Tab** hai lần từ trang Tốc kích rồi bấm **2** hoặc **E** để xem Song Long. Hai rồng trồi lên từ mặt đất rồi lần lượt phun năng lượng.

Nhấp tên linh thú để xem từng chiêu. Hai mốc thời gian tính từ lúc gọi linh thú. Mỗi chiêu gây sát thương một lần, chỉ lên quái trong vùng đánh ở mốc trúng. Đánh hụt sẽ không có tiếng va chạm hay rung màn hình.

| Hệ | Linh thú | Tên tiếng Anh | Trúng / hết (giây) | Đòn đánh và hiệu lực khi trúng |
|---|---|---|---|---|
| Hỏa | [Niết Bàn Vũ](review/beast-fire.gif) | Phoenix | 0,52 / 1,08 | Phượng hoàng trỗi dậy, bung cánh lửa hất quái ra hai phía. |
| Băng | [Sói Gọi Mùa Đông](review/beast-ice.gif) | Snow Wolf | 0,43 / 0,96 | Sói vồ thấp, khép hàm băng và đóng băng quái trong 1,55 giây. |
| Lôi | [Hổ Xé Tầng Mây](review/beast-storm.gif) | White Tiger | 0,34 / 0,82 | Hổ bổ chéo, cào ba vệt sét khiến quái tê liệt 0,48 giây. |
| Thủy | [Kình Ngư Lật Biển](review/beast-water.gif) | Divine Whale | 0,76 / 1,37 | Cá voi vượt sóng rồi đập xuống, đẩy quái theo hướng sóng tràn. |
| Phong | [Ưng Bắt Mây](review/beast-wind.gif) | Eagle | 0,39 / 1,06 | Đại bàng bổ nhào, cuốn quái vào lốc rồi quật xuống. Vuốt gây sát thương một lần. Quái không thể đánh khi đang bị cuốn. |
| Thổ | [Tê Giác Phá Thành](review/beast-earth.gif) | Ancient Rhino | 0,59 / 1,14 | Tê giác húc bật từng phiến đá, đẩy lùi và làm choáng quái 0,78 giây. |
| Quang | [Hươu Gõ Cửa Trời](review/beast-light.gif) | Celestial Stag | 0,67 / 1,26 | Hươu giậm vó gọi cột nắng phá giáp. Quái chịu thêm 25% sát thương trong 2 giây. |
| Ám | [Quạ Báo Tử](review/beast-dark.gif) | Shadow Raven | 0,72 / 1,22 | Quạ lượn vòng rồi thu sập hố đen, kéo quái về tâm và làm choáng 0,85 giây. |


### Xác nhận nét bằng mắt hoặc ngón cái

Hướng dẫn nhắm mắt hoặc chốt bằng tay trái thuộc chế độ cũ, không áp dụng cho `--gesture`. Trong bản mặc định, bấm `F` hoặc nắm tay phải để chốt; ngón cái không dùng bình máu.

Game xử lý ảnh tại máy, chỉ kiểm tra mắt khi vẽ và không lưu hình. Nếu thiếu assets/face_landmarker.task hoặc không thấy mặt, dùng ngón cái trái. Các ngưỡng này mới được thử giả lập.
