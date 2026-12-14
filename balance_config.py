"""Shared campaign numbers. Area and spell slot indices start at zero."""

START_GOLD = 0
ENEMY_COUNT = 36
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
SLOT_IDS = (1, 3, 6, 10, 14, 8, 20, 27)
SLOT_LEVELS = (1, 1, 2, 3, 4, 4, 5, 7)
SLOT_MP = (7, 12, 16, 20, 23, 26, 32, 38)
SLOT_CD = (.68, 1.5, 2.6, 4., 4.5, 5., 6.5, 8.)
SLOT_POWER = (1.5, 2.3, 3., 3.8, 4.2, 4.6, 5., 6.)
SCHOOL_POWER = (1., 1.07, .94, .945, .90, 1.065, .98, 1.09)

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
