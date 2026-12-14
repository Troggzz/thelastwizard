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

    assert g.state == 'menu'
    g.render()
    press(pg.K_RETURN)
    assert g.state == 'lobby'
    g.render()
    press(pg.K_RETURN)
    assert g.state == 'play' and g.character_intro > 0
    g.render()
    visited = set()
    arrivals = set()
    bosses = set()
    night = False
    last_action = -1
    reached_gate = None
    with patch.object(pg.key, 'get_pressed', lambda: held):
        for frame in range(120 * 900):
            g.update(1/120)
            if frame % 12:
                continue
            now = frame / 120
            held.clear()
            p = g.player
            area = g.area_index
            night |= m.day_cycle.night_strength(g.day_time) > .9
            if g.state == 'victory':
                assert arrivals == {(i, j) for i in range(1, 4) for j in range(4)}
                print(f'Rendered {len(arrivals)} chapter scenes')
                assert len(bosses) == len(visited) == len(g.boss_relics_collected) == 4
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
                press(pg.K_SPACE)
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
                        press(pg.K_3)
                        press(pg.K_4)
                        assert g.campaign.owned == {'armor', 'focus'}
                    before = p.potions_mp
                    for _ in range(6):
                        if g.coins >= 30:
                            press(pg.K_2)
                    assert p.potions_mp > before
                    for _ in range(3):
                        if g.coins >= 25:
                            press(pg.K_1)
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
            if p.hp < p.max_hp-54 and p.potions_hp:
                press(pg.K_1)
            if p.mp < 52 and p.potions_mp:
                press(pg.K_2)
            if g.souls.charge == 3 and g.souls.ally is None and not g.souls.cooldown:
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
                for key, cost, reach in [('R',42,88),('SWORDS',38,178),('METEOR',48,175),
                                         ('DRAGON',36,180),('CHAINS',30,175),('Q',10,185),('E',27,145)]:
                    if abs(dx) <= reach and p.mp >= cost and p.spell_cd.get(key,0) <= 0:
                        press(ord(m.training.HOTKEYS[m.training.STANDARD.index(key)].lower()))
                        last_action = now
                        break
                else:
                    if abs(dx) <= 60 and p.attack_cd <= 0:
                        press(pg.K_j)
                        last_action = now
        raise RuntimeError(f'Stalled at area={area+1} x={p.x:.1f} state={g.state}, boss={g.boss}')


if __name__ == '__main__':
    play()
