"""Merchant at the gate. Coordinates match the game's 480 × 270 canvas."""
from functools import lru_cache
from math import sin
import sys

import pygame
from control_bindings import key_label

import balance_config as cfg
from campaign import NPCS, SHOP_LINES
from gate_art import merchant, PALETTE
from market import BY_ID, ITEMS

INK = (12, 15, 32)
PANEL = (25, 32, 54)
EDGE = (62, 80, 107)
GOLD = (255, 209, 119)
MINT = (117, 235, 180)
PINK = (255, 145, 153)
WHITE = (251, 244, 228)
MUTED = (176, 193, 220)
LABELS = {'power': 'Sức mạnh', 'defense': 'Giáp', 'max_hp': 'Máu',
          'max_mp': 'Mana', 'speed': 'Tốc độ'}
TABS = tuple(pygame.Rect(10 + i * 58, 61, 55, 17) for i in range(len(cfg.GROUPS)))
FIRST = tuple(next(i for i, item in enumerate(ITEMS) if item['group'] == group)
              for group in cfg.GROUPS)
CLOSE = pygame.Rect(407, 9, 62, 22)
BUY = pygame.Rect(339, 188, 124, 30)
LEFT = pygame.Rect(4, 100, 17, 58)
RIGHT = pygame.Rect(459, 100, 17, 58)


def _card(offset):
    return pygame.Rect(240 + 88 * offset - 41, 98, 82, 71) if offset else pygame.Rect(194, 84, 92, 86)


def hit_test(pos, index):
    if CLOSE.collidepoint(pos):
        return 'close', None
    if BUY.collidepoint(pos):
        return 'buy', index
    for tab, first in zip(TABS, FIRST):
        if tab.collidepoint(pos):
            return 'select', first
    for rect, offset in [(LEFT, -1), (RIGHT, 1)] + [(_card(i), i) for i in range(-2, 3)]:
        if rect.collidepoint(pos):
            return 'select', (index + offset) % len(ITEMS)
    return None


@lru_cache(maxsize=len(ITEMS))
def _icon(index):
    item = ITEMS[index]
    group = item['group']
    color = (MINT, (117, 199, 255), (211, 157, 255))[item['tier'] - 1]
    shade = tuple(c // 2 for c in color)
    s = pygame.Surface((20, 20), pygame.SRCALPHA)
    rect = s.fill
    line = lambda c, a, b, w=1: pygame.draw.line(s, c, a, b, w)
    poly = lambda c, *pts: pygame.draw.polygon(s, c, pts)
    if group == 'potion':
        color = (255, 99, 119) if index == 0 else (77, 177, 255)
        rect(WHITE, (7, 4, 6, 6))
        rect(GOLD, (6, 2, 8, 3))
        pygame.draw.circle(s, WHITE, (10, 12), 7)
        pygame.draw.circle(s, color, (10, 12), 6)
        rect(WHITE, (5, 9, 10, 1))
        rect(WHITE, (6, 11, 2, 3))
    elif group == 'charm':
        color = (MINT, (129, 213, 252), GOLD, PINK)[index - FIRST[1]]
        for x in (7, 10, 13):
            rect(GOLD, (x, 12, 1, 7 - abs(x - 10)))
        poly(color, (10, 1), (18, 8), (10, 16), (2, 8))
        poly(INK, (10, 4), (15, 8), (10, 12), (5, 8))
        rect(WHITE, (9, 6, 2, 4))
    elif group == 'staff':
        line(GOLD, (3, 18), (15, 4), 3)
        line(WHITE, (3, 17), (14, 4))
        pygame.draw.circle(s, shade, (14, 5), 5)
        poly(color, (14, 0), (18, 5), (14, 10), (10, 5))
        rect(WHITE, (13, 2, 2, 4))
    elif group == 'coat':
        poly(shade, (5, 3), (14, 3), (19, 9), (15, 11), (14, 9), (16, 18), (3, 18), (5, 9), (3, 11), (0, 9))
        poly(color, (4, 3), (8, 2), (10, 7), (12, 2), (16, 3), (14, 9), (5, 9))
        rect(GOLD, (5, 10, 10, 2))
        line(WHITE, (10, 7), (10, 17))
    elif group == 'hat':
        poly(color, (3, 14), (10, 2), (17, 1), (13, 5), (16, 14))
        rect(shade, (2, 14, 16, 3))
        rect(GOLD, (5, 11, 10, 2))
        rect(WHITE, (10, 10, 3, 3))
    elif group == 'boots':
        poly(color, (3, 4), (13, 4), (11, 12), (17, 14), (18, 17), (4, 17), (5, 12))
        rect(GOLD, (3, 3, 11, 2))
        rect(shade, (4, 16, 14, 2))
        rect(WHITE, (5, 10, 7, 2))
    elif group == 'ring':
        pygame.draw.circle(s, GOLD, (10, 11), 7, 2)
        poly(color, (5, 4), (8, 1), (12, 1), (15, 4), (10, 9))
        rect(WHITE, (8, 3, 3, 2))
    else:
        rect(WHITE, (3, 3, 14, 15))
        rect(shade, (3, 1, 14, 15))
        rect(color, (3, 1, 3, 15))
        rect(GOLD, (8, 5, 7, 1))
        rect(GOLD, (8, 8, 5, 1))
        rect(PINK, (12, 13, 2, 6))
    return s


def _box(surface, rect, fill, edge):
    pygame.draw.rect(surface, fill, rect, border_radius=4)
    pygame.draw.rect(surface, edge, rect, 1, border_radius=4)


def _details(market, item, player):
    group = item['group']
    if group == 'potion':
        hp = item['id'] == 'hp'
        count = player.potions_hp if hp else player.potions_mp
        return f'Trong túi   {count}/{cfg.POTION_CAP}', f"Hồi {cfg.POTION_HP if hp else cfg.POTION_MP} {'máu' if hp else 'mana'} mỗi bình"
    old = BY_ID.get(market.equipped.get(group))
    label = 'Đang dùng   ' + (old['name'] if old else 'Chưa có')
    if group == 'charm':
        label = 'Dùng trong màn kế tiếp' if not market.pending else 'Đã chọn   ' + BY_ID[market.pending]['name']
    if group == 'book':
        def bonus(book, sign):
            slots = '/'.join(str(i + 1) for i in book['slots'])
            return f"{slots} {sign}{book['bonus']:.0%}"
        label += '   ·   Chiêu '
        if old and old != item:
            label += bonus(old, '-') + '   →   '
        label += bonus(item, '+')
    # The current charm always expires at the gate, even if renewed.
    differences = item['stats'] if group == 'charm' else market.compare(item)
    return label, '     '.join(f'{LABELS[k]} {v:+}' for k, v in differences.items()) or 'Chỉ số giữ nguyên'


def _action(market, item, player, area):
    if player.level < item['level']:
        return f"Khoá  ·  Cấp {item['level']}"
    if item['group'] == 'charm':
        if area == len(cfg.BOSS_HP) - 1:
            return 'Hết hành trình'
        if market.pending:
            return 'Đã chọn bùa'
    elif market.equipped.get(item['group']) == item['id']:
        return 'Đang dùng'
    return 'Trang bị' if item['id'] in market.owned else f"Mua  ·  {item['price']} xu"


def draw(surface, g):
    m = sys.modules[type(g).__module__]
    m.TEXT_QUEUE.clear()
    market, index, player = g.market, g.market_index, g.player
    selected, now = ITEMS[index], g.time
    area = g.area_index
    accent = PALETTE[area][2]
    surface.fill(INK)

    def text(label, x, y, color=WHITE, font=m.FONT_SMALL, center=True):
        m.draw_text(surface, label, x, y, color, font, center)

    ok, message, when = market.reaction
    reacting = now - when < 2.6
    portrait = pygame.Surface((48, 56), pygame.SRCALPHA)
    merchant(portrait, area, 24, 52, now)
    bounce = round(3 * sin((now - when) * 20)) if now - when < .32 else 0
    surface.blit(portrait, (8 + (0 if ok else bounce), 1 + (bounce if ok else 0)))
    text(NPCS[area].upper(), 61, 8, accent, m.FONT, False)
    _box(surface, (59, 26, 245, 25), PANEL, EDGE)
    text(message if reacting else SHOP_LINES[area], 181, 38, (MINT if ok else PINK) if reacting else WHITE)
    text(f'{g.coins} xu', 353, 20, GOLD, m.FONT_MED)
    text(f'Cấp {player.level}', 353, 39, MUTED)
    _box(surface, CLOSE, PANEL, EDGE)
    back = key_label(g, pygame.K_ESCAPE, 'menu')
    text(f'{back}  ·  Rời', *CLOSE.center)
    text(f'{index + 1} / {len(ITEMS)}', 438, 43, MUTED)
    for tab, (group, label) in zip(TABS, cfg.GROUPS.items()):
        active = selected['group'] == group
        _box(surface, tab, (41, 58, 79) if active else PANEL, accent if active else EDGE)
        text(label, *tab.center, accent if active else MUTED)
    previous, start, direction = getattr(g, '_market_scroll', (index, now, 0))
    if previous != index:
        direction = 1 if (index - previous) % len(ITEMS) <= len(ITEMS) // 2 else -1
        start = now
    g._market_scroll = index, start, direction
    slide = round(direction * 88 * max(0, 1 - (now - start) / .18) ** 3)
    for offset in (-2, -1, 1, 2, 0):
        i = (index + offset) % len(ITEMS)
        item = ITEMS[i]
        card = _card(offset).move(slide, 0)
        x = card.centerx
        key = item['id']
        locked = player.level < item['level']
        equipped = item['group'] != 'charm' and market.equipped.get(item['group']) == key
        owned = key in market.owned
        _box(surface, card, PANEL if offset else (42, 47, 67), EDGE if offset else GOLD)
        size = 24 if offset else 34
        icon = pygame.transform.scale(_icon(i), (size, size))
        if locked:
            icon.set_alpha(125)
        surface.blit(icon, (x - size // 2, card.y + 5))
        text(item['name'], x, card.bottom - 33, MUTED if locked else WHITE, m.FONT_TINY if offset else m.FONT_SMALL)
        state = 'Đang dùng' if equipped else ('Đã có' if owned else f"{item['price']} xu")
        if market.pending == key:
            state = 'Đã chọn'
        text(state, x, card.bottom - 20, MINT if owned else GOLD)
        text(('Khoá  ·  ' if locked else '') + f"Cấp {item['level']}", x, card.bottom - 8, PINK if locked else MUTED, m.FONT_TINY)
    for rect, direction in ((LEFT, -1), (RIGHT, 1)):
        x, y = rect.center
        pygame.draw.lines(surface, GOLD, False, ((x - direction * 3, y - 5), (x + direction * 2, y), (x - direction * 3, y + 5)), 2)
    _box(surface, (10, 178, 460, 48), PANEL, EDGE)
    label, delta = _details(market, selected, player)
    text(label, 20, 184, MUTED, m.FONT_SMALL, False)
    text(delta, 20, 201, WHITE, m.FONT, False)
    blocked = market.blocked(selected, player, g.coins, area)
    action = _action(market, selected, player, area)
    _box(surface, BUY, (41, 44, 61) if blocked else (29, 78, 72), EDGE if blocked else MINT)
    text(action, *BUY.center, MUTED if blocked else MINT, m.FONT)
    left, right, buy = (key_label(g, k, 'menu') for k in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_RETURN))
    text(f'{left}  {right}   Chọn món      ·      {buy}   Mua / trang bị      ·      {back}   Rời quầy', 240, 237, MUTED)
