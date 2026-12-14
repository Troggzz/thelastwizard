"""Khai báo chung cho nhận diện, hướng dẫn và phép cố định."""
from dataclasses import dataclass
from typing import Optional
from spell_specs import MANA_COSTS, SPELL_COOLDOWNS

import kit_path
from gesture_kit import POSES, SIGNS as FINGERS

STROKES = {'O':'E','Z':'Q','V':'GRAVITY','CARET':'METEOR','DOUBLE_V':'SWORDS'}

@dataclass(frozen=True)
class Action:
    start: str
    motion: str
    guide: str
    key: str
    name: str
    mana: int
    cooldown: float

ACTIONS = {
    'absorb': Action('open','fist','Xòe rồi nắm','GRAVITY','Trọng lực',MANA_COSTS['GRAVITY'],SPELL_COOLDOWNS['GRAVITY']),
    'burst': Action('fist','open','Nắm rồi xòe','E','Cầu lửa',MANA_COSTS['E'],1.7),
    'shoot': Action('gun','up','Tay súng nhấc lên','STORM_SPEAR','Thương sét',12,1.5),
    'push': Action('open','push','Xòe đẩy tới','WIND_02','Gió',16,2.6),
    'slash': Action('open','wave','Vẫy ngang qua lại','SWORDS','Mưa kiếm',MANA_COSTS['SWORDS'],SPELL_COOLDOWNS['SWORDS']),
    'heal': Action('thumb','hold','Giơ ngón cái','RESTORE','Hồi máu',20,5),
}


@dataclass(frozen=True)
class Binding:
    action: str                 # attack | Q | E | R | SOUL | potion_hp | potion_mp
    label: str                  # tên hiển thị trong game
    hold: float                 # thời gian giữ ổn định trước khi kích hoạt (giây)
    repeat: Optional[float]     # nếu giữ tiếp, lặp lại sau bao lâu (None = một lần)


BINDINGS: dict[str, Binding] = {
    "four": Binding("R", "4 ngón: phép R", 0.18, 1.20),
    "one":   Binding("Q", "1 ngón: phép Q", 0.12, 0.40),
    "two":   Binding("SOUL", "2 ngón: Gọi Hồn", 0.30, None),
    "three": Binding("E", "3 ngón: phép E", 0.15, 1.00),
    "rock":  Binding("potion_mp", "Trỏ + út: bình năng lượng", 0.60, None),
}
