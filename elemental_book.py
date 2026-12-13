"""Ordered spell data, independent of the game and renderer.

Each row contains HUD label, affinity, ink, power per hit, Vietnamese and
English names, in-game description and VFX search terms.
"""
BOOK = {
    'MAGMA_CORE': ('LÕI LỬA','HỎA',(255,142,67),2,'Lõi Dung Nham','Magma Core',
                   'Lõi nóng nổ 3 đợt, đợt cuối hất văng địch','lava core, volcanic burst, ember spray'),
    'PERMAFROST': ('VĨNH BĂNG','BĂNG',(134,224,255),5,'Vĩnh Băng','Permafrost',
                   'Băng kết thành vòng, giữ chân địch 1,6 giây','ice crown, frost prison, ice shatter'),
    'STORM_CAGE': ('LÔI NGỤC','LÔI',(137,193,255),1,'Lôi Ngục','Storm Cage',
                   'Sét đánh qua 4 trụ, mỗi nhịp khóa chân 0,3 giây','lightning cage, arc discharge, thunder hit'),
    'LEVIATHAN': ('HẢI LONG','THỦY',(81,224,221),2,'Hải Long Triều','Leviathan',
                  'Hải long dâng 3 đợt sóng đẩy lùi địch','sea serpent, tidal surge, water crash'),
    'GALE_REAPERS': ('PHONG ĐAO','PHONG',(133,242,203),1,'Ngũ Phong Đao','Gale Reapers',
                     'Năm lưỡi gió cắt nối tiếp qua vùng địch','wind scythe, slicing gust, air blade'),
    'STONE_TITAN': ('CỰ THẠCH','THỔ',(255,182,115),2,'Cự Thạch Quyền','Stone Titan',
                    'Nện đất 3 nhịp, làm địch choáng từng đợt','stone fist, seismic slam, rock debris'),
    'SOLAR_FLARE': ('NHẬT DIỆM','QUANG',(255,218,100),6,'Nhật Diệm','Solar Flare',
                    'Tụ sáng rồi giáng một cột lửa, phá giáp 1 giây','solar beam, sunburst, radiant blast'),
    'UMBRAL_GRASP': ('ẢNH TRẢO','ÁM',(233,144,255),2,'Ảnh Trảo','Umbral Grasp',
                     'Ba lần vồ, móng vuốt kéo địch vào tâm','shadow hands, dark grasp, void pull'),
    'PLASMA_RIFT': ('HỒ QUANG','HỎA LÔI',(255,133,212),3,'Khe Hồ Quang','Plasma Rift',
                    'Xé hai đường plasma, làm địch khựng lại','plasma tear, electric rift, arc flare'),
    'GLACIER_BREAK': ('BĂNG LIỆT','BĂNG THỔ',(158,224,255),2,'Băng Sơn Liệt','Glacier Break',
                      'Ba nhịp vỡ băng giữ chân rồi đẩy lùi địch','glacier fracture, ice shards, rock burst'),
    'THUNDER_ROOT': ('LÔI CĂN','LÔI MỘC',(177,240,98),2,'Lôi Căn','Thunder Root',
                     'Rễ nhiễm điện trói địch qua 3 nhịp sét','electric vines, root snare, lightning surge'),
    'ECLIPSE_DIVE': ('THỰC ẢNH','QUANG ÁM',(255,147,122),6,'Nhật Thực Giáng','Eclipse Dive',
                     'Giáng xuống một lần, làm địch choáng nặng','eclipse dive, dark corona, shadow crash'),
    'VOID_TORRENT': ('ÁM TRIỀU','ÁM THỦY',(154,154,255),1,'Ám Triều','Void Torrent',
                     'Xoáy nước hư vô kéo về tâm qua 4 nhịp','void whirlpool, dark current, abyss vortex'),
    'ASTRAL_ORBIT': ('TINH HOÀN','TINH',(255,199,131),1,'Ngũ Tinh Hoàn','Astral Orbit',
                     'Năm lần tinh tú va chạm, phá giáp ở nhịp cuối','planet orbit, star impact, astral rings'),
    'STEAM_DRAGON': ('VÂN LONG','HỎA THỦY',(145,235,255),2,'Vân Long','Steam Dragon',
                     'Rồng hơi nước đánh 3 nhịp, đẩy mạnh ở nhịp cuối','steam dragon, scalding breath, vapor burst'),
    'PRISM_CATASTROPHE': ('LĂNG KÍNH','QUANG',(235,186,255),2,'Đại Phá Lăng Kính','Prism Catastrophe',
                          'Lăng kính tán sắc 4 lần, làm choáng khi vỡ','prism split, spectral rays, crystal burst'),
}
