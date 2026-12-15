"""Short, isolated playthroughs using the normal campaign simulation."""
from copy import copy
import random
import sys

import pygame
from control_bindings import key_label
import chapter_story
import balance_config as cfg

from campaign import Campaign, CHAPTERS
from soul_magic import Souls, GUARDIANS


CARDS = tuple(pygame.Rect(14 + i % 2 * 230, 40 + i // 2 * 83, 222, 76) for i in range(4))
BACK = pygame.Rect(386, 9, 80, 21)
ACTIONS = (
    ('start', pygame.K_RETURN, 'ENTER', 'Đầu màn'),
    ('boss', pygame.K_b, 'B', 'Đánh trùm'),
    ('npc', pygame.K_n, 'N', 'Gặp NPC'),
    ('replay', pygame.K_r, 'R', 'Chơi lại'),
)
BUTTONS = tuple(pygame.Rect(14 + i * 114, 213, 110, 31) for i in range(4))


def can_replay(g, index):
    return (index, 0, 'clear', 0) in g.market.claims and (index, 1, 'clear', 0) not in g.market.claims


def handle_key(g, key):
    if key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
        g.presentation.ui_sound('back')
        g.state = 'menu'
        return
    g.replay_message = ''
    if pygame.K_1 <= key <= pygame.K_4:
        g.preview_index = key - pygame.K_1
    elif key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d):
        g.preview_index ^= 1
    elif key in (pygame.K_UP, pygame.K_DOWN, pygame.K_w, pygame.K_s):
        g.preview_index ^= 2
    else:
        if key in (pygame.K_KP_ENTER, pygame.K_SPACE):
            key = pygame.K_RETURN
        for mode, shortcut, _, _ in ACTIONS:
            if key == shortcut:
                if mode == 'replay' and not can_replay(g, g.preview_index):
                    g.replay_message = 'Chỉ nhận thưởng một lần cho mỗi màn đã vượt trong hành trình.'
                    return
                g.presentation.ui_sound('confirm')
                start(g, g.preview_index, mode)
                break
        return
    g.presentation.ui_sound('move')


def handle_mouse(g, position):
    if BACK.collidepoint(position):
        handle_key(g, pygame.K_ESCAPE)
        return
    for i, rect in enumerate(CARDS):
        if rect.collidepoint(position):
            handle_key(g, pygame.K_1 + i)
            return
    for rect, (_, key, _, _) in zip(BUTTONS, ACTIONS):
        if rect.collidepoint(position):
            handle_key(g, key)
            return


def _thumbnail(background):
    # Keep the scenery's aspect ratio and leave the boss side in daylight.
    image = pygame.transform.scale(background.subsurface((22, 38, 436, 144)), (218, 72))
    shade = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    for x in range(image.get_width()):
        alpha = max(22, min(202, 428 - x * 2))
        shade.fill((8, 13, 31, alpha), (x, 0, 1, image.get_height()))
    image.blit(shade, (0, 0))
    return image


def draw(g, surface):
    # Reuse the live game's high-resolution text queue, even under python main.py.
    m = sys.modules[type(g).__module__]
    text = m.draw_text
    if not hasattr(g, '_stage_cards'):
        g._stage_cards = [_thumbnail(bg) for bg in g.area_backgrounds]
    surface.fill((11, 14, 33))
    text(surface, 'THỬ MÀN', 14, 7, m.GOLD, m.FONT_BIG)
    left, right = (key_label(g, k, 'menu') for k in (pygame.K_LEFT, pygame.K_RIGHT))
    text(surface, f'{left}  {right}  ↑  ↓    Chọn màn hoặc nhấp chuột', 125, 14, m.WHITE, m.FONT_SMALL)
    pygame.draw.rect(surface, (69, 79, 111), BACK, 1, border_radius=4)
    text(surface, f"{key_label(g, pygame.K_ESCAPE, 'menu')}  ·  Menu", *BACK.center, m.WHITE, m.FONT_SMALL, True)
    for i, (rect, area) in enumerate(zip(CARDS, m.AREAS)):
        chosen = i == g.preview_index
        edge = m.GOLD if chosen else (67, 81, 110)
        surface.blit(g._stage_cards[i], (rect.x + 2, rect.y + 2))
        pygame.draw.rect(surface, edge, rect, 2 if chosen else 1)
        boss = g.lobby_boss_previews[area['boss_style']]
        surface.blit(boss, boss.get_rect(midbottom=(rect.right - 34, rect.bottom - 4)))
        text(surface, f'MÀN 0{i + 1}    ·    Phím {i + 1}', rect.x + 11, rect.y + 10,
             m.GOLD if chosen else m.CYAN, m.FONT_SMALL)
        text(surface, area['name'], rect.x + 11, rect.y + 27, m.WHITE, m.FONT_MED)
        text(surface, area['boss'], rect.x + 11, rect.y + 49, (212, 216, 239), m.FONT_SMALL)
    ready = can_replay(g, g.preview_index)
    for rect, (mode, shortcut, _, label) in zip(BUTTONS, ACTIONS):
        key = key_label(g, shortcut, 'menu')
        edge = (81, 108, 141)
        color = m.WHITE
        if mode == 'replay':
            color = edge = m.GOLD if ready else (119, 130, 157)
            if ready:
                label += f' +{cfg.REPLAY_GOLD[g.preview_index]}'
        pygame.draw.rect(surface, (28, 39, 65), rect, border_radius=4)
        pygame.draw.rect(surface, edge, rect, 1, border_radius=4)
        text(surface, f'{key}  ·  {label}', *rect.center, color, m.FONT_SMALL, True)
    tip = ('Chơi lại từ đầu và qua cổng để nhận xu một lần. Các nút thử không ghi tiến trình.'
           if ready else 'Ba chế độ thử không ghi tiến trình. Vượt màn chính để mở thưởng chơi lại.')
    text(surface, getattr(g, 'replay_message', '') or tip, 240, 256, (198, 209, 235), m.FONT_SMALL, True)


def active(g):
    return getattr(g, '_stage_snapshot', None) is not None


def start(g, index, mode):
    """Enter one chapter with fresh stats and the previous gates' rewards."""
    if index not in range(len(CHAPTERS)) or mode not in ('start', 'boss', 'npc', 'replay'):
        raise ValueError('Invalid chapter or checkpoint')
    if g.training:
        raise ValueError('Leave the practice room before previewing a chapter')
    if active(g):
        leave(g)
    if mode == 'replay' and not can_replay(g, index):
        return
    g.preview_index, g.preview_mode = index, mode
    g._stage_snapshot = (g.__dict__.copy(), random.getstate())
    # make_area clears combat lists in place. Keep the original run's objects
    # untouched, while sharing the expensive sprites, sounds and user settings.
    g.player, g.campaign, g.souls = type(g.player)(), Campaign(), Souls()
    g.market = type(g.market)()
    g.campaign.owned = g.market.owned
    g.pages = type(g.pages)()
    g.needs_element = False
    g.school = tuple(sys.modules[type(g).__module__].training.room_book.SCHOOLS)[g.element_index]
    g.market_index = 0
    g.presentation = copy(g.presentation)
    g.world_audio.presentation = g.presentation
    for name in ('effects', 'numbers', 'magic_active', 'sequences', 'legacy_active'):
        setattr(g.presentation, name, [])
    g.presentation.last_sound = {}
    g.presentation.beast_kick = None
    for name in ('enemies', 'loot_drops', 'projectiles', 'boss_hazards', 'lightning_arcs',
                 'spell_effects', 'spell_sequences', 'particles', 'accents'):
        setattr(g, name, [])
    g.area_index = g.bosses_defeated = index
    g.completed_quests = set(range(index))
    g.boss_relics_collected = set()
    g.map4_balance_applied = g.finished = False
    g.game_started = True
    g.coins, g.gems, g.kills = (0 if mode == 'replay' else 528), 25, 0
    g.day_time = g.ending_time = g.character_intro = 0.
    g.last_save_notice = g.message_timer = g.gesture_flash_timer = 0.
    g.last_cast_key = ''
    g.checkpoint = None
    for previous in range(index):
        g.apply_boss_relic(previous, silent=True)
        g.player.power += cfg.AREA_POWER[previous+1]
    if index == 3:
        g.apply_map4_balance()
    g.player.hp, g.player.mp = g.player.max_hp, g.player.max_mp
    g.make_area()
    # Reproduce an ordinary run up to the selected checkpoint, in the copy only.
    clears = index + int(mode == 'npc')
    for style in GUARDIANS[:clears]:
        g.souls.bind(style)
    kills = cfg.ENEMY_COUNT * (index + int(mode in ('boss', 'npc')))
    if kills:
        for enemy in g.enemies[:2]:
            g.souls.collect(enemy)
        g.souls.kills, g.souls.charge = kills - 2*clears, 3
        g.player.level = min(8, 2 + kills // 19)
    g.state = 'play'
    g.world_audio.update(g)
    if mode in ('start', 'replay'):
        if mode == 'replay':
            g.market.replays.add(index)
            g.market.claims.add((index, 1, 'clear', 0))
            g.needs_element = True
            if not index:
                g.state = 'elements'
        g.campaign.begin(index)
        if index:
            g.character_intro = chapter_story.DURATION
        return

    g.enemies.clear()
    g.quest_kills = g.area['quest_goal']
    g.completed_quests.add(index)
    g.quest_completed = True
    g.camera_x = g.world_w - g.area_backgrounds[0].get_width()
    if mode == 'boss':
        g.spawn_boss()
        g.player.x = g.boss.x - 100
        g.campaign.on_progress(index, g.player.x, g.world_w, boss_active=True)
    else:
        g.bosses_defeated += 1
        g.apply_boss_relic(index, silent=True)
        g.open_rest_area()
        g.player.x = g.campaign.npc_x - 52


def leave(g, *, crossed=False):
    """Return to the selector without advancing the campaign or its RNG."""
    if not active(g):
        return
    g.presentation.fire_loop(False)
    reward = (crossed and g.preview_mode == 'replay' and g.campaign.merchant_ready
              and g.bosses_defeated > g.area_index and g.portal_x is not None
              and g.player.x >= g.portal_x - 7)
    state, rng = g._stage_snapshot
    for name in ('running', 'fullscreen', 'preview_visible', 'gesture', 'hand_fx_level'):
        state[name] = getattr(g, name)
    # The shallow copy already shares the user's volume and mute settings.
    g.__dict__.clear()
    g.__dict__.update(state)
    g.world_audio.presentation = g.presentation
    random.setstate(rng)
    if reward and can_replay(g, g.preview_index):
        g.market.retry(g.preview_index)
        gained = g.market.reward(g.preview_index, 'clear')
        g.coins += gained
        g.state = 'menu'  # original campaign restored, commit only its updated ledger
        g.save_progress()
        g.replay_message = f'Đã nhận {gained} xu. Túi hành trình có {g.coins} xu.' if g.last_save_notice > 0 else 'Không thể lưu phần thưởng.'
    g.state = 'stage_preview'
    if g.gesture:
        g.gesture.set_context(False)
    g.world_audio.update(g)
