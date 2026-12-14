"""Compact control hints for the campaign and training rooms."""
import pygame

import balance_config as cfg
import journey_spells
import training
from hand_actions import ACTIONS, SLOT_HINTS, CONFIG_ERROR

GOLD = (255, 214, 130)
WHITE = (245, 243, 255)
CYAN = (108, 238, 238)
DIM = (177, 174, 203)


def draw(g, surface, text, font, panel):
    panel(surface, pygame.Rect(309, 62, 167, 81), (7, 10, 33, 232), (132, 118, 186), 1)
    text(surface, 'H  Ẩn', 448, 65, GOLD, font)
    if CONFIG_ERROR:
        text(surface, 'Lỗi cấu hình cử chỉ', 315, 65, GOLD, font)
        text(surface, 'Kiểm tra gesture-bindings.json', 315, 83, WHITE, font)
        text(surface, 'Dùng chuột hoặc bàn phím', 315, 94, WHITE, font)
        return
    if g.training and not training.is_journey(g):
        text(surface, 'PHÉP TAY CỐ ĐỊNH', 315, 65, GOLD, font)
        for i, spec in enumerate(ACTIONS.values()):
            text(surface, spec.guide, 315, 75 + i*9, WHITE, font)
            text(surface, spec.name, 414, 75 + i*9, CYAN, font)
        text(surface, 'Chốt nét · Nhắm mắt / cái trái', 315, 130, GOLD, font)
        return
    text(surface, 'T trái · P phải · Nắm trái đi', 315, 65, GOLD, font)
    for i, key in enumerate(journey_spells.HOTKEYS):
        x, y = 315 + 80*(i // 5), 76 + 10*(i % 5)
        tier = cfg.SLOT_LEVELS[journey_spells.SLOT_KEYS.index(key)] if key in journey_spells.SLOT_KEYS else 1
        locked = not g.training and g.player.level < tier
        text(surface, key, x, y, GOLD if locked else CYAN, font)
        text(surface, SLOT_HINTS[key], x + 11, y, DIM if locked else WHITE, font)
        if locked:
            text(surface, f'C{tier}', x + 61, y, GOLD, font)
    text(surface, 'C = cấp mở · Chốt nét bằng cái trái', 315, 130, GOLD, font)
