"""PHÁP SƯ CUỐI CÙNG - Trò chơi nhập vai hành động 2D

Python 3.10+ / Pygame. Tài nguyên đi kèm trong assets.
Trò chơi hiển thị ở độ phân giải 480x270 và phóng theo màn hình.
"""
from __future__ import annotations

import json
from functools import lru_cache
import math
import os
import random
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import pygame
from campaign import Campaign, NPCS
from presentation import Presentation
import melee_animation as melee
import stage_preview
import world_art
import day_cycle
from world_audio import WorldAudio
import ending
import prologue
import chapter_story
import hud_art
import gate_art
import actor_art
import training
import balance_config as cfg
import market
import fire_vfx
import story_pages
import menu_hand
from hand_actions import ACTIONS, POSES
import market_view
import element_view
import journey_spells
from control_bindings import Controls, MOTIONS
from control_view import ControlView
from quick_view import QuickView
import camera_preview
import stick_view
import lab_compare
from lab_playback import Playback
import impact_art
import spell_lighting
import familiar_contact
from soul_magic import Souls, COST as SOUL_COST
import soul_art
import enemy_respawn
from v41_solo_panel import draw_solo_panel
from spell_specs import (PLAYER_REACH, BOSS_REACH, GRAVITY_IMPACT, SWORD_HIT_TIMES, METEOR_IMPACT,
                         SPELL_DURATIONS, SPELL_COSTS, SPELL_COOLDOWNS, MANA_COSTS, DRAGON_REFUND)

try:  # Điều khiển bằng cử chỉ tay là tính năng tùy chọn.
    from gesture_control import BINDINGS as GESTURE_BINDINGS, GestureController as TwoHandController
    from solo_gesture import SoloGestureController as GestureController
except Exception:  # noqa: BLE001 - thiếu file/thư viện thì game vẫn chạy bằng bàn phím
    GestureController = None  # type: ignore[assignment]
    TwoHandController = None
    GESTURE_BINDINGS = {}

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
BASE_W, BASE_H = 480, 270
FPS = 60
SAVE_PATH = Path(__file__).with_name("save.json")
TITLE = "PHÁP SƯ CUỐI CÙNG"


def effect_settings():
    path = SAVE_PATH.with_name('settings.json')
    try:
        data = json.loads(path.read_text(encoding='utf-8-sig'))
        return data if isinstance(data, dict) else None
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        return None


HAND_FX_LABELS = ('Tắt', 'Nhẹ', 'Vừa', 'Rõ')
HAND_FX_BUTTON = pygame.Rect(381, 247, 97, 20)
HAND_FX_OPTIONS = tuple(pygame.Rect(183 + 48*i, 197, 46, 16) for i in range(4))


CONTROLS_BUTTON = pygame.Rect(3, 247, 96, 20)
CAMERA_BUTTON = pygame.Rect(130, 218, 220, 16)


def persist_effects(reduced, hand_fx_level=None, controls=None):
    data = effect_settings()
    if data is None:
        return False
    if controls is not None:
        data['controls'] = controls
    data['reduced_effects'] = reduced
    if hand_fx_level is not None:
        data['hand_fx_level'] = hand_fx_level
    path = SAVE_PATH.with_name('settings.json')
    temp = path.with_suffix('.json.tmp')
    try:
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        temp.replace(path)
        return True
    except OSError:
        return False


pygame.init()
pygame.display.set_caption(TITLE)


def window_size(desktop):
    # Reserve the title bar and taskbar and preserve the 16:9 canvas.
    w, h = desktop
    unit = min(120, (w-24)//16, (h-80)//9)
    return 16*max(30, unit), 9*max(30, unit)


WINDOW_W, WINDOW_H = window_size(pygame.display.get_desktop_sizes()[0])
WINDOW = pygame.display.set_mode((WINDOW_W, WINDOW_H))
CANVAS = pygame.Surface((BASE_W, BASE_H))
CLOCK = pygame.time.Clock()

# Segoe UI / Arial include Vietnamese diacritics on Windows.
def ui_font(size: int, bold: bool = True):
    return pygame.font.SysFont("segoeui", size, bold=bold) or pygame.font.Font(None, size)

FONT_HUD = ui_font(5)
FONT_TINY = ui_font(6)
FONT_SMALL = ui_font(7)
FONT = ui_font(8)
FONT_MED = ui_font(10)
FONT_BIG = ui_font(15)
FONT_TITLE = ui_font(22)

WHITE = (245, 240, 255)
GOLD = (255, 207, 92)
PURPLE = (174, 105, 255)
CYAN = (96, 220, 255)
RED = (242, 82, 96)
GREEN = (106, 225, 135)
DARK = (10, 12, 30)

AREAS = [
    {
        "name": "RỪNG TINH LINH",
        "subtitle": "Phong ấn Sinh Mệnh đang bị bóng tối điều khiển",
        "boss": "CỔ THỤ THỨC TỈNH",
        "boss_title": "Người bảo vệ khu rừng bị bóng tối điều khiển",
        "sky": (20, 28, 74), "far": (36, 50, 112), "near": (27, 47, 68),
        "ground": (48, 73, 68), "accent": (140, 83, 255),
        "enemy": ["slime", "goblin", "goblin"],
        "enemy_art": ("slime-lightning", "tree", "mushroom"),
        "boss_color": (74, 178, 99), "boss_kind": "goblin", "gem": "MẢNH PHONG ẤN SINH MỆNH",
        "boss_style": "roots",
        "boss_frame_prefix": "thu_than_co_moc",
        "quest_name": "Diệt 8 quái rừng",
        "quest_goal": cfg.QUEST_GOALS[0], "quest_reward": cfg.QUEST_REWARDS[0],
        "story": "Aetheria từng được Hội Pháp Sư Cổ Đại bảo vệ bằng Trái Tim Nguyên Sơ. Ma Vương Varkhan phá vỡ bốn phong ấn; người thầy của Elandor hy sinh và trao cây trượng cổ cho học trò cuối cùng. Tại đây, phong ấn Sinh Mệnh khiến Cổ Thụ hóa điên cuồng. Hãy giải thoát cho bà và lấy mảnh phong ấn đầu tiên.",
        "epilogue": "Cổ Thụ: “Ánh sáng đã trở lại. Hãy mang mảnh phong ấn Sinh Mệnh đi. Bóng tối dưới lòng đất đang chờ con.”",
    },
    {
        "name": "HẦM NGỤC VỌNG ÂM",
        "subtitle": "Lần theo dấu vết phong ấn Độc Tố trong hầm sâu",
        "boss": "CHÚA TỂ ĐỘC DƯỢC",
        "boss_title": "Pháp sư nghiên cứu độc dược bị tha hóa",
        "sky": (24, 16, 47), "far": (49, 31, 75), "near": (40, 31, 54),
        "ground": (67, 51, 57), "accent": (190, 87, 255),
        "enemy": ["skeleton", "bat", "skeleton"],
        "enemy_art": ("skeleton-lightning", "bat", "mage"),
        "boss_color": (143, 222, 91), "boss_kind": "skeleton", "gem": "MẢNH PHONG ẤN ĐỘC TỐ",
        "boss_style": "poison",
        "boss_frame_prefix": "doc_xa_ham_nguc",
        "quest_name": "Dọn dẹp phòng thí nghiệm",
        "quest_goal": cfg.QUEST_GOALS[1], "quest_reward": cfg.QUEST_REWARDS[1],
        "story": "Phong ấn Độc Tố bị phá hủy, khí độc từ phòng thí nghiệm tràn vào Hầm Ngục Vọng Âm. Chúa Tể Độc Dược từng tìm thuốc giải cho năng lượng hắc ám, nhưng chất độc đã chiếm lấy ông. Hãy xuống hầm sâu, tìm nguồn độc và giải thoát cho ông.",
        "epilogue": "Chúa Tể Độc Dược: “Ta đã thất bại... nhưng con vẫn còn cơ hội. Đừng để chuyện này lặp lại.”",
    },
    {
        "name": "VƯƠNG QUỐC BĂNG GIÁ",
        "subtitle": "Giải thoát nữ hoàng và phong ấn Băng Tâm",
        "boss": "NỮ HOÀNG BĂNG SƯƠNG",
        "boss_title": "Người bảo vệ tự đóng băng để giữ phong ấn",
        "sky": (18, 44, 84), "far": (54, 101, 148), "near": (38, 81, 116),
        "ground": (110, 151, 171), "accent": (88, 215, 255),
        "enemy": ["ice", "bat", "ice"],
        "enemy_art": ("skeleton-ice", "slime-ice", "knight-ice"),
        "boss_color": (114, 204, 255), "boss_kind": "ice", "gem": "MẢNH PHONG ẤN BĂNG TÂM",
        "boss_style": "ice",
        "boss_frame_prefix": "cu_long_bang_gia",
        "quest_name": "Giải thoát 12 linh băng",
        "quest_goal": cfg.QUEST_GOALS[2], "quest_reward": cfg.QUEST_REWARDS[2],
        "story": "Phong ấn Băng Tâm bị tổn thương đã bao phủ vương quốc trong mùa đông vĩnh cửu. Nữ Hoàng Băng Sương tự đóng băng mình để giữ phong ấn, nhưng bóng tối biến sự hy sinh ấy thành lời nguyền. Hãy vượt bão tuyết và giải thoát cho bà.",
        "epilogue": "Nữ Hoàng Băng Sương: “Con đã giải thoát vương quốc. Sức mạnh không nằm ở sự kiểm soát, mà ở ý chí bảo vệ.”",
    },
    {
        "name": "PHÁO ĐÀI MA VƯƠNG",
        "subtitle": "Truy tìm sự thật về Varkhan và Trái Tim Nguyên Sơ",
        "boss": "HỎA NGỤC MA VƯƠNG VARKHAN",
        "boss_title": "Cựu pháp sư cổ đại bị tham vọng thiêu đốt",
        "sky": (54, 12, 37), "far": (93, 26, 62), "near": (62, 25, 43),
        "ground": (83, 43, 54), "accent": (255, 86, 123),
        "enemy": ["demon", "skeleton", "demon"],
        "enemy_art": ("knight", "skeleton-fire", "slime-fire"),
        "boss_color": (218, 74, 111), "boss_kind": "demon", "gem": "MẢNH PHONG ẤN HỎA NGUYÊN",
        "boss_style": "fire",
        "boss_frame_prefix": "ma_vuong_hoa_nguc",
        "quest_name": "Tiêu diệt 14 quân ma",
        "quest_goal": cfg.QUEST_GOALS[3], "quest_reward": cfg.QUEST_REWARDS[3],
        "story": "Sau khi bốn phong ấn suy yếu, Varkhan, cựu pháp sư của Hội, muốn kiểm soát mọi nguồn ma lực để tạo ra một thế giới hoàn hảo. Tham vọng khiến ông hóa thành Ma Vương và phá hủy cân bằng Aetheria. Hãy đánh bại Varkhan, lấy mảnh Hỏa Nguyên và khôi phục Trái Tim.",
        "epilogue": "Varkhan: “Ta từng tin phép thuật có thể cứu tất cả.”\nElandor: “Người không thiếu sức mạnh; người đã quên lý do mình bắt đầu.”",
    },
]

BOSS_PLAYER_ATTACK_FRAMES = {
    "roots": (4, 5, 6),
    "ice": (5,),
    "fire": (4, 5),
}
ENEMY_CONSUMABLE_DROP_CHANCE = cfg.DROP_CHANCE
MAP4_MAX_HP_BONUS = cfg.MAP4_MAX_HP_BONUS
MAP4_POWER_BONUS = cfg.MAP4_POWER_BONUS
LEGACY_FINAL_STATS = cfg.LEGACY_FINAL_STATS
BOSS_RELICS = cfg.BOSS_RELICS
PLAYER_SKINS = cfg.PLAYER_SKINS
SKIN_IDS = list(PLAYER_SKINS)
TRAIN_RECT = pygame.Rect(261, 174, 96, 21)
STAGE_RECT = pygame.Rect(363, 174, 96, 21)
MAIN_START_RECT = pygame.Rect(261, 143, 198, 24)
MAIN_SHOP_RECT = pygame.Rect(261, 201, 198, 20)
SHOP_CARD_RECTS = [
    pygame.Rect(34, 57, 199, 63), pygame.Rect(247, 57, 199, 63),
    pygame.Rect(34, 130, 199, 63), pygame.Rect(247, 130, 199, 63),
]
SHOP_ACTION_RECT = pygame.Rect(125, 204, 230, 28)
SHOP_BACK_RECT = pygame.Rect(170, 244, 140, 20)

# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------
def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))

def tint_sprite(sprite: pygame.Surface, tint: tuple[int, int, int, int]) -> pygame.Surface:
    tinted = sprite.copy()
    tinted.fill(tint, special_flags=pygame.BLEND_RGBA_MULT)
    return tinted


def fit_surface(image: pygame.Surface, size: tuple[int, int]) -> pygame.Surface:
    scale = min(size[0] / image.get_width(), size[1] / image.get_height())
    fitted_size = (max(1, int(image.get_width() * scale)),
                   max(1, int(image.get_height() * scale)))
    return pygame.transform.scale(image, fitted_size)


# Text is drawn as a high-resolution overlay after the pixel-art scene is scaled.
# This keeps the scenery crisp while making Vietnamese UI text smooth and readable.
TEXT_QUEUE: list[tuple] = []
UI_FONT_CACHE: dict[tuple[int, bool], pygame.font.Font] = {}

def draw_text(surface: pygame.Surface, text: str, x: int, y: int,
              color=WHITE, font=FONT, center=False, shadow=True) -> None:
    # Keep layout coordinates in the 480x270 game canvas; render glyphs at
    # native 1920x1080 resolution in Game.render().
    TEXT_QUEUE.append((str(text), int(x), int(y), color, font.get_height(), bool(center), bool(shadow)))

@lru_cache(maxsize=768)
def _glyph(font, text, color):
    return font.render(text, True, color)


def flush_ui_text(target: pygame.Surface) -> None:
    scale_x = target.get_width() / BASE_W
    scale_y = target.get_height() / BASE_H
    for text, x, y, color, logical_height, center, shadow in TEXT_QUEUE:
        px_size = max(9, round(logical_height * scale_y))
        key = (px_size, True)
        font_obj = UI_FONT_CACHE.get(key)
        if font_obj is None:
            font_path = pygame.font.match_font('segoeui') or pygame.font.match_font('arial')
            font_obj = pygame.font.Font(font_path, px_size) if font_path else pygame.font.Font(None, px_size)
            font_obj.set_bold(True)
            UI_FONT_CACHE[key] = font_obj
        image = _glyph(font_obj,text,tuple(color))
        rect = image.get_rect()
        if center:
            rect.center = (round(x * scale_x), round(y * scale_y))
        else:
            rect.topleft = (round(x * scale_x), round(y * scale_y))
        if shadow:
            shadow_img = _glyph(font_obj,text,(8,8,22))
            target.blit(shadow_img, rect.move(max(1, round(scale_x)), max(1, round(scale_y))))
        target.blit(image, rect)
    TEXT_QUEUE.clear()


def panel(surface: pygame.Surface, rect: pygame.Rect, fill=(12, 15, 39, 225),
          border=(119, 91, 185), width=1) -> None:
    layer = pygame.Surface(rect.size, pygame.SRCALPHA)
    layer.fill(fill)
    surface.blit(layer, rect.topleft)
    pygame.draw.rect(surface, border, rect, width)
    pygame.draw.rect(surface, (35, 30, 65), rect.inflate(-4, -4), 1)
    # pixel corner ornaments
    for px, py in [(rect.left + 3, rect.top + 3), (rect.right - 5, rect.top + 3),
                   (rect.left + 3, rect.bottom - 5), (rect.right - 5, rect.bottom - 5)]:
        surface.fill(GOLD, (px, py, 2, 2))


def bar(surface: pygame.Surface, x: int, y: int, w: int, h: int,
        value: float, maximum: float, color, label: str = "") -> None:
    pygame.draw.rect(surface, (14, 13, 28), (x, y, w, h))
    pygame.draw.rect(surface, (117, 117, 150), (x, y, w, h), 1)
    ratio = 0 if maximum <= 0 else clamp(value / maximum, 0, 1)
    if ratio > 0:
        pygame.draw.rect(surface, color, (x + 1, y + 1, int((w - 2) * ratio), h - 2))
        pygame.draw.line(surface, tuple(min(255, c + 50) for c in color),
                         (x + 2, y + 1), (x + int((w - 2) * ratio), y + 1))
    if label:
        draw_text(surface, label, x + w // 2, y + h // 2, WHITE, FONT_SMALL, True)


def save_json(data: dict) -> bool:
    try:
        staging = SAVE_PATH.with_suffix('.json.tmp')
        staging.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        staging.replace(SAVE_PATH)
        return True
    except OSError:
        return False


def load_json() -> Optional[dict]:
    try:
        if SAVE_PATH.exists():
            return json.loads(SAVE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return None

# -----------------------------------------------------------------------------
# Game entities
# -----------------------------------------------------------------------------
@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    color: tuple
    size: int = 2

    def update(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 38 * dt
        self.life -= dt


@dataclass
class Projectile:
    x: float
    y: float
    vx: float
    damage: int
    color: tuple
    radius: int = 3
    splash: int = 0
    owner: str = "player"
    life: float = 2.5
    vy: float = 0.0
    effect: str = ""
    origin_x: Optional[float] = None
    reach: float = math.inf


@dataclass
class Enemy:
    x: float
    y: float
    kind: str
    hp: int
    max_hp: int
    speed: float
    damage: int
    w: int = 12
    h: int = 15
    direction: int = -1
    attack_timer: float = 0.0
    hurt_timer: float = 0.0
    dead: bool = False
    anim_time: float = 0.0
    attack_anim: float = 0.0
    attack_cooldown: float = 0.0
    knockback: float = 0.0
    knockback_vx: float = 0.0
    death_timer: float = 0.0
    patrol_origin: float = 0.0
    patrol_phase: float = 0.0
    frozen: float = 0.0
    moving: bool = False
    walk_distance: float = 0.
    ranged_attack: bool = False
    hp_visible: float = 0.
    walk_phase: float = 0.
    stagger: float = 0.
    armor_broken: float = 0.
    recoil: Optional[tuple] = None
    summon_contact: Optional[tuple] = None
    airborne_ground: Optional[float] = None
    spawn_id: int = -1


@dataclass
class LootDrop:
    x: float
    y: float
    kind: str
    relic_index: int = -1
    life: float = 24.0
    age: float = 0.0
    vy: float = -34.0
    collected: bool = False


@dataclass
class Boss:
    x: float
    y: float
    name: str
    hp: int
    max_hp: int
    color: tuple
    kind: str = "demon"
    style: str = "fire"
    phase: int = 1
    attack_timer: float = 1.2
    attack_anim: float = 0.0
    hurt_timer: float = 0.0
    dead: bool = False
    attack_index: int = 0
    finish_timer: float = 0.0
    finish_duration: float = 2.6


@dataclass
class BossHazard:
    x: float
    y: float
    radius: int
    damage: int
    color: tuple
    effect: str
    telegraph: float = 0.72
    active_timer: float = 1.05
    damage_timer: float = 0.0
    telegraph_duration: float = 0.72
    damage_interval: float = 0.78
    origin_x: Optional[float] = None


@dataclass
class LightningArc:
    points: list[tuple[float, float]]
    life: float = 0.18


@dataclass
class SpellEffect:
    kind: str
    x: float
    y: float
    color: tuple
    radius: int
    duration: float
    life: float


@dataclass
class Player:
    x: float = 40
    y: float = 190
    vx: float = 0
    vy: float = 0
    hp: int = cfg.PLAYER['hp']
    max_hp: int = cfg.PLAYER['max_hp']
    mp: float = cfg.PLAYER['mp']
    max_mp: int = cfg.PLAYER['max_mp']
    level: int = cfg.PLAYER['level']
    xp: int = cfg.PLAYER['xp']
    xp_next: int = cfg.PLAYER['xp_next']
    power: int = cfg.PLAYER['power']
    defense: int = cfg.PLAYER['defense']
    speed: float = cfg.PLAYER['speed']
    potions_hp: int = cfg.PLAYER['potions_hp']
    potions_mp: int = cfg.PLAYER['potions_mp']
    skill_points: int = cfg.PLAYER['skill_points']
    facing: int = 1
    on_ground: bool = False
    attack_cd: float = 0
    attack_anim: float = 0
    attack_facing: int = 1
    attack_pending: bool = False
    dash_cd: float = 0.
    dash_time: float = 0.
    dash_echo: float = 0.
    dash_origin: tuple = (0.,0.)
    dash_facing: int = 1
    spell_cd: dict = field(default_factory=lambda: {"Q": 0.0, "E": 0.0, "R": 0.0})
    invuln: float = 0
    poison_timer: float = 0.0
    burn_timer: float = 0.0
    slow_timer: float = 0.0
    poison_tick_timer: float = 0.0
    burn_tick_timer: float = 0.0


def make_area_background(area_index: int) -> pygame.Surface:
    """Create a distinct pixel-art backdrop for each story region."""
    rng = random.Random(7400 + area_index)
    surf = pygame.Surface((620, 349)).convert()
    palettes = [
        ((12, 30, 54), (28, 75, 79), (46, 91, 75)),       # spirit forest
        ((12, 10, 27), (42, 31, 57), (69, 51, 65)),       # echo dungeon
        ((18, 48, 83), (65, 117, 158), (151, 195, 218)),  # frozen kingdom
        ((32, 8, 27), (87, 20, 39), (111, 38, 48)),       # demon fortress
    ]
    top, mid, low = palettes[area_index]
    for y in range(349):
        t = y / 348
        col = tuple(int(top[c] * (1-t) + mid[c] * t) for c in range(3))
        pygame.draw.line(surf, col, (0, y), (619, y))
    # Distant silhouettes and a low horizon.
    if area_index == 0:
        # Ancient trees, luminous crowns and hanging vines.
        for x in range(-20, 660, 78):
            trunk_w = rng.randint(13, 23)
            trunk_h = rng.randint(120, 190)
            pygame.draw.rect(surf, (25, 48, 49), (x, 250-trunk_h, trunk_w, trunk_h))
            pygame.draw.rect(surf, (53, 77, 61), (x+4, 250-trunk_h+18, 4, trunk_h-18))
            for _ in range(5):
                cx, cy = x+rng.randint(-25, 35), 250-trunk_h+rng.randint(-22, 45)
                pygame.draw.circle(surf, rng.choice([(25,68,68),(31,91,78),(45,105,83)]), (cx,cy), rng.randint(19,31))
            if rng.random() < .65:
                vx = x + rng.randint(2, trunk_w)
                pygame.draw.line(surf, (38, 105, 85), (vx, 80), (vx+rng.randint(-8,8), 175), 2)
        for x in range(25, 620, 65):
            pygame.draw.ellipse(surf, (34, 86, 76), (x, 230, 52, 28))
            pygame.draw.ellipse(surf, (92, 198, 151), (x+14, 236, 8, 5))
            pygame.draw.circle(surf, (157, 245, 204), (x+18, 235), 2)
        for _ in range(38):
            x, y = rng.randrange(620), rng.randrange(35, 235)
            pygame.draw.circle(surf, (129, 236, 185), (x,y), 1)
    elif area_index == 1:
        # Masonry, ribs, archways and hanging chains.
        for y in range(22, 252, 28):
            shift = 0 if (y//28)%2 else 18
            for x in range(-20+shift, 640, 38):
                pygame.draw.rect(surf, (49, 42, 67), (x,y,36,25))
                pygame.draw.rect(surf, (75, 62, 87), (x,y,36,25), 1)
                pygame.draw.line(surf, (31, 28, 48), (x+4,y+20), (x+30,y+20), 1)
        for x in (95, 305, 505):
            pygame.draw.rect(surf, (23, 20, 39), (x,75,70,177))
            pygame.draw.arc(surf, (93, 76, 105), (x-5,42,80,90), 0, math.pi, 5)
            pygame.draw.rect(surf, (81, 65, 91), (x-5,83,8,168))
            pygame.draw.rect(surf, (81, 65, 91), (x+62,83,8,168))
        for x in (42, 250, 455, 580):
            pygame.draw.line(surf, (102, 103, 121), (x,0), (x,70), 2)
            pygame.draw.line(surf, (102, 103, 121), (x-5,68), (x+5,68), 2)
            pygame.draw.polygon(surf, (255, 139, 65), [(x,72),(x-7,88),(x,98),(x+7,88)])
            pygame.draw.circle(surf, (255, 193, 92), (x,86), 3)
    elif area_index == 2:
        # Snow peaks, frozen palace and crystal formations.
        for x in range(-40, 700, 105):
            peak = rng.randint(85, 150)
            pygame.draw.polygon(surf, (74, 119, 157), [(x,245),(x+55,peak),(x+120,245)])
            pygame.draw.polygon(surf, (210, 235, 246), [(x+55,peak),(x+35,peak+38),(x+52,peak+30),(x+72,peak+42)])
        pygame.draw.rect(surf, (43, 86, 126), (210,116,205,137))
        pygame.draw.polygon(surf, (68, 124, 166), [(190,120),(245,65),(300,120),(355,60),(430,120)])
        for x, h in [(235,70),(280,108),(355,118),(400,78)]:
            pygame.draw.rect(surf, (57, 105, 148), (x,150-h,18,h+103))
            pygame.draw.polygon(surf, (178, 222, 239), [(x-5,150-h),(x+9,130-h),(x+23,150-h)])
            pygame.draw.rect(surf, (20, 61, 102), (x+6,175-h//2,6,12))
        for x in range(25,620,53):
            h=rng.randint(18,42)
            pygame.draw.polygon(surf, (111, 193, 222), [(x,250),(x+9,250-h),(x+18,250)])
            pygame.draw.line(surf, (215,245,255), (x+9,250-h),(x+9,245),1)
        for _ in range(55):
            x,y=rng.randrange(620),rng.randrange(245)
            surf.set_at((x,y),(205,235,255))
    else:
        # Black fortress, jagged towers, lava river and ember sky.
        pygame.draw.circle(surf, (133, 35, 55), (480, 78), 43)
        pygame.draw.circle(surf, (197, 63, 67), (480, 78), 30, 2)
        for x, w, h in [(-5,70,145),(75,62,105),(165,78,165),(280,68,125),(390,82,184),(520,76,150)]:
            pygame.draw.rect(surf, (27, 19, 35), (x,245-h,w,h))
            pygame.draw.polygon(surf, (19, 13, 27), [(x-9,245-h),(x+w//2,205-h),(x+w+9,245-h)])
            for wx in range(x+12,x+w-5,19):
                pygame.draw.rect(surf, (230, 78, 67), (wx,245-h+35,5,12))
        pygame.draw.polygon(surf, (45, 15, 31), [(0,252),(80,238),(150,252),(235,235),(310,252),(400,236),(490,252),(620,238),(620,275),(0,275)])
        for x in range(15,620,43):
            pygame.draw.line(surf, (185, 48, 54), (x,260),(x+rng.randint(-12,12),278), rng.randint(2,4))
        for _ in range(45):
            x,y=rng.randrange(620),rng.randrange(240)
            surf.set_at((x,y),rng.choice([(255,111,62),(255,174,82),(190,52,66)]))
    # Distant silhouettes and foreground depth.
    pygame.draw.rect(surf, (18, 22, 38), (0, 252, 620, 97))
    if area_index == 0:
        for x in range(0,620,42):
            pygame.draw.ellipse(surf,(31,66,58),(x,244,54,22))
    elif area_index == 1:
        for x in range(0,620,40):
            pygame.draw.rect(surf,(39,34,51),(x,250,38,8))
    elif area_index == 2:
        pygame.draw.polygon(surf,(101,151,181),[(0,260),(120,249),(245,261),(370,250),(500,262),(620,251),(620,349),(0,349)])
        for x in range(12,620,65):
            pygame.draw.line(surf,(198,228,240),(x,266),(x+22,260),2)
    else:
        pygame.draw.polygon(surf,(64,24,40),[(0,265),(95,253),(180,267),(290,252),(390,267),(500,253),(620,265),(620,349),(0,349)])
        for x in range(30,620,80):
            pygame.draw.line(surf,(219,65,58),(x,272),(x+22,292),2)
    return surf


def make_fallback_mage(frame: int = 0) -> pygame.Surface:
    image = pygame.Surface((28, 36), pygame.SRCALPHA)
    bob = frame % 2
    # Hood, face, robe, belt, boots and staff.
    pygame.draw.polygon(image, (91, 45, 151), [(5,13+bob),(13,1),(24,13),(21,22),(7,22)])
    pygame.draw.rect(image, (236, 190, 145), (10,12+bob,9,9))
    pygame.draw.rect(image, (34, 24, 63), (8,21,13,11))
    pygame.draw.polygon(image, (105, 63, 180), [(8,21),(21,21),(26,34),(3,34)])
    pygame.draw.rect(image, (239, 194, 83), (9,25,12,2))
    pygame.draw.rect(image, (48, 34, 67), (6,33,7,3))
    pygame.draw.rect(image, (48, 34, 67), (17,33,7,3))
    pygame.draw.line(image, (205,174,123), (24,12),(27,34),2)
    pygame.draw.circle(image, (125,220,255), (24,10), 3)
    pygame.draw.circle(image, (238,250,255), (24,10), 1)
    return image


def make_fallback_enemy(kind: str, attack: bool = False) -> pygame.Surface:
    colors = {"goblin": (80,176,91), "skeleton": (190,185,164),
              "ice": (105,194,226), "demon": (191,62,82)}
    c = colors.get(kind, (100,190,130))
    image = pygame.Surface((30, 36), pygame.SRCALPHA)
    if kind == "skeleton":
        pygame.draw.circle(image, c, (15,10), 8)
        pygame.draw.rect(image, (218,210,190), (11,18,8,12))
        pygame.draw.line(image, (230,220,198), (12,25),(5,33),3)
        pygame.draw.line(image, (230,220,198), (18,25),(25,33),3)
        pygame.draw.rect(image, (40,28,40), (11,9,3,3))
        pygame.draw.rect(image, (40,28,40), (17,9,3,3))
    elif kind == "ice":
        pygame.draw.polygon(image,c,[(15,1),(26,12),(22,29),(15,35),(6,27),(4,12)])
        pygame.draw.polygon(image,(205,245,255),[(15,4),(19,15),(14,25),(10,14)])
        pygame.draw.circle(image,(27,64,104),(11,15),2)
        pygame.draw.circle(image,(27,64,104),(20,15),2)
    elif kind == "demon":
        pygame.draw.polygon(image,(105,29,53),[(5,13),(1,2),(11,8),(19,8),(29,1),(25,15),(26,29),(15,35),(4,29)])
        pygame.draw.ellipse(image,c,(5,10,20,22))
        pygame.draw.circle(image,(255,210,110),(11,15),2)
        pygame.draw.circle(image,(255,210,110),(20,15),2)
    else:
        pygame.draw.polygon(image,(42,105,58),[(3,12),(7,2),(13,8),(20,7),(27,2),(28,15),(24,30),(7,31)])
        pygame.draw.ellipse(image,c,(5,9,20,23))
        pygame.draw.circle(image,(255,230,130),(11,16),2)
        pygame.draw.circle(image,(255,230,130),(20,16),2)
    if attack:
        pygame.draw.line(image,(255,225,150),(20,18),(29,24),3)
    return image


def make_boss_sprite(style: str) -> pygame.Surface:
    image = pygame.Surface((104, 120), pygame.SRCALPHA)
    if style == "roots":
        pygame.draw.polygon(image, (52, 39, 31), [(38, 49), (65, 46), (73, 91), (61, 105), (42, 101), (30, 82)])
        pygame.draw.polygon(image, (104, 71, 41), [(42, 52), (61, 50), (65, 87), (54, 95), (39, 83)])
        pygame.draw.line(image, (87, 57, 34), (42, 64), (15, 34), 10)
        pygame.draw.line(image, (87, 57, 34), (62, 63), (89, 31), 10)
        pygame.draw.line(image, (127, 83, 43), (35, 75), (20, 67), 5)
        pygame.draw.line(image, (127, 83, 43), (69, 74), (84, 66), 5)
        pygame.draw.line(image, (127, 83, 43), (45, 98), (26, 115), 6)
        pygame.draw.line(image, (127, 83, 43), (59, 98), (78, 115), 6)
        for center, radius, color in [
                ((52, 24), 23, (30, 94, 51)), ((27, 35), 18, (44, 125, 59)),
                ((77, 35), 18, (38, 111, 54)), ((51, 45), 18, (62, 143, 65))]:
            pygame.draw.circle(image, (22, 61, 39), (center[0], center[1] + 3), radius + 2)
            pygame.draw.circle(image, color, center, radius)
        pygame.draw.polygon(image, (169, 116, 48), [(43, 13), (47, 2), (54, 13), (63, 5), (61, 22)])
        pygame.draw.circle(image, (160, 219, 101), (40, 41), 5)
        pygame.draw.circle(image, (160, 219, 101), (63, 41), 5)
        pygame.draw.circle(image, (255, 246, 184), (41, 41), 2)
        pygame.draw.circle(image, (255, 246, 184), (64, 41), 2)
        pygame.draw.line(image, (57, 42, 30), (47, 64), (56, 64), 2)
        for x, y in [(21, 28), (78, 28), (32, 54), (70, 53), (52, 16)]:
            pygame.draw.circle(image, (208, 235, 118), (x, y), 2)
        pygame.draw.line(image, (151, 105, 55), (48, 69), (52, 91), 3)
        pygame.draw.line(image, (151, 105, 55), (42, 77), (49, 82), 2)
        pygame.draw.line(image, (151, 105, 55), (61, 77), (55, 82), 2)
        pygame.draw.polygon(image, (79, 181, 75), [(19, 52), (7, 45), (15, 58)])
        pygame.draw.polygon(image, (91, 196, 79), [(84, 50), (98, 43), (90, 58)])
        pygame.draw.circle(image, (208, 245, 133), (52, 77), 4, 1)
    elif style == "poison":
        pygame.draw.polygon(image, (30, 31, 48), [(19, 50), (17, 26), (32, 8), (69, 7), (88, 27), (84, 50), (77, 47), (80, 90), (62, 110), (39, 107), (23, 88)])
        pygame.draw.polygon(image, (76, 62, 81), [(30, 50), (34, 24), (68, 23), (76, 52), (69, 90), (54, 102), (37, 88)])
        pygame.draw.polygon(image, (43, 52, 59), [(24, 42), (22, 23), (38, 8), (64, 9), (81, 26), (78, 43), (69, 31), (65, 17), (39, 17), (32, 31)])
        pygame.draw.line(image, (167, 193, 103), (29, 24), (40, 15), 2)
        pygame.draw.line(image, (167, 193, 103), (63, 15), (74, 25), 2)
        pygame.draw.polygon(image, (218, 210, 183), [(35, 34), (43, 23), (63, 24), (71, 37), (66, 54), (52, 62), (38, 53)])
        pygame.draw.polygon(image, (50, 42, 57), [(37, 35), (45, 31), (48, 37), (43, 41)])
        pygame.draw.polygon(image, (50, 42, 57), [(57, 37), (62, 31), (69, 35), (63, 42)])
        pygame.draw.polygon(image, (115, 224, 78), [(42, 47), (62, 47), (52, 57)])
        for y in (70, 78, 86):
            pygame.draw.line(image, (218, 210, 183), (39, y), (65, y), 3)
            pygame.draw.line(image, (218, 210, 183), (52, y - 2), (52, y + 3), 2)
        pygame.draw.polygon(image, (115, 175, 77), [(31, 20), (26, 13), (39, 17)])
        pygame.draw.polygon(image, (115, 175, 77), [(65, 17), (79, 13), (72, 22)])
        pygame.draw.line(image, (90, 132, 71), (33, 99), (27, 116), 6)
        pygame.draw.line(image, (90, 132, 71), (67, 98), (74, 116), 6)
        pygame.draw.line(image, (116, 179, 80), (82, 45), (88, 102), 4)
        pygame.draw.circle(image, (116, 239, 81), (88, 37), 11)
        pygame.draw.circle(image, (226, 255, 157), (88, 37), 5)
        pygame.draw.circle(image, (111, 209, 77), (26, 68), 4)
        pygame.draw.circle(image, (111, 209, 77), (77, 73), 3)
        pygame.draw.line(image, (119, 87, 67), (38, 91), (66, 91), 4)
        pygame.draw.rect(image, (95, 220, 95), (39, 83, 6, 11))
        pygame.draw.rect(image, (194, 255, 138), (41, 85, 2, 5))
        pygame.draw.rect(image, (95, 220, 95), (59, 83, 6, 11))
        pygame.draw.rect(image, (194, 255, 138), (61, 85, 2, 5))
        pygame.draw.line(image, (203, 184, 137), (49, 70), (55, 70), 2)
    elif style == "ice":
        pygame.draw.polygon(image, (30, 78, 119), [(18, 53), (4, 36), (20, 39), (27, 21), (37, 46), (67, 44), (80, 19), (85, 40), (101, 34), (88, 57), (83, 91), (52, 112), (22, 91)])
        pygame.draw.polygon(image, (67, 145, 183), [(30, 47), (52, 35), (75, 48), (73, 86), (52, 103), (32, 87)])
        pygame.draw.polygon(image, (181, 232, 247), [(52, 38), (39, 53), (43, 83), (52, 94), (63, 81), (65, 53)])
        pygame.draw.polygon(image, (207, 246, 255), [(51, 38), (41, 20), (48, 24), (52, 2), (57, 24), (64, 18)])
        pygame.draw.polygon(image, (167, 229, 248), [(29, 48), (14, 24), (27, 30), (32, 18), (42, 47)])
        pygame.draw.polygon(image, (167, 229, 248), [(75, 48), (91, 24), (77, 30), (72, 18), (62, 47)])
        pygame.draw.circle(image, (19, 100, 147), (44, 58), 4)
        pygame.draw.circle(image, (19, 100, 147), (61, 58), 4)
        pygame.draw.polygon(image, (46, 156, 202), [(52, 65), (45, 75), (52, 81), (59, 75)])
        pygame.draw.polygon(image, (101, 195, 223), [(30, 69), (16, 78), (34, 94), (42, 86)])
        pygame.draw.polygon(image, (101, 195, 223), [(74, 69), (89, 78), (69, 94), (62, 86)])
        pygame.draw.polygon(image, (238, 253, 255), [(52, 45), (56, 61), (52, 74), (48, 60)])
        pygame.draw.line(image, (218, 249, 255), (40, 92), (30, 117), 5)
        pygame.draw.line(image, (218, 249, 255), (64, 92), (74, 117), 5)
        for x, y in [(17, 58), (86, 62), (24, 98), (79, 99)]:
            pygame.draw.circle(image, (232, 250, 255), (x, y), 2)
        pygame.draw.line(image, (180, 236, 255), (32, 84), (52, 111), 3)
        pygame.draw.line(image, (180, 236, 255), (72, 84), (52, 111), 3)
        pygame.draw.polygon(image, (255, 255, 255), [(52, 5), (56, 15), (52, 23), (48, 15)])
        pygame.draw.circle(image, (113, 219, 255), (52, 15), 3)
        pygame.draw.line(image, (231, 252, 255), (44, 75), (60, 75), 2)
        pygame.draw.line(image, (231, 252, 255), (52, 68), (52, 82), 2)
    else:
        pygame.draw.polygon(image, (64, 17, 34), [(12, 49), (3, 25), (22, 34), (24, 11), (43, 42), (61, 41), (82, 10), (82, 34), (101, 24), (91, 51), (94, 83), (72, 108), (51, 117), (27, 106), (10, 81)])
        pygame.draw.polygon(image, (133, 34, 48), [(25, 50), (38, 39), (64, 39), (79, 53), (75, 87), (52, 104), (29, 88)])
        pygame.draw.polygon(image, (45, 25, 39), [(39, 49), (51, 43), (65, 50), (63, 66), (52, 72), (40, 64)])
        pygame.draw.polygon(image, (255, 180, 67), [(39, 54), (48, 51), (45, 57)])
        pygame.draw.polygon(image, (255, 180, 67), [(57, 51), (66, 54), (59, 58)])
        pygame.draw.polygon(image, (255, 103, 42), [(52, 67), (43, 84), (52, 80), (60, 89), (63, 73)])
        pygame.draw.polygon(image, (83, 19, 37), [(28, 54), (2, 45), (14, 74), (35, 86)])
        pygame.draw.polygon(image, (83, 19, 37), [(77, 54), (102, 43), (90, 74), (69, 87)])
        pygame.draw.polygon(image, (170, 45, 44), [(32, 82), (51, 76), (71, 83), (68, 102), (51, 110), (34, 101)])
        pygame.draw.line(image, (255, 116, 47), (51, 82), (51, 103), 3)
        pygame.draw.line(image, (233, 80, 45), (37, 101), (29, 118), 6)
        pygame.draw.line(image, (233, 80, 45), (65, 101), (74, 118), 6)
        pygame.draw.circle(image, (255, 193, 72), (18, 74), 3)
        pygame.draw.circle(image, (255, 193, 72), (86, 74), 3)
        pygame.draw.line(image, (78, 42, 49), (83, 58), (96, 116), 4)
        pygame.draw.circle(image, (255, 117, 41), (83, 54), 9)
        pygame.draw.circle(image, (255, 221, 100), (83, 54), 4)
        pygame.draw.polygon(image, (255, 190, 65), [(46, 39), (51, 26), (56, 39)])
        pygame.draw.circle(image, (255, 217, 115), (51, 52), 3)
        pygame.draw.line(image, (255, 130, 48), (42, 88), (60, 96), 2)
        pygame.draw.line(image, (255, 130, 48), (60, 96), (47, 105), 2)
    return image


# -----------------------------------------------------------------------------
# Main game
# -----------------------------------------------------------------------------
class Game:
    def __init__(self, camera_index: int = 0, auto_gesture: bool = False, *, two_hands=False) -> None:
        self.training = self.trial_page = False
        self.lab = Playback()
        self.volume_drag = False
        training.clear_numbers(self)
        self.souls = Souls()
        self.accents = []
        self.running = True
        self.state = "menu"
        self.preview_index = 0
        self.preview_mode = 'start'
        self.lobby_selection = 0
        self.has_saved_game = False
        self.game_started = False
        self.finished = False
        self.ending_time = 0.
        self.day_time = 0.
        # Điều khiển cử chỉ tay (webcam). Tắt mặc định để không tự mở camera.
        self.two_hands = two_hands
        self._keyboard_until = {}
        self._confirm_key = None
        self._held_keys = set()
        controller = TwoHandController if two_hands else GestureController
        self.gesture = (controller(camera_index, reserve_index=True, right_draw_only=True) if two_hands
                        else controller(camera_index)) if controller else None
        self.camera_focus = True
        self.preview_visible = True
        self.gesture_guide_visible = True
        self.hand_result = ('—','—','')
        self.gesture_flash = ""
        self.gesture_flash_timer = 0.0
        self._preview_rect = pygame.Rect(0, 0, 0, 0)
        self._preview_cache: tuple = (None, None, None)
        self.player = Player()
        self.campaign = Campaign()
        self.market = market.Market()
        self.campaign.owned = self.market.owned
        self.market_index = self.element_index = self.menu_index = self.upgrade_index = 0
        self.school = None
        self.fire = fire_vfx.FireFX()
        prefs = effect_settings() or {}
        self.controls = Controls(prefs.get('controls'))
        self.control_view = self.quick_view = None
        self.control_rows = []
        self.sync_controls()
        self.fire.reduced = prefs.get('reduced_effects') is True
        level = prefs.get('hand_fx_level', 1)
        self.hand_fx_level = level if type(level) is int and level in range(len(HAND_FX_LABELS)) else 1
        self.sync_hand_effects()
        self.pages = story_pages.Pages()
        self.walk_target = None
        self.needs_element = False
        self.gate_reward = 0
        self.equipped_skin = "classic"
        self.character_intro = 0.
        self.unlocked_skins = {"classic"}
        self.shop_selection = 0
        self.shop_message = ""
        self.area_index = 0
        self.map4_balance_applied = False
        self.world_w = 2800
        self.camera_x = 0.0
        self.enemies: list[Enemy] = []
        self.loot_drops: list[LootDrop] = []
        self.projectiles: list[Projectile] = []
        self.boss_hazards: list[BossHazard] = []
        self.lightning_arcs: list[LightningArc] = []
        self.spell_effects: list[SpellEffect] = []
        self.spell_sequences: list[dict] = []
        self.cast_pose = 0.0
        self.last_cast_key = ""
        self.particles: list[Particle] = []
        self.boss: Optional[Boss] = None
        self.boss_spawned = False
        self.bosses_defeated = 0
        self.boss_relics_collected: set[int] = set()
        self.coins = cfg.START_GOLD
        self.gems = cfg.START_GEMS
        self.kills = 0
        self.quest_kills = 0
        self.completed_quests: set[int] = set()
        self.quest_completed = False
        self.portal_x: Optional[float] = None
        self.message = ""
        self.message_timer = 0.0
        self.story_page = 0
        self.story_return = "menu"
        self.upgrade_message = "Chọn một chỉ số để nâng cấp (1-4)."
        self.time = 0.0
        self.shake = 0.0
        self.fullscreen = False
        self.paused_from = "play"
        self.last_save_notice = 0.0
        self.asset_dir = Path(__file__).with_name("assets")
        self.presentation = Presentation(self.asset_dir)
        self.world_audio = WorldAudio(self.presentation)
        self.boss_showcase = None
        showcase_path = self.asset_dir / "boss_showcase.webp"
        if not showcase_path.exists():
            attached_showcase = Path(
                r"C:\Users\hieuh\AppData\Roaming\Code\agentSessionData\d0226ca2-2504-4e53-a293-954dc6ab58a7"
                r"\attachments\00785765-5f91-40c8-8b22-68bed3fa6bdb"
                r"\244b7ab8-9d47-4520-b9d5-e580ed80b631.webp"
            )
            if attached_showcase.exists():
                try:
                    showcase_path.write_bytes(attached_showcase.read_bytes())
                except OSError:
                    pass
        try:
            self.boss_showcase = pygame.image.load(str(showcase_path)).convert()
            self.boss_showcase = pygame.transform.smoothscale(
                self.boss_showcase, (BASE_W, BASE_H)
            )
        except (pygame.error, FileNotFoundError):
            self.boss_showcase = None
        # Region backdrops are generated in code, so each map always matches
        # its story name and does not depend on missing background files.
        self.area_backgrounds = [pygame.Surface((BASE_W, BASE_H)) for _ in range(4)]
        for area, preview in enumerate(self.area_backgrounds):
            world_art.draw_backdrop(preview, area, 0, 0.)
        self.lobby_area_previews = [
            pygame.transform.scale(background, (298, 98))
            for background in self.area_backgrounds
        ]

        # Use supplied character/enemy artwork when available; otherwise build
        # small pixel-art fallback sprites so the project can still launch.
        try:
            self.mage_portrait = pygame.image.load(str(self.asset_dir / "mage_portrait.png")).convert_alpha()
        except (pygame.error, FileNotFoundError):
            self.mage_portrait = make_fallback_mage(0)
        self.mage_portrait = pygame.transform.smoothscale(self.mage_portrait, (42, 42))
        self.mage_frames = []
        for i in range(8):
            try:
                frame = pygame.image.load(str(self.asset_dir / f"mage_frame_{i}.png")).convert_alpha()
            except (pygame.error, FileNotFoundError):
                frame = make_fallback_mage(i)
            self.mage_frames.append(frame)
        cover = self.mage_frames[0]
        self.menu_mage = pygame.transform.scale(cover, (round(236 * cover.get_width() / cover.get_height()), 236))
        self.menu_shade = pygame.Surface((BASE_W, BASE_H), pygame.SRCALPHA)
        for x in range(BASE_W):
            alpha = round(22 + 210 * clamp((x - 178) / 113, 0, 1))
            pygame.draw.line(self.menu_shade, (4, 11, 27, alpha), (x, 0), (x, BASE_H))
        self.enemy_sprites = {}
        for kind, index in (("goblin", 0), ("skeleton", 1), ("ice", 2), ("demon", 3)):
            try:
                idle = pygame.image.load(str(self.asset_dir / f"enemy_{index}_idle.png")).convert_alpha()
            except (pygame.error, FileNotFoundError):
                idle = make_fallback_enemy(kind, False)
            try:
                attack = pygame.image.load(str(self.asset_dir / f"enemy_{index}_attack.png")).convert_alpha()
            except (pygame.error, FileNotFoundError):
                attack = make_fallback_enemy(kind, True)
            self.enemy_sprites[kind] = {"idle": idle, "attack": attack}
        # Pre-scale and pre-flip every gameplay sprite once; render loop only blits.
        self.mage_frames = [actor_art.mage(frame, height=49) for frame in self.mage_frames]
        self.mage_frames_left = [pygame.transform.flip(frame, True, False) for frame in self.mage_frames]
        self.skin_frames = {
            skin_id: [tint_sprite(frame, skin["tint"]) for frame in self.mage_frames]
            for skin_id, skin in PLAYER_SKINS.items()
        }
        self.skin_frames_left = {
            skin_id: [pygame.transform.flip(frame, True, False) for frame in frames]
            for skin_id, frames in self.skin_frames.items()
        }
        self.skin_portraits = {
            skin_id: tint_sprite(self.mage_portrait, skin["tint"])
            for skin_id, skin in PLAYER_SKINS.items()
        }
        enemy_sizes = {"goblin": (38, 46), "skeleton": (40, 49), "ice": (48, 49), "demon": (47, 52)}
        for kind, poses in self.enemy_sprites.items():
            w, h = enemy_sizes[kind]
            for pose, image in list(poses.items()):
                scaled = actor_art.clean_edges(pygame.transform.scale(image, (w, h)))
                poses[pose] = scaled
                poses[pose + "_right"] = pygame.transform.flip(scaled, True, False)
        self.boss_sprites = {}
        for area in AREAS:
            frame_paths = sorted(self.asset_dir.glob(
                f"{area['boss_frame_prefix']}_*.png"))
            if len(frame_paths) != 6:
                raise FileNotFoundError(
                    f"Expected 6 boss frames for {area['boss_frame_prefix']} "
                    f"in {self.asset_dir}, found {len(frame_paths)}."
                )
            self.boss_sprites[area["boss_style"]] = [
                actor_art.clean_edges(fit_surface(
                    pygame.image.load(str(frame_path)).convert_alpha(),
                    (176, 120),
                ), frame_path.stem)
                for frame_path in frame_paths
            ]
        self.lobby_boss_previews = {
            style: fit_surface(sprites[0], (58, 68))
            for style, sprites in self.boss_sprites.items()
        }
        self.boss_sprites_left = {
            style: [pygame.transform.flip(sprite, True, False) for sprite in sprites]
            for style, sprites in self.boss_sprites.items()
        }
        self.boss_player_attack_sprites = {
            style: {
                frame_number - 1: fit_surface(sprites[frame_number - 1], (124, 84))
                for frame_number in BOSS_PLAYER_ATTACK_FRAMES.get(style, ())
            }
            for style, sprites in self.boss_sprites.items()
        }
        self.boss_player_attack_sprites_left = {
            style: {
                frame_index: pygame.transform.flip(sprite, True, False)
                for frame_index, sprite in sprites.items()
            }
            for style, sprites in self.boss_player_attack_sprites.items()
        }
        self.checkpoint = None
        self.load_progress()
        self.make_area()
        if self.has_saved_game and not self.finished:
            if self.bosses_defeated > self.area_index:
                self.open_rest_area(resumed=True)
            else:
                self.campaign.begin(self.area_index)
                self.restore_checkpoint()
            self.state = 'menu'
        if auto_gesture and self.gesture is not None:
            self.gesture.start()

    @property
    def area(self) -> dict:
        return AREAS[self.area_index]

    def load_progress(self) -> None:
        data = load_json()
        if not data:
            return
        self.has_saved_game = bool(data.get("has_saved_game", True))
        self.game_started = self.has_saved_game
        try:
            self.souls = Souls.load(data.get('souls'))
            self.area_index = int(clamp(data.get("area", 0), 0, 3))
            self.map4_balance_applied = bool(data.get("map4_balance_applied", False))
            p = data.get("player", {})
            for key in ["hp", "max_hp", "max_mp", "level", "xp", "xp_next", "power",
                        "defense", "potions_hp", "potions_mp", "skill_points"]:
                if key in p and hasattr(self.player, key):
                    setattr(self.player, key, int(p[key]))
            self.player.hp = int(clamp(self.player.hp, 1, self.player.max_hp))
            self.player.max_mp = max(cfg.SAVED_MP_FLOOR if 'market' in data else cfg.PLAYER['max_mp'], self.player.max_mp)
            self.player.mp = self.player.max_mp
            self.coins = max(0, int(data.get("coins", 0)))
            self.school = data.get('school') if data.get('school') in training.room_book.SCHOOLS else None
            self.needs_element = bool(data.get('needs_element', False))
            if self.school:
                self.element_index = tuple(training.room_book.SCHOOLS).index(self.school)
            self.campaign.owned = set(data.get('merchant_equipment', [])) & {'armor', 'focus'}
            self.gems = int(data.get("gems", 0))
            self.bosses_defeated = int(clamp(data.get("bosses_defeated", 0), 0, 4))
            # Pre-party saves only knew the number of gates already cleared.
            for area in AREAS[:self.bosses_defeated]:
                self.souls.bind(area['boss_style'])
            self.souls.guardians = [a['boss_style'] for a in AREAS[:self.bosses_defeated]]
            # Old four-boss saves were still allowed to shop at the final gate.
            self.finished = self.bosses_defeated == len(AREAS) and bool(data.get('finished', False))
            self.day_time = day_cycle.normalize(data.get('day_time', 0.))
            self.kills = max(0, int(data.get('kills', 0)))
            self.player.speed = clamp(int(p.get('speed', cfg.PLAYER['speed'])), *cfg.SAVED_SPEED_RANGE)
            self.player.mp = clamp(float(p.get('mp', self.player.max_mp)), 0, self.player.max_mp)
            self.checkpoint = data.get('checkpoint')
            saved_relics = data.get("boss_relics_collected", [])
            if isinstance(saved_relics, list) and 'boss_relics_collected' in data:
                self.boss_relics_collected = {
                    relic_index for relic_index in saved_relics
                    if isinstance(relic_index, int) and 0 <= relic_index < len(BOSS_RELICS)
                }
            else:
                # Existing saves from the old progression get migrated to the
                # relic model instead of receiving duplicate relic bonuses.
                self.boss_relics_collected = set(range(self.bosses_defeated))
                for stat, bonus in cfg.RELIC_BONUS.items():
                    setattr(self.player, stat, cfg.PLAYER[stat] + bonus * self.bosses_defeated)
                for stat in ('level', 'xp', 'xp_next'):
                    setattr(self.player, stat, cfg.PLAYER[stat])
                self.player.hp = self.player.max_hp
                self.player.mp = self.player.max_mp
            self.market.load(data.get('market'), self.player, legacy_owned=self.campaign.owned)
            self.campaign.owned = self.market.owned
            saved_quests = data.get("completed_quests", [])
            if isinstance(saved_quests, list):
                self.completed_quests = {
                    area_id for area_id in saved_quests
                    if isinstance(area_id, int) and 0 <= area_id < len(AREAS)
                }
            saved_skins = data.get("unlocked_skins", ["classic"])
            if isinstance(saved_skins, list):
                self.unlocked_skins = {"classic"} | {
                    skin_id for skin_id in saved_skins
                    if isinstance(skin_id, str) and skin_id in PLAYER_SKINS
                }
            equipped_skin = data.get("equipped_skin", "classic")
            if isinstance(equipped_skin, str) and equipped_skin in self.unlocked_skins:
                self.equipped_skin = equipped_skin
            if self.area_index == 3 and not self.map4_balance_applied:
                self.apply_map4_balance()
                self.say(
                    f"MAP 4: +{MAP4_MAX_HP_BONUS} MÁU TỐI ĐA, "
                    f"+{MAP4_POWER_BONUS} SỨC MẠNH",
                    4.0,
                )
            if 1 <= self.player.level <= len(cfg.EARLY_LEVEL_XP):
                self.player.xp_next = cfg.next_level_xp(self.player.xp_next, level=self.player.level)
                self.add_xp(0)  # Giữ XP dư và cấp điểm nâng cấp nếu đã đủ mốc mới.
        except (TypeError, ValueError):
            pass

    def restore_checkpoint(self):
        cp = self.checkpoint
        if not isinstance(cp, dict) or cp.get('area') != self.area_index:
            return
        # Spawn IDs recur in the same order for each area. No stale attacks on reload.
        try:
            x = clamp(float(cp['x']), 0, self.world_w - 20)
            living = {int(i): (float(pos), int(hp)) for i, pos, hp in cp['living']}
            boss_hp = int(cp.get('boss_hp', 0))
            step = int(cp.get('step', 0))
            count = int(cp['quest'])
        except (KeyError, TypeError, ValueError, OverflowError):
            return
        self.player.x = x
        self.camera_x = clamp(x - BASE_W*.42, 0, self.world_w - BASE_W)
        self.campaign.clue_seen = bool(cp.get('clue_seen', x >= self.world_w * .25))
        # Resume at the beginning of the interrupted caption so it can be read in full.
        beat = cp.get('chapter_beat')
        if (self.area_index and not (step or count or boss_hp) and x <= 300
                and type(beat) is int and 0 <= beat < len(chapter_story.BRIDGES[self.area_index][1])):
            self.character_intro = chapter_story.DURATION - beat * chapter_story.SCENE
        if count or boss_hp or x > 300:
            # A saved fight resumes immediately, even from a pre-picker version.
            self.needs_element = False
        self.quest_kills = clamp(count, 0, len(self.enemies))
        self.enemies = [e for e in self.enemies if e.spawn_id in living]
        enemy_respawn.restore(self, cp.get('respawns'))
        for e in self.enemies:
            pos, hp = living[e.spawn_id]
            e.x = clamp(pos, 0, self.world_w-e.w)
            e.hp = clamp(hp, 1, e.max_hp)
        if step or x > 300 or count:
            self.campaign.current = None
            self.campaign.queue.clear()
            self.campaign.intro_time = 0.
            self.campaign.intro_safe = False
            self.campaign.story_step = clamp(step, 0, 2)
            self.player.invuln = 1.25
        if boss_hp > 0:
            self.spawn_boss(restoring=True)
            self.boss.hp = min(boss_hp, self.boss.max_hp)

    def save_progress(self, mark_saved: bool = True) -> None:
        if self.training or self.state in ('gameover','stage_preview') or stage_preview.active(self):
            return
        p = self.player
        checkpoint = None
        if self.bosses_defeated <= self.area_index and p.hp > 0:
            checkpoint = dict(area=self.area_index, x=p.x, quest=self.quest_kills,
                              step=self.campaign.story_step,
                              clue_seen=self.campaign.clue_seen,
                              respawns=enemy_respawn.save(self),
                              living=[(e.spawn_id, e.x, e.hp) for e in self.enemies if not e.dead],
                              boss_hp=self.boss.hp if self.boss and not self.boss.dead else 0)
            if self.area_index and self.character_intro > 0 and self.campaign.intro_safe:
                checkpoint['chapter_beat'] = chapter_story.beat_at(self.character_intro)
        saved = save_json({
            "has_saved_game": self.has_saved_game or mark_saved,
            "checkpoint": checkpoint,
            "kills": self.kills,
            "area": self.area_index,
            "souls": self.souls.save(),
            "coins": self.coins,
            "market": self.market.save(),
            "school": self.school,
            "needs_element": self.needs_element,
            "gems": self.gems,
            "bosses_defeated": self.bosses_defeated,
            "finished": self.finished,
            "day_time": self.day_time,
            "map4_balance_applied": self.map4_balance_applied,
            "boss_relics_collected": sorted(self.boss_relics_collected),
            "completed_quests": sorted(self.completed_quests),
            "unlocked_skins": sorted(self.unlocked_skins),
            "equipped_skin": self.equipped_skin,
            'merchant_equipment': sorted(self.campaign.owned),
            "player": {k: getattr(p, k) for k in ["hp", "max_hp", "mp", "max_mp", "speed", "level", "xp",
                       "xp_next", "power", "defense", "potions_hp", "potions_mp", "skill_points"]},
        })
        if saved:
            self.has_saved_game = self.has_saved_game or mark_saved
            self.last_save_notice = 2.0
        else:
            self.last_save_notice = -1.
            self.say('Không thể lưu. Kiểm tra thư mục game.', 3.)

    def reset_hand_input(self):
        self.hand_result = ('—','—','')
        if hasattr(self.gesture,'cancel_input'):
            self.gesture.cancel_input()

    def make_area(self) -> None:
        self.reset_hand_input()
        self.walk_target = None
        self.gate_reward = 0
        if not self.training:
            self.market.begin(self.area_index, self.player)
        self.player.invuln = self.player.attack_cd = 0.
        self.player.poison_timer = self.player.burn_timer = self.player.slow_timer = 0.
        self.player.poison_tick_timer = self.player.burn_tick_timer = 0.
        self.player.spell_cd.clear()
        self.player.facing = 1
        self.player.on_ground = True
        self.fire.clear()
        self.presentation.freeze = self.shake = 0.
        self.presentation.effects.clear()
        self.presentation.numbers.clear()
        self.presentation.magic_active.clear()
        self.player.attack_pending = False
        self.player.attack_anim = 0.
        self.accents.clear()
        self.player.dash_cd = 0.
        self.souls.seal = 0.
        for slot, ally in enumerate(self.souls.allies):
            ally.x = 157 - slot * 38
            ally.attack_anim = 0.
        self.player.dash_time = 0.
        self.player.dash_echo = 0.
        self.world_w = 2800
        self.player.x = 204
        self.player.y = 178
        self.player.vx = self.player.vy = 0
        self.camera_x = 0
        self.enemies.clear()
        self.loot_drops.clear()
        self.projectiles.clear()
        self.boss_hazards.clear()
        self.lightning_arcs.clear()
        self.spell_effects.clear()
        self.spell_sequences.clear()
        self.cast_pose = 0.0
        self.presentation.legacy_active.clear()
        self.presentation.clear_sequences()
        self.particles.clear()
        self.boss = None
        self.boss_spawned = False
        self.portal_x = None
        self.campaign.shop_open = False
        self.campaign.merchant_ready = False
        self.quest_kills = 0
        self.quest_completed = self.area_index in self.completed_quests
        random.seed(3100 + self.area_index)
        kinds = self.area["enemy"]
        for i in range(cfg.ENEMY_SLOT_COUNT):
            # Small encounters with a breathing space between them.
            x = 319 + (i // 3) * 195 + (0, 52, 100)[i % 3] + random.randint(-6, 6)
            # Pick the same combat slot as before. Artwork varies independently
            # of AI, health, attacks and the random sequence for the next wave.
            opening = (1, 0, 2) if self.area_index == 0 else (0, 1, 2)
            slot = opening[i] if i < 3 else random.randrange(len(kinds))
            kind = kinds[slot]
            hp, maxhp, speed, damage, w, h = cfg.enemy_stats(kind, self.area_index)
            enemy = Enemy(x, 200 - h, kind, hp, maxhp, speed, damage, w, h, random.choice([-1, 1]))
            enemy.sprite_prefix = self.area["enemy_art"][slot]
            enemy.spawn_id = i
            enemy.patrol_origin = x
            enemy.patrol_phase = random.random() * math.tau
            enemy.attack_cooldown = random.uniform(.2, .65)
            if i in cfg.ENEMY_SPAWN_IDS:
                self.enemies.append(enemy)
        enemy_respawn.reset(self)

    def say(self, text: str, duration: float = 2.8) -> None:
        self.message = text
        self.message_timer = duration

    def complete_map_quest(self) -> None:
        if self.quest_completed or self.quest_kills < self.area["quest_goal"]:
            return
        coins, xp, hp_potions, mp_potions = self.area["quest_reward"]
        self.quest_completed = True
        self.completed_quests.add(self.area_index)
        self.coins += coins
        market.grant_potions(self.player, hp_potions, mp_potions)
        self.add_xp(xp)
        self.say(
            f"NHIỆM VỤ XONG: +{hp_potions} BÌNH MÁU, +{mp_potions} BÌNH MANA",
            3.2,
        )
        self.save_progress()

    def start_new_game(self) -> None:
        self.finished = False
        self.day_time = self.ending_time = 0.
        self.character_intro = prologue.DURATION
        self.souls = Souls()
        self.pages.reset()
        self.needs_element = True
        self.school = None
        self.element_index = self.market_index = 0
        self.market = market.Market()
        self.campaign.owned = self.market.owned
        self.player = Player()
        self.player.hp = self.player.max_hp
        self.area_index = 0
        self.map4_balance_applied = False
        self.bosses_defeated = self.kills = 0
        self.boss_relics_collected.clear()
        self.completed_quests.clear()
        self.campaign.owned.clear()
        self.coins, self.gems = cfg.START_GOLD, cfg.START_GEMS
        self.has_saved_game = False
        self.game_started = True
        self.make_area()
        self.story_page = 0
        self.story_return = "play"
        self.campaign.begin(0)
        self.state = 'play'

    def add_xp(self, amount: int) -> None:
        p = self.player
        p.xp += amount
        while p.xp >= p.xp_next:
            p.xp -= p.xp_next
            p.level += 1
            p.xp_next = cfg.next_level_xp(p.xp_next, level=p.level)
            p.skill_points += cfg.POINTS_PER_LEVEL
            message = f'Cấp {p.level}  +{cfg.POINTS_PER_LEVEL} điểm'
            if self.school and p.level > 1 and p.level in cfg.SLOT_LEVELS:
                slot = cfg.SLOT_LEVELS.index(p.level)
                name = training.NAMES[journey_spells.spell_id(self.school, slot)]
                message += f'  •  Mở {journey_spells.SLOT_KEYS[slot]} {name}'
            self.say(message, 3.2)

    def apply_boss_relic(self, relic_index: int, *, silent=False) -> None:
        if relic_index in self.boss_relics_collected:
            return
        relic = BOSS_RELICS[relic_index]
        p = self.player
        bonuses = relic["bonuses"]
        p.max_hp += int(bonuses["max_hp"])
        p.hp = min(p.max_hp, p.hp + int(bonuses["max_hp"]))
        p.max_mp += int(bonuses["max_mp"])
        p.mp = min(p.max_mp, p.mp + int(bonuses["max_mp"]))
        p.power += int(bonuses["power"])
        self.boss_relics_collected.add(relic_index)
        if silent:
            return
        self.world_audio.cue('relic')
        self.save_progress()
        self.say(
            f"NHẬN {relic['name']}! +{bonuses['max_hp']} Máu tối đa, "
            f"+{bonuses['max_mp']} Năng lượng tối đa, +{bonuses['power']} Sức mạnh",
            3.6,
        )

    def apply_map4_balance(self) -> None:
        if self.map4_balance_applied:
            return
        self.player.max_hp += MAP4_MAX_HP_BONUS
        self.player.hp = min(
            self.player.max_hp,
            self.player.hp + MAP4_MAX_HP_BONUS,
        )
        self.player.power += MAP4_POWER_BONUS
        self.map4_balance_applied = True

    def burst(self, x: float, y: float, color: tuple, count: int = 8) -> None:
        for _ in range(min(count, max(0, 256-len(self.particles)))):
            a = random.random() * math.tau
            speed = random.uniform(15, 65)
            self.particles.append(Particle(x, y, math.cos(a) * speed,
                                           math.sin(a) * speed, random.uniform(.25, .65),
                                           color, random.choice([1, 2, 3])))

    def damage_enemy(self, enemy: Enemy, damage: int, x: float, y: float, allied=False, *, beast=False) -> None:
        if enemy.dead:
            return
        if enemy.armor_broken > 0:
            damage = round(damage * cfg.BROKEN_ARMOR_MULTIPLIER)
        if self.training and allied and self.lab.key == 'SOUL':
            self.lab.record_hit(self)
        enemy.hp -= damage
        source_x = self.player.x + 6
        self.presentation.impact(x, y, damage, damage >= 25, generic_sound=not beast,
                                 color=self.area['accent'], direction=1 if x >= source_x else -1,
                                 reduced=self.fire.reduced)
        if self.training:
            # The text queue is composited after the spell layer. Fan out quick repeats.
            previous = sum(abs(px-x)<10 and life>.35 for px,_,_,life in self.presentation.numbers[:-1])
            self.presentation.numbers[-1][:2] = [x+(0,-8,8)[previous%3],enemy.y-(116 if beast else 16)-6*(previous%3)]
        self.shake = max(self.shake, .08 if damage >= 25 else .045)
        enemy.hurt_timer = .18
        enemy.hp_visible = 1.8
        enemy.knockback = .04 if allied else .16
        enemy.knockback_vx = (1 if enemy.x + enemy.w / 2 >= self.player.x + 6 else -1) * 62
        self.burst(x, y, (250, 227, 155), 7)
        self.burst(x, y, self.area["accent"], 3)
        if enemy.hp <= 0:
            enemy.dead = True
            enemy.death_timer = .85
            if not allied:
                previous_slots = self.souls.capacity
                self.souls.collect(enemy)
            if self.training:
                return
            enemy_respawn.schedule(self, enemy)
            self.coins += self.market.reward(self.area_index, 'enemy', enemy.spawn_id)
            self.kills += 1
            self.quest_kills += 1
            self.add_xp(cfg.ENEMY_XP[self.area_index])
            if random.random() < cfg.DROP_CHANCE:
                kind = "hp" if random.random() < cfg.HP_SHARE else "mp"
                self.loot_drops.append(LootDrop(enemy.x + enemy.w / 2, enemy.y + 5, kind))
            self.burst(enemy.x + enemy.w / 2, enemy.y + 7, self.area["accent"], 18)
            self.complete_map_quest()
            if not allied and self.souls.capacity > previous_slots:
                self.say(f'Gọi Hồn cấp {self.souls.level}  ·  Mở ô thứ {self.souls.capacity}!', 2.5)

    def damage_boss(self, damage: int, damage_type: str = "") -> None:
        if not self.boss or self.boss.dead:
            return
        if self.boss.style == "ice" and damage_type == "fire":
            damage = math.ceil(damage * cfg.FIRE_VS_ICE_MULTIPLIER)
        if self.school:
            b = self.boss
            rate = b.max_hp * cfg.BOSS_DPS_LIMIT
            b.allowance = min(rate, b.allowance + (self.time - b.last_hit) * rate)
            b.last_hit = self.time
            damage = min(damage, int(b.allowance))
            b.allowance -= damage
            if damage <= 0:
                return
        self.boss.hp -= damage
        impact_x = self.boss.x+21
        self.presentation.impact(impact_x, self.boss.y+10, damage, True,
                                 color=self.area['accent'],
                                 direction=1 if impact_x >= self.player.x+6 else -1,
                                 reduced=self.fire.reduced)
        self.boss.hurt_timer = .14
        self.burst(self.boss.x + 21, self.boss.y + 10, self.area["accent"], 5)
        self.shake = .10
        if self.boss.hp <= 0:
            self.boss.dead = True
            self.spell_sequences.clear()
            self.presentation.clear_sequences()
            self.boss.finish_timer = self.boss.finish_duration
            enemy_respawn.clear(self)
            self.souls.bind(self.boss.style)
            self.campaign.current = None
            self.campaign.queue.clear()
            p = self.player
            p.facing = 1 if self.boss.x+21 >= p.x+6 else -1
            p.attack_anim = p.dash_echo = p.dash_time = p.vx = 0.
            p.attack_pending = False
            self.cast_pose, self.last_cast_key = .55, 'SOUL'
            self.accents.clear()
            self.bosses_defeated = max(self.bosses_defeated, self.area_index + 1)
            self.gems += cfg.BOSS_GEMS
            self.gate_reward = sum(self.market.reward(self.area_index, k) for k in ('boss', 'clear'))
            self.coins += self.gate_reward
            self.add_xp(cfg.BOSS_XP[self.area_index])
            if self.area_index not in self.boss_relics_collected:
                relic = BOSS_RELICS[self.area_index]
                self.loot_drops.append(LootDrop(
                    self.boss.x + 15,
                    self.boss.y + 12,
                    "relic",
                    relic_index=self.area_index,
                ))
            self.portal_x = None
            self.state = "boss_finish"
            self.world_audio.cue('seal')
            self.say(f"Đã thu hồn {self.area['boss']}  ·  X gọi đồng minh", 4)
            finish_colors = {
                "roots": (113, 220, 111), "poison": (154, 226, 73),
                "ice": (104, 221, 255), "fire": (255, 104, 52),
            }
            self.burst(self.boss.x + 15, self.boss.y + 15,
                       finish_colors[self.boss.style], 42)
            self.save_progress()

    def cast_spell(self, key: str, *, fixed=False) -> None:
        self.character_intro=0.
        p = self.player
        if self.state != 'play' or self.campaign.shop_open:
            return
        if self.training and key in training.NAMES:
            self.lab.start(self, key)
        if key == 'SOUL':
            if self.training:
                self.souls.charge = SOUL_COST
                self.souls.imprint = self.souls.imprint or ('goblin', 38, 10, 32, 14, 18)
            self.souls.summon(self, Enemy)
            return
        if (self.training or fixed) and key in training.SPELLS:
            training.cast(self,key)
            return
        if not fixed and self.school and not self.training and key in journey_spells.SLOTS:
            journey_spells.cast(self, key)
            return
        costs = MANA_COSTS
        cooldowns = {"Q": .65, "E": 1.7, "R": 6.5, **SPELL_COOLDOWNS}
        if key not in costs:return
        if not fixed and not self.training and (p.spell_cd.get(key,0) > 0 or p.mp < costs[key]):
            if p.mp < costs[key]:
                self.say("KHÔNG ĐỦ NĂNG LƯỢNG!", 1.0)
            return
        if not fixed and not self.training:
            p.mp -= costs[key]
            p.spell_cd[key] = cooldowns[key]
        self.campaign.intro_safe = False
        self.presentation.cast(key, p.x+8+p.facing*15, p.y+7, p.facing)
        p.attack_anim=0.
        p.attack_pending=False
        self.cast_pose = .55 if key in SPELL_COSTS else .25
        self.last_cast_key = key
        damage = cfg.spell_damage(p.power, campaign=not self.training)
        origin = p.x + 6
        boss = self.boss
        boss_dx = (boss.x + 21 - origin) * p.facing if boss and not boss.dead else math.inf
        first_number = len(self.presentation.numbers)
        if key == "Q":
            candidates = [(e.x+e.w/2, e) for e in self.enemies if not e.dead
                          and 0 <= (e.x+e.w/2-origin)*p.facing <= PLAYER_REACH]
            if 0 <= boss_dx <= PLAYER_REACH:
                candidates.append((boss.x+21, boss))
            tx, target = min(candidates, key=lambda item: abs(item[0]-origin),
                             default=(clamp(origin+p.facing*150,0,self.world_w), None))
            self.accent('Q',tx,184,p.facing)
            self.presentation.animate('lightning-strike',tx,199,.62)
            self.presentation.legacy('Q',tx,184,p.facing,source=(p.x+8,p.y+8))
            self.spawn_lightning_arc((p.x+8,p.y+8),(tx,184))
            if target is not None and target is boss:
                self.damage_boss(damage,'lightning')
                self.chain_lightning(tx,184,damage,origin=origin)
            elif target:
                self.damage_enemy(target,damage,tx,target.y+7)
                self.chain_lightning(tx,target.y+7,damage,target,origin=origin)
                if 0 <= boss_dx <= PLAYER_REACH and abs(boss.x+21-tx) <= 112:
                    self.spawn_lightning_arc((tx,184),(boss.x+21,172))
                    self.damage_boss(damage,'lightning')
            if len(self.presentation.numbers) > first_number:
                self.fire.hit(self,key,tx,p.facing,first_number)
            self.shake=max(self.shake,.12)
        elif key == "E":
            self.projectiles.append(Projectile(origin, p.y + 9, p.facing * 145,
                                               damage * 2, (255, 126, 55), 8, 38,
                                               effect="fire", origin_x=origin, reach=PLAYER_REACH))
        elif key == "R":
            cx = origin + p.facing * 48
            self.burst(cx, p.y + 10, (111, 65, 255), 30)
            if self.area_damage(cx, p.y + 10, 70, damage * 4, origin=origin):
                self.fire.hit(self,key,cx,p.facing,first_number)
            self.ring_effect(cx, p.y + 10, (127, 86, 255), 2)
            self.accent('R',cx,p.y+10,p.facing)
            self.presentation.legacy('R',cx,p.y+10,p.facing)
            self.shake=max(self.shake,.22)
        elif key in SPELL_COSTS:
            # Leave room for the outer edge of the blast. Close bosses can be hit too.
            distance = {'GRAVITY':105, 'SWORDS':122, 'METEOR':100, 'DRAGON':125, 'CHAINS':120}[key]
            if 0 <= boss_dx < distance:
                distance = boss_dx
            cx = clamp(origin + p.facing * distance, 0, self.world_w)
            self.spell_sequences.append({
                'key': key, 'x': cx, 'y': 200, 'age': 0.0,
                'next_hit': 0, 'damage': damage, 'facing': p.facing, 'origin': origin,
            })
            beat = {'METEOR': METEOR_IMPACT, 'GRAVITY': GRAVITY_IMPACT, 'DRAGON': .65, 'CHAINS': .45}.get(key)
            if beat:
                self.spell_sequences[-1].update(fire_beats=(beat,),fire_source=origin)
            self.presentation.spell_sequence(key, origin if key=='DRAGON' else cx,
                188 if key in ('DRAGON','CHAINS') else 200, p.facing, travel=abs(cx-origin))

    def start_dash(self, direction, *, blink=False):
        p = self.player
        if self.state != 'play' or self.campaign.shop_open or p.dash_cd > 0 or p.dash_time > 0:
            return
        facing = 1 if direction > 0 else -1
        target = clamp(p.x + facing * cfg.DASH_DISTANCE, 0, self.world_w - 20)
        if blink and target == p.x:
            return
        self.campaign.intro_safe = False
        self.walk_target = None
        p.dash_time = 0. if blink else cfg.DASH_DURATION
        p.dash_echo, p.dash_cd = .65, cfg.DASH_COOLDOWN
        p.dash_origin = (p.x+6,p.y+22)
        p.dash_facing = p.facing = facing
        p.attack_pending, p.attack_anim, self.cast_pose = False, 0., 0.
        p.invuln = max(p.invuln, cfg.DASH_INVULNERABILITY)
        if blink:
            self.burst(p.x+6, p.y+4, (118, 246, 235), 10)
            p.x, p.vx = target, 0.
            self.burst(p.x+6, p.y+4, (184, 232, 255), 14)
            self.camera_x = clamp(p.x - BASE_W * .42, 0, self.world_w - BASE_W)
        self.presentation.sound('blink')

    def accent(self, key, x, y, facing):
        self.accents.append([key,x,y,0.,facing])
        self.accents = self.accents[-12:]

    def update_dash(self, dt: float) -> None:
        p=self.player
        step=min(dt,p.dash_time)
        if step<=0:return
        p.x=clamp(p.x+p.dash_facing*(cfg.DASH_DISTANCE/cfg.DASH_DURATION)*step,0,self.world_w-20)
        p.dash_time=max(0.,p.dash_time-step)
        p.facing=p.dash_facing
        p.vx=p.dash_facing*(cfg.DASH_DISTANCE/cfg.DASH_DURATION)
        if step>0:self.burst(p.x+6-p.dash_facing*9,p.y+20,(126,167,184),2)

    def update_spell_sequences(self, dt: float) -> None:
        """Cùng một đồng hồ cho triệu hồi, hút địch và mốc gây sát thương."""
        self.presentation.tick_sequences(dt)
        for spell in list(self.spell_sequences):
            before = spell['age']
            spell['age'] += dt
            age, key = spell['age'], spell['key']
            origin = spell.get('origin')
            cx, cy, damage = spell['x'], spell['y'] - 12, spell['damage']
            if key in training.SPELLS:
                training.tick_spell(self,spell)
            elif key == 'GRAVITY':
                pull_dt = max(0.0, min(age, GRAVITY_IMPACT) - min(before, GRAVITY_IMPACT))
                for enemy in self.enemies:
                    if enemy.dead or not self.within_cast(enemy.x + enemy.w/2, origin):
                        continue
                    dx = cx - (enemy.x + enemy.w / 2)
                    if abs(dx) < 145 and abs(enemy.y + enemy.h / 2 - cy) < 55 and pull_dt:
                        # Giảm bước sát tâm để không vượt qua tâm hút.
                        enemy.x += math.copysign(min(abs(dx), (45 + abs(dx) * 2) * pull_dt), dx)
                        enemy.knockback = 0.0
                        enemy.attack_anim = 0.0
                        enemy.attack_cooldown = max(enemy.attack_cooldown, .2)
                if spell['next_hit'] == 0 and age >= GRAVITY_IMPACT:
                    spell['next_hit'] = 1
                    self.accent(key,cx,cy,spell['facing'])
                    first = len(self.presentation.numbers)
                    if self.area_damage(cx, cy, 80, damage * 3, origin=origin):
                        self.fire.hit(self,key,cx,spell['facing'],first)
                    self.shake = max(self.shake, .18)
            elif key == 'SWORDS':
                # Tám đợt kiếm đúng các mốc xuyên xuống của hoạt ảnh.
                while spell['next_hit'] < len(SWORD_HIT_TIMES) and age >= SWORD_HIT_TIMES[spell['next_hit']]:
                    spell['next_hit'] += 1
                    self.accent(key,cx,cy,spell['facing'])
                    self.area_damage(cx, cy, 68, math.ceil(damage * .55), origin=origin)
                    self.shake = max(self.shake, .055)
                    if self.state != 'play':
                        break
            elif key == 'METEOR' and spell['next_hit'] == 0 and age >= METEOR_IMPACT:
                spell['next_hit'] = 1
                self.accent(key,cx,cy,spell['facing'])
                first = len(self.presentation.numbers)
                if self.area_damage(cx, cy, 90, damage * 4, 'fire', origin=origin):
                    self.fire.hit(self,key,cx,spell['facing'],first)
                self.shake = max(self.shake, .24)
            elif key in ('DRAGON','CHAINS') and spell['next_hit']==0 and age >= (.65 if key=='DRAGON' else .45):
                spell['next_hit']=1
                self.accent(key,cx,cy,spell['facing'])
                first = len(self.presentation.numbers)
                landed = self.area_damage(cx,cy,65,damage*(3 if key=='DRAGON' else 2),origin=origin)
                if landed:
                    self.fire.hit(self,key,cx,spell['facing'],first)
                if landed and key == 'DRAGON':
                    self.presentation.freeze = max(self.presentation.freeze, .078)
                    self.presentation.beast_kick = (self.presentation.elapsed, 5 * spell['facing'])
                    if not self.training:
                        self.player.mp = min(self.player.max_mp, self.player.mp + DRAGON_REFUND)
                if key=='CHAINS':
                    for enemy in self.enemies:
                        if (not enemy.dead and self.within_cast(enemy.x+enemy.w/2, origin)
                                and math.hypot(enemy.x+enemy.w/2-cx,enemy.y+7-cy)<65):
                            enemy.frozen=max(enemy.frozen,1.)
                self.shake=max(self.shake,.12)
            if self.state != 'play':
                self.spell_sequences.clear()
                self.presentation.clear_sequences()
                return
        self.spell_sequences = [s for s in self.spell_sequences if s['age'] < SPELL_DURATIONS.get(s['key'],training.duration(s['key']))]

    def sync_controls(self):
        if getattr(self.gesture, 'one_hand', False):
            return
        if hasattr(self.gesture, 'set_poses'):
            self.gesture.set_poses(self.controls.left)
            self.gesture.set_menu_poses(self.controls.menu)
        if hasattr(self.gesture, 'set_preset'):
            self.gesture.set_preset(self.controls.preset)
        if hasattr(self.gesture, 'set_stroke_delay'):
            self.gesture.set_stroke_delay(self.controls.stroke_delay)
        if getattr(self.gesture, 'right_draw_only', False):
            self.gesture.set_camera_arm_delay(self.controls.camera_arm_delay)
            self.gesture.set_camera_shortcuts(self.controls.camera_shortcuts)

    def has_interact_target(self) -> bool:
        return self.training or self.near_gate() or self.campaign.near_npc(self.player.x)

    def near_gate(self) -> bool:
        return (self.state == 'play' and self.portal_x is not None
                and abs(self.player.x - self.portal_x) <= 32
                and not (stage_preview.active(self) and self.preview_mode == 'replay'))

    def enter_final_gate(self) -> None:
        self.apply_boss_relic(self.area_index)
        self.finished = True
        self.campaign.merchant_ready = False
        self.campaign.farewell = False
        self.portal_x = self.walk_target = None
        self.ending_time = 0.
        self.pages.reset()
        self.state = 'ending'
        self.save_progress()

    def _auto_attack_tick(self) -> None:
        if not self.controls.auto_attack or self.training or self.state != 'play' or self.campaign.shop_open:
            return
        if self.campaign.current is not None or self.campaign.intro_safe:
            return
        if self.gesture is not None and self.gesture.pen.busy:
            return
        p = self.player
        if p.attack_cd > 0 or p.attack_anim > 0:
            return
        origin_x, origin_y = p.x + 6, p.y + 11
        nearest_dx = None
        for enemy in self.enemies:
            if not enemy.dead:
                dx = (enemy.x + enemy.w / 2) - origin_x
                dy = abs((enemy.y + enemy.h / 2) - origin_y)
                if abs(dx) <= 54 and dy <= 36:
                    if nearest_dx is None or abs(dx) < abs(nearest_dx):
                        nearest_dx = dx
        if self.boss and not self.boss.dead:
            dx = (self.boss.x + 15) - origin_x
            dy = abs((self.boss.y + 16) - origin_y)
            if abs(dx) <= 62 and dy <= 42:
                if nearest_dx is None or abs(dx) < abs(nearest_dx):
                    nearest_dx = dx
        if nearest_dx is not None:
            if abs(nearest_dx) > 2:
                p.facing = 1 if nearest_dx > 0 else -1
            self.use_attack()

    def open_controls(self):
        self.volume_drag = False
        self.walk_target = None
        self.control_view = ControlView()
        self.control_rows = self.control_table()
        self.presentation.fire_loop(False)
        if self.training:
            training.clear_numbers(self)

    def control_table(self):
        rows = self.controls.rows(self)
        if not getattr(self.gesture, 'one_hand', False):
            return rows
        return [dict(row, hand='—', options=[], selected='', hint='Đổi bằng phím hoặc chuột.')
                if row['id'] != 'setting/auto_attack' else row
                for row in rows if row['key'] or row['id'] == 'setting/auto_attack']

    def control_result(self, result):
        if not result:
            return
        if result[0] == 'close':
            self.control_view = None
            self.control_rows = []
            return
        if result[0] == 'reset':
            self.controls.reset()
            message = 'Đã khôi phục các phím và cử chỉ mặc định.'
        else:
            column, ident, value = result
            row = next(r for r in self.control_rows if r['id'] == ident)
            try:
                swapped = self.controls.change(row, column, value)
            except ValueError as error:
                self.control_view.message = str(error)
                return
            message = 'Đã hoán đổi hai lệnh.' if swapped is not None else 'Đã cập nhật ' + row['label']
        self.sync_controls()
        self.control_rows = self.control_table()
        if not persist_effects(self.fire.reduced, self.hand_fx_level, self.controls.export()):
            message += ' · Chỉ phiên này, không ghi được cài đặt.'
        self.control_view.message = message

    def quick_result(self, key):
        if key is not None:
            self.quick_view = None
            if key != -1:
                self.dispatch_key(key, hand=True)

    def menu_scene(self):
        if self.control_view:
            return 'controls'
        if self.quick_view:
            return 'quick'
        if self.training and self.lab.paused:
            return 'lab_pause'
        if self.state == 'ending' or (self.state == 'play' and self.character_intro > 0):
            return 'story'
        if self.campaign.shop_open:
            return 'market'
        if self.state in ('menu','lobby','shop','stage_preview','elements','gameover','victory','pause','upgrade'):
            return self.state
        return None

    def finish_pages(self):
        self.pages.reset()
        if self.state == 'ending':
            if stage_preview.active(self):
                stage_preview.leave(self)
            else:
                self.state = 'victory'
        elif self.needs_element:
            self.state = 'elements'
            self.walk_target = None
            self.presentation.sound('open')

    def choose_element(self, action):
        if action == 'try':
            training.enter(self, Player, Enemy, Campaign)
            training.switch_room(self, self.element_index+1, Enemy)
        elif action == 'confirm':
            self.school = element_view.ORDER[self.element_index]
            self.needs_element = False
            self.state = 'play'
            self.save_progress()
            self.presentation.ui_sound('confirm')
        elif action == 'back':
            if stage_preview.active(self):
                stage_preview.leave(self)
                return
            self.save_progress()
            self.state = 'lobby'
            self.lobby_selection = 1
        elif action == 'move':
            self.presentation.ui_sound('move')

    def cast_motion(self, spec):
        """Phép tay độc lập với ô phím và hệ đang chọn."""
        p, key = self.player, spec.key
        timer = 'hand_' + key
        if not self.training:
            if p.spell_cd.get(timer, 0) > 0:
                return f'Đang hồi {p.spell_cd[timer]:.1f}s'
            if p.mp < spec.mana:
                return f'Thiếu mana · cần {spec.mana} MP'
            if key == 'RESTORE' and p.hp >= p.max_hp:
                return 'Máu đã đầy'
            p.mp -= spec.mana
            p.spell_cd[timer] = spec.cooldown
        self.campaign.intro_safe = False
        if key in ('RESTORE','STORM_SPEAR'):
            if self.training:
                self.lab.reset()
            self.cast_pose, self.last_cast_key = .35, key
            p.attack_pending, p.attack_anim = False, 0.
            if key == 'RESTORE':
                p.hp = min(p.max_hp,p.hp+35)
                self.ring_effect(p.x+6,p.y+9,GREEN,2)
                self.burst(p.x+6,p.y+9,GREEN,20)
            else:
                # Một đường sét thẳng theo hướng nhìn, không lan sang mục tiêu phía sau.
                x = p.x+6
                end = clamp(x+p.facing*PLAYER_REACH,0,self.world_w)
                self.spawn_lightning_arc((x,p.y+8),(end,188))
                self.presentation.sound('storm')
                damage = cfg.spell_damage(p.power, campaign=not self.training)
                self.area_damage((x+end)/2,188,abs(end-x)/2+1,damage*2,'lightning',origin=x)
        else:
            self.cast_spell(key,fixed=True)
            if key in training.SPELLS:
                self.spell_sequences[-1]['origin'] = p.x+6
        return ''

    def apply_solo_gesture(self, ev) -> None:
        # Webcam chỉ được gọi các thao tác này trong gameplay; không phát phím giả.
        if (ev.gesture != 'solo' or self.state != 'play' or self.menu_scene()
                or not self.camera_focus):
            return
        action = ev.action
        p = self.player
        if action == 'jump':
            if p.on_ground:
                p.vy, p.on_ground = -138, False
            return
        kind, _, value = action.partition(':')
        if kind == 'slot' and value in ('1', '2', '3', '4', '5'):
            slot = int(value) - 1
            key = journey_spells.SLOTS[slot]
            if self.training:
                page = training.current_page(self)
                if slot >= len(page):
                    self.gesture.report_result(f'Ô {slot + 1} không có chiêu')
                    return
                key = page[slot]
            old_mp = p.mp
            self.cast_spell(key)
            name = (training.NAMES[journey_spells.spell_id(self.school, slot)]
                    if self.school and not self.training else training.NAMES.get(key, key))
            ok = self.training or p.mp < old_mp
            self.gesture.report_result(name if ok else f'{name} · chưa sẵn sàng')
        elif kind == 'rune':
            if value == 'blink':
                old_cd = p.dash_cd
                self.start_dash(p.facing, blink=True)
                self.gesture.report_result('Dịch chuyển' if p.dash_cd > old_cd else 'Dịch chuyển · chưa sẵn sàng')
                return
            action = {'fire': 'burst', 'lightning': 'shoot', 'heal': 'heal', 'wind': 'push'}.get(value)
            spec = ACTIONS.get(action)
            if value == 'ice':
                spec = type(ACTIONS['push'])('', '', 'V', 'FROST', 'Băng trụ', 16, 2.6)
            if spec is not None:
                reason = self.cast_motion(spec)
                self.gesture.report_result(f'{spec.name} · {reason}' if reason else spec.name)

    def apply_gesture(self, ev) -> None:
        if not self.camera_focus:
            return
        if getattr(self.gesture, 'one_hand', False):
            self.apply_solo_gesture(ev)
            return
        p = self.player
        scene = self.menu_scene()
        if self.control_view:
            self.control_result(self.control_view.gesture(ev.action,self.control_rows))
            return
        if scene:
            self._confirm_key = None
            if ev.action == 'cmd_settings':
                self.open_controls()
                return
            if ev.action.startswith('cmd_'):
                shortcut = {
                    'menu': {'cmd_try': pygame.K_p, 'cmd_alt': pygame.K_t, 'cmd_save': pygame.K_s},
                    'elements': {'cmd_try': pygame.K_p},
                    'pause': {'cmd_save': pygame.K_s, 'cmd_quit': pygame.K_q},
                    'stage_preview': {'cmd_try': pygame.K_b, 'cmd_alt': pygame.K_n, 'cmd_save': pygame.K_r},
                    'victory': {'cmd_save': pygame.K_r},
                    'lab_pause': {'cmd_try': pygame.K_PERIOD, 'cmd_alt': pygame.K_F4},
                }.get(scene,{}).get(ev.action)
                if shortcut is not None:
                    self.dispatch_key(shortcut, hand=True)
                return
            if scene == 'lab_pause':
                if ev.action in ('menu_back','menu_confirm'):
                    self.dispatch_key(pygame.K_p, hand=True)
                return
            if scene == 'story':
                if ev.action == 'story_next' and self.pages.click(self):
                    self.finish_pages()
                return
            if ev.action == 'menu_select':
                self.presentation.ui_sound('move')
                return
            if ev.action == 'menu_back' and scene == 'menu':
                self.menu_index = 0
                return
            if ev.action in ('menu_left','menu_right') and scene == 'stage_preview':
                self.preview_index = (self.preview_index + (1 if ev.action == 'menu_right' else -1)) % 4
                return
            key = {'menu_left': pygame.K_LEFT, 'menu_right': pygame.K_RIGHT,
                   'menu_up': pygame.K_UP, 'menu_down': pygame.K_DOWN,
                   'menu_confirm': pygame.K_RETURN, 'menu_back': pygame.K_ESCAPE}.get(ev.action)
            if key is not None:
                self.handle_key(key, hand=True)
            return
        if self.state != 'play':
            return
        if self.training and self.lab.paused:
            return
        if ev.action == 'upgrade':
            self.dispatch_key(pygame.K_u, hand=True)
            return
        if ev.action == 'cmd_quick':
            self.dispatch_key(pygame.K_F4, hand=True)
            return
        if ev.action == 'cmd_pause':
            self.dispatch_key(pygame.K_p if self.training else pygame.K_ESCAPE, hand=True)
            return
        token = getattr(ev, 'token', '')
        action = self.controls.events.get(token,ev.action).split('.')[0]
        if pygame.time.get_ticks() < self._keyboard_until.get(action, 0):
            return
        if action in ACTIONS and (token or ev.gesture == 'motion'):
            spec = ACTIONS[action]
            if ev.aim:
                p.facing = ev.aim
            reason = self.cast_motion(spec)
            self.hand_result = (spec.guide, '—' if reason else spec.name, reason)
            return
        if ev.action == 'interact':
            if self.training:
                training.exit_room(self)
            elif self.has_interact_target():
                self.dispatch_key(pygame.K_f, hand=True)
            return
        if ev.action in ('dash_left','dash_right'):
            self.start_dash(-1 if ev.action == 'dash_left' else 1, blink=True)
            return
        if ev.action == 'jump':
            if p.on_ground:
                p.vy, p.on_ground = -138, False
            return
        if ev.aim:  # nghiêng tay sang trái/phải để quay hướng trước khi tung chiêu
            p.facing = ev.aim
        if action == "attack":
            self.use_attack()
        elif action in journey_spells.ACTIONS:
            if self.training and self.trial_page and action != 'SOUL':
                layout = journey_spells.ACTIONS if training.is_journey(self) else training.STANDARD
                page = training.current_page(self)
                if action not in layout or layout.index(action) >= len(page):
                    return
                action = page[layout.index(action)]
            old_mp = p.mp
            self.cast_spell(action)
            resolved = journey_spells.spell_id(self.school, journey_spells.SLOTS.index(action)) if (
                not self.training and self.school and action in journey_spells.SLOTS) else action
            success = self.training or p.mp < old_mp
            if action == 'SOUL':
                success = bool(self.souls.allies) and self.souls.charge == 0
            reason = '' if success else ('Đang hồi' if p.spell_cd.get(action) else 'Kiểm tra cấp, mana hoặc hồn')
            gesture_name = 'Nét vẽ' if ev.gesture == 'drawing' else POSES.get(ev.gesture, ev.gesture)
            if ev.token.startswith('hold.') and getattr(self.gesture, 'reserve_index', False):
                gesture_name = self.controls.token_label(ev.token, reserve_index=True)
            self.hand_result = (gesture_name,
                                training.NAMES.get(resolved,resolved) if success else '—',reason)
            if ev.gesture == 'drawing' and success:
                self.gesture_flash = self.hand_result[1]
                self.gesture_flash_timer = .7
        elif action == "potion_hp":
            self.use_potion("hp")
        elif action == "potion_mp":
            self.use_potion("mp")
        bindings = self.gesture.bindings if self.gesture and hasattr(self.gesture, 'bindings') else GESTURE_BINDINGS
        binding = bindings.get(ev.gesture)
        if binding:
            self.gesture_flash = binding.label
            self.gesture_flash_timer = 0.7

    def toggle_gesture(self) -> None:
        if self.gesture is None or not self.gesture.available:
            self.say("Thiếu thư viện điều khiển cử chỉ. Cài đặt bằng: python -m pip install -r requirements.txt", 3.5)
            return
        self.hand_result = ('—','—','')
        self.gesture.toggle()
        self.say("Đã bật điều khiển cử chỉ tay" if self.gesture.enabled else "Đã tắt điều khiển cử chỉ tay", 1.8)

    @staticmethod
    def within_cast(x, origin):
        return origin is None or abs(x-origin) <= PLAYER_REACH

    def area_damage(self, cx: float, cy: float, radius: float, damage: int,
                    damage_type: str = "", *, beast=False, origin=None) -> bool:
        landed = False
        for enemy in self.enemies:
            x = enemy.x + (6 if origin is None else enemy.w/2)
            if (not enemy.dead and self.within_cast(x, origin)
                    and math.hypot(x - cx, enemy.y + 7 - cy) < radius):
                self.damage_enemy(enemy, damage, x, enemy.y + 7, beast=beast)
                landed = True
        if (self.boss and not self.boss.dead and self.within_cast(self.boss.x + 21, origin)
                and math.hypot(self.boss.x + 21 - cx, self.boss.y + 15 - cy) < radius + 12):
            before = self.boss.hp
            self.damage_boss(damage, damage_type)
            landed |= self.boss.hp < before
        return landed

    def spawn_lightning_arc(self, start: tuple[float, float],
                            end: tuple[float, float]) -> None:
        points = [start]
        segments = 5
        for index in range(1, segments):
            ratio = index / segments
            x = start[0] + (end[0] - start[0]) * ratio
            y = start[1] + (end[1] - start[1]) * ratio
            points.append((x + random.uniform(-8, 8), y + random.uniform(-8, 8)))
        points.append(end)
        self.lightning_arcs.append(LightningArc(points))

    def chain_lightning(self, x: float, y: float, damage: int,
                        first_target: Optional[Enemy] = None, *, origin=None) -> None:
        in_range = [e for e in self.enemies if self.within_cast(e.x + e.w/2, origin)]
        hit_ids: set[int] = set()
        previous = (x, y)
        if first_target is not None:
            hit_ids.add(id(first_target))
            previous = (first_target.x + first_target.w / 2,
                        first_target.y + first_target.h / 2)
            self.spawn_lightning_arc((x, y), previous)
            for enemy in in_range:
                enemy_x = enemy.x + enemy.w / 2
                enemy_y = enemy.y + enemy.h / 2
                if (not enemy.dead and id(enemy) not in hit_ids and
                        math.hypot(enemy_x - previous[0], enemy_y - previous[1]) <= 30):
                    self.damage_enemy(enemy, max(1, damage // 2),
                                      enemy_x, enemy_y)
                    hit_ids.add(id(enemy))

        for hop in range(3):
            candidates = [
                enemy for enemy in in_range
                if not enemy.dead and id(enemy) not in hit_ids
                and math.hypot(enemy.x + enemy.w / 2 - previous[0],
                               enemy.y + enemy.h / 2 - previous[1]) <= 112
            ]
            if not candidates:
                break
            target = min(candidates, key=lambda enemy: math.hypot(
                enemy.x + enemy.w / 2 - previous[0],
                enemy.y + enemy.h / 2 - previous[1]))
            target_x = target.x + target.w / 2
            target_y = target.y + target.h / 2
            self.spawn_lightning_arc(previous, (target_x, target_y))
            chain_damage = max(1, int(damage * .8 ** (hop + 1)))
            self.damage_enemy(target, chain_damage, target_x, target_y)
            hit_ids.add(id(target))

            for enemy in in_range:
                enemy_x = enemy.x + enemy.w / 2
                enemy_y = enemy.y + enemy.h / 2
                if (not enemy.dead and id(enemy) not in hit_ids and
                        math.hypot(enemy_x - target_x, enemy_y - target_y) <= 30):
                    self.damage_enemy(enemy, max(1, chain_damage // 2),
                                      enemy_x, enemy_y)
                    hit_ids.add(id(enemy))
            previous = (target_x, target_y)

    def ring_effect(self, x: float, y: float, color: tuple, mult: int = 1) -> None:
        kind = "rune" if mult == 1 else "void"
        radius = 43 if kind == "rune" else 70
        duration = .46 if kind == "rune" else .68
        self.spell_effects.append(
            SpellEffect(kind, x, y, color, radius, duration, duration))

    def use_attack(self) -> None:
        """Quick staff strike: directional, short range, no mana cost."""
        p = self.player
        if p.attack_cd > 0:
            return
        self.character_intro = 0.0
        self.cast_pose = 0.0
        p.attack_cd = melee.COOLDOWN
        self.campaign.intro_safe = False
        p.attack_anim = melee.DURATION
        p.attack_facing = p.facing
        p.attack_pending = True

    def update_melee(self, dt: float) -> None:
        p = self.player
        previous = p.attack_anim
        p.attack_anim = max(0., previous - dt)
        if not p.attack_pending or previous <= 0:
            return
        if melee.DURATION - p.attack_anim < melee.CONTACT:
            return
        p.attack_pending = False
        self.presentation.sound('swing')
        self.presentation.legacy('J',p.x+6,p.y+4,p.attack_facing)
        # Hit zone starts just in front of the mage and reaches about 58 px.
        origin_x = p.x + 6
        hit_y = p.y + 12
        hit_center = origin_x + p.attack_facing * 34

        for enemy in self.enemies:
            if enemy.dead:
                continue
            enemy_x = enemy.x + enemy.w / 2
            enemy_y = enemy.y + enemy.h / 2
            in_front = (enemy_x - origin_x) * p.attack_facing >= -2
            in_range = abs(enemy_x - hit_center) <= 30
            if in_front and in_range and abs(enemy_y - hit_y) <= 25:
                self.damage_enemy(enemy, cfg.staff_damage(p.power), enemy_x, enemy_y)
                self.accent('J',enemy_x,enemy_y,p.attack_facing)
                enemy.knockback_vx = p.attack_facing * 58
                enemy.knockback = .10

        if self.boss and not self.boss.dead:
            boss_x = self.boss.x + 21
            in_front = (boss_x - origin_x) * p.attack_facing >= -4
            if in_front and abs(boss_x - hit_center) <= 42:
                self.accent('J',boss_x,hit_y,p.attack_facing)
                self.damage_boss(cfg.staff_damage(p.power))

    def upgrade(self, choice: int) -> None:
        p = self.player
        if p.skill_points <= 0:
            self.upgrade_message = "Bạn chưa có điểm nâng cấp. Hãy tiêu diệt quái vật và trùm!"
            return
        if choice == 1:
            p.max_hp += cfg.UPGRADE_MAX_HP
            p.hp = min(p.max_hp, p.hp + cfg.UPGRADE_HEAL)
            self.upgrade_message = "+25 máu tối đa, hồi 35 máu."
        elif choice == 2:
            p.max_mp += cfg.UPGRADE_MAX_MP
            p.mp = min(p.max_mp, p.mp + cfg.UPGRADE_RESTORE_MP)
            self.upgrade_message = "+20 năng lượng tối đa, hồi 30 năng lượng."
        elif choice == 3:
            p.power += cfg.UPGRADE_POWER
            self.upgrade_message = "+1 sức mạnh phép thuật."
        elif choice == 4:
            p.defense += cfg.UPGRADE_DEFENSE
            p.speed = min(cfg.UPGRADE_SPEED_CAP + self.market.modifier('speed'), p.speed + cfg.UPGRADE_SPEED)
            self.upgrade_message = "+1 phòng thủ và tăng tốc độ."
        p.skill_points -= 1
        self.save_progress()

    def use_potion(self, kind: str, automatic: bool = False) -> None:
        p = self.player
        if kind == "hp" and p.potions_hp > 0 and p.hp < p.max_hp:
            p.potions_hp -= 1
            p.hp = min(p.max_hp, p.hp + cfg.POTION_HP)
            self.burst(p.x + 6, p.y + 8, GREEN, 12)
            message = "TỰ ĐỘNG HỒI 55 MÁU" if automatic else "ĐÃ HỒI 55 MÁU"
            self.say(message, 1.2)
        elif kind == "mp" and p.potions_mp > 0 and p.mp < p.max_mp:
            p.potions_mp -= 1
            p.mp = min(p.max_mp, p.mp + cfg.POTION_MP)
            self.burst(p.x + 6, p.y + 8, CYAN, 12)
            message = "TỰ ĐỘNG HỒI 45 NĂNG LƯỢNG" if automatic else "ĐÃ HỒI 45 NĂNG LƯỢNG"
            self.say(message, 1.2)

    def spawn_boss(self, restoring=False) -> None:
        if self.boss_spawned or self.training or self.bosses_defeated > self.area_index:
            return
        self.boss_spawned = True
        hp = cfg.BOSS_HP[self.area_index]
        self.boss = Boss(self.world_w - 300, 174, self.area["boss"], hp, hp,
                         self.area["boss_color"], self.area["boss_kind"], self.area["boss_style"])
        self.boss.allowance = hp * cfg.BOSS_DPS_LIMIT
        self.boss.last_hit = self.time
        if restoring:
            return
        self.world_audio.cue('boss')
        self.say(f"CẨN THẬN! {self.area['boss']} XUẤT HIỆN!", 3.4)
        self.shake = .25

    def boss_update(self, dt: float) -> None:
        b = self.boss
        if not b or b.dead:
            return
        p = self.player
        b.hurt_timer = max(0, b.hurt_timer - dt)
        b.attack_anim = max(0.0, b.attack_anim - dt)
        b.phase = 2 if b.hp < b.max_hp * cfg.BOSS_PHASE_THRESHOLD else 1
        # Keep the combat origin fixed. Breathing motion belongs to draw_boss.
        origin = b.x + 21
        if abs(p.x+6-origin) > BOSS_REACH:
            # Re-enter a visible windup instead of firing immediately on return.
            b.attack_timer = max(.65, b.attack_timer)
            return
        b.attack_timer -= dt
        if b.attack_timer <= 0:
            b.attack_timer = 1.9 if b.phase == 1 else 1.3
            b.attack_anim = 1.2
            move_index = b.attack_index
            b.attack_index += 1
            special_move = move_index % 2 == 1
            style = b.style
            patterns = {
                "roots": ((113, 220, 111), "root"),
                "poison": ((154, 226, 73), "poison"),
                "ice": ((104, 221, 255), "ice"),
                "fire": ((255, 104, 52), "fire"),
            }
            color, effect = patterns[style]
            projectile_damage = cfg.BOSS_DAMAGE[self.area_index]
            projectile_count = 0
            projectile_speed = 0
            spread_step = 0.0
            projectile_radius = 3
            projectile_splash = 0
            hazard_specs = []

            if style == "roots":
                if special_move:
                    for offset in (-30, 0, 30):
                        hazard_specs.append((
                            clamp(p.x + 6 + offset, 12, self.world_w - 12),
                            15, .82, .72, .78))
                    move_name = "Cẩn thận: dây gai sắp mọc lên!"
                else:
                    projectile_count, projectile_speed, spread_step = 3, 118, .18
                    move_name = "Gai nhọn xuyên phòng!"
            elif style == "poison":
                if special_move:
                    hazard_specs.append((p.x + 6, 36, .86, 3.2, .9))
                    move_name = "Cẩn thận: độc khí sắp lan tỏa!"
                else:
                    projectile_count, projectile_speed = 1, 88
                    projectile_radius, projectile_splash = 5, 25
                    move_name = "Độc Vũ phun dịch độc!"
            elif style == "ice":
                if special_move:
                    hazard_specs.append((p.x + 6, 22, .76, .9, .78))
                    projectile_count, projectile_speed, spread_step = 3, 146, .2
                    move_name = "Cẩn thận: sóng băng sắp đóng băng mặt đất!"
                else:
                    projectile_count, projectile_speed, spread_step = 5, 132, .16
                    move_name = "Băng Vũ Phi Thăng!"
            else:
                if special_move:
                    for index, offset in enumerate((-34, 0, 34)):
                        hazard_specs.append((
                            clamp(p.x + 6 + offset, 12, self.world_w - 12),
                            19, .72 + index * .2, .72, .78))
                    move_name = "Cẩn thận: khe nứt dung nham sắp phun trào!"
                else:
                    projectile_count, projectile_speed = 1, 84
                    projectile_radius, projectile_splash = 5, 30
                    move_name = "Hỏa Cầu Địa Ngục!"

            for i in range(projectile_count):
                dx = p.x + 6 - origin
                dy = p.y + 10 - (b.y - 13)
                spread = (i - (projectile_count - 1) / 2) * spread_step
                ang = math.atan2(dy, dx) + spread
                self.projectiles.append(Projectile(
                    origin, b.y - 13, math.cos(ang) * projectile_speed,
                    projectile_damage, color, projectile_radius, projectile_splash,
                    "enemy", 3.0, math.sin(ang) * projectile_speed, effect,
                    origin_x=origin, reach=BOSS_REACH))
            placed = set()
            for x, radius, telegraph, duration, damage_interval in hazard_specs:
                x = clamp(x, max(radius, origin-BOSS_REACH+radius),
                          min(self.world_w-radius, origin+BOSS_REACH-radius))
                if x in placed:
                    continue
                placed.add(x)
                self.boss_hazards.append(BossHazard(
                    x, 194, radius, projectile_damage, color, effect,
                    telegraph=telegraph, active_timer=duration,
                    damage_timer=0.0, telegraph_duration=telegraph,
                    damage_interval=damage_interval, origin_x=origin))
            self.say(move_name, 1.0)
            self.burst(b.x + 15, b.y + 17, color, 8)

    def hit_player(self, damage: int, effect: str = "", *, contact_facing: int = 0) -> None:
        p = self.player
        if p.invuln > 0:
            return
        if self.training:
            p.invuln = .72
            self.burst(p.x+6,p.y+8,RED,5)
            return
        actual = max(1, damage - p.defense * cfg.DEFENSE_REDUCTION)
        p.hp -= actual
        if contact_facing and not self.fire.reduced:
            self.accent('PLAYER_HIT', p.x+6, p.y+8, contact_facing)
        p.invuln = .72
        self.shake = .14
        self.burst(p.x + 6, p.y + 8, RED, 8)
        if effect == "poison":
            p.poison_timer = max(p.poison_timer, 4.0)
        elif effect == "fire":
            p.burn_timer = max(p.burn_timer, 3.0)
        elif effect == "root":
            p.slow_timer = max(p.slow_timer, 2.2)
        elif effect == "ice":
            p.slow_timer = max(p.slow_timer, 2.8)
        if p.hp <= 0:
            p.hp = 0
            self.state = "gameover"

    def boss_hazards_update(self, dt: float) -> None:
        p = self.player
        for hazard in self.boss_hazards:
            if hazard.telegraph > 0:
                hazard.telegraph = max(0.0, hazard.telegraph - dt)
                continue
            hazard.active_timer -= dt
            hazard.damage_timer = max(0.0, hazard.damage_timer - dt)
            if (hazard.damage_timer <= 0 and
                    (hazard.origin_x is None or abs(p.x+6-hazard.origin_x) <= BOSS_REACH) and
                    abs(p.x + 6 - hazard.x) <= hazard.radius and
                    abs(p.y + 11 - hazard.y) < 30):
                self.hit_player(hazard.damage, hazard.effect)
                hazard.damage_timer = hazard.damage_interval
        self.boss_hazards = [hazard for hazard in self.boss_hazards if hazard.active_timer > 0]

    def update(self, dt: float) -> None:
        scene = self.menu_scene()
        if self.gesture is not None:
            one_hand = getattr(self.gesture, 'one_hand', False)
            if not one_hand and hasattr(self.gesture, 'set_play_state'):
                self.gesture.set_play_state(training=self.training, has_target=self.has_interact_target())
            self.gesture.set_context(self.camera_focus and self.state == 'play' and not scene,
                                     menu=scene if self.camera_focus else None)
            for ev in self.gesture.poll():
                self.apply_gesture(ev)
                if self.menu_scene() != scene:
                    return
        if self.control_view or self.quick_view:
            return
        if self.training:
            if self.lab.paused:
                if not self.lab.step:
                    self.presentation.fire_loop(False)
                    return
                self.lab.step = False
                dt = 1 / FPS
            else:
                dt *= self.lab.speed
        self.time += dt
        self.world_audio.update(self)
        if self.state != 'play' or self.campaign.shop_open:
            self.presentation.fire_loop(False)
        if scene == 'story' and self.pages.tick(self, dt):
            self.finish_pages()
            return
        if self.state == 'ending':
            previous = self.ending_time
            self.ending_time += dt
            for knock in ending.KNOCKS:
                cue_time = ending.SCENE * (1 + knock / 5)
                if previous < cue_time <= self.ending_time and not self.presentation.muted:
                    sound = self.presentation.sounds.get('world-knock')
                    if sound:
                        sound.play()
            if self.ending_time >= ending.DURATION:
                self.finish_pages()
            return
        if (self.state == 'play' and self.character_intro > 0 and self.area_index
                and not self.campaign.intro_safe):
            # A checkpoint already in combat takes precedence over the arrival scene.
            self.character_intro = 0.
        if self.state=='play' and getattr(self,'character_intro',0)>0:
            if self.area_index == 1:
                elapsed = chapter_story.DURATION - self.character_intro
                for knock in chapter_story.KNOCKS:
                    if elapsed < knock <= chapter_story.DURATION - (self.character_intro - dt):
                        self.world_audio.cue('knock')
            self.character_intro -= dt
            if self.character_intro < 1e-9:
                self.character_intro = 0.
                self.finish_pages()
            return
        if self.state == 'play' and not self.training and not self.campaign.shop_open:
            self.day_time = day_cycle.normalize(self.day_time + dt)
        active = self.state in ('play', 'boss_finish')
        visible_thought = True
        thought = self.campaign.current
        if thought and thought['anchor'] in ('npc','boss'):
            anchor_x = self.campaign.npc_x if thought['anchor']=='npc' else (self.boss.x+15 if self.boss else self.campaign.npc_x-100)
            visible_thought = -25 <= anchor_x-self.camera_x <= BASE_W+25
        obscured = bool(self.spell_sequences) and not self.campaign.merchant_ready
        self.campaign.tick(dt, paused=not active or not visible_thought or obscured)
        self.presentation.tick(dt if active else 0)
        self.fire.tick(dt if active else 0)
        self.message_timer = max(0, self.message_timer - dt)
        if self.last_save_notice < 0:
            self.last_save_notice = min(0, self.last_save_notice + dt)
        else:
            self.last_save_notice = max(0, self.last_save_notice - dt)
        self.shake = max(0, self.shake - dt)
        self.gesture_flash_timer = max(0.0, self.gesture_flash_timer - dt)
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]
        for arc in self.lightning_arcs:
            arc.life -= dt
        self.lightning_arcs = [arc for arc in self.lightning_arcs if arc.life > 0]
        for effect in self.spell_effects:
            effect.life -= dt
        self.spell_effects = [effect for effect in self.spell_effects if effect.life > 0]
        if self.state == "boss_finish":
            self.boss_hazards.clear()
            self.projectiles.clear()
            if self.boss:
                before = self.boss.finish_timer
                self.boss.finish_timer = max(0.0, before - dt)
                self.cast_pose = min(.55, self.boss.finish_timer)
                if before > self.boss.finish_duration*.16 >= self.boss.finish_timer:
                    self.presentation.sound('soul')
                if self.boss.finish_timer <= 0:
                    self.open_rest_area()
            return
        if self.state != "play":
            return
        if self.campaign.shop_open:
            return
        if self.training:
            training.tick_numbers(self)
        for hit in self.accents:
            hit[3] += dt
        self.accents = [hit for hit in self.accents if hit[3] < .38]
        if self.presentation.freeze > 0:
            return
        p = self.player
        keys = pygame.key.get_pressed()
        move = self.controls.direction(keys) if self.camera_focus else 0
        if self.camera_focus and move == 0 and self.gesture is not None:
            move = self.gesture.snapshot().get('move', 0.0)
        if abs(move) > .01:
            self.walk_target = None
        elif self.walk_target is not None:
            dx = self.walk_target - p.x - 6
            if abs(dx) <= max(1., dt*p.speed):
                self.walk_target = None
            else:
                move = 1 if dx > 0 else -1
        if abs(move) > .01 or self.campaign.current is None:
            self.campaign.intro_safe = False
        p.poison_timer = max(0.0, p.poison_timer - dt)
        p.burn_timer = max(0.0, p.burn_timer - dt)
        p.slow_timer = max(0.0, p.slow_timer - dt)
        if p.poison_timer > 0:
            p.poison_tick_timer -= dt
            if p.poison_tick_timer <= 0:
                self.hit_player(cfg.POISON_DAMAGE)
                p.poison_tick_timer = .9
        else:
            p.poison_tick_timer = 0.0
        if p.burn_timer > 0:
            p.burn_tick_timer -= dt
            if p.burn_tick_timer <= 0:
                self.hit_player(cfg.BURN_DAMAGE)
                p.burn_tick_timer = .7
        else:
            p.burn_tick_timer = 0.0
        p.vx = move * p.speed * (0.55 if p.slow_timer > 0 else 1.0)
        if move and p.attack_anim <= 0:
            p.facing = 1 if move > 0 else -1
        if p.dash_time>0:
            self.update_dash(dt)
        else:
            p.x += p.vx * dt
        p.dash_echo=max(0.,p.dash_echo-dt)
        p.dash_cd=max(0.,p.dash_cd-dt)
        p.x = clamp(p.x, 0, self.world_w - 20)
        p.vy += 330 * dt
        p.y += p.vy * dt
        ground_y = 200
        if p.y + 22 >= ground_y:
            p.y = ground_y - 22
            p.vy = 0
            p.on_ground = True
        else:
            p.on_ground = False
        p.mp = min(p.max_mp, p.mp + cfg.MP_REGEN * dt)
        p.attack_cd = max(0, p.attack_cd - dt)
        self.update_melee(dt)
        self._auto_attack_tick()
        self.cast_pose = max(0, self.cast_pose - dt)
        p.invuln = max(0, p.invuln - dt)
        for k in p.spell_cd:
            p.spell_cd[k] = max(0, p.spell_cd[k] - dt)
        self.camera_x = clamp(p.x - BASE_W * .42, 0, self.world_w - BASE_W)

        if self.training:
            self.lab.tick(self, dt)
        self.update_spell_sequences(dt)
        if self.state != "play":
            return

        if self.training:
            if not any(not e.dead for e in self.enemies):
                self.respawn -= dt
                if self.respawn <= 0:
                    training.targets(self,Enemy)
        self.souls.tick(self,dt)
        if self.state != 'play':
            return
        # AI state machine: patrol, detect, chase, wind-up, attack and recover.
        if self.campaign.intro_safe:
            return
        if not self.training:
            enemy_respawn.tick(self, dt, view_width=BASE_W)
        darkness = 0. if self.training else day_cycle.night_strength(self.day_time)
        for e in self.enemies:
            old_x = e.x
            e.moving = False
            e.hp_visible = max(0., e.hp_visible-dt)
            e.stagger=max(0.,e.stagger-dt)
            e.armor_broken=max(0.,e.armor_broken-dt)
            e.walk_phase=(e.walk_phase+dt)%math.tau
            if e.frozen <= 0:
                e.anim_time += dt
            e.frozen=max(0,e.frozen-dt)
            e.hurt_timer = max(0.0, e.hurt_timer - dt)
            e.attack_cooldown = max(0.0, e.attack_cooldown - dt)
            previous_attack = e.attack_anim
            e.attack_anim = max(0.0, e.attack_anim - dt)
            if e.dead:
                e.death_timer = max(0.0, e.death_timer - dt)
                continue
            if e.airborne_ground is not None or e.frozen > 0:
                continue
            # A summon can stun and displace in the same frame. Resolve its
            # impulse during the stun, without letting the target attack.
            if e.stagger > 0:
                if e.summon_contact and self.presentation.recoiling(e) and e.knockback > 0:
                    e.x = clamp(e.x + e.knockback_vx * dt, 0, self.world_w - e.w)
                    e.knockback = max(0., e.knockback - dt)
                    e.knockback_vx *= max(0., 1. - 7. * dt)
                continue
            ex = e.x + e.w/2
            ally = min(self.souls.allies, key=lambda a: abs(a.x+a.w/2-ex), default=None)
            aim_ally = ally and self.souls.seal <= .5 and abs(ally.x+ally.w/2-ex) < abs(p.x+6-ex)
            target = ally if aim_ally else p
            dx = target.x + (ally.w/2 if aim_ally else 6) - ex
            distance = abs(dx)
            vertical_close = abs((target.y + 11) - (e.y + e.h / 2)) < 30
            if previous_attack <= 0 and e.knockback <= 0 and abs(dx)>1:
                e.direction = 1 if dx > 0 else -1
            detect_range = 205 if e.kind in ("goblin", "skeleton", "demon") else 165
            if getattr(e, 'respawned', False):
                # A patrol returning behind the party guards its camp until approached.
                detect_range = 65
            attack_range = 24 if e.kind in ("slime", "bat") else 30
            ranged_skeleton = self.area_index == 1 and e.kind == "skeleton"
            if e.knockback > 0:
                e.x += e.knockback_vx * dt
                e.knockback = max(0.0, e.knockback - dt)
                e.knockback_vx *= max(0.0, 1.0 - 7.0 * dt)
            elif previous_attack <= 0:
                if distance <= detect_range and vertical_close:
                    ranged = ranged_skeleton and attack_range < distance <= 150
                    if not ranged and distance > attack_range:
                        move_speed = e.speed * (1.45 if distance < 65 else 1.3) * (1+cfg.NIGHT_SPEED_BONUS*darkness)
                        e.x += e.direction * move_speed * dt
                    elif e.attack_cooldown <= 0:
                        e.attack_anim = .34
                        e.ranged_attack = ranged
                        e.attack_cooldown = 1.35 if ranged else (1.0 if e.kind in ('ice','demon') else .82)
                else:
                    patrol_target = e.patrol_origin + math.sin(e.anim_time * .85 + e.patrol_phase) * 34
                    if abs(patrol_target-e.x)>3 and e.speed>0:
                        e.direction = 1 if patrol_target > e.x else -1
                        e.x += e.direction*e.speed*.34*dt
            # The contact frame, projectile release and melee collision share a clock.
            if previous_attack > .20 >= e.attack_anim and dx*e.direction>=-2:
                strike = round(e.damage * (1+cfg.NIGHT_DAMAGE_BONUS*darkness))
                if e.ranged_attack:
                    dy = target.y+10-(e.y+e.h/2)
                    scale = 155/max(1.,math.hypot(dx,dy))
                    self.projectiles.append(Projectile(e.x+e.w/2,e.y+e.h/2,dx*scale,
                        strike,(224,213,184),radius=4,owner='enemy',life=2.2,vy=dy*scale,effect='bone',
                        origin_x=e.x+e.w/2, reach=150))
                elif distance < attack_range+8 and vertical_close:
                    if aim_ally:
                        self.souls.hurt(self, strike, ally)
                    else:
                        self.hit_player(strike, contact_facing=e.direction)
            e.x = clamp(e.x, 0, self.world_w - e.w)
            e.moving = abs(e.x-old_x)>.001 and e.knockback<=0
            if e.moving:
                e.walk_distance += abs(e.x-old_x)
        self.enemies = [e for e in self.enemies if not (e.dead and e.death_timer <= 0)]

        # Floating HP/MP drops settle and can be collected by touching them.
        for drop in self.loot_drops:
            drop.age += dt
            if drop.kind != 'relic':
                drop.life -= dt
            if drop.y < 184:
                drop.y += drop.vy * dt
                drop.vy += 125 * dt
            else:
                drop.y = 184
            if abs((p.x + 6) - drop.x) < 17 and abs((p.y + 12) - drop.y) < 27:
                if drop.kind == "relic":
                    relic_index = drop.relic_index
                    if 0 <= relic_index < len(BOSS_RELICS):
                        self.apply_boss_relic(relic_index)
                    drop.collected = True
                    relic = BOSS_RELICS[relic_index] if 0 <= relic_index < len(BOSS_RELICS) else None
                    self.burst(drop.x, drop.y, relic["color"] if relic else GOLD, 20)
                elif drop.kind == "hp":
                    market.grant_potions(p, hp=1)
                    auto_use = p.hp <= p.max_hp * cfg.AUTO_HP_THRESHOLD
                    drop.collected = True
                    if auto_use:
                        self.use_potion(drop.kind, automatic=True)
                    else:
                        self.say("ĐÃ CẤT BÌNH MÁU VÀO TÚI", 1.4)
                    self.burst(drop.x, drop.y, GREEN, 12)
                else:
                    market.grant_potions(p, mp=1)
                    auto_use = p.mp <= p.max_mp * cfg.AUTO_MP_THRESHOLD
                    drop.collected = True
                    if auto_use:
                        self.use_potion(drop.kind, automatic=True)
                    else:
                        self.say("ĐÃ CẤT BÌNH NĂNG LƯỢNG VÀO TÚI", 1.4)
                    self.burst(drop.x, drop.y, CYAN, 12)
        self.loot_drops = [d for d in self.loot_drops if d.life > 0 and not d.collected]

        # Boss gate opens near the end of the map.
        if not self.training and p.x > self.world_w - 520 and not self.boss_spawned:
            self.spawn_boss()
        if not self.training:
            self.campaign.on_progress(self.area_index, p.x, self.world_w,
                                      bool(self.boss and not self.boss.dead))
        self.boss_update(dt)
        self.boss_hazards_update(dt)

        # Move projectiles and resolve collisions.
        for proj in self.projectiles:
            travel_dt = min(dt, proj.life)
            if proj.origin_x is not None and proj.vx:
                remaining = max(0., proj.reach - abs(proj.x-proj.origin_x))
                travel_dt = min(travel_dt, remaining/abs(proj.vx))
            proj.x += proj.vx * travel_dt
            proj.y += proj.vy * travel_dt
            if proj.owner == "player":
                proj.y += math.sin(self.time * 8 + proj.x * .1) * 5 * dt
            if proj.owner == "player":
                for e in self.enemies:
                    if not self.within_cast(e.x+e.w/2,proj.origin_x):
                        continue
                    if not e.dead and abs(proj.x - (e.x + e.w / 2)) < e.w / 2 + proj.radius and abs(proj.y - (e.y + e.h / 2)) < e.h / 2 + proj.radius:
                        first = len(self.presentation.numbers)
                        self.damage_enemy(e, proj.damage, e.x + 6, e.y + 7)
                        if proj.effect == "lightning":
                            self.chain_lightning(proj.x, proj.y, proj.damage, e, origin=proj.origin_x)
                        elif proj.splash:
                            self.area_damage(proj.x, proj.y, proj.splash, proj.damage // 2,
                                             proj.effect, origin=proj.origin_x)
                            if proj.effect == "fire":
                                self.spell_effects.append(SpellEffect(
                                    "fire", proj.x, proj.y, proj.color,
                                    proj.splash, .3, .3))
                        proj.life = 0
                        if proj.effect=='fire':
                            if self.training:
                                self.lab.record_hit(self, proj)
                            self.fire.hit(self,'E',proj.x,1 if proj.vx>=0 else -1,first)
                            self.accent('E',proj.x,proj.y,1 if proj.vx>=0 else -1)
                            self.presentation.legacy('FIRE_HIT',proj.x,proj.y,1 if proj.vx>=0 else -1)
                            self.presentation.sound('fire-impact')
                        break
                if (proj.life > 0 and self.boss and not self.boss.dead
                        and self.within_cast(self.boss.x+21,proj.origin_x)
                        and abs(proj.x - (self.boss.x + 21)) < 20
                        and abs(proj.y - (self.boss.y + 18)) < 22):
                    first = len(self.presentation.numbers)
                    self.damage_boss(proj.damage, proj.effect)
                    if proj.effect == "lightning":
                        self.chain_lightning(self.boss.x + 21, self.boss.y + 18,
                                             proj.damage, origin=proj.origin_x)
                    elif proj.splash:
                        self.area_damage(proj.x, proj.y, proj.splash,
                                         proj.damage // 2, proj.effect, origin=proj.origin_x)
                        if proj.effect == "fire":
                            self.spell_effects.append(SpellEffect(
                                "fire", proj.x, proj.y, proj.color,
                                proj.splash, .3, .3))
                    proj.life = 0
                    if proj.effect=='fire':
                        self.fire.hit(self,'E',proj.x,1 if proj.vx>=0 else -1,first)
                        self.accent('E',proj.x,proj.y,1 if proj.vx>=0 else -1)
                        self.presentation.legacy('FIRE_HIT',proj.x,proj.y,1 if proj.vx>=0 else -1)
                        self.presentation.sound('fire-impact')
            else:
                hit = next((a for a in self.souls.allies if self.souls.seal <= .5
                            and (proj.origin_x is None or abs(a.x+a.w/2-proj.origin_x)<=proj.reach)
                            and math.hypot(proj.x-a.x-a.w/2,proj.y-a.y-a.h/2) < proj.radius+8), None)
                if hit:
                    self.souls.hurt(self, proj.damage, hit)
                    proj.life = 0
                    continue
                distance = math.hypot(proj.x - (p.x + 6), proj.y - (p.y + 10))
                if ((proj.origin_x is None or abs(p.x+6-proj.origin_x)<=proj.reach)
                        and distance <= 8+proj.radius):
                    if p.invuln <= 0 and proj.splash:
                        self.burst(proj.x, proj.y, proj.color, 9)
                        self.spell_effects.append(SpellEffect(
                            'contact', proj.x, proj.y, proj.color, proj.splash, .23, .23))
                    self.hit_player(proj.damage, proj.effect)
                    proj.life = 0
            proj.life = 0 if travel_dt < dt else proj.life-dt
        self.projectiles = [pr for pr in self.projectiles if pr.life > 0 and -50 < pr.x < self.world_w + 50]
        self.presentation.fire_loop(any(pr.owner == 'player' and pr.effect == 'fire'
                                        for pr in self.projectiles))

        # Portal / next region.
        if self.state == 'play' and self.portal_x is not None and p.x >= self.portal_x - 7:
            self.cross_gate()

    def cross_gate(self) -> None:
        # Chơi lại nhận thưởng theo màn; Thử màn tiếp tục trong bản sao không lưu.
        if self.campaign.farewell:
            self.enter_final_gate()
            return
        if stage_preview.active(self) and self.preview_mode == 'replay':
            stage_preview.leave(self, crossed=True)
            return
        if self.area_index >= 3:
            return
        if self.area_index < self.bosses_defeated:
            self.apply_boss_relic(self.area_index)
        self.area_index += 1
        power_bonus = cfg.AREA_POWER[self.area_index]
        self.player.power += power_bonus
        map4_bonus = MAP4_POWER_BONUS if self.area_index == 3 and not self.map4_balance_applied else 0
        if self.area_index == 3:
            self.apply_map4_balance()
        self.make_area()
        self.player.hp = self.player.max_hp
        self.player.mp = self.player.max_mp
        self.campaign.begin(self.area_index)
        self.character_intro = chapter_story.DURATION
        self.pages.reset()
        self.needs_element = True
        self.save_progress()
        if self.area_index == 3:
            self.say(f"MAP 4: +{power_bonus + map4_bonus} SỨC MẠNH, "
                     f"+{MAP4_MAX_HP_BONUS} MÁU TỐI ĐA", 3.0)
        else:
            self.say(f"KHU VỰC MỚI: {self.area['name']} (+{power_bonus} SỨC MẠNH)", 3.0)
        self.story_page = self.area_index
        self.story_return = 'play'
        self.state = 'play'
        self.world_audio.update(self)
        self.world_audio.cue('cross')

    # ------------------------------------------------------------------
    # Input
    # ------------------------------------------------------------------
    def spell_bindings(self):
        if self.training:
            keys, spells = training.hotkeys(self), training.current_page(self)
        elif self.school:
            keys, spells = journey_spells.HOTKEYS, journey_spells.ACTIONS
        else:
            keys, spells = training.HOTKEYS, training.STANDARD
        return dict(zip(map(ord, keys.lower()), spells))

    def handle_key_up(self, key: int) -> None:
        self._held_keys.discard(key)
        self.pages.release(key)
        if self.training and pygame.K_0 <= key <= pygame.K_9:
            training.number_up(self, key - pygame.K_0 or 10)

    def change_volume(self, value, feedback=True):
        self.presentation.set_volume(round(value, 2))
        self.world_audio.update(self)
        if feedback:
            self.presentation.ui_sound('move')

    def sync_hand_effects(self):
        if self.gesture is not None:
            self.gesture.hand_fx_level = self.hand_fx_level
            self.gesture.reduced_motion = self.fire.reduced

    def set_hand_effects(self, level):
        self.hand_fx_level = level
        self.sync_hand_effects()
        status = 'Hiệu ứng tay · ' + HAND_FX_LABELS[level]
        if not persist_effects(self.fire.reduced, level):
            status += ' · chỉ phiên này'
        self.say(status, 1.5)

    def draw_volume(self, surface):
        panel(surface, CONTROLS_BUTTON, (11, 20, 36, 244), (77, 138, 142), 1)
        draw_text(surface, self.controls.label(pygame.K_F6)+'  Cài đặt', *CONTROLS_BUTTON.center, CYAN, FONT_TINY, True)
        volume = self.presentation.volume
        muted = self.presentation.muted or not volume
        panel(surface, pygame.Rect(102, 247, 276, 20), (11, 20, 36, 244), (67, 90, 111), 1)
        draw_text(surface, self.controls.label('m')+'   '+('TẮT TIẾNG' if muted else 'ÂM LƯỢNG'), 149, 257, WHITE, FONT_TINY, True)
        draw_text(surface, '−', 193, 256, GOLD, FONT_SMALL, True)
        draw_text(surface, '+', 327, 256, GOLD, FONT_SMALL, True)
        draw_text(surface, f'{round(volume*100)}%', 354, 257, WHITE, FONT_TINY, True)
        width = round(volume * 110)
        surface.fill((55, 71, 93), (205, 255, 110, 4))
        surface.fill((100, 110, 122) if muted else CYAN, (205, 255, width, 4))
        surface.fill(GOLD, (203+width, 252, 5, 10))

    def handle_key(self, key: int, *, hand=False) -> None:
        if not hand and self.gesture:
            self.gesture.reset_menu()
        if self.control_view:
            self.control_result(self.control_view.key(key,self.control_rows))
            return
        scene = self.menu_scene()
        # Translate hardware once. Mouse buttons and hand commands already carry semantic keys.
        if not hand and scene != 'story' and not (self.training and pygame.K_0 <= key <= pygame.K_9):
            scope = 'play' if scene in (None,'lab_pause') else 'menu'
            key = self.controls.translate(key,scope)
            if key is None:
                return
        if self.quick_view:
            self.quick_result(self.quick_view.key(key))
            return
        if not hand and self.two_hands:
            now = pygame.time.get_ticks()
            previous, self._confirm_key = self._confirm_key, None
            if scene in ('market', 'shop', 'elements') and key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                selected = (scene, self.market_index, self.shop_selection, self.element_index)
                if not previous or previous[0] != selected or now >= previous[1]:
                    self._confirm_key = (selected, now + 3000)
                    self.presentation.ui_sound('move')
                    return
                key = pygame.K_RETURN
            if not scene and self.state == 'play':
                # Camera events may arrive a few frames after the physical key.
                action = self.spell_bindings().get(key) or {
                    pygame.K_j: 'attack', pygame.K_1: 'potion_hp', pygame.K_2: 'potion_mp',
                    pygame.K_SPACE: 'jump', pygame.K_UP: 'jump', pygame.K_f: 'interact',
                }.get(key)
                if action:
                    self._keyboard_until[action] = now + 220
                if key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                    self._keyboard_until.update(dash_left=now+220, dash_right=now+220)
        # Bàn phím ưu tiên hơn cử chỉ vẽ: Esc chỉ hủy nét, phím chiêu hủy nét rồi gọi trực tiếp 1 lần.
        if (not hand and self.state == 'play' and not scene and self.gesture is not None
                and self.gesture.pen.busy):
            if (key == pygame.K_f
                    and getattr(self.gesture, 'right_draw_only', False) and self.gesture.finish_drawing()):
                return
            if key == pygame.K_ESCAPE and not getattr(self.gesture.pen, 'wait_release', False):
                self.gesture.cancel_drawing()
                if not getattr(self.gesture, 'one_hand', False):
                    return
            if key in self.spell_bindings() or key in (pygame.K_1, pygame.K_2, pygame.K_j):
                self.gesture.cancel_drawing()
        self.dispatch_key(key,hand=hand)

    def dispatch_key(self, key: int, *, hand=False) -> None:
        if self.menu_scene() == 'story':
            if self.pages.key(self, key):
                self.finish_pages()
            return
        if key == pygame.K_F6:
            self.open_controls()
            return
        if self.state == 'play' and not self.campaign.shop_open:
            if key == pygame.K_F4:
                self.walk_target = None
                self.quick_view = QuickView(self.controls.quick_items(self))
                if self.training:
                    training.clear_numbers(self)
                self.presentation.fire_loop(False)
                return
            if key in MOTIONS:
                self.cast_motion(ACTIONS[MOTIONS[key]])
                return
        if key == pygame.K_F7:
            self.set_hand_effects((self.hand_fx_level + 1) % len(HAND_FX_LABELS))
            return
        if key == pygame.K_F8:
            self.fire.reduced = not self.fire.reduced
            self.sync_hand_effects()
            status = 'Giảm rung và chớp' if self.fire.reduced else 'Hiệu ứng đầy đủ'
            if not persist_effects(self.fire.reduced):
                status += ' · chỉ phiên này'
            self.say(status, 1.5)
            return
        if self.state == 'elements' and key not in (pygame.K_F11, pygame.K_g):
            if key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                delta = -1 if key in (pygame.K_LEFT, pygame.K_a) else 1
                element_view.select(self, self.element_index + delta)
                self.choose_element('move')
            elif pygame.K_1 <= key <= pygame.K_8:
                element_view.select(self, key-pygame.K_1)
                self.choose_element('move')
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.choose_element('confirm')
            elif key == pygame.K_p:
                self.choose_element('try')
            elif key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                self.choose_element('back')
            return
        if key in (pygame.K_MINUS, pygame.K_KP_MINUS, pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
            delta = -.1 if key in (pygame.K_MINUS, pygame.K_KP_MINUS) else .1
            self.change_volume(self.presentation.volume + delta)
            return
        if key == pygame.K_m:
            if not self.presentation.volume:
                self.change_volume(.8)
                return
            self.presentation.muted = not self.presentation.muted
            self.world_audio.update(self)
            self.presentation.ui_sound('confirm')
            return
        if self.state in ('lobby','shop','menu','pause','victory','gameover','stage_preview') or self.campaign.shop_open:
            if key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                self.presentation.ui_sound('back')
            elif key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_c, pygame.K_p, pygame.K_s, pygame.K_t, pygame.K_n, pygame.K_b) or pygame.K_1 <= key <= pygame.K_4:
                self.presentation.ui_sound('confirm')
            elif key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_w, pygame.K_a, pygame.K_d):
                self.presentation.ui_sound('move')
        if self.state == 'play' and self.campaign.shop_open:
            if key in (pygame.K_ESCAPE, pygame.K_f, pygame.K_BACKSPACE):
                self.interact_npc()
            elif key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                delta = -1 if key in (pygame.K_LEFT, pygame.K_a) else 1
                self.market_index = (self.market_index + delta) % len(cfg.ITEMS)
            elif key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                delta = -1 if key in (pygame.K_UP, pygame.K_w) else 1
                groups = list(cfg.GROUPS)
                cur_group = cfg.ITEMS[self.market_index]['group']
                group_idx = (groups.index(cur_group) + delta) % len(groups)
                self.market_index = market_view.FIRST[group_idx]
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.buy_npc_item(self.market_index)
            elif pygame.K_1 <= key <= pygame.K_4:
                item_id = ('hp','mp','armor','focus')[key-pygame.K_1]
                self.market_index = next(i for i,v in enumerate(cfg.ITEMS) if v['id']==item_id)
                self.buy_npc_item(self.market_index)
            return
        if (self.state == 'play' and not self.training
                and key in (pygame.K_RETURN, pygame.K_KP_ENTER)
                and (self.campaign.skip_line() or self.campaign.talk(self.player.x))):
            return
        if key == pygame.K_F11:
            self.fullscreen = not self.fullscreen
            flags = pygame.FULLSCREEN if self.fullscreen else 0
            global WINDOW
            size = (1920, 1080) if self.fullscreen else (WINDOW_W, WINDOW_H)
            if self.fullscreen:
                modes = pygame.display.list_modes()
                available = [] if modes == -1 else [m for m in modes if m[0]*9 == m[1]*16]
                if available:
                    size = min(available, key=lambda m: abs(m[0] - 1920))
            try:
                WINDOW = pygame.display.set_mode(size, flags)
                # Some SDL drivers leave the previous fullscreen dimensions in
                # place for the first call that only drops the fullscreen flag.
                if not self.fullscreen and WINDOW.get_size() != size:
                    WINDOW = pygame.display.set_mode(size)
            except pygame.error:
                self.fullscreen = False
                WINDOW = pygame.display.set_mode((WINDOW_W, WINDOW_H))
            return
        if self.state == 'stage_preview':
            stage_preview.handle_key(self, key)
            return
        if stage_preview.active(self):
            if key == pygame.K_ESCAPE and self.state in ('play', 'boss_finish', 'gameover', 'pause'):
                stage_preview.leave(self)
                return
            if self.state == 'gameover' and key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                stage_preview.start(self, self.preview_index, self.preview_mode)
                return
        if key == pygame.K_g and self.state in ("menu", "lobby", "play", "pause", "elements"):
            self.toggle_gesture()
            return
        if key == pygame.K_h and self.state in ("play", "pause"):
            self.gesture_guide_visible = not self.gesture_guide_visible
            return
        if self.state in ('menu', 'lobby', 'shop') and key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
            self._slide_start = self.time
            self._slide_dir = -1 if key in (pygame.K_LEFT, pygame.K_UP) else 1
        if self.state == "menu":
            if key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
                self.menu_index = (self.menu_index + (-1 if key in (pygame.K_LEFT, pygame.K_UP) else 1)) % 4
                return
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                key = (pygame.K_RETURN,pygame.K_p,pygame.K_t,pygame.K_s)[self.menu_index]
            if key == pygame.K_p:
                training.enter(self,Player,Enemy,Campaign)
            elif key == pygame.K_t:
                self.state = 'stage_preview'
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self.lobby_selection = 0
                self.state = "lobby"
            elif key == pygame.K_s:
                self.state = "shop"
            elif key == pygame.K_c:
                self.lobby_selection = 1 if self.has_saved_game else 0
                self.state = "lobby"
            elif key == pygame.K_ESCAPE:
                self.running = False
        elif self.state == "shop":
            if key in (pygame.K_LEFT, pygame.K_a, pygame.K_UP, pygame.K_w):
                self.shop_selection = (self.shop_selection - 1) % len(SKIN_IDS)
                self.shop_message = ""
            elif key in (pygame.K_RIGHT, pygame.K_d, pygame.K_DOWN, pygame.K_s):
                self.shop_selection = (self.shop_selection + 1) % len(SKIN_IDS)
                self.shop_message = ""
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self.activate_shop_selection()
            elif key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                self.state = "menu"
        elif self.state == "lobby":
            if key in (pygame.K_UP, pygame.K_w, pygame.K_LEFT):
                self.lobby_selection = (self.lobby_selection - 1) % 2
            elif key in (pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT):
                self.lobby_selection = (self.lobby_selection + 1) % 2
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self.start_lobby_choice()
            elif key == pygame.K_c:
                self.lobby_selection = 1
                self.start_lobby_choice()
            elif key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                self.state = "menu"
        elif self.state == "story":
            if key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                self.state = self.story_return
                if self.state == "play":
                    self.say(self.area["subtitle"], 2.5)
            elif key == pygame.K_ESCAPE:
                self.state = self.story_return
        elif self.state == "map_intro":
            if key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e, pygame.K_ESCAPE):
                self.state = "story"
        elif self.state == "boss_epilogue":
            if key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e, pygame.K_ESCAPE):
                self.portal_x = self.world_w - 105
                self.state = "play"
                self.say("CỔNG ĐÃ MỞ! HÃY ĐI ĐẾN CUỐI BẢN ĐỒ.", 2.0)
        elif self.state == "play":
            if self.training and key == pygame.K_ESCAPE:
                training.exit_room(self)
            elif self.training and training.lab_command(self, key, Enemy):
                return
            elif self.training and key == pygame.K_TAB:
                training.next_page(self)
            elif self.training and key in (pygame.K_LEFTBRACKET, pygame.K_RIGHTBRACKET):
                step = 1 if key == pygame.K_RIGHTBRACKET else -1
                training.switch_room(self,training.room_index(self)+step,Enemy)
            elif self.training and pygame.K_0 <= key <= pygame.K_9:
                training.number_down(self, key - pygame.K_0 or 10)
            elif self.training and key == pygame.K_BACKSPACE:
                training.reset(self, Enemy)
            elif key in (pygame.K_LSHIFT,pygame.K_RSHIFT):
                held = pygame.key.get_pressed()
                direction = self.controls.direction(held)
                self.start_dash(direction or self.player.facing)
            elif (spell := self.spell_bindings().get(key)):
                self.cast_spell(spell)
            elif key == pygame.K_f:
                self.interact_npc()
            elif key in (pygame.K_SPACE, pygame.K_UP) and self.player.on_ground:
                self.player.vy = -138
                self.player.on_ground = False
            elif key == pygame.K_j:
                self.use_attack()
            elif key == pygame.K_1:
                self.use_potion("hp")
            elif key == pygame.K_2:
                self.use_potion("mp")
            elif key == pygame.K_u and not self.training:
                self.state = "upgrade"
            elif key == pygame.K_ESCAPE:
                self.paused_from = "play"
                self.state = "pause"
            elif key == pygame.K_F5:
                self.save_progress()
        elif self.state == "upgrade":
            if key in (pygame.K_LEFT, pygame.K_RIGHT):
                self.upgrade_index = (self.upgrade_index + (1 if key == pygame.K_RIGHT else -1)) % 4
            elif key == pygame.K_RETURN:
                self.upgrade(self.upgrade_index+1)
            elif key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                self.upgrade(key - pygame.K_0)
            elif key in (pygame.K_u, pygame.K_ESCAPE):
                self.state = "play"
        elif self.state == "pause":
            if key in (pygame.K_ESCAPE, pygame.K_RETURN):
                self.state = "play"
            elif key == pygame.K_s:
                self.save_progress()
            elif key == pygame.K_q:
                self.save_progress()
                self.state = "menu"
        elif self.state == 'gameover' and key in (pygame.K_RETURN, pygame.K_ESCAPE):
            self.player.hp = self.player.max_hp
            self.player.mp = self.player.max_mp
            self.market.retry(self.area_index)
            self.make_area()
            self.campaign.begin(self.area_index)
            self.state = 'play' if key == pygame.K_RETURN else 'menu'
            self.save_progress()
        elif self.state == 'victory':
            if key == pygame.K_r:
                self.ending_time = 0.
                self.pages.reset()
                self.state = 'ending'
            elif key in (pygame.K_ESCAPE, pygame.K_RETURN):
                self.state = 'menu'

    def start_lobby_choice(self) -> None:
        if self.lobby_selection == 0:
            self.start_new_game()
        elif self.has_saved_game:
            self.game_started = True
            if self.finished:
                self.state = "victory"
            else:
                self.state = 'elements' if self.needs_element and not self.character_intro else 'play'
                self.say("ĐÃ TẢI TIẾN TRÌNH ĐÃ LƯU", 2)
        else:
            self.say("CHƯA CÓ TIẾN TRÌNH ĐỂ TIẾP TỤC", 1.8)

    def handle_mouse_click(self, position: tuple[int, int]) -> None:
        self._confirm_key = None
        if self.gesture:
            self.gesture.reset_menu()
        if self.control_view:
            self.control_result(self.control_view.click(position,self.control_rows))
            return
        if self.quick_view:
            self.quick_result(self.quick_view.click(position))
            return
        if self.state in ('menu','pause') and CONTROLS_BUTTON.collidepoint(position):
            self.open_controls()
            return
        if self.state == 'menu' and CAMERA_BUTTON.collidepoint(position):
            self.toggle_gesture()
            return
        if self.menu_scene() == 'story':
            if self.pages.click(self):
                self.finish_pages()
            return
        if self.state == 'elements':
            self.choose_element(element_view.click(self, position))
            return
        if self.state == 'pause':
            for level, box in enumerate(HAND_FX_OPTIONS):
                if box.collidepoint(position):
                    self.set_hand_effects(level)
                    return
        if self.state in ('gameover','pause') and position[1] < 247:
            self.dispatch_key(pygame.K_RETURN)
            return
        if self.state == 'stage_preview':
            stage_preview.handle_mouse(self, position)
            return
        if self.state == 'menu' and HAND_FX_BUTTON.collidepoint(position):
            self.dispatch_key(pygame.K_F7)
            return
        if self.state in ('menu','pause') and pygame.Rect(102,247,276,20).collidepoint(position):
            x = position[0]
            if 200 <= x <= 320:
                self.volume_drag = True
                self.change_volume((x-205)/110)
            else:
                self.dispatch_key(pygame.K_m if x < 183 else pygame.K_MINUS if x < 200 else pygame.K_PLUS)
            return
        if self.state in ('lobby','shop','menu'):
            self.presentation.ui_sound('confirm')
        if self.state == 'victory':
            self.state = 'menu'
            return
        if self.state == 'play' and self.campaign.shop_open:
            result = market_view.hit_test(position, self.market_index)
            if result:
                action, index = result
                if action == 'close':
                    self.interact_npc()
                elif action == 'buy':
                    self.buy_npc_item(index)
                else:
                    self.market_index = index
                    self.presentation.ui_sound('move')
            return
        if self.state == 'play' and not self.training:
            x, y = position
            if (self.near_gate() and abs(x + self.camera_x - self.portal_x) <= 22
                    and 135 <= y <= 205):
                self.cross_gate()
            elif self.campaign.near_npc(self.player.x) and abs(x+self.camera_x-self.campaign.npc_x)<24 and 135<=y<=205:
                self.interact_npc()
            elif hud_art.BAR_TOP <= y < 257 and (7 if self.school else 8) <= x < 476:
                if self.school:
                    slot = training.slot_at((x, 235), len(journey_spells.ACTIONS))
                    if slot is not None:
                        self.cast_spell(journey_spells.ACTIONS[slot])
                else:
                    self.cast_spell(training.STANDARD[(x-8)//52])
            elif y >= 257:
                if x < 68:
                    self.use_attack()
                elif x < 128:
                    self.start_dash(self.player.facing)
                elif x < 195:
                    self.use_potion('hp')
                elif x < 260:
                    self.use_potion('mp')
                elif x < 380:
                    self.dispatch_key(pygame.K_u if self.player.skill_points else pygame.K_f)
            elif 60 <= y < hud_art.BAR_TOP and not self._preview_rect.collidepoint(position):
                self.walk_target = clamp(x+self.camera_x,6,self.world_w-14)
                if self.portal_x is not None and abs(self.walk_target-self.portal_x) <= 22:
                    self.walk_target = self.portal_x + 8
            return
        if self.training and self.state == 'play':
            if hud_art.LAB_BACK.collidepoint(position):
                training.exit_room(self)
                return
            for rect, key, _, _ in hud_art.lab_buttons(self):
                if rect.collidepoint(position):
                    self.dispatch_key(key)
                    return
            for i in range(len(training.ROOMS)):
                if training.room_rect(i).collidepoint(position):
                    training.switch_room(self,i,Enemy)
                    return
            slot = training.slot_at(position, len(training.current_page(self)))
            if slot is not None:
                self.cast_spell(training.current_page(self)[slot])
            elif pygame.Rect(312,6,161,35).collidepoint(position):
                self.dispatch_key(pygame.K_TAB)
            return
        if self.state == "menu":
            if TRAIN_RECT.collidepoint(position):
                training.enter(self,Player,Enemy,Campaign)
            elif STAGE_RECT.collidepoint(position):
                self.state = 'stage_preview'
            elif MAIN_START_RECT.collidepoint(position):
                self.lobby_selection = 0
                self.state = "lobby"
            elif MAIN_SHOP_RECT.collidepoint(position):
                self.state = "shop"
            return
        if self.state == "shop":
            if SHOP_BACK_RECT.collidepoint(position):
                self.state = "menu"
                return
            if SHOP_ACTION_RECT.collidepoint(position):
                self.activate_shop_selection()
                return
            for index, rect in enumerate(SHOP_CARD_RECTS):
                if rect.collidepoint(position):
                    self.shop_selection = index
                    self.shop_message = ""
                    return
            return
        if self.state == 'upgrade':
            if 91 <= position[0] < 389 and 99 <= position[1] < 175:
                self.upgrade(1 + (position[1]-99)//19)
            else:
                self.state = 'play'
            return
        if self.state != "lobby":
            return
        if pygame.Rect(30, 218, 202, 32).collidepoint(position):
            self.lobby_selection = 0
            self.start_lobby_choice()
        elif pygame.Rect(248, 218, 202, 32).collidepoint(position):
            self.lobby_selection = 1
            self.start_lobby_choice()

    def activate_shop_selection(self) -> None:
        skin_id = SKIN_IDS[self.shop_selection]
        skin = PLAYER_SKINS[skin_id]
        if skin_id in self.unlocked_skins:
            self.equipped_skin = skin_id
            self.shop_message = f"ĐÃ TRANG BỊ: {skin['name']}"
            self.save_progress(mark_saved=False)
        elif self.coins >= skin["price"]:
            self.coins -= skin["price"]
            self.unlocked_skins.add(skin_id)
            self.equipped_skin = skin_id
            self.shop_message = f"ĐÃ MUA VÀ TRANG BỊ: {skin['name']}"
            self.save_progress(mark_saved=False)
        else:
            self.shop_message = "KHÔNG ĐỦ VÀNG ĐỂ MUA TRANG PHỤC NÀY"

    def open_rest_area(self, resumed=False) -> None:
        """Keep the merchant and any unclaimed relic at the cleared gate."""
        enemy_respawn.clear(self)
        self.cast_pose = 0.
        self.boss_spawned = True
        self.player.poison_timer = self.player.burn_timer = self.player.slow_timer = 0.
        self.player.attack_pending = False
        self.player.attack_anim = 0.
        self.player.dash_time = 0.
        self.player.dash_echo = 0.
        self.character_intro=0.
        self.needs_element = False
        self.walk_target = None
        self.spell_sequences.clear()
        self.presentation.legacy_active.clear()
        self.presentation.clear_sequences()
        self.portal_x = self.world_w-105
        # Thử màn 4 được xem kết; Chơi lại vẫn qua cổng để nhận thưởng như cũ.
        replay = stage_preview.active(self) and self.preview_mode == 'replay'
        self.campaign.after_boss(self.area_index, self.world_w, resumed=resumed,
                                 farewell=self.area_index == 3 and not replay)
        if self.player.x >= self.campaign.npc_x:
            # A player attacking from behind the boss still gets a chance to shop.
            self.player.x = self.campaign.npc_x - 42
            self.camera_x = self.world_w - BASE_W
        if resumed:
            self.player.x = self.campaign.npc_x - 52
            self.camera_x = self.world_w - BASE_W
            if self.area_index not in self.boss_relics_collected:
                self.loot_drops.append(LootDrop(self.player.x+32,184,'relic',self.area_index))
        self.enemies.clear()
        self.projectiles.clear()
        self.boss_hazards.clear()
        self.state = 'play'
        if not resumed:
            self.world_audio.cue('gate')

    def interact_npc(self) -> None:
        if self.near_gate():
            self.cross_gate()
        elif self.campaign.farewell:
            if not self.campaign.talk(self.player.x):
                self.say('Đến gần cổng cuối rồi bấm F để kết thúc.', 1.7)
        elif self.campaign.toggle_shop(self.player.x):
            self.player.vx = 0
            self.player.dash_time = 0.
            self.presentation.sound('open')
            if self.gesture is not None:
                self.gesture.set_context(not self.campaign.shop_open, menu=self.menu_scene())
            self.walk_target = None
        elif not self.training:
            self.say('Đến gần người bán trước cổng →' if self.campaign.merchant_ready else 'Hạ thủ lĩnh để gặp người bán ở cổng.', 1.7)

    def buy_npc_item(self, index: int) -> None:
        self.coins, ok, message = self.campaign.buy(self.market, index, self.player, self.coins, self.time)
        if not message:
            return
        self.presentation.sound('purchase' if ok else 'error')
        if ok:
            self.save_progress()

    def draw_thought(self, surface, text, speaker, anchor_x, anchor_y, *, challenge=False):
        """Bong bóng gắn với nhân vật, giới hạn chiều rộng để giữ đường chơi."""
        lines, line = [], ''
        # Đo bằng đúng font hiển thị 4x; font nhỏ ở canvas có tỷ lệ glyph khác.
        measure = ui_font(FONT_SMALL.get_height()*4)
        for word in text.split():
            if measure.size((line+' '+word).strip())[0]/4 > 174:
                lines.append(line)
                line = word
            else:
                line = (line+' '+word).strip()
        if line:
            lines.append(line)
        # Tên boss đã nằm trên thanh máu. Chừa khoảng trống cho cả đầu
        # boss cao nhất và hai bảng thông tin khi camera sát mép bản đồ.
        width = 194
        text_y = 3 if challenge else 18
        height = text_y + len(lines)*11 + 3
        x = int(clamp(anchor_x-width/2,169 if challenge else 8,BASE_W-width-8))
        y = int(anchor_y-height-(11 if challenge else 16))
        if not challenge:
            y = int(clamp(y,82,195-height))
            player_x = self.player.x+6-self.camera_x
            if x-16 <= player_x <= x+width+16 and y+height > self.player.y-18:
                x = int(clamp(x,169,BASE_W-width-8))
                y = max(45,int(self.player.y-18-height))
        shadow = pygame.Rect(x+2,y+3,width,height)
        pygame.draw.rect(surface,(10,14,25),shadow,border_radius=9)
        pygame.draw.rect(surface,(238,232,211),(x,y,width,height),border_radius=9)
        pygame.draw.rect(surface,(165,152,119),(x,y,width,height),1,border_radius=9)
        tail_x = int(clamp(anchor_x,x+12,x+width-12))
        pygame.draw.circle(surface,(238,232,211),(tail_x,y+height+4),3)
        pygame.draw.circle(surface,(238,232,211),(tail_x+3,y+height+(8 if challenge else 11)),2)
        if not challenge:
            draw_text(surface,speaker,x+10,y+5,(98,66,37),FONT_SMALL,shadow=False)
        for i,line in enumerate(lines):
            draw_text(surface,line,x+10,y+text_y+i*11,(35,38,46),FONT_SMALL,shadow=False)

    def draw_campaign(self, surface) -> None:
        c = self.campaign
        npc_sx = int(c.npc_x-self.camera_x)
        if self.spell_sequences and not c.merchant_ready:
            return
        if c.intro_time > 0 and c.story_step == 0:
            draw_text(surface,'ELANDOR · HỌC TRÒ CUỐI CÙNG' if self.area_index == 0 else f'CHƯƠNG {self.area_index+1}',158,79,GOLD,FONT_SMALL)
        if c.current and self.state != 'boss_finish':
            anchor = c.current['anchor']
            challenge = anchor == 'boss' and self.boss is not None and not self.boss.dead
            if anchor == 'npc':
                ax, ay = npc_sx,145
            elif anchor == 'boss':
                ax, ay = (self.boss.x+15 if self.boss else c.npc_x-100)-self.camera_x,145
                if challenge:
                    ay = 201-max(frame.get_height() for frame in self.boss_sprites[self.boss.style])
            else:
                ax, ay = self.player.x+6-self.camera_x,self.player.y-15
            # Lời của người ở ngoài camera đợi đến khi họ ở trong khung hình.
            if -25 <= ax <= BASE_W+25:
                self.draw_thought(surface,c.current['text'],c.current['speaker'],ax,ay,challenge=challenge)
        if self.gate_reward and c.merchant_ready:
            draw_text(surface, f'Thủ lĩnh và hoàn màn   +{self.gate_reward} xu', 390, 67, GOLD, FONT_SMALL, True)

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------
    def draw_background(self, surface: pygame.Surface) -> None:
        world_art.draw_backdrop(surface,4 if self.training else self.area_index,self.camera_x,self.time,self.day_time)

    def draw_player(self, surface: pygame.Surface) -> None:
        p = self.player
        center_x = int(p.x + 6 - self.camera_x)
        foot_y = int(p.y + 22)
        if center_x < -70 or center_x > BASE_W + 70:
            return
        if p.dash_echo>0:
            frames=self.skin_frames if p.dash_facing>0 else self.skin_frames_left
            echo=frames[self.equipped_skin][2].copy()
            echo.fill((48,151,171,0),special_flags=pygame.BLEND_RGB_ADD)
            fade=min(1.,p.dash_echo/.31)
            echo.set_alpha(round(183*fade))
            ox,oy=p.dash_origin
            left=round(ox-self.camera_x)-echo.get_width()//2
            top=round(oy)-echo.get_height()
            for row in range(0,echo.get_height(),3):
                drift=round((1-fade)**2*(row*13%23)*p.dash_facing)
                surface.blit(echo,(left+drift,top+row),(0,row,echo.get_width(),3))
        # Keep crisp pixel-art edges: preloaded sprite frames are scaled once at startup.
        moving = abs(p.vx) > 5
        if p.attack_anim > 0:
            frame_index = 0
        elif self.cast_pose > 0:
            frame_index = 4 if self.cast_pose > .12 else 5
        elif moving:
            frame_index = 2 if int(self.time * (22 if p.dash_time>0 else 9)) % 2 == 0 else 3
        else:
            frame_index = 0 if int(self.time * 2.5) % 2 == 0 else 1
        frames = self.skin_frames.get(self.equipped_skin, self.mage_frames)
        frames_left = self.skin_frames_left.get(self.equipped_skin, self.mage_frames_left)
        render_facing = p.attack_facing if p.attack_anim > 0 else p.facing
        sprite = frames[frame_index] if render_facing >= 0 else frames_left[frame_index]
        if p.invuln > 0 and p.dash_time <= 0:
            # A broken cyan guard fades with immunity. Keep the mage visible.
            guard = pygame.Rect(center_x-17, foot_y-43, 35, 44)
            span = min(1., p.invuln/.72) * 1.35
            for angle in (0, math.pi):
                pygame.draw.arc(surface,(96,218,236),guard,angle-span,angle+span,2)
            if int(self.time*18)%2 == 0:
                sprite = sprite.copy()
                sprite.set_alpha(172)
        target_w, target_h = sprite.get_size()
        pygame.draw.ellipse(surface, (10, 10, 28), (center_x - 13, foot_y - 3, 27, 5))
        if p.dash_time>0:
            for i in (3,2,1):
                ghost=sprite.copy()
                ghost.set_alpha(30+12*(3-i))
                surface.blit(ghost,(center_x-target_w//2-p.dash_facing*i*12,foot_y-target_h))
                pygame.draw.line(surface,(99,151,164),(center_x-p.dash_facing*i*15,foot_y-9-i*4),(center_x-p.dash_facing*(i*15+14),foot_y-9-i*4))
        if p.attack_anim > 0:
            age = melee.DURATION - p.attack_anim
            sprite = melee.body(sprite, p.attack_facing)
            surface.blit(sprite, (center_x - target_w // 2 + melee.lean(age)*p.attack_facing, foot_y - target_h))
            melee.draw_weapon(surface, center_x, foot_y, age, p.attack_facing)
        else:
            surface.blit(sprite, (center_x - target_w // 2, foot_y - target_h))
        if self.cast_pose > 0:
            # Dựng trượng khi triệu hồi; không vung cung chém cận chiến.
            color = {'GRAVITY': (185, 109, 255), 'SWORDS': (110, 224, 255),
                     'METEOR': (255, 164, 68)}.get(self.last_cast_key, (204, 166, 255))
            if self.last_cast_key in training.SPELLS:
                color = training.SPELLS[self.last_cast_key][2]
            elif self.last_cast_key == 'SOUL':
                color = (98,245,203)
            hand = (center_x + p.facing * 10, foot_y - 28)
            tip = (center_x + p.facing * 17, foot_y - 55)
            pygame.draw.line(surface, (58, 38, 66), hand, tip, 4)
            pygame.draw.line(surface, (232, 203, 150), hand, tip, 2)
            radius = 6 + int(math.sin(self.cast_pose * 15) * 2)
            pygame.draw.circle(surface, color, tip, radius, 1)
            pygame.draw.circle(surface, (249, 242, 222), tip, 2)
            for i in range(4):
                angle = self.time * 4 + i * math.pi / 2
                pos = (tip[0] + round(math.cos(angle) * 10), tip[1] + round(math.sin(angle) * 5))
                pygame.draw.line(surface, color, pos, (pos[0], pos[1] - 3), 1)
    def draw_enemy(self, surface: pygame.Surface, e: Enemy) -> None:
        sx = int(e.x - self.camera_x)
        foot = int(e.y + e.h)
        if sx < -75 or sx > BASE_W + 75:
            return
        if not self.training and not e.dead and e.airborne_ground is None:
            day_cycle.enemy_aura(surface, sx + e.w // 2, foot, self.day_time, self.area_index)
        if self.presentation.enemy(surface, e, self.camera_x, self.area_index):
            if (not e.dead and e.hp_visible > 0 and e.airborne_ground is None
                    and not self.presentation.recoiling(e)):
                center = sx + e.w//2
                top = foot - (39 if e.kind in ('slime','bat') else 47)
                pygame.draw.rect(surface,(26,15,31),(center-13,top,26,4),border_radius=1)
                pygame.draw.rect(surface,(220,81,80),(center-12,top+1,round(24*max(0,e.hp/e.max_hp)),2))
            return
        if e.kind in self.enemy_sprites:
            pose = "attack" if e.attack_anim > 0 else "idle"
            sprite = self.enemy_sprites[e.kind][pose if e.direction < 0 else pose + "_right"]
            target_w, target_h = sprite.get_size()
            bob = 0 if pose == "attack" or e.hurt_timer > 0 else int(math.sin(e.anim_time * 7.0) * 1.2)
            if e.dead:
                fade = max(0.0, e.death_timer / .85)
                sprite = sprite.copy()
                sprite.set_alpha(int(255 * fade))
                bob -= int((1.0 - fade) * 8)
            elif e.hurt_timer > 0:
                sprite = sprite.copy()
                sprite.fill((115, 75, 95, 0), special_flags=pygame.BLEND_RGBA_ADD)
            pygame.draw.ellipse(surface, (10, 9, 25), (sx - 8, foot - 3, target_w + 16, 5))
            surface.blit(sprite, (sx + e.w // 2 - target_w // 2, foot - target_h + bob))
            if not e.dead:
                bar(surface, sx + e.w // 2 - 18, foot - target_h - 7, 36, 4, e.hp, e.max_hp, RED)
            return
        y = foot - 27
        body = (255, 240, 220) if e.hurt_timer > 0 else {"slime": (89, 220, 151), "bat": (127, 88, 175)}.get(e.kind, (110, 190, 130))
        if e.kind == "bat":
            flap = int(math.sin(e.anim_time * 14) * 5)
            pygame.draw.polygon(surface, body, [(sx + 6, y + 10), (sx - 5, y + 3 - flap), (sx + 1, y + 18), (sx + 18, y + 18), (sx + 25, y + 3 + flap), (sx + 15, y + 10)])
            pygame.draw.rect(surface, (57, 31, 90), (sx + 7, y + 8, 9, 15))
        else:
            bounce = int(abs(math.sin(e.anim_time * 9 + e.x * .03)) * 4)
            pygame.draw.ellipse(surface, body, (sx, y + 10 - bounce, 23, 16 + bounce))
            pygame.draw.rect(surface, (35, 42, 52), (sx + 6, y + 17 - bounce, 3, 3))
            pygame.draw.rect(surface, (35, 42, 52), (sx + 15, y + 17 - bounce, 3, 3))
        if not e.dead:
            bar(surface, sx - 2, y - 5, 28, 4, e.hp, e.max_hp, RED)

    def draw_loot(self, surface: pygame.Surface) -> None:
        for drop in self.loot_drops:
            x = int(drop.x - self.camera_x)
            bob = int(math.sin(drop.age * 6.0) * 2)
            pulse = int((math.sin(drop.age * 8.0) + 1) * 1.5)
            if drop.kind == "relic":
                relic_index = drop.relic_index
                color = BOSS_RELICS[relic_index]["color"] if 0 <= relic_index < len(BOSS_RELICS) else GOLD
                pygame.draw.polygon(surface, color, [
                    (x, int(drop.y) - 25 + bob),
                    (x + 10, int(drop.y) - 12 + bob),
                    (x + 7, int(drop.y) + 2 + bob),
                    (x - 7, int(drop.y) + 2 + bob),
                    (x - 10, int(drop.y) - 12 + bob),
                ])
                pygame.draw.circle(surface, (255, 239, 170), (x, int(drop.y) - 11 + bob), 4 + pulse)
                continue
            color = (255, 75, 104) if drop.kind == "hp" else (63, 177, 255)
            glow = (255, 145, 165) if drop.kind == "hp" else (135, 220, 255)
            pygame.draw.circle(surface, color, (x, int(drop.y) - 7 + bob), 7 + pulse, 1)
            pygame.draw.rect(surface, (224, 229, 244), (x - 3, int(drop.y) - 17 + bob, 6, 3))
            pygame.draw.rect(surface, color, (x - 5, int(drop.y) - 14 + bob, 10, 14))
            pygame.draw.rect(surface, glow, (x - 3, int(drop.y) - 12 + bob, 2, 8))
            pygame.draw.rect(surface, (245, 238, 255), (x - 2, int(drop.y) - 20 + bob, 4, 3))

    def draw_boss(self, surface: pygame.Surface) -> None:
        b = self.boss
        if not b:
            return
        if b.dead:
            self.draw_boss_finisher(surface, b)
            return
        sx = int(b.x - self.camera_x)
        foot = 202
        boss_sprites = (
            self.boss_sprites_left[b.style]
            if self.player.x < b.x + 15 else self.boss_sprites[b.style]
        )
        attack_frame_index = self.boss_attack_frame_index(b)
        if (attack_frame_index is not None and
                attack_frame_index + 1 in BOSS_PLAYER_ATTACK_FRAMES.get(b.style, ())):
            sprite = boss_sprites[0]
        elif attack_frame_index is not None:
            sprite = boss_sprites[attack_frame_index]
        elif b.attack_timer <= .65:
            sprite = boss_sprites[1]
        else:
            sprite = boss_sprites[0]
        if b.hurt_timer > 0:
            sprite = sprite.copy()
            sprite.fill((*b.color, 0), special_flags=pygame.BLEND_RGBA_ADD)
        glow = {
            "roots": (113, 220, 111), "poison": (154, 226, 73),
            "ice": (104, 221, 255), "fire": (255, 104, 52),
        }[b.style]
        center_x, center_y = sx + 21, foot - 59
        pulse = int(math.sin(self.time * 5.0) * 2)
        pygame.draw.ellipse(surface, (10, 8, 25), (sx - 37, foot - 6, 116, 10))
        pygame.draw.ellipse(surface, glow, (sx - 23, foot - 91 - pulse, 89, 84 + pulse), 1)
        for i in range(4):
            angle = self.time * 1.3 + i * math.tau / 4
            fx = int(center_x + math.cos(angle) * 55)
            fy = int(center_y + math.sin(angle) * 38)
            if b.style == "roots":
                pygame.draw.ellipse(surface, glow, (fx - 5, fy - 2, 10, 5))
                pygame.draw.line(surface, (223, 255, 175), (fx - 4, fy + 1), (fx + 4, fy - 1), 1)
            elif b.style == "poison":
                pygame.draw.circle(surface, glow, (fx, fy), 3 + i % 2)
                pygame.draw.circle(surface, (225, 255, 174), (fx - 1, fy - 1), 1)
            elif b.style == "ice":
                pygame.draw.polygon(surface, glow, [(fx, fy - 5), (fx + 3, fy), (fx, fy + 5), (fx - 3, fy)])
            else:
                pygame.draw.polygon(surface, glow, [(fx, fy - 6 - i % 2), (fx + 4, fy + 3), (fx - 4, fy + 3)])
        bob = int(math.sin(self.time * 3.2) * 1.5)
        surface.blit(sprite, (center_x - sprite.get_width() // 2, foot - sprite.get_height() + bob))
        panel(surface, pygame.Rect(169, 6, 138, 21), (9, 10, 30, 235), (185, 103, 154))
        draw_text(surface, b.name, 238, 12, GOLD, FONT_TINY if b.style == 'fire' else FONT_SMALL, True)
        bar(surface, 173, 19, 130, 5, b.hp, b.max_hp, (226, 57, 94))

    @staticmethod
    def boss_attack_frame_index(boss: Boss) -> Optional[int]:
        if boss.attack_anim <= 0:
            return None
        attack_frame = min(3, int((1.2 - boss.attack_anim) / .3))
        return 2 + attack_frame

    def draw_boss_player_attack(self, surface: pygame.Surface) -> None:
        """Draw only the front rim above actors, so the mage never hides the edge."""
        for hazard in self.boss_hazards:
            if hazard.active_timer <= 0:
                continue
            x, y = round(hazard.x-self.camera_x), round(hazard.y)
            r = hazard.radius
            active = hazard.telegraph <= 0
            rim = (255, 241, 189) if active else (255, 177, 74)
            for side in (-1, 1):
                edge = x + side*r
                points = [(edge, y-6), (edge, y+3), (edge-side*4, y+6)]
                pygame.draw.lines(surface, (35, 12, 28), False, points, 3)
                pygame.draw.lines(surface, rim, False, points, 1)
            if not active:
                # This bar fills *inside* a fixed-size warning. Its ends never move.
                amount = 1 - hazard.telegraph / hazard.telegraph_duration
                extent = round((r-3)*amount)
                surface.fill((53, 19, 30), (x-r+2, y+6, 2*r-3, 3))
                surface.fill(rim, (x-extent, y+7, 2*extent+1, 1))

    def draw_boss_finisher(self, surface: pygame.Surface, boss: Boss) -> None:
        progress = clamp(1.0 - boss.finish_timer / boss.finish_duration, 0.0, 1.0)
        sx = int(boss.x - self.camera_x)
        center = (sx + 21, 143)
        color = {
            "roots": (113, 220, 111), "poison": (154, 226, 73),
            "ice": (104, 221, 255), "fire": (255, 104, 52),
        }[boss.style]
        shockwave = 8 + int(progress * 70)
        pygame.draw.circle(surface, color, center, shockwave, 1)

        finisher_frame = 0 if boss.style == "roots" else 5
        boss_sprites = (
            self.boss_sprites_left[boss.style]
            if self.player.x < boss.x + 15 else self.boss_sprites[boss.style]
        )
        sprite = boss_sprites[finisher_frame]
        scale = max(.45, 1.0 - progress * .55)
        size = (max(1, int(sprite.get_width() * scale)),
                max(1, int(sprite.get_height() * scale)))
        sprite = pygame.transform.scale(sprite, size)
        sprite.set_alpha(int(255 * (1.0 - progress)))
        surface.blit(sprite, (center[0] - size[0] // 2, 202 - size[1]))

        if boss.style == "roots":
            for index in range(4):
                root_x = sx - 5 + index * 17
                bend_x = root_x + int(math.sin(progress * 8 + index) * 9)
                pygame.draw.lines(surface, color, False, [
                    (root_x, 201), (root_x - 2, 184), (bend_x, 169),
                    (center[0] + (index - 2) * 4, center[1] + 8),
                ], 2)
                leaf_y = 175 + index * 3
                pygame.draw.polygon(surface, (185, 255, 139), [
                    (bend_x, leaf_y), (bend_x + 6, leaf_y - 4),
                    (bend_x + 4, leaf_y + 2),
                ])
        elif boss.style == "poison":
            for index in range(6):
                angle = self.time * 2.2 + index * math.tau / 6
                orbit = 18 + int(progress * 32)
                bubble_x = center[0] + int(math.cos(angle) * orbit)
                bubble_y = center[1] + int(math.sin(angle) * orbit * .55)
                radius = 3 + index % 3
                pygame.draw.circle(surface, color, (bubble_x, bubble_y), radius, 1)
                pygame.draw.circle(surface, (218, 255, 157),
                                   (bubble_x - 1, bubble_y - 1), 1)
        elif boss.style == "ice":
            for index in range(8):
                angle = index * math.tau / 8 + .2
                inner = 10 + int(progress * 13)
                outer = 24 + int(progress * 42)
                tip = (center[0] + int(math.cos(angle) * outer),
                       center[1] + int(math.sin(angle) * outer))
                side_a = (center[0] + int(math.cos(angle + .18) * inner),
                          center[1] + int(math.sin(angle + .18) * inner))
                side_b = (center[0] + int(math.cos(angle - .18) * inner),
                          center[1] + int(math.sin(angle - .18) * inner))
                pygame.draw.polygon(surface, color, [side_a, tip, side_b], 1)
        else:
            for index in range(9):
                angle = index * math.tau / 9 + self.time
                inner = 11 + int(progress * 10)
                outer = 27 + int(progress * 38)
                tip = (center[0] + int(math.cos(angle) * outer),
                       center[1] + int(math.sin(angle) * outer))
                left = (center[0] + int(math.cos(angle - .15) * inner),
                        center[1] + int(math.sin(angle - .15) * inner))
                right = (center[0] + int(math.cos(angle + .15) * inner),
                         center[1] + int(math.sin(angle + .15) * inner))
                pygame.draw.polygon(surface, (255, 194, 85), [left, tip, right])

    def draw_boss_hazards(self, surface: pygame.Surface) -> None:
        """Every hazard owns its position and clock, including staggered eruptions."""
        for h in self.boss_hazards:
            x, y = round(h.x-self.camera_x), round(h.y)
            r = h.radius
            if h.active_timer <= 0 or x+r < 0 or x-r >= BASE_W:
                continue
            active = h.telegraph <= 0
            ink = h.color if active else (255, 138, 55)
            pool = pygame.Surface((2*r+1, 13), pygame.SRCALPHA)
            pygame.draw.ellipse(pool, (*ink, 135 if active else 66), pool.get_rect())
            pygame.draw.ellipse(pool, (*ink, 245), pool.get_rect(), 2)
            surface.blit(pool, (x-r, y-6))
            if not active:
                for u in range(x-r+5, x+r-4, 8):
                    pygame.draw.line(surface, ink, (u-2, y+2), (u+2, y-2))
                continue
            if h.effect == 'poison':
                for i in range(11):
                    rise = (h.active_timer*1.25 + i*.38) % 1
                    u = x + ((i*19) % (2*r-8)) - r+4
                    v = y - round((1-rise)*(12 + i%3*5))
                    size = 1 + round(3*rise)
                    pygame.draw.circle(surface, (74, 130, 41), (u,v), size)
                    pygame.draw.circle(surface, (211, 255, 115), (u,v), size, 1)
                continue
            style = 'roots' if h.effect == 'root' else h.effect
            frames = self.boss_player_attack_sprites.get(style)
            if not frames:
                continue
            # Choose a ground-effect frame, never the boss's body or player position.
            indices = tuple(frames)
            index = min(len(indices)-1, int(h.active_timer*len(indices)/.72))
            sprite = frames[indices[-1-index]]
            height = min(34, round((2*r+1)*sprite.get_height()/sprite.get_width()))
            sprite = pygame.transform.scale(sprite, (2*r+1, height))
            surface.blit(sprite, (x-r, y+5-height))

    def draw_projectiles(self, surface: pygame.Surface) -> None:
        for p in self.projectiles:
            x = int(p.x - self.camera_x)
            y = int(p.y)
            direction = 1 if p.vx >= 0 else -1
            if p.owner == "player":
                if p.effect=='fire':
                    self.presentation.draw_fireball(surface,x,y,2.5-p.life,direction)
                    continue
                if p.effect == "lightning":
                    flicker = int(math.sin(self.time * 34 + p.x) * 3)
                    bolt = [
                        (x - direction * 15, y + 5),
                        (x - direction * 10, y - 4 + flicker),
                        (x - direction * 6, y + 3),
                        (x - direction * 2, y - 5 - flicker),
                        (x, y),
                    ]
                    pygame.draw.lines(surface, (38, 129, 255), False, bolt, 6)
                    pygame.draw.lines(surface, (104, 215, 255), False, bolt, 3)
                    pygame.draw.lines(surface, (238, 252, 255), False, bolt, 1)
                    pygame.draw.circle(surface, (68, 173, 255), (x, y), 6)
                    pygame.draw.circle(surface, (245, 255, 255), (x, y), 2)
                    continue
                if p.effect == "fire":
                    flicker = int(math.sin(self.time * 31 + p.x * .2) * 3)
                    flame = [
                        (x, y),
                        (x - direction * 8, y - 4 - flicker),
                        (x - direction * 19, y - 6),
                        (x - direction * 14, y),
                        (x - direction * 19, y + 6),
                        (x - direction * 8, y + 4 + flicker),
                    ]
                    pygame.draw.polygon(surface, (224, 56, 32), flame)
                    pygame.draw.polygon(surface, (255, 135, 43), [
                        (x, y), (x - direction * 8, y - 3),
                        (x - direction * 14, y),
                        (x - direction * 8, y + 3),
                    ])
                    pygame.draw.circle(surface, (255, 244, 190), (x, y), 2)
                    continue
                # Bright comet trail and a layered spell core, matching the reference FX.
                pygame.draw.line(surface, p.color, (x - direction * 18, y), (x, y), 5)
                pygame.draw.line(surface, (224, 212, 255), (x - direction * 12, y), (x, y), 2)
                pygame.draw.circle(surface, p.color, (x, y), p.radius + 2)
                pygame.draw.circle(surface, (242, 231, 255), (x, y), max(2, p.radius - 1))
                pygame.draw.circle(surface, (255, 255, 255), (x, y), 1)
                if p.radius >= 5:
                    pygame.draw.circle(surface, p.color, (x, y), p.radius + 5, 1)
            else:
                if p.effect != "bone":
                    pygame.draw.line(surface, p.color, (x - direction * 8, y), (x, y), 3)
                if p.effect == "bone":
                    angle = math.atan2(p.vy, p.vx) + self.time * 5
                    axis_x = math.cos(angle) * 6
                    axis_y = math.sin(angle) * 6
                    end_a = (int(x - axis_x), int(y - axis_y))
                    end_b = (int(x + axis_x), int(y + axis_y))
                    pygame.draw.line(surface, (126, 116, 101), end_a, end_b, 5)
                    pygame.draw.line(surface, (242, 232, 207), end_a, end_b, 3)
                    pygame.draw.circle(surface, (242, 232, 207), end_a, 3)
                    pygame.draw.circle(surface, (242, 232, 207), end_b, 3)
                    pygame.draw.circle(surface, (96, 83, 73), (x, y), 1)
                elif p.effect == "ice":
                    pygame.draw.polygon(surface, p.color, [(x, y - p.radius - 2),
                        (x + p.radius, y), (x, y + p.radius + 2), (x - p.radius, y)])
                elif p.effect == "fire":
                    pygame.draw.polygon(surface, p.color, [(x, y - p.radius - 2),
                        (x + p.radius, y + p.radius), (x, y + p.radius // 2),
                        (x - p.radius, y + p.radius)])
                elif p.effect == "root":
                    pygame.draw.polygon(surface, p.color, [(x, y - p.radius - 2),
                        (x + p.radius, y - 1), (x, y + p.radius + 2),
                        (x - p.radius, y + 1)])
                else:
                    pygame.draw.circle(surface, p.color, (x, y), p.radius + 1)
                    pygame.draw.circle(surface, (219, 255, 190), (x + 2, y - 2), 1)
                if p.effect == "poison":
                    pygame.draw.circle(surface, (224, 255, 146), (x, y), max(1, p.radius // 2))
                elif p.effect == "ice":
                    pygame.draw.line(surface, (235, 252, 255), (x, y - p.radius), (x, y + p.radius), 1)
                elif p.effect == "root":
                    pygame.draw.line(surface, (212, 255, 183), (x - 2, y), (x + 2, y), 1)
                elif p.effect != "bone":
                    pygame.draw.circle(surface, (255, 225, 240), (x, y), max(1, p.radius // 2))

    def draw_lightning_arcs(self, surface: pygame.Surface) -> None:
        for arc in self.lightning_arcs:
            points = [(int(x - self.camera_x), int(y)) for x, y in arc.points]
            pygame.draw.lines(surface, (38, 129, 255), False, points, 5)
            pygame.draw.lines(surface, (142, 223, 255), False, points, 2)
            pygame.draw.lines(surface, (245, 255, 255), False, points, 1)

    def draw_spell_effects(self, surface: pygame.Surface) -> None:
        for effect in self.spell_effects:
            progress = 1.0 - effect.life / effect.duration
            x = int(effect.x - self.camera_x)
            y = int(effect.y)
            radius = max(3, int(effect.radius * progress))
            center = (x, y)

            if effect.kind == 'contact':
                # Fire and venom scatter from the exact contact point.
                reach = round(effect.radius * (1-(1-progress)**3))
                for i in range(9):
                    angle = i*math.tau/9
                    dx,dy = math.cos(angle), math.sin(angle)
                    end = (x+round(dx*reach), y+round(dy*reach*.76))
                    start = (x+round(dx*reach*progress), y+round(dy*reach*.76*progress))
                    pygame.draw.line(surface, effect.color, start, end, 2)
                    pygame.draw.circle(surface, (255,224,132) if effect.color[0]>200 else (211,255,117),
                                       end, max(1,round(3*(1-progress))))
            elif effect.kind in ('rune', 'void'):
                # Mảnh ma lực vỡ có hướng; lõi tối giữ tương phản với mép sáng.
                void = effect.kind == 'void'
                count = 13 if void else 9
                expansion = 1 - (1-progress)**3
                reach = effect.radius * expansion
                for index in range(count):
                    angle = index * 2.399 + (.4 if void else -.6)
                    variation = .58 + .42 * math.sin(index*7.17)**2
                    distance = reach * variation
                    dx, dy = math.cos(angle), math.sin(angle)
                    px, py = x+dx*distance, y+dy*distance*.65
                    length = (15 if void else 11)*(1-progress) + 2
                    width = (3 if void else 2)*(1-progress)+.5
                    points = [(px+dx*length,py+dy*length),
                              (px-dy*width,py+dx*width),
                              (px-dx*length*.45,py-dy*length*.45),
                              (px+dy*width,py-dx*width)]
                    pygame.draw.polygon(surface,(27,15,44) if void else (45,31,74),points)
                    pygame.draw.line(surface,(164,113,211) if void else (202,173,239),
                                     (px,py),(px+dx*length,py+dy*length),1)
                if progress < .14:
                    size = max(1,round((1-progress/.14)*(22 if void else 14)))
                    pygame.draw.line(surface,(248,234,255),(x-size,y),(x+size,y),2)
                    pygame.draw.line(surface,(221,189,255),(x,y-size),(x,y+size),1)
            elif effect.kind == "fire":
                pygame.draw.circle(surface, (255, 91, 34), center, radius, 2)
                for index in range(7):
                    angle = index * math.tau / 7 + self.time * 2
                    tip_x = x + int(math.cos(angle) * radius)
                    tip_y = y + int(math.sin(angle) * radius)
                    side_x = x + int(math.cos(angle + .18) * radius * .55)
                    side_y = y + int(math.sin(angle + .18) * radius * .55)
                    other_x = x + int(math.cos(angle - .18) * radius * .55)
                    other_y = y + int(math.sin(angle - .18) * radius * .55)
                    pygame.draw.polygon(surface, (255, 145, 47), [
                        center, (side_x, side_y), (tip_x, tip_y),
                        (other_x, other_y),
                    ])
                pygame.draw.circle(surface, (255, 236, 166), center,
                                   max(2, radius // 4))

    def draw_hud(self, surface: pygame.Surface) -> None:
        hud_art.draw(self, surface, draw_text, FONT_SMALL, FONT_TINY, FONT_HUD)

    def draw_gesture_hud(self, surface: pygame.Surface) -> None:
        if getattr(self.gesture, 'one_hand', False):
            return
        camera_preview.draw(self, surface, draw_text, FONT_HUD, panel,
                            show_guide=self.gesture_guide_visible)
        if self.gesture is None or self.state != 'play' or self.menu_scene():
            return
        if self.training and (self.lab.compare or self.lab.paused):
            return
        info = self.gesture.snapshot()
        nav = info.get('navigation', {})
        if info.get('state') == 'running' and nav.get('center') and info.get('tracking_live', True):
            stick_view.draw(surface, nav, self.player.dash_cd, training=self.training)

    def blit_gesture_preview(self) -> None:
        """Vẽ khung hình webcam ở độ phân giải cửa sổ (không bị pixel hóa)."""
        if self.gesture is None or self._preview_rect.width == 0:
            return
        preview = self.gesture.snapshot().get("preview")
        if preview is None:
            return
        data, w, h = preview
        sx = WINDOW.get_width() / BASE_W
        sy = WINDOW.get_height() / BASE_H
        r = self._preview_rect
        target = pygame.Rect(round(r.x * sx), round(r.y * sy), round(r.w * sx), round(r.h * sy))
        cached_data, cached_size, cached_surface = self._preview_cache
        if cached_data is not data or cached_size != target.size:
            raw = pygame.image.frombuffer(data, (w, h), "RGB")
            cached_surface = pygame.transform.smoothscale(raw, target.size)
            self._preview_cache = (data, target.size, cached_surface)
        WINDOW.blit(cached_surface, target.topleft)

    def draw_world(self, surface: pygame.Surface) -> None:
        self._world_text_start = len(TEXT_QUEUE)
        original_camera = self.camera_x
        if self.presentation.beast_kick and self.state == 'play':
            self.camera_x += self.presentation.camera_kick()
        elif self.presentation.impact_kick and self.state == 'play' and not self.campaign.shop_open:
            self.camera_x += self.presentation.camera_kick()
        elif self.shake > 0 and self.state == 'play' and not self.campaign.shop_open:
            self.camera_x += math.sin(self.time*170)*min(2.5,self.shake*25)
        if self.fire.reduced:
            self.camera_x = original_camera
        self.draw_background(surface)
        if not self.fire.reduced:
            spell_lighting.draw(self,surface,training.SPELLS)
        if any(fire_vfx.active(seq['key']) for seq in self.spell_sequences):
            training.draw(self,surface,fire_only=True)
        fire_vfx.launch(self,surface)
        self.fire.draw(surface,self.camera_x)
        if self.portal_x is not None:
            gate_art.portal(surface,self.area_index,int(self.portal_x-self.camera_x),200,self.time)
        if self.campaign.merchant_ready:
            gate_art.merchant(surface,self.area_index,int(self.campaign.npc_x-self.camera_x),200,self.time)
        self.draw_boss_hazards(surface)
        # The player may leave a short magic sparkle trail.
        recoiling = []
        for e in self.enemies:
            if (e.airborne_ground is not None or self.presentation.recoiling(e)):
                recoiling.append(e)
            else:
                self.draw_enemy(surface, e)
        self.souls.draw(self,surface)
        self.draw_loot(surface)
        self.draw_projectiles(surface)
        self.draw_lightning_arcs(surface)
        if (self.boss_spawned and self.boss and
                (not self.boss.dead or self.boss.finish_timer > 0)):
            self.draw_boss(surface)
        self.draw_player(surface)
        self.draw_boss_player_attack(surface)
        self.draw_spell_effects(surface)
        for particle in self.particles:
            sx = int(particle.x - self.camera_x)
            sy = int(particle.y)
            if 0 <= sx < BASE_W and -5 < sy < BASE_H:
                surface.fill(particle.color, (sx, sy, particle.size, particle.size))
        self.presentation.draw(surface,self.camera_x,draw_text,FONT_SMALL,reduced=self.fire.reduced)
        training.draw(self,surface,fire_only=False)
        for key,x,y,age,facing in self.accents:
            impact_art.draw(surface,key,round(x-self.camera_x),round(y),age,facing)
        if self.training:
            training.draw_trial_accents(self,surface)
        for enemy in recoiling:
            self.draw_enemy(surface, enemy)
        if recoiling:
            familiar_contact.draw(self, surface, recoiling)
        if self.state == 'boss_finish' and self.boss:
            soul_art.draw_capture(self, surface, self.boss, 1-self.boss.finish_timer/self.boss.finish_duration)
        if self.fire.hold > 0 and not self.fire.reduced:
            if self.fire.frame is None:
                self.fire.frame = surface.copy()
            else:
                surface.blit(self.fire.frame,(0,0))
        self.draw_hud(surface)
        self.camera_x = original_camera
        if self.training and self.lab.compare and self.lab.key in training.room_book.SPELLS:
            TEXT_QUEUE[:] = [entry for entry in TEXT_QUEUE if not 41 <= entry[2] < 209]
            self._preview_rect = pygame.Rect(0, 0, 0, 0)
            lab_compare.draw(surface, training.comparison_keys(self, self.lab.key), self.lab.age, self.lab.boxes,
                             lambda t,x,y,c: draw_text(surface,t,x,y,c,FONT_TINY,shadow=False))
            return
        if self.campaign.shop_open:
            TEXT_QUEUE.clear()
            market_view.draw(surface, self)
            return
        self.draw_campaign(surface)

    def menu_card(self, rect, index, selection):
        t = min(1., max(0., (self.time - getattr(self, '_slide_start', -1.))/.22))
        slide = getattr(self, '_slide_dir', 0) * (1-t)**3
        focus = 1-abs(slide) if index == selection else 0.
        return rect.inflate(round(6*focus), round(3*focus)).move(round(11*slide), -round(2*focus))

    def draw_menu(self, surface: pygame.Surface) -> None:
        world_art.draw_backdrop(surface, 0, 0, self.time, 135)
        surface.blit(self.menu_shade, (0, 0))
        pygame.draw.ellipse(surface, (8, 14, 31), (35, 223, 169, 15))
        surface.blit(self.menu_mage, (126 - self.menu_mage.get_width() // 2, 11))
        draw_text(surface, 'HÀNH TRÌNH KHÔI PHỤC AETHERIA', 360, 39, CYAN, FONT_TINY, True)
        draw_text(surface, 'Pháp Sư', 360, 62, (255, 229, 168), FONT_TITLE, True)
        draw_text(surface, 'Cuối Cùng', 360, 88, (255, 229, 168), FONT_TITLE, True)
        draw_text(surface, 'Bốn phong ấn. Một pháp sư cuối cùng.', 360, 113, WHITE, FONT_SMALL, True)
        pygame.draw.line(surface, (117, 101, 71), (304, 128), (416, 128))
        for i, (rect, label) in enumerate((
                (MAIN_START_RECT, 'BẮT ĐẦU HÀNH TRÌNH'), (TRAIN_RECT, self.controls.label('p','menu')+'  ·  PHÒNG TẬP'),
                (STAGE_RECT, self.controls.label('t','menu')+'  ·  THỬ MÀN'), (MAIN_SHOP_RECT, f'TRANG PHỤC    ·    {self.coins} XU'))):
            rect = self.menu_card(rect, i, self.menu_index)
            selected = i == self.menu_index
            primary = i == 0
            ink = (34, 24, 20) if primary else (255, 226, 160) if selected else (220, 229, 247)
            fill = (221, 177, 94, 255) if primary else (19, 34, 56, 249)
            border = (255, 224, 156) if selected else (140, 115, 70)
            panel(surface, rect, fill, border, 2 if selected else 1)
            draw_text(surface, label, *rect.center, ink, FONT_MED if primary else FONT, True, not primary)
        gesture_on = self.gesture is not None and self.gesture.enabled
        draw_text(surface, self.controls.label("g")+"  ·  CAMERA  ·  " + ("ĐANG BẬT" if gesture_on else "ĐANG TẮT"),
                  360, 231, GREEN if gesture_on else CYAN, FONT_SMALL, True)
        draw_text(surface, self.controls.label(pygame.K_F11)+" - TOÀN MÀN HÌNH     ESC - THOÁT", 123, 238, (194, 196, 218), FONT_TINY, True)
        self.draw_volume(surface)
        panel(surface, HAND_FX_BUTTON, (11, 20, 36, 244), (67, 90, 111), 1)
        draw_text(surface, self.controls.label(pygame.K_F7)+'  Hiệu ứng tay · ' + HAND_FX_LABELS[self.hand_fx_level],
                  *HAND_FX_BUTTON.center, CYAN, FONT_HUD, True, False)

    def draw_shop(self, surface: pygame.Surface) -> None:
        self.draw_background(surface)
        veil = pygame.Surface((BASE_W, BASE_H), pygame.SRCALPHA)
        veil.fill((5, 7, 24, 175))
        surface.blit(veil, (0, 0))
        panel(surface, pygame.Rect(15, 13, 450, 253), (9, 11, 34, 244), (154, 111, 226), 2)
        draw_text(surface, "CỬA HÀNG TRANG PHỤC", 240, 28, GOLD, FONT_BIG, True)
        draw_text(surface, f"SỐ VÀNG: {self.coins}", 240, 43, CYAN, FONT_SMALL, True)

        for index, (skin_id, rect) in enumerate(zip(SKIN_IDS, SHOP_CARD_RECTS)):
            rect = self.menu_card(rect, index, self.shop_selection)
            skin = PLAYER_SKINS[skin_id]
            owned = skin_id in self.unlocked_skins
            equipped = skin_id == self.equipped_skin
            border = GOLD if index == self.shop_selection else (
                GREEN if equipped else (123, 108, 182))
            panel(surface, rect, (28, 27, 55, 246), border,
                  2 if index == self.shop_selection else 1)
            preview = self.skin_frames[skin_id][int(self.time * 2) % len(self.mage_frames)]
            surface.blit(preview, (rect.x + 8, rect.y + 7))
            draw_text(surface, skin["name"], rect.x + 43, rect.y + 8, WHITE, FONT_SMALL)
            status = "ĐANG TRANG BỊ" if equipped else (
                "ĐÃ SỞ HỮU" if owned else f"{skin['price']} VÀNG")
            draw_text(surface, status, rect.x + 43, rect.y + 26,
                      GREEN if equipped or owned else GOLD, FONT_TINY)
            draw_text(surface, "TRANG PHỤC PHÁP SƯ", rect.x + 43, rect.y + 42,
                      (190, 188, 215), FONT_TINY)

        panel(surface, SHOP_ACTION_RECT, (42, 30, 75, 248), GOLD, 2)
        action_label = "TRANG BỊ / MUA TRANG PHỤC ĐÃ CHỌN"
        draw_text(surface, action_label, SHOP_ACTION_RECT.centerx,
                  SHOP_ACTION_RECT.centery - 2, GOLD, FONT_SMALL, True)
        if self.shop_message:
            draw_text(surface, self.shop_message, 240, 238, GREEN if "KHÔNG" not in self.shop_message else RED,
                      FONT_TINY, True)
        panel(surface, SHOP_BACK_RECT, (24, 31, 59, 248), (123, 108, 182), 1)
        draw_text(surface, "QUAY LẠI MENU", SHOP_BACK_RECT.centerx,
                  SHOP_BACK_RECT.centery - 2, WHITE, FONT_TINY, True)

    def draw_lobby(self, surface: pygame.Surface) -> None:
        self.draw_background(surface)
        shade = pygame.Surface((BASE_W, BASE_H), pygame.SRCALPHA)
        shade.fill((5, 7, 24, 105))
        surface.blit(shade, (0, 0))

        panel(surface, pygame.Rect(12, 8, 456, 27), (8, 10, 31, 235), (154, 111, 226), 1)
        draw_text(surface, "SẢNH PHÁP SƯ", 25, 13, GOLD, FONT_BIG)
        draw_text(surface, "CHUẨN BỊ HÀNH TRÌNH CỦA BẠN", 455, 17, CYAN, FONT_TINY, True)

        panel(surface, pygame.Rect(12, 42, 136, 164), (8, 11, 35, 238), (123, 108, 182), 1)
        draw_text(surface, "NHÂN VẬT", 80, 51, WHITE, FONT_SMALL, True)
        frames = self.skin_frames.get(self.equipped_skin, self.mage_frames)
        portrait = frames[int(self.time * 2) % len(frames)]
        pygame.draw.ellipse(surface, (18, 19, 47), (44, 131, 72, 10))
        surface.blit(portrait, (80 - portrait.get_width() // 2, 75))
        draw_text(surface, "PHÁP SƯ CUỐI CÙNG", 80, 145, GOLD, FONT_TINY, True)
        draw_text(surface, f"LEVEL  {self.player.level}", 25, 162, WHITE, FONT_TINY)
        draw_text(surface, f"PHONG ẤN  {self.bosses_defeated}/4", 25, 178, CYAN, FONT_TINY)
        draw_text(surface, "HP", 25, 191, RED, FONT_TINY)
        bar(surface, 44, 192, 90, 6, self.player.hp, self.player.max_hp, RED)

        panel(surface, pygame.Rect(156, 42, 312, 164), (8, 11, 35, 238), (123, 108, 182), 1)
        preview_rect = pygame.Rect(163, 49, 298, 98)
        surface.blit(self.lobby_area_previews[self.area_index], preview_rect.topleft)
        veil = pygame.Surface(preview_rect.size, pygame.SRCALPHA)
        veil.fill((5, 8, 22, 65))
        surface.blit(veil, preview_rect.topleft)
        draw_text(surface, f"CHƯƠNG {self.area_index + 1}  |  {self.area['name']}",
                  171, 56, GOLD, FONT_SMALL)
        boss_preview = self.lobby_boss_previews[self.area["boss_style"]]
        surface.blit(boss_preview, (390, 68))
        boss_label = self.area["boss"]
        draw_text(surface, boss_label, 176, 119, WHITE, FONT_TINY)
        draw_text(surface, self.area["boss_title"], 176, 132, CYAN, FONT_TINY)
        draw_text(surface, f"ĐÃ HẠ GỤC: {self.bosses_defeated}/4", 168, 160, GOLD, FONT_SMALL)
        draw_text(surface, self.area["subtitle"], 168, 177, WHITE, FONT_TINY)

        new_game_rect = pygame.Rect(30, 218, 202, 32)
        continue_rect = pygame.Rect(248, 218, 202, 32)
        for index, (rect, label) in enumerate((
                (new_game_rect, "BẮT ĐẦU HÀNH TRÌNH"),
                (continue_rect, "TIẾP TỤC TIẾN TRÌNH ĐÃ LƯU"))):
            rect = self.menu_card(rect, index, self.lobby_selection)
            disabled = index == 1 and not self.has_saved_game
            border = (255, 207, 92) if index == self.lobby_selection else (123, 108, 182)
            fill = (35, 29, 67, 245) if not disabled else (18, 19, 34, 220)
            color = GOLD if index == self.lobby_selection else WHITE
            if disabled:
                color = (116, 117, 139)
            panel(surface, rect, fill, border, 2 if index == self.lobby_selection else 1)
            draw_text(surface, label, rect.centerx, rect.centery - 3, color, FONT_SMALL, True)

        draw_text(surface, f"↑/↓ CHỌN   {self.controls.label(pygame.K_RETURN,'menu')} BẮT ĐẦU   ESC QUAY LẠI MENU",
                  240, 259, (196, 194, 220), FONT_TINY, True)

    def draw_map_intro(self, surface: pygame.Surface) -> None:
        if self.boss_showcase is not None:
            surface.blit(self.boss_showcase, (0, 0))
        else:
            self.draw_background(surface)
            draw_text(surface, "BOSS SHOWCASE", 240, 125, GOLD, FONT_TITLE, True)
        veil = pygame.Surface((BASE_W, 24), pygame.SRCALPHA)
        veil.fill((5, 7, 24, 210))
        surface.blit(veil, (0, BASE_H - 24))
        draw_text(surface, "ENTER / SPACE / E - TIẾP TỤC",
                  BASE_W // 2, BASE_H - 12, GOLD, FONT_SMALL, True)

    def draw_story(self, surface: pygame.Surface) -> None:
        self.draw_background(surface)
        panel(surface, pygame.Rect(43, 54, 394, 161), (7, 9, 30, 238), (157, 107, 218), 2)
        is_epilogue = self.state == "boss_epilogue"
        title = f"SAU TRẬN CHIẾN: {self.area['boss']}" if is_epilogue else (
            f"CHƯƠNG {self.area_index + 1}: {self.area['name']}")
        subtitle = "Mảnh phong ấn đã được trao lại cho Elandor" if is_epilogue else self.area["subtitle"]
        story = self.area["epilogue"] if is_epilogue else self.area["story"]
        draw_text(surface, title, 240, 75, GOLD, FONT_BIG, True)
        draw_text(surface, subtitle, 240, 96, CYAN, FONT_SMALL, True)
        words = story.split()
        lines, line = [], ""
        for word in words:
            if FONT.render(line + " " + word, False, WHITE).get_width() > 350:
                lines.append(line)
                line = word
            else:
                line = (line + " " + word).strip()
        if line:
            lines.append(line)
        for i, text in enumerate(lines[:5]):
            draw_text(surface, text, 66, 123 + i * 12, WHITE, FONT_SMALL)
        prompt = "ENTER / SPACE - MỞ CỔNG" if is_epilogue else "ENTER / SPACE - TIẾP TỤC"
        draw_text(surface, prompt, 240, 194, GOLD, FONT, True)

    def draw_upgrade(self, surface: pygame.Surface) -> None:
        self.draw_world(surface)
        del TEXT_QUEUE[self._world_text_start:]
        self._preview_rect = pygame.Rect(0,0,0,0)
        veil = pygame.Surface((BASE_W, BASE_H), pygame.SRCALPHA)
        veil.fill((4, 5, 18, 205))
        surface.blit(veil, (0, 0))
        panel(surface, pygame.Rect(91, 43, 298, 190), (14, 12, 39, 248), (156, 104, 225), 2)
        draw_text(surface, "NÂNG CẤP PHÁP SƯ", 240, 61, GOLD, FONT_BIG, True)
        draw_text(surface, f"ĐIỂM NÂNG CẤP: {self.player.skill_points}", 240, 81, CYAN, FONT, True)
        options = ["1 - SINH LỰC: +25 MÁU TỐI ĐA", "2 - NĂNG LƯỢNG: +20 TỐI ĐA",
                   "3 - PHÉP THUẬT: +1 SÁT THƯƠNG", "4 - PHÒNG THỦ + TỐC ĐỘ"]
        for i, t in enumerate(options):
            if i == self.upgrade_index:
                pygame.draw.rect(surface,(56,45,78),(103,99+i*19,274,18),border_radius=4)
            draw_text(surface, t, 240, 108 + i * 19, GOLD if i == self.upgrade_index else WHITE, FONT, True)
        draw_text(surface, self.upgrade_message, 240, 191, GREEN, FONT_SMALL, True)
        draw_text(surface, "U / ESC - QUAY LẠI TRẬN ĐẤU", 240, 216, GOLD, FONT_SMALL, True)

    def draw_pause(self, surface: pygame.Surface) -> None:
        self.draw_world(surface)
        del TEXT_QUEUE[self._world_text_start:]
        self._preview_rect = pygame.Rect(0,0,0,0)
        veil = pygame.Surface((BASE_W, BASE_H), pygame.SRCALPHA)
        veil.fill((3, 4, 18, 190))
        surface.blit(veil, (0, 0))
        panel(surface, pygame.Rect(68,32,344,206), (10,19,33,249), (174,144,90), 1)
        draw_text(surface, f'CHƯƠNG {self.area_index+1}   ·   {self.area["name"]}',240,54,GOLD,FONT_MED,True)
        draw_text(surface, self.area['subtitle'],240,77,WHITE,FONT_SMALL,True)
        draw_text(surface, f'{len(self.boss_relics_collected)}/4 phong ấn     ·     {self.kills} quái     ·     {day_cycle.clock_text(self.day_time)}',240,96,CYAN,FONT_SMALL,True)
        draw_text(surface, 'Ban đêm, quái đuổi nhanh hơn 15% và đánh mạnh hơn 25%.',240,112,(248,180,132),FONT_TINY,True)
        pygame.draw.line(surface,(80,91,108),(90,126),(390,126))
        key = self.controls.label
        for i,line in enumerate((f"{key('a')} / {key('d')}   Di chuyển       {key(' ')}   Nhảy       {key(pygame.K_LSHIFT)}   Lướt",
                                 f"{key('u')}   Nâng cấp       {key('f')}   Mở quầy       {key('g')}   Camera       {key('m')}   Âm thanh",
                                 f"{key('s','menu')}   Lưu      {key('q','menu')}   Lưu và về menu      {key(pygame.K_F4)}   Lệnh nhanh trong trận",
                                 f"{key(pygame.K_RETURN,'menu')} / Esc   Tiếp tục")):
            draw_text(surface,line,240,138+i*16,GOLD if i==3 else WHITE,FONT_SMALL,True)
        draw_text(surface, self.controls.label(pygame.K_F7)+'  Hiệu ứng tay', 139, 205, WHITE, FONT_TINY, True)
        for level, box in enumerate(HAND_FX_OPTIONS):
            active = level == self.hand_fx_level
            pygame.draw.rect(surface, CYAN if active else (33, 51, 72), box, border_radius=3)
            draw_text(surface, HAND_FX_LABELS[level], *box.center, DARK if active else WHITE, FONT_TINY, True, False)
        self.draw_volume(surface)
        if self.last_save_notice:
            draw_text(surface,'Đã lưu' if self.last_save_notice>0 else 'Không thể lưu',240,225,GREEN if self.last_save_notice>0 else RED,FONT_SMALL,True)

    def draw_gameover(self, surface: pygame.Surface) -> None:
        self.draw_world(surface)
        del TEXT_QUEUE[self._world_text_start:]
        self._preview_rect = pygame.Rect(0,0,0,0)
        veil = pygame.Surface((BASE_W, BASE_H), pygame.SRCALPHA)
        veil.fill((20, 2, 15, 215))
        surface.blit(veil, (0, 0))
        draw_text(surface, "PHÁP SƯ ĐÃ THẤT BẠI", 240, 103, RED, FONT_TITLE, True)
        draw_text(surface, "Đừng bỏ cuộc. Hãy thử lại một lần nữa!", 240, 131, WHITE, FONT, True)
        draw_text(surface, self.controls.label(pygame.K_RETURN,'menu')+" - THỬ LẠI KHU VỰC", 240, 159, GOLD, FONT_MED, True)
        back = 'ESC - CHỌN LẠI MÀN' if stage_preview.active(self) else 'ESC - VỀ MENU'
        draw_text(surface, back, 240, 179, WHITE, FONT_SMALL, True)

    def draw_victory(self, surface: pygame.Surface) -> None:
        self.draw_background(surface)
        panel(surface, pygame.Rect(48, 38, 384, 192), (8, 10, 32, 238), (218, 175, 92), 2)
        draw_text(surface, "TRÁI TIM NGUYÊN SƠ ĐÃ ĐƯỢC PHỤC HỒI", 240, 61, GOLD, FONT_BIG, True)
        draw_text(surface, 'Bốn mảnh phong ấn đã hợp nhất. Aetheria bừng sáng.',
                  240, 99, WHITE, FONT, True)
        draw_text(surface, 'Dưới ánh đèn của thầy, Elandor đón học trò đầu tiên.',
                  240, 123, CYAN, FONT, True)
        draw_text(surface, f"LEVEL {self.player.level}   |   {self.coins} VÀNG   |   {self.bosses_defeated}/4 MẢNH PHONG ẤN",
                  240, 180, GOLD, FONT, True)
        draw_text(surface, "CẢM ƠN BẠN ĐÃ CHƠI PHÁP SƯ CUỐI CÙNG", 240, 198, WHITE, FONT_SMALL, True)
        draw_text(surface, self.controls.label('r','menu')+'  XEM LẠI ĐOẠN KẾT     ESC  VỀ MENU', 240, 216, GOLD, FONT_SMALL, True)

    def draw_character_intro(self, surface):
        if self.area_index:
            chapter_story.draw(surface, self, draw_text, FONT_MED, FONT_SMALL)
            return
        prologue.draw(surface, prologue.DURATION - self.character_intro, self,
                      draw_text, FONT_TITLE, FONT_MED, FONT_SMALL)

    def render(self) -> None:
        TEXT_QUEUE.clear()
        self._preview_rect = pygame.Rect(0, 0, 0, 0)
        CANVAS.fill(DARK)
        if self.control_view:
            self.control_view.draw(self,self.control_rows)
        elif self.quick_view:
            self.quick_view.draw(self)
        elif self.state == "menu":
            self.draw_menu(CANVAS)
        elif self.state == 'elements':
            element_view.draw(self, CANVAS)
        elif self.state == 'stage_preview':
            stage_preview.draw(self, CANVAS)
        elif self.state == "shop":
            self.draw_shop(CANVAS)
        elif self.state == "map_intro":
            self.draw_map_intro(CANVAS)
        elif self.state == "story":
            self.draw_story(CANVAS)
        elif self.state == "lobby":
            self.draw_lobby(CANVAS)
        elif self.state == "play":
            if self.character_intro > 0:
                self.draw_character_intro(CANVAS)
            else:
                self.draw_world(CANVAS)
        elif self.state == "boss_finish":
            self.draw_world(CANVAS)
        elif self.state == "boss_epilogue":
            self.draw_story(CANVAS)
        elif self.state == "upgrade":
            self.draw_upgrade(CANVAS)
        elif self.state == "pause":
            self.draw_pause(CANVAS)
        elif self.state == "gameover":
            self.draw_gameover(CANVAS)
        elif self.state == 'ending':
            ending.draw(CANVAS, self.ending_time, draw_text, FONT, FONT_SMALL, pages=self.pages)
        elif self.state == "victory":
            self.draw_victory(CANVAS)
        scene = self.menu_scene()
        if (not scene and self.state == 'play' and self.preview_visible
                and getattr(self.gesture, 'one_hand', False)
                and self.gesture.state != 'off'):
            # Khung webcam ve tren CANVAS o toa do logic, roi duoc scale chung.
            camera_preview.draw(self, CANVAS, draw_text, FONT_HUD, panel)
        if scene and self.gesture and not getattr(self.gesture, 'one_hand', False):
            info = self.gesture.snapshot().get('menu')
            if info:
                y = 15 if scene in ('menu','story') else 258
                if y == 258:
                    TEXT_QUEUE[:] = [entry for entry in TEXT_QUEUE if entry[2] < 249]
                menu_hand.draw(CANVAS, info, draw_text, FONT_TINY, y=y)
        # Nearest-neighbour scaling keeps hard pixel edges.
        if self._confirm_key and self._confirm_key[0][0] == scene:
            remaining = self._confirm_key[1] - pygame.time.get_ticks()
            if remaining > 0:
                panel(CANVAS, pygame.Rect(125, 25, 230, 19), (11, 20, 36, 244), GOLD, 1)
                draw_text(CANVAS, f'Enter lần nữa để xác nhận · {math.ceil(remaining/1000)}s',
                          240, 35, GOLD, FONT_SMALL, True)
            else:
                self._confirm_key = None
        pygame.transform.scale(CANVAS, WINDOW.get_size(), WINDOW)
        self.blit_gesture_preview()
        flush_ui_text(WINDOW)
        if (not scene and self.state == 'play' and self.gesture_guide_visible
                and getattr(self.gesture, 'one_hand', False)
                and self.gesture.state != 'off'):
            draw_solo_panel(WINDOW, dict(self.gesture.snapshot(), solo_training=self.training),
                            compact=True)
        pygame.display.flip()

    def run(self) -> None:
        # Fixed-step simulation avoids uneven movement when Windows briefly
        # delays a frame. Rendering remains capped at the display refresh rate.
        fixed_dt = 1.0 / 120.0
        accumulator = 0.0
        while self.running:
            frame_dt = min(CLOCK.tick(FPS) / 1000.0, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEWHEEL and self.control_view:
                    self.control_view.wheel(event.y,self.control_rows)
                elif event.type == pygame.KEYDOWN:
                    if self.camera_focus and event.key not in self._held_keys and not getattr(event, 'repeat', False):
                        self._held_keys.add(event.key)
                        self.handle_key(event.key)
                elif event.type == pygame.KEYUP:
                    self.handle_key_up(event.key)
                elif event.type == pygame.WINDOWFOCUSLOST:
                    self.camera_focus = False
                    self._held_keys.clear()
                    self._keyboard_until.clear()
                    self._confirm_key = None
                    self.volume_drag = False
                    self.pages.blur()
                    self.reset_hand_input()
                    self.walk_target = None
                    if self.gesture:
                        self.gesture.reset_menu()
                    if self.training:
                        training.clear_numbers(self)
                elif event.type == pygame.WINDOWFOCUSGAINED:
                    self.camera_focus = True
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    self.volume_drag = False
                elif event.type == pygame.MOUSEMOTION and self.volume_drag and self.state in ('menu','pause'):
                    self.change_volume((event.pos[0]*BASE_W/WINDOW.get_width()-205)/110, False)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    position = (
                        int(event.pos[0] * BASE_W / WINDOW.get_width()),
                        int(event.pos[1] * BASE_H / WINDOW.get_height()),
                    )
                    self.handle_mouse_click(position)
            accumulator += frame_dt
            accumulator = min(accumulator, 0.10)
            while accumulator >= fixed_dt:
                self.update(fixed_dt)
                accumulator -= fixed_dt
            self.render()
        if self.gesture is not None:
            self.gesture.stop()
        if self.training:
            training.exit_room(self)
        if self.game_started and self.state != 'menu':
            self.save_progress()
        pygame.quit()


def main() -> None:
    # Tham số: --gesture (tự bật webcam khi mở game), --cam N (chọn webcam số N).
    args = sys.argv[1:]
    camera_index = 0
    if "--cam" in args:
        try:
            camera_index = int(args[args.index("--cam") + 1])
        except (IndexError, ValueError):
            print("Cách dùng: --cam <số>, ví dụ --cam 1")
    try:
        Game(camera_index=camera_index, auto_gesture="--gesture" in args, two_hands="--solo" not in args).run()
    except Exception as exc:
        pygame.quit()
        print("Trò chơi gặp lỗi:", exc)
        raise


if __name__ == "__main__":
    main()
