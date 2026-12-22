"""Shared campaign numbers. Area and spell slot indices start at zero."""

START_GOLD = 0
START_GEMS = 25
BOSS_GEMS = 1

# XP từ cấp hiện tại lên cấp kế; mốc 5 → 6 giữ nguyên để không đổi các cấp sau.
EARLY_LEVEL_XP = (90, 135, 190, 260, 702)

# Player() is also used in menus. The campaign fills hp to max_hp on entry.
PLAYER = dict(hp=100, max_hp=180, mp=240, max_mp=240, level=1, xp=0, xp_next=EARLY_LEVEL_XP[0],
              power=1, defense=0, speed=120, potions_hp=5, potions_mp=3, skill_points=0)
DASH_DISTANCE = 110
DASH_DURATION = .24
DASH_COOLDOWN = .85
DASH_INVULNERABILITY = .30
SAVED_SPEED_RANGE = (80, 180)
SAVED_MP_FLOOR = 120
MP_REGEN = 6.0
AUTO_HP_THRESHOLD = .45
AUTO_MP_THRESHOLD = .20
XP_FACTOR = 1.32
XP_INCREMENT = 25
POINTS_PER_LEVEL = 1
UPGRADE_MAX_HP = 25
UPGRADE_HEAL = 35
UPGRADE_MAX_MP = 20
UPGRADE_RESTORE_MP = 30
UPGRADE_POWER = 1
UPGRADE_DEFENSE = 1
UPGRADE_SPEED = 4
UPGRADE_SPEED_CAP = 135

# Power granted when entering each area, in addition to relics and the final bonus.
AREA_POWER = (0, 1, 1, 4)
MAP4_MAX_HP_BONUS = 30
MAP4_POWER_BONUS = 2
LEGACY_FINAL_STATS = dict(max_hp=204, max_mp=256, power=5, defense=0, speed=120)
RELIC_BONUS = dict(max_hp=6, max_mp=4, power=1)
BOSS_RELICS = [
    dict(name='BÁU VẬT SINH MỆNH', bonuses=RELIC_BONUS.copy(), color=(113, 220, 111)),
    dict(name='BÁU VẬT ĐỘC TỐ', bonuses=RELIC_BONUS.copy(), color=(154, 226, 73)),
    dict(name='BÁU VẬT BĂNG TÂM', bonuses=RELIC_BONUS.copy(), color=(104, 221, 255)),
    dict(name='BÁU VẬT HỎA NGUYÊN', bonuses=RELIC_BONUS.copy(), color=(255, 104, 52)),
]
PLAYER_SKINS = {
    'classic': dict(name='ÁO CHOÀNG CỔ ĐIỂN', price=0, tint=(255, 255, 255, 255)),
    'forest': dict(name='LINH HỒN RỪNG', price=120, tint=(190, 255, 180, 255)),
    'ice': dict(name='BĂNG TÂM', price=180, tint=(165, 220, 255, 255)),
    'fire': dict(name='HỎA NGUYÊN', price=240, tint=(255, 175, 145, 255)),
}

# Combat scales. Slot and school multipliers apply after spell_damage().
SPELL_BASE = 8
SPELL_PER_POWER = 3
SPELL_DAMAGE_MULTIPLIER = 1.40
SOUL_HEALTH_MULTIPLIER = 1.75
SOUL_DAMAGE_MULTIPLIER = 1.50
STAFF_BASE = 6
STAFF_PER_POWER = 1
DEFENSE_REDUCTION = 2
BROKEN_ARMOR_MULTIPLIER = 1.25
FIRE_VS_ICE_MULTIPLIER = 1.5
NIGHT_SPEED_BONUS = .15
NIGHT_DAMAGE_BONUS = .25
POISON_DAMAGE = 4
BURN_DAMAGE = 5
BOSS_PHASE_THRESHOLD = .48
# Sát thương gốc mỗi lần trúng đòn boss, từ map 1 đến map 4.
BOSS_DAMAGE = (13, 17, 21, 25)


def spell_damage(power, *, campaign=True):
    base = SPELL_BASE + power * SPELL_PER_POWER
    return round(base * SPELL_DAMAGE_MULTIPLIER) if campaign else base


def staff_damage(power):
    return STAFF_BASE + power * STAFF_PER_POWER


def next_level_xp(previous, *, level):
    if 1 <= level <= len(EARLY_LEVEL_XP):
        return EARLY_LEVEL_XP[level - 1]
    return int(previous * XP_FACTOR + XP_INCREMENT)


# Bỏ vị trí thứ ba mỗi cụm, giữ ID và tọa độ cũ cho bản lưu.
ENEMY_SLOT_COUNT = 36
ENEMY_SPAWN_IDS = tuple(i for i in range(ENEMY_SLOT_COUNT) if i % 3 != 2)
ENEMY_COUNT = len(ENEMY_SPAWN_IDS)
ENEMY_GOLD = (2, 2, 3, 3)
BOSS_GOLD = (46, 60, 72, 88)
CLEAR_GOLD = (34, 46, 52, 64)
REPLAY_GOLD = (8, 10, 12, 15)  # once per completed area, after crossing the gate
REPLAY_DIVISOR = 3  # upper bound on replay income
ENEMY_XP = (18, 23, 28, 33)
BOSS_XP = (180, 240, 300, 360)
QUEST_GOALS = (8, 10, 12, 14)
QUEST_REWARDS = ((0, 80, 1, 1), (0, 100, 1, 1), (0, 125, 1, 1), (0, 180, 1, 1))
DROP_CHANCE = .12
HP_SHARE = .58
POTION_CAP = 8
POTION_HP = 55
POTION_MP = 45
BUY_DELAY = .45

# hp, max hp, speed, contact damage, hitbox width, height
ENEMY_STATS = {
    'slime': (24, 27, 26, 7, 11, 10), 'goblin': (38, 38, 36, 10, 12, 16),
    'skeleton': (48, 48, 31, 12, 12, 17), 'bat': (22, 22, 48, 8, 11, 10),
    'ice': (58, 58, 25, 14, 13, 18), 'demon': (68, 68, 38, 16, 14, 18),
}
ENEMY_DAMAGE_BONUS = (4, 6, 14, 19)


def enemy_stats(kind, area):
    hp, maximum, speed, damage, w, h = ENEMY_STATS[kind]
    return (int(hp * 1.4) + area * 22, int(maximum * 1.4) + area * 22,
            speed * 1.18 + area * 4, damage + ENEMY_DAMAGE_BONUS[area], w, h)


BOSS_HP = (420, 650, 880, 1110)
BOSS_DPS_LIMIT = .115
# Elemental slots in key order Q E R T C B N Z. X and Y are shared.
SLOT_IDS = {
    'FIRE':  (1, 5, 8, 9, 7, 16, 14, 13),
    'ICE':   (1, 6, 8, 10, 13, 16, 19, 23),
    'STORM': (1, 2, 3, 4, 8, 10, 13, 16),
    'WATER': (1, 2, 5, 7, 8, 13, 16, 18),
    'WIND':  (1, 8, 10, 12, 18, 19, 21, 22),
    'EARTH': (1, 2, 3, 4, 8, 14, 16, 19),
    'LIGHT': (1, 2, 5, 7, 8, 15, 18, 19),
    'DARK':  (2, 3, 4, 5, 8, 9, 10, 12),
}
RESERVE_IDS = {
    'FIRE': (12, 10, 19, 25, 23), 'ICE': (27,), 'STORM': (21, 26, 27),
    'WATER': (21, 22, 25, 26, 27), 'WIND': (23, 27), 'EARTH': (22, 23, 24, 27),
    'LIGHT': (20, 23, 27), 'DARK': (13, 14, 15, 19, 23, 25, 26, 27, 24),
}
# Hit times, ground offsets, radius, practice power per hit and visual duration.
# Campaign power still comes from SLOT_POWER and is divided among the hits.
SIGNATURE_STRIKES = {
    'FIRE_28':  ((.42, .74), (0, 0), 82, 3, 1.28),
    'FIRE_29':  ((.58, .94), (0, 0), 88, 3, 1.56),
    'ICE_28':   ((.26, .40, .54, .68), (0, 0, 0, 0), 75, 1, 1.12),
    'ICE_29':   ((.35, .59, .83), (-54, 0, 54), 80, 2, 1.42),
    'STORM_28': ((.29, .51, .72), (-12, 0, 12), 87, 2, 1.18),
    'STORM_29': ((.40, .61, .93), (0, 0, 0), 93, 2, 1.36),
    'WATER_28': ((.48,), (0,), 92, 7, 1.10),
    'WATER_29': ((.62, .87), (-27, 26), 99, 3, 1.48),
    'WIND_28':  ((.36, .67), (32, -22), 97, 3, 1.26),
    'WIND_29':  ((.76,), (0,), 104, 7, 1.24),
    'EARTH_28': ((.56,), (0,), 78, 7, 1.28),
    'EARTH_29': ((.62,), (0,), 84, 7, 1.48),
    'LIGHT_28': ((.28, .48, .71), (-32, 0, 32), 85, 2, 1.27),
    'LIGHT_29': ((.42,), (0,), 92, 7, 1.06),
    'DARK_28':  ((.24, .63), (0, 0), 72, 3, 1.22),
    'DARK_29':  ((.32, .51, .75), (0, 0, 0), 77, 2, 1.35),
}
SLOT_LEVELS = (1, 1, 1, 2, 3, 4, 5, 7)
SLOT_MP = (7, 10, 12, 20, 23, 26, 32, 38)
SLOT_CD = (.68, 1.2, 1.5, 4., 4.5, 5., 6.5, 8.)
SLOT_POWER = (1.5, 1.9, 2.3, 3.8, 4.2, 4.6, 5., 6.)
SCHOOL_POWER = (.93, .86, .80, .94, .80, .89, .96, 1.03)

TIER_LEVELS = (1, 4, 6)
GROUPS = {'potion': 'Bình', 'charm': 'Bùa', 'staff': 'Trượng', 'coat': 'Áo',
          'hat': 'Mũ', 'boots': 'Giày', 'ring': 'Nhẫn', 'book': 'Sách'}


def _item(key, name, group, tier, price, *, slots=(), bonus=0., **stats):
    return dict(id=key, name=name, group=group, tier=tier, level=TIER_LEVELS[tier - 1],
                price=price, stats=stats, slots=slots, bonus=bonus)


# A first clear pays 80–152 coins. The top equipment costs two to three clears.
ITEMS = (
    _item('hp', 'Bình Hồng Lộ', 'potion', 1, 125),
    _item('mp', 'Bình Lam Tinh', 'potion', 1, 114),
    _item('ward', 'Bùa Mai Rùa', 'charm', 1, 72, defense=1, speed=-3),
    _item('breeze', 'Bùa Lướt Mây', 'charm', 1, 65, speed=12, max_mp=-12),
    _item('vigor', 'Bùa Rễ Sâu', 'charm', 2, 88, max_hp=32, max_mp=-16),
    _item('ember', 'Bùa Tro Hồng', 'charm', 3, 110, power=1, max_hp=-14),
    _item('focus', 'Trượng Tầm Gửi', 'staff', 1, 124, power=1, max_mp=-20),
    _item('quartz', 'Trượng Thạch Anh', 'staff', 2, 212, power=1, max_mp=18, speed=-5),
    _item('sun', 'Trượng Nhật Thực', 'staff', 3, 338, power=2, max_hp=-20),
    _item('armor', 'Áo Vỏ Cây', 'coat', 1, 105, defense=1, speed=-2),
    _item('silk', 'Áo Tơ Trăng', 'coat', 2, 195, max_hp=26, max_mp=12, speed=-4),
    _item('basalt', 'Áo Huyền Nham', 'coat', 3, 329, defense=2, speed=-8),
    _item('reed', 'Mũ Cỏ Lau', 'hat', 1, 80, max_mp=16),
    _item('mist', 'Mũ Sương Mai', 'hat', 2, 181, max_mp=36, max_hp=-6),
    _item('crown', 'Miện Sao Băng', 'hat', 3, 308, max_mp=54, speed=-4),
    _item('sail', 'Hài Buồm Nâu', 'boots', 1, 86, speed=5),
    _item('wing', 'Hài Cánh Én', 'boots', 2, 182, speed=11, max_mp=-10),
    _item('comet', 'Hài Sao Chổi', 'boots', 3, 306, speed=16, max_hp=-10),
    _item('bud', 'Nhẫn Mầm Non', 'ring', 1, 94, max_hp=12),
    _item('tide', 'Nhẫn Thủy Triều', 'ring', 2, 202, max_hp=20, max_mp=18, speed=-3),
    _item('heart', 'Nhẫn Tim Núi', 'ring', 3, 322, max_hp=44, max_mp=-24),
    _item('primer', 'Sơ Pháp', 'book', 1, 117, slots=(0, 1), bonus=.08, max_mp=-8),
    _item('codex', 'Tam Thức', 'book', 2, 190, slots=(2, 3, 4), bonus=.12, speed=-3),
    _item('grimoire', 'Cấm Thư', 'book', 3, 315, slots=(5, 6, 7), bonus=.16, max_hp=-12),
)
