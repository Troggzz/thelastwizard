"""Portable elemental room catalogue. All distances are in logical pixels."""
from dataclasses import dataclass
import balance_config as cfg

# Vietnamese, English, primary ink, clock scale, spread, signature reaction
SCHOOLS = {
    'FIRE': ('Hỏa','Fire',(255,125,49),1.,1.,'Nổ hất văng'),
    'ICE': ('Băng','Ice',(124,222,255),1.07,.91,'Đóng băng'),
    'STORM': ('Lôi','Lightning',(167,158,255),.90,1.06,'Giật tê'),
    'WATER': ('Thủy','Water',(52,202,250),1.04,1.12,'Đẩy theo dòng'),
    'WIND': ('Phong','Wind',(112,247,193),.94,1.18,'Cuốn vào tâm'),
    'EARTH': ('Thổ','Earth',(239,170,102),1.12,.95,'Làm choáng'),
    'LIGHT': ('Quang','Radiant',(255,222,111),.98,1.04,'Phá giáp'),
    'DARK': ('Ám','Shadow',(225,110,255),1.09,.88,'Hút rồi khóa'),
}
TIERS = ('Tốc kích','Khống chế','Tuyệt kỹ')
PAGE_TITLES = TIERS + ('Hành trình', 'Chiêu đặc biệt')
SIGNATURE_NAMES = {
    'FIRE_28': ('Đèn Lồng', 'Đèn Lồng Ăn Lửa', 'Flame Eater Lantern', 'Đèn hút lửa rồi phun hai đợt lửa cuộn'),
    'FIRE_29': ('Kim Long', 'Kim Long Giáng Thế', 'Golden Dragon Descent', 'Rồng vàng uốn mình, phun lửa rồi bổ xuống'),
    'ICE_28': ('Đàn Hạc', 'Đàn Hạc Pha Lê', 'Crystal Harp', 'Bốn dây đàn rung, thả bốn tinh thể xuống'),
    'ICE_29': ('Ngự Giá', 'Ngự Giá Băng Hà', 'Glacial Sleigh', 'Xe trượt chở tượng băng lướt tới rồi vỡ'),
    'STORM_28': ('Sứa Dông', 'Sứa Dông', 'Storm Jellyfish', 'Sứa co nhịp, xúc tu phóng điện xuống đất'),
    'STORM_29': ('Máy Sấm', 'Máy Phát Sấm', 'Thunder Dynamo', 'Máy tích điện rồi phóng ba nhịp sấm'),
    'WATER_28': ('Chai Biển', 'Chai Nhốt Biển', 'Bottled Sea', 'Chai vỡ tung, cá lao ra cùng hai ngọn sóng'),
    'WATER_29': ('Tàu Ma', 'Tàu Ma Mắc Cạn', 'Ghost Ship Wreck', 'Tàu ma mắc cạn, thân tàu vỡ giữa bọt sóng'),
    'WIND_28': ('Diều Bay', 'Diều Đứt Dây', 'Breakaway Kite', 'Diều đứt dây, đảo hướng bổ xuống hai lần'),
    'WIND_29': ('Phi Luân', 'Tứ Dực Phi Luân', 'Four Sail Vane', 'Bốn cánh căng gió xoay vút vào mục tiêu'),
    'EARTH_28': ('Bọ Hung', 'Bọ Hung Đội Núi', 'Mountain Scarab', 'Bọ hung đội đất, hất tung từng phiến đá'),
    'EARTH_29': ('Đứt Gãy', 'Đứt Gãy Lục Địa', 'Continental Rupture', 'Hai tầng đất gãy, trồi lên rồi sụp xuống'),
    'LIGHT_28': ('Nhật Kế', 'Đồng Hồ Mặt Trời', 'Solar Dial', 'Bóng kim quét ba mốc sáng trên mặt đất'),
    'LIGHT_29': ('Thánh Thư', 'Thánh Thư Khai Minh', 'Illuminated Codex', 'Sách mở bung, chữ vàng trút xuống tâm đích'),
    'DARK_28': ('Rối Bóng', 'Nhà Hát Bóng', 'Puppet Theatre', 'Rối bóng giật mình, dây đứt hai nhịp'),
    'DARK_29': ('Cối Nghiền', 'Cối Nghiền Ác Mộng', 'Nightmare Mill', 'Bánh răng xoay ngược chiều nuốt bóng địch'),
}
# Short HUD label, full Vietnamese name, English name, motion, search cue.
BEASTS = {
    'FIRE': ('PHƯỢNG', 'Niết Bàn Vũ', 'Phoenix', 'Phượng trỗi dậy, bung quạt lửa', 'phoenix rising flame wings'),
    'ICE': ('SÓI TUYẾT', 'Sói Gọi Mùa Đông', 'Snow Wolf', 'Sói vồ thấp, khép hai hàm băng', 'frost wolf ice fangs'),
    'STORM': ('BẠCH HỔ', 'Hổ Xé Tầng Mây', 'White Tiger', 'Hổ bổ chéo, xé ba vệt sét', 'thunder tiger triple claw'),
    'WATER': ('CÁ VOI', 'Kình Ngư Lật Biển', 'Divine Whale', 'Cá voi vượt sóng, đập triều về trước', 'whale breach tidal wave'),
    'WIND': ('ĐẠI BÀNG', 'Ưng Bắt Mây', 'Eagle', 'Bổ nhào, cuốn quái lên cao rồi quật xuống', 'eagle talon dive cyclone slam'),
    'EARTH': ('TÊ GIÁC', 'Tê Giác Phá Thành', 'Ancient Rhino', 'Tê giác húc bật từng phiến đá', 'earth rhino charge fissure'),
    'LIGHT': ('HƯƠU', 'Hươu Gõ Cửa Trời', 'Celestial Stag', 'Hươu giậm vó, gọi cột nắng', 'radiant stag antler sunbeam'),
    'DARK': ('QUẠ', 'Quạ Báo Tử', 'Shadow Raven', 'Quạ lượn vòng, thu sập hố đen', 'shadow raven implosion'),
}
# Seconds to contact, radius, base multiplier (plus finisher), recovery seconds.
BEAST_STRIKES = {
    'FIRE':  (.52, 82, 4, .56),
    'ICE':   (.43, 64, 3, .53),
    'STORM': (.34, 57, 4, .48),
    'WATER': (.76, 89, 5, .61),
    'WIND':  (.39, 78, 3, .67),
    'EARTH': (.59, 67, 5, .55),
    'LIGHT': (.67, 80, 4, .59),
    'DARK':  (.72, 92, 3, .50),
}
# Label, English search name, motion, beats, impact centers, hit radius
FORMS = (
    ('Xuyên','Lance','Lao thẳng xuyên tâm',(.34,),(0,),57),
    ('Nguyệt','Crescent','Trăng khuyết lướt đi rồi quay về',(.4,.76),(30,-30),58),
    ('Tam Trảo','Triple Claw','Ba vết cào quét ngang',(.32,.5,.68),(-35,0,35),44),
    ('Thiên Trụ','Sky Pillar','Cột năng lượng giáng từ trời',(.5,),(0,),64),
    ('Liên Kích','Ricochet','Bật qua hai cánh rồi dội về tâm',(.36,.62,.88),(-55,55,0),46),
    ('Bạo Chủng','Burst Seed','Gieo hạt rồi phát nổ lần hai',(.46,.92),(0,0),70),
    ('Toàn Phá','Spiral Drill','Mũi xoắn khoan qua bốn điểm',(.4,.58,.76,.94),(-55,-20,15,50),41),
    ('Linh Thú','Spirit Beast','Linh thú tấn công mục tiêu',(.54,),(0,),72),
    ('Song Trảm','Twin Slash','Hai nhát cắt giao nhau',(.44,.72),(0,0),65),
    ('Lốc','Vortex','Xoáy siết bốn lần',(.52,.78,1.04,1.3),(0,0,0,0),89),
    ('Ngục','Prison','Lồng khép rồi vỡ tung',(.64,1.18),(0,0),80),
    ('Triều','Advancing Wall','Tường tràn qua bốn vị trí',(.48,.7,.92,1.14),(-65,-20,25,70),47),
    ('Tinh Vệ','Satellites','Ba vệ tinh lần lượt đánh xuống',(.56,.84,1.12),(-30,35,0),59),
    ('Xiềng','Chains','Xiềng chéo siết chặt hai lần',(.55,.98),(0,0),76),
    ('Song Môn','Twin Gates','Hai cổng dồn lực về giữa',(.5,.86,1.22),(-45,45,0),66),
    ('Đại Chung','Resonant Bell','Ba hồi chuông chấn động',(.68,1.12,1.56),(0,0,0),98),
    ('Nanh','Fang Trap','Bẫy răng cắn từ hai phía',(.56,1.02),(-40,40),58),
    ('Tam Xà','Hydra','Ba đầu rắn tấn công nối tiếp',(.66,.96,1.26),(-50,0,50),53),
    ('Thần Chùy','Sky Hammer','Búa khổng lồ nện vỡ đất',(.78,),(0,),101),
    ('Song Long','Twin Dragons','Hai rồng trồi lên, lần lượt phun năng lượng',(.72,1.16),(-30,30),82),
    ('Vạn Kiếm','Blade Rain','Năm đợt kiếm quét dọc chiến tuyến',(.62,.8,.98,1.16,1.34),(-60,-30,0,30,60),53),
    ('Thần Mộc','World Tree','Cây thần bùng lên hai nhịp',(.74,1.18),(0,0),99),
    ('Nhật Thực','Eclipse','Thiên thể co sập trong một đòn',(.88,),(0,),108),
    ('Tinh Vũ','Starfall','Bốn sao rơi xen kẽ hai cánh',(.68,.91,1.14,1.37),(-64,60,-22,15),65),
    ('Cự Hàm','Titan Jaws','Hàm khổng lồ nghiền hai lần',(.8,1.25),(0,0),91),
    ('Thánh Điện','Cathedral','Hai trụ mở đường cho đòn ở giữa',(.7,1,1.3),(-52,52,0),76),
    ('Tận Thế','Apocalypse','Hai cánh khép lại rồi tâm nổ kép',(.7,.94,1.18,1.64),(-65,65,0,0),88),
)


@dataclass(frozen=True)
class Spell:
    school: str
    variant: int
    beats: tuple
    offsets: tuple
    radius: int
    power: int
    duration: float

    @property
    def tier(self):
        return min(self.variant // 9, len(TIERS)-1)

    def damage_scale(self, index):
        return self.power + ((1, 1, 3)[self.tier] if index == len(self.beats)-1 else 0)


SPELLS = {}
PAGES = []
for school, (_, _, _, clock, spread, _) in SCHOOLS.items():
    keys = []
    for i, (_, _, _, times, positions, radius) in enumerate(FORMS):
        key = f'{school}_{i+1:02}'
        hits = tuple(round(t * clock, 2) for t in times)
        offsets = tuple(round(dx * spread) for dx in positions)
        power = max(1, (3, 4, 7)[i//9] // len(times))
        reach, tail = round(radius*spread), (.48,.61,.82)[i//9]
        if i == 7:
            beat, reach, power, tail = BEAST_STRIKES[school]
            hits = (beat,)
        SPELLS[key] = Spell(school, i, hits, offsets, reach, power, round(hits[-1]+tail, 2))
        keys.append(key)
    PAGES.extend(tuple(keys[i:i+9]) for i in range(0,27,9))
    for number in (28, 29):
        key = f'{school}_{number}'
        SPELLS[key] = Spell(school, number-1, *cfg.SIGNATURE_STRIKES[key])
    campaign = tuple(f'{school}_{slot:02}' for slot in cfg.SLOT_IDS[school])
    PAGES.append(campaign[:3] + ('SOUL', 'SWORDS') + campaign[3:])
    PAGES.append((f'{school}_28', f'{school}_29'))
