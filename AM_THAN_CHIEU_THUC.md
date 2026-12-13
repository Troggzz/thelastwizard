# Bảng giao âm thanh: Pháp Sư Cuối Cùng

Bản ngày 13/12/2026. Các mốc dưới đây tính từ t=0 là lúc game nhận chiêu thành công và trừ mana. Đây là thời gian trong thế giới game: chiêu triệu hồi dừng đồng hồ khi tạm dừng, mở shop hoặc dừng hình do đòn trúng. Thời gian hồi chiêu là điều kiện dùng lại, không phải chiều dài đoạn âm thanh. Xem thêm [sổ tay VFX bốn trang](DANH_SACH_VFX_CHIEU.md).

Các tên tiếng Anh là tên mô tả để tìm tư liệu và trao đổi với người làm âm thanh. Ba chiêu băng, gió và hồi phục đã bỏ. Bảng này mô tả mã hiện tại, không giả định rằng chiêu cũ đã có giai đoạn tích lực.

Trong chiến dịch, mọi khoảng cách dưới đây tính theo px của sân chơi. Phép có tầm ngang tối đa 190 px từ chỗ niệm, kể cả sét lan và vụ nổ. Trùm có tầm 210 px. Khi trùm đứng gần hơn ở phía trước, tâm T, Y, C, B và N dừng tại trùm.

| Phím / nét vẽ | Tên Việt — English | Mana / hồi chiêu | Tác dụng và thời gian hình ảnh hiện tại |
|---|---|---|---|
| Q / Z | Lôi Điện Liên Hoàn — Chain Lightning | 10 / 0,65 giây | Sét giáng vào quái hoặc trùm gần nhất phía trước trong tầm 190, lan qua các mục tiêu gần. Sát thương ngay t=0; không có đạn bay hay chờ tích lực. Cột sét cao phân nhánh, chớp va chạm ngay đầu, tia chạy theo mục tiêu và điện dư tan dần; tổng 0,62 giây. |
| E / O | Cầu Lửa — Fireball | 27 / 1,7 giây | Phóng cầu lửa ngay t=0, tốc độ ngang 145 đơn vị/giây. Chạm quái/boss mới nổ, sát thương lan bán kính 38. Cầu lửa có lõi nứt, lưỡi lửa kéo đuôi, khói và tàn lửa; đạn bay tối đa 190 px, tức khoảng 1,31 giây (190/145), và dừng sớm hơn khi va chạm hoặc rời bản đồ. Khi trúng có lóe lõi, lửa bắn nhiều hướng và khói tan trong 0,55 giây sau va chạm. Nếu bay hết hạn không trúng thì không có vụ nổ. |
| R / xòe tay phép | Hư Không Bùng Nổ — Void Nova | 42 / 6,5 giây | Tâm cách pháp sư 48, bán kính 70. Sát thương ngay t=0. Vết xé không gian dựng đứng, lòng đen và viền tím đỏ, mảnh đá bay ngược lên rồi khép lại 0–1,10 giây; không có thời gian chờ trước sát thương. |
| T / V | Hắc Động Tụ Địch — Gravity Well / Black Hole Implosion | 32 / 5,5 giây | Tâm cách pháp sư 105. Kéo quái trong vùng ngang 145 về tâm từ 0–1,65 giây; boss chịu vụ nổ nhưng không bị kéo. Co sập gây sát thương bán kính 80 tại đúng 1,65 giây. Tàn dư tan hết ở 1,95 giây. |
| Y / W | Vạn Kiếm Quy Tông — Thousand Swords / Sword Rain / Spectral Blade Barrage | 38 / 6 giây | Tâm cách pháp sư tối đa 122, vùng sát thương bán kính 68. Triệu hồi 24 hình kiếm theo 8 đợt, mỗi đợt 3 kiếm. Kiếm xuất hiện từ khoảng 0,03 giây; đâm vào các mốc 0,55; 0,69; 0,83; 0,97; 1,11; 1,25; 1,39; 1,53 giây. Tổng hoạt ảnh 1,85 giây. Tên “ngàn kiếm” diễn tả phong cách, không tạo 1.000 đối tượng. |
| C / ^ | Thiên Thạch — Meteor Strike | 48 / 7,5 giây | Tâm cách pháp sư tối đa 100, bán kính va chạm 90. Vòng báo vị trí từ t=0; thiên thạch xuất hiện từ 0,20 giây. Chạm đất và gây sát thương đúng 0,85 giây, dư chấn tan hết ở 1,40 giây. |
| Shift + hướng / kéo hết cần | Lướt Ma Thuật — Arcane Dash / Magic Dash | 0 / 0,85 giây | Lướt liên tục 110 đơn vị trong 0,24 giây, không đổi vị trí ngay khi bấm. Khóa hướng khi bắt đầu, dừng ở biên; không gây sát thương. Bảo vệ 0,30 giây, có bụi/vệt chuyển động trên đường lướt. |
| B / bàn phím | Long Lôi — Lightning Dragon / Thunder Dragon Strike | 36 / 5 giây | Hiện đầu và thân rồng điện trong 0–0,11 giây, lao theo hướng nhìn tới đích cách tối đa 125 px. Chạm đích và gây sát thương vùng bán kính 65 tại 0,65 giây; điện dư tan hết ở 1,25 giây. |
| N / bàn phím | Xiềng Ma Thuật — Arcane Chains / Chain Bind | 30 / 5 giây | Tâm cách pháp sư 120, vùng bán kính 65. Xích dựng và đan từ đất trong 0–0,45 giây; siết trúng gây sát thương tại 0,45 giây và giữ quái thường 1 giây. Hình xích bắt đầu tháo lúc 1,25 giây, tan hết 1,60 giây; boss chịu sát thương nhưng không bị khóa. |
| J / nắm tay phép | Đánh Trượng — Staff Strike | 0 / 0,30 giây | Đòn gần khóa hướng ngay khi bắt đầu. Thu trượng 0–0,055 giây, tăng tốc vung 0,055–0,085 giây; tiếp xúc và gây sát thương đúng 0,085 giây, theo đà tới 0,135 giây rồi thu về hết ở 0,30 giây. Lưỡi sáng xuất hiện lúc tiếp xúc và tan trong 0,20 giây tiếp theo (tới khoảng 0,285 giây). Đánh hụt vẫn có tiếng vung, không có âm trúng đòn. |

Mỗi phép có tia thi triển theo chất liệu riêng ở pháp sư trong 0–0,42 giây; đã bỏ vòng tròn thi triển chung. Đây là lớp trang trí đồng thời, không làm chậm mốc sát thương kể trên. Đòn trúng có số sát thương nổi 0,75 giây; đây không phải thời lượng riêng của chiêu.

## Lịch âm thanh đang dùng

| Chiêu | Tệp trong assets/audio | Mốc phát / chiều dài tệp hiện tại | Chất âm và từ khóa để làm bản riêng |
|---|---|---|---|
| Chain Lightning | storm.wav | t=0 / 0,65 giây | Đánh điện sắc, tiếng nứt điện và trầm sấm ngắn. Keywords: lightning strike, electric arc snap, thunder impact. |
| Fireball | flame.wav; fire-impact.wav | Phóng tại t=0 / 0,80 giây; nổ tại thời điểm va chạm / 0,55 giây | Phóng lửa rít, sau đó bụp trầm và tàn lửa. Keywords: fireball launch whoosh, flame travel, fire explosion impact. |
| Void Nova | void-rupture.wav | t=0 / 1,10 giây | Nổ trầm lớn, rạn không gian và đuôi hút tối. Keywords: void rupture, dark nova explosion, dimensional crack. |
| Gravity Well | gravity.wav; gravity-collapse.wav | Hút từ t=0 / 1,65 giây; nổ co tại t=1,65 / 0,55 giây | Lớp hút tăng dần, hạ cao độ, dồn về tâm; co sập có cú trầm ngắn. Keywords: gravity charge, black hole suction, vortex pull, implosion impact. |
| Thousand Swords | sword-summon.wav; sword-hit.wav | Triệu hồi t=0 / 0,48 giây; tiếng đâm tại 8 mốc đâm / mỗi tiếng 0,22 giây | Triệu hồi kim loại ma thuật, tiếng lao sắc, đâm ngân ngắn. Keywords: spectral sword summon, blade launch whoosh, sword impact, blade barrage. |
| Meteor Strike | meteor-charge.wav; meteor-impact.wav | Dồn lực t=0 / 0,85 giây; va chạm t=0,85 / 0,90 giây | Trầm rung báo nguy, rít lao xuống, nổ đất đá và đuôi lửa. Keywords: meteor charge rumble, falling meteor whoosh, meteor impact explosion. |
| Arcane Dash | swing.ogg | t=0 / 0,445 giây | Hiện dùng tiếng vút có sẵn; chưa có âm dash riêng. Keywords: magic dash whoosh, arcane dash burst, speed trail, dash stop. |
| Lightning Dragon | storm.wav; heavy.ogg | Tạo rồng t=0 / 0,65 giây; đập đích tại t=0,65 / 0,313 giây | Hiện dùng lại tiếng sét và va chạm nặng, chưa có tiếng gầm rồng riêng. Keywords: lightning dragon summon, thunder serpent travel, electric dragon roar, dragon strike impact. |
| Arcane Chains | sword-summon.wav; sword-hit.wav | Gọi xích t=0 / 0,48 giây; siết tại t=0,45 / 0,22 giây | Hiện dùng lại tiếng triệu hồi/kim loại; chưa có âm kéo xích riêng. Keywords: magical chain summon, chain rattle, chain bind snap, iron chain tighten, chain release. |
| Staff Strike | swing.ogg | t=0,085 giây / tệp 0,445 giây; toàn động tác 0,30 giây | Tiếng vung phát lúc trượng tới điểm tiếp xúc, hit/heavy chỉ phát khi trúng mục tiêu. Keywords: staff swing whoosh, wooden staff hit. |

Đòn gây sát thương còn phát hit.ogg (0,118 giây) hoặc heavy.ogg (0,313 giây) tùy sức mạnh; khi thay âm từng chiêu nên nghe chung các lớp này để tránh chồng tiếng quá mạnh. Các tệp WAV của phép là tổng hợp cục bộ hiện tại; có thể thay bằng âm riêng cùng tên. Không có giọng đọc hay âm tải từ dịch vụ ngoài trong bộ WAV này.

## Gợi ý xuất âm cho người làm âm thanh

Đây là đề xuất thiết kế, không phải những tính năng đã lập trình thêm:

- Xuất riêng phần mở, phần di chuyển/hút và phần va chạm thay vì một tệp dài cho cả chiêu. Với Fireball, thời gian bay thay đổi theo khoảng cách, nên âm nổ phải phát theo va chạm thật; không ghép cứng nổ vào cuối tệp phóng.
- Gravity: đoạn tích tụ và hút 0–1,65 giây; implosion tại 1,65 giây; đuôi hình kết thúc 1,95 giây. Tệp nổ hiện tại có đuôi tới t=2,20 giây, dài hơn hình 0,25 giây. Có thể xuất bản đuôi ngắn 0,30 giây nếu muốn hình và tiếng tắt cùng lúc.
- Swords: đoạn triệu hồi khoảng 0–0,35 giây; mỗi đợt có thể thêm launch whoosh trước mốc đâm 0,13 giây. Hiện mã phát tiếng triệu hồi và tiếng đâm, chưa có sự kiện âm launch riêng. Tám mốc launch đề xuất: 0,42; 0,56; 0,70; 0,84; 0,98; 1,12; 1,26; 1,40 giây. Giữ hit ngắn để tám tiếng không thành nền ồn.
- Meteor: ghép charge và tiếng rít xuống cho tới 0,85 giây; nổ đúng 0,85 giây. Hình kết thúc 1,40 giây; tệp impact hiện tại có đuôi tới 1,75 giây. Muốn khớp cả điểm tắt, xuất đuôi 0,55 giây.
- Lightning Dragon: âm hình thành 0–0,11 giây, tiếng rít/gầm điện bay 0,11–0,65 giây, cú đánh đúng 0,65 giây; đuôi điện tới 1,25 giây. Các lớp gầm/bay là đề xuất làm âm riêng, hiện mã dùng lại storm/heavy.
- Arcane Chains: âm kéo xích 0–0,45 giây, cú siết đúng 0,45 giây, căng kim loại ngắn sau đó; có thể thêm thả xích tại 1,25 giây và đuôi tới 1,60 giây. Hiện chưa có sự kiện âm riêng cho lúc thả xích; hình tháo xích và thời gian khóa quái không hoàn toàn trùng nhau.
- Arcane Dash: tiếng bật/vút ở t=0, luồng gió ngắn 0–0,24 giây và dừng ở 0,24 giây. Đây là lướt liên tục, tránh tiếng đóng/mở cổng dịch chuyển.
- Staff Strike: tổng 0,30 giây; đặt nhát vút chính ở 0,085 giây. Tệp swing hiện tại kéo dài tới khoảng 0,530 giây theo mốc bắt đầu đòn. Có thể xuất tiếng vút ngắn hơn nếu muốn tắt theo pha thu trượng; không gộp tiếng va chạm vào swing vì đòn có thể hụt.
- Q/R đánh ngay khi nhận lệnh, nên âm attack có lực từ đầu tệp. Không thêm đoạn tích lực dài trước cú nổ nếu chưa đổi cả luật sát thương. Arcane Dash bắt đầu lướt ngay, không thêm tiếng tích tụ làm thao tác nghe chậm.
- Đề xuất định dạng trao đổi: WAV PCM 16-bit, mono hoặc stereo, tách từng cue và ghi tên/mốc phát ở tên bản duyệt. Bộ WAV hiện có dùng mono 22.050 Hz; đây là đặc điểm tệp đang dùng, không bắt buộc nghệ sĩ phải làm ở tốc độ mẫu đó.

Âm phát và hình ảnh không phải tất cả cùng tự động dừng theo thế giới: các cue đã phát có thể tiếp tục ngân khi pause/shop, còn sự kiện va chạm mới của các phép triệu hồi chờ đồng hồ game chạy tiếp. Chưa đánh giá nghe qua loa/tai nghe thật và chưa kiểm tra webcam tay thật.

## Tám tuyệt kỹ thử nghiệm trong phòng tập

Các chiêu này là đề xuất để người chơi thử chọn, chưa gắn vào chiến dịch. Mỗi chiêu có file mở riêng và file hit riêng; chiêu nhiều nhịp phát file hit lặp tại các thời điểm ghi trong sổ tay. WAV thử được tổng hợp cục bộ trong tools/render_spell_audio.py.

| Phím | English | Nhịp trúng | Tổng thời lượng hình | Tệp mở / trúng |
|---|---|---|---|---|
| Q | Inferno Wave | 0,48 / 0,68 / 0,88s | 1,65s | firewave.wav / firewave-hit.wav |
| E | Glacial Lance | 0,74s | 1,65s | frostlance.wav / frostlance-hit.wav |
| R | Thunderclap Storm | 0,54 / 0,78 / 1,02s | 1,65s | thunderclap.wav / thunderclap-hit.wav |
| T | Groundbreak Fissure | 0,44 / 0,62 / 0,80 / 0,98s | 1,65s | groundbreak.wav / groundbreak-hit.wav |
| Y | Holy Smite | 0,72s | 1,65s | holysmite.wav / holysmite-hit.wav |
| C | Shadow Rift | 0,50 / 0,80s | 1,65s | shadowrift.wav / shadowrift-hit.wav |
| X | Blade Storm | 0,48 / 0,66 / 0,84 / 1,02s | 1,65s | bladestorm.wav / bladestorm-hit.wav |
| B | Spectral Barrage | 0,40 / 0,58 / 0,76 / 0,94 / 1,12s | 1,65s | spiritbarrage.wav / spiritbarrage-hit.wav |

Các mốc âm thanh trúng đồng bộ với sát thương của mỗi nhịp. Ảnh pha thi triển/trúng/đuôi nằm trong review/skills-04-ultimate.png; mô tả chuyển động và từ khóa tìm tư liệu cho toàn bộ bốn trang nằm ở DANH_SACH_VFX_CHIEU.md.

Xem chuyển động thực tế trong review/preview-old-spells.gif, review/preview-all-spells.gif và từng review/motion-Q.gif, motion-E.gif, motion-R.gif, motion-BLINK.gif, motion-J.gif. GIF được lấy từ vòng chơi thật với quái thử máu cao và save tạm, không gán sẵn vụ nổ khi đạn chưa trúng. Khung xuất bỏ HUD để xem rõ hiệu ứng; đây là ảnh kiểm tra, giao diện game giữ nguyên. GIF không chứa âm thanh.

Nguồn đối chiếu: extra_spell_vfx.py, melee_animation.py, legacy_vfx.py, main.py (cast_spell, use_attack, Projectile, update_spell_sequences), spell_specs.py, presentation.py (cast, tick_sequences, draw_sequences), tools/prepare_magic.py. Tệp này mô tả bộ chiêu ở ngày trên; khi đổi các mốc cần cập nhật cùng tài liệu.

## Âm thanh phòng tập, trang 05 và 06

Mỗi chiêu có hai tệp trong `assets/audio`. Tệp mở phát khi nhận lệnh thi triển và kết thúc ở nhịp trúng đầu tiên. Tệp `-hit.wav` phát lại ở từng mốc trúng, kể cả khi không có quái trong vùng. Các mốc tính từ lúc thi triển, theo giây trong game. Cột cuối gợi ý từ khóa tìm tiếng mở và tiếng trúng nếu muốn tự thay âm.

| Chiêu | Tệp mở / tệp trúng | Mở (s) | Mốc trúng (s) | Một tiếng trúng (s) | Từ khóa tiếng mở / trúng |
|---|---|---:|---|---:|---|
| Magma Core | magma_core.wav / magma_core-hit.wav | 0,64 | 0,64 · 1,02 · 1,40 | 0,36 | bubbling lava / volcanic burst, ember crackle |
| Permafrost | permafrost.wav / permafrost-hit.wav | 0,72 | 0,72 | 0,75 | freezing crystal chime / ice shatter, glass scatter |
| Storm Cage | storm_cage.wav / storm_cage-hit.wav | 0,56 | 0,56 · 0,84 · 1,12 · 1,40 | 0,26 | high voltage charge / electric arc snap, thunder punch |
| Leviathan | leviathan.wav / leviathan-hit.wav | 0,68 | 0,68 · 1,02 · 1,36 | 0,32 | whale call, ocean swell / wave crash, bubble pop |
| Gale Reapers | gale_reapers.wav / gale_reapers-hit.wav | 0,42 | 0,42 · 0,67 · 0,92 · 1,17 · 1,42 | 0,21 | spinning wind / fast air slash |
| Stone Titan | stone_titan.wav / stone_titan-hit.wav | 0,62 | 0,62 · 1,08 · 1,54 | 0,43 | heavy stone steps / boulder slam, rubble fall |
| Solar Flare | solar_flare.wav / solar_flare-hit.wav | 0,88 | 0,88 | 0,82 | celestial choir rise / radiant blast, golden chimes |
| Umbral Grasp | umbral_grasp.wav / umbral_grasp-hit.wav | 0,60 | 0,60 · 1,05 · 1,50 | 0,42 | reversed breath / dark pulse, claw grab |
| Plasma Rift | plasma_rift.wav / plasma_rift-hit.wav | 0,70 | 0,70 · 1,20 | 0,44 | plasma charge / electric rip, laser zap |
| Glacier Break | glacier_break.wav / glacier_break-hit.wav | 0,62 | 0,62 · 1,00 · 1,38 | 0,36 | glacier creak / ice shelf collapse |
| Thunder Root | thunder_root.wav / thunder_root-hit.wav | 0,55 | 0,55 · 1,02 · 1,49 | 0,41 | roots twisting / wood crack, spark discharge |
| Eclipse Dive | eclipse_dive.wav / eclipse_dive-hit.wav | 0,80 | 0,80 | 0,86 | ominous dive / dark impact, resonant gong |
| Void Torrent | void_torrent.wav / void_torrent-hit.wav | 0,52 | 0,52 · 0,86 · 1,20 · 1,54 | 0,31 | vortex suction / pulsing void splash |
| Astral Orbit | astral_orbit.wav / astral_orbit-hit.wav | 0,48 | 0,48 · 0,72 · 0,96 · 1,20 · 1,44 | 0,225 | orbiting star whistle / stardust ping |
| Steam Dragon (1+2) | steam_dragon.wav / steam_dragon-hit.wav | 0,72 | 0,72 · 1,13 · 1,54 | 0,39 | dragon growl / steam valve burst |
| Prism Catastrophe (3+4) | prism_catastrophe.wav / prism_catastrophe-hit.wav | 0,58 | 0,58 · 0,82 · 1,06 · 1,30 | 0,22 | glass arpeggio / prismatic fracture |

Để thay âm, lưu cùng tên rồi mở lại game. Bộ này dùng WAV PCM 16-bit mono 44.100 Hz. Để tạo lại riêng 32 tệp trên, chạy `python tools/render_spell_audio.py --elements-only` bằng môi trường có NumPy và Pygame. Lệnh sẽ ghi đè các bản thay thế cùng tên.
