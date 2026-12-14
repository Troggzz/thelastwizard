"""Headless campaign smoke run. Only the keyboard and save location are substituted."""
from collections import Counter, defaultdict
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main as m
import pygame as pg
import balance_config as cfg
import journey_spells as spells
from market import BY_ID


ROUTE = spells.SCHOOLS[4:]
assert ROUTE == ('WIND', 'EARTH', 'LIGHT', 'DARK')


def play():
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]) as tmp, \
            patch.object(m, 'SAVE_PATH', Path(tmp)/'save.json'):
        _run()


def _run():
    g = m.Game()
    held = defaultdict(bool)
    inputs = Counter()

    def press(key):
        inputs[pg.key.name(key)] += 1
        g.handle_key(key)
        g.handle_key_up(key)

    def choose(area):
        assert g.state == 'elements' and not g.character_intro
        before = g.player.level, g.player.xp, g.coins
        index = spells.SCHOOLS.index(ROUTE[area])
        press(pg.K_1 + index)
        assert g.element_index == index
        for _ in range(30):
            g.update(1/120)
        g.render()
        press(pg.K_RETURN)
        assert g.state == 'play' and g.school == ROUTE[area]
        assert (g.player.level, g.player.xp, g.coins) == before

    def buy(item_id):
        item = BY_ID[item_id]
        previous = g.coins
        assert not g.market.blocked(item, g.player, previous, g.area_index), (item_id, previous)
        before = getattr(g.player, 'potions_' + item_id, None)
        number = ('hp', 'mp', 'armor', 'focus').index(item_id)
        press(pg.K_1 + number)
        press(pg.K_RETURN)  # immediate extra confirmation must not charge again
        assert g.coins == previous - item['price'] >= 0, (item_id, previous, g.coins)
        if item['group'] == 'potion':
            assert getattr(g.player, 'potions_' + item_id) == before + 1
        else:
            assert g.market.equipped[item['group']] == item_id
        for _ in range(int(cfg.BUY_DELAY * 120) + 1):
            g.update(1/120)
        purchases[item_id] += 1

    assert g.state == 'menu'
    g.render()
    press(pg.K_RETURN)
    assert g.state == 'lobby'
    g.render()
    press(pg.K_RETURN)
    assert g.state == 'play' and g.character_intro > 0
    assert g.coins == 0
    g.render()
    visited = set()
    arrivals = set()
    bosses = set()
    choices = []
    purchases = Counter()
    casts = Counter()
    night = False
    last_action = -1
    reached_gate = None
    with patch.object(pg.key, 'get_pressed', lambda: held):
        for frame in range(120 * 900):
            g.update(1/120)
            if frame % 12:
                continue
            now = g.time
            held.clear()
            p = g.player
            area = g.area_index
            night |= m.day_cycle.night_strength(g.day_time) > .9
            if g.state == 'victory':
                assert arrivals == {(i, j) for i in range(1, 4) for j in range(4)}
                print(f'Rendered {len(arrivals)} chapter scenes')
                assert len(bosses) == len(visited) == len(g.boss_relics_collected) == 4
                assert tuple(choices) == ROUTE and set(casts) == set(ROUTE)
                assert g.campaign.owned == {'armor', 'focus'} and purchases['mp'] > 0
                print('Campaign casts', dict(casts), 'purchases', dict(purchases))
                assert g.finished and len(g.completed_quests) == 4
                assert m.load_json()['finished']
                g.render()
                print(f'Victory at {now:.1f}s; kills={g.kills} level={p.level} night={night}')
                press(pg.K_r)
                assert g.state == 'ending' and g.ending_time == 0
                for _ in range(3):
                    g.render()
                    for _ in range(round(m.ending.SCENE * 120)):
                        g.update(1/120)
                g.update(1/120)
                assert g.state == 'victory'
                press(pg.K_RETURN)
                assert g.state == 'menu'
                # Open a fresh instance to exercise the real on-disk continue route.
                g = m.Game()
                press(pg.K_c)
                assert g.state == 'lobby' and g.lobby_selection == 1
                press(pg.K_RETURN)
                assert g.state == 'victory' and g.player.level == p.level
                press(pg.K_RETURN)
                assert g.state == 'menu'
                press(pg.K_RETURN)
                assert g.state == 'lobby' and g.lobby_selection == 0
                press(pg.K_RETURN)
                assert g.state == 'play' and g.character_intro > 0
                assert g.area_index == g.bosses_defeated == g.kills == g.quest_kills == 0
                assert not (g.finished or g.completed_quests or g.boss_relics_collected)
                assert not (g.campaign.owned or g.campaign.merchant_ready or g.campaign.shop_open)
                assert not (g.boss or g.portal_x or g.souls.ally or g.souls.charge)
                assert g.player.level == 1 and g.player.hp == g.player.max_hp
                assert g.day_time == 0 and not g.map4_balance_applied
                assert g.coins == 0 and g.school is None
                for page in range(len(m.prologue.MEMORIES) + 1):
                    assert g.character_intro > 0
                    press(pg.K_SPACE)
                    if page < len(m.prologue.MEMORIES):
                        assert g.state == 'play' and g.character_intro > 0
                        for _ in range(48):
                            g.update(1/120)
                choose(0)
                held[pg.K_d] = True
                start_x = g.player.x
                for _ in range(30):
                    g.update(1/120)
                assert g.character_intro == 0 and g.player.x > start_x
                g.render()
                print('Ending replay, reload completed game, fresh start and movement passed')
                print(dict(inputs))
                return
            if g.state == 'gameover':
                raise RuntimeError(f'Defeated at {now:.1f}s area={area+1} x={p.x:.1f} kills={g.kills} boss={g.boss}')
            if g.state == 'elements':
                assert area == len(choices)
                choose(area)
                choices.append(g.school)
                continue
            if g.state == 'play' and g.character_intro > 0 and area:
                beat = (area, m.chapter_story.beat_at(g.character_intro))
                if beat not in arrivals:
                    g.render()
                    arrivals.add(beat)
            if g.state != 'play' or g.character_intro > 0:
                continue
            if g.campaign.merchant_ready:
                if area not in visited and g.campaign.near_npc(p.x):
                    if reached_gate is None:
                        reached_gate = now
                    if g.campaign.current and now-reached_gate < 9:
                        continue
                    press(pg.K_f)
                    assert g.campaign.shop_open
                    if area == 0:
                        buy('armor')
                    elif area == 1:
                        buy('focus')
                        assert g.campaign.owned == {'armor', 'focus'}
                    for kind in ('mp', 'hp'):
                        if not g.market.blocked(BY_ID[kind], p, g.coins, area):
                            buy(kind)
                    g.render()
                    press(pg.K_ESCAPE)
                    assert not g.campaign.shop_open
                    visited.add(area)
                    reached_gate = None
                    print(f'Gate {area+1} at {now:.1f}s; kills={g.quest_kills} hp={p.hp} mana={int(p.mp)} level={p.level} soul={g.souls.level} xp={g.souls.xp} slots={g.souls.capacity}', flush=True)
                held[pg.K_d] = True
                continue
            if p.skill_points:
                press(pg.K_u)
                for _ in range(p.skill_points):
                    press(pg.K_4 if p.defense < 2 else pg.K_3)
                assert p.skill_points == 0
                press(pg.K_u)
            if p.hp <= p.max_hp-cfg.POTION_HP and p.potions_hp:
                press(pg.K_1)
            if p.mp < 52 and p.potions_mp:
                press(pg.K_2)
            if g.souls.charge == m.SOUL_COST and g.souls.ally is None and not g.souls.cooldown:
                press(pg.K_x)
            if g.boss and area not in bosses:
                bosses.add(area)
                g.render()
            # Keep advancing past cleared camps. Fight a returning patrol if
            # it closes to melee range, but don't backtrack across the map.
            foes = [e.x+e.w/2 for e in g.enemies if not e.dead and
                    (not getattr(e, 'respawned', False) or e.x+e.w/2 >= p.x-35)]
            if g.boss and not g.boss.dead:
                foes.append(g.boss.x+21)
            dx = min((x-p.x-6 for x in foes), key=abs, default=500)
            if dx > 46 or p.facing < 0 and dx >= 0:
                held[pg.K_d] = True
            elif dx < -46 or p.facing > 0 and dx < 0:
                held[pg.K_a] = True
            if dx*p.facing < 0 or g.presentation.freeze > 0:
                continue
            if now-last_action >= .18 and not p.attack_pending:
                # Save the large finishers for the boss. Regular patrols need
                # only the early spells, which have lower mana costs.
                for slot in (range(len(spells.SLOTS)-1, -1, -1) if g.boss else (2, 1, 0)):
                    key = spells.SLOTS[slot]
                    cost = cfg.SLOT_MP[slot]
                    if (abs(dx) <= min(155, m.PLAYER_REACH) and p.level >= cfg.SLOT_LEVELS[slot]
                            and p.mp >= cost and p.spell_cd.get(key,0) <= 0):
                        previous = p.mp
                        press(ord(m.training.HOTKEYS[m.training.STANDARD.index(key)].lower()))
                        assert p.mp == previous - cost and p.spell_cd[key] > 0
                        casts[g.school] += 1
                        last_action = now
                        break
                else:
                    if abs(dx) <= 60 and p.attack_cd <= 0:
                        press(pg.K_j)
                        last_action = now
        raise RuntimeError(f'Stalled at area={area+1} x={p.x:.1f} state={g.state}, boss={g.boss}')


if __name__ == '__main__':
    play()
