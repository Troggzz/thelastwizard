"""Play the four-stage campaign through the actual click or hand input paths.

Run tools/play_pointer.py [mouse|hand]. Both modes use a new, isolated save.
Menu and combat clips both generate synthetic 21-point hands for recognition.
"""
from collections import Counter
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import main as m
import element_view
import journey_spells as spells
import market_view
from gesture_control import GestureController
from hand_actions import ACTIONS


def fixture(name):
    path = ROOT / 'tests' / 'fixtures' / (name + '_hand.json')
    return json.loads(path.read_text(encoding='utf8'))


COMBAT, MENU = fixture('combat'), fixture('menu')
DT = COMBAT['dt']
assert DT == MENU['dt']


POSES = {'one': (8,), 'two': (8, 12), 'three': (8, 12, 16), 'four': (8, 12, 16, 20),
         'rock': (8, 20), 'open': (8, 12, 16, 20), 'fist': (), 'thumb': (), 'pinky': (20,)}


def hand(pose, x=.74, y=.68):
    points = [(x, y)] * 21
    points[2:5] = [(x-.03, y-.04), (x-.04, y-.06), (x-.04, y-.065)]
    if pose == 'open':
        points[4] = (x-.15, y-.09)
    if pose == 'thumb':
        points[4] = (x-.04, y-.2)
    for i, tip in enumerate((8, 12, 16, 20)):
        px = x + (i-1)*.03
        points[tip-3:tip+1] = [(px, y-d) for d in (.1, .13, .15, .21 if tip in POSES[pose] else .06)]
    return points


class Replay(GestureController):
    """Substitute only the device samples and the sensor clock."""
    def __init__(self):
        super().__init__()
        self.state = 'running'
        self.counts = Counter()

    @property
    def enabled(self):
        return True

    def snapshot(self):
        # Replay runs faster than the wall clock used by the camera watchdog.
        return dict(super().snapshot(), move=self._move, tracking_live=True)

    def combat(self, walk, spell, now):
        if spell == 'rest':
            if walk in ('right', 'left') and self.nav.center is None:
                walk = 'rest'  # re-center the wrist on returning to navigation
            x, y, left = COMBAT['movement'][walk]
            hands = [hand(left, x, y)]
        elif self.motion.locked or self._pair_locked:
            hands = []  # lower the hand before the next action
        elif spell in COMBAT['pairs']:
            left, right = COMBAT['pairs'][spell]
            hands = [hand(left, .24), hand(right)]
        else:
            hands = [hand(COMBAT['spells'][spell])]
        self.feed_frame(hands, now, 640, 480)

    def draw(self, spell):
        vertices = COMBAT['drawings'][spell]
        for i, ((x, y), (u, v)) in enumerate(zip(vertices, vertices[1:])):
            for j in range(5):
                right = hand('one', .62+.18*(x+(u-x)*j/4), .51+.18*(y+(v-y)*j/4))
                for _ in range(7 if i == j == 0 else 1):
                    yield [hand('open', .25), right]
        for _ in range(5):
            yield [hand('thumb', .25), right]
        yield []

    def poll(self):
        events = super().poll()
        self.counts.update(e.action for e in events)
        return events


class Run:
    def __init__(self, mode):
        self.mode = mode
        self.game = m.Game()
        self.hand = Replay() if mode == 'hand' else None
        if self.hand:
            self.game.gesture = self.hand
        self.ticks = 0
        self.next_click = 0.
        self.rows = []

    @property
    def now(self):
        return self.ticks * DT

    def tick(self):
        for _ in range(3):
            self.game.update(DT/3)
        self.ticks += 1
        if self.now > 900 or self.game.state == 'gameover':
            g = self.game
            raise RuntimeError(f'{self.mode} {g.state} at {self.now:.2f} area={g.area_index+1} '
                               f'x={g.player.x:.1f} hp={g.player.hp} mp={g.player.mp:.1f} '
                               f'kills={g.quest_kills} boss={g.boss} shop={g.campaign.shop_open}')

    def command(self, clip, pos):
        if self.hand:
            for count, x, y, pose in MENU['clips'][clip]:
                for _ in range(count):
                    self.hand.feed_frame([hand(pose, x, y)], self.now, 640, 480)
                    self.tick()
        else:
            self.game.handle_mouse_click(pos)
            self.tick()

    def story(self):
        g = self.game
        g.render()
        while g.state == 'ending' or (g.state == 'play' and g.character_intro > 0):
            self.command('point', (240,145))
            if not self.hand:
                for _ in range(7):
                    self.tick()

    def choose(self, area):
        g = self.game
        assert g.state == 'elements', (area, g.state)
        g.render()
        before = g.player.level, g.coins
        if area:
            previous = g.element_index
            self.command('right', element_view.NEXT.center)
            assert g.element_index == (previous+1) % len(spells.SCHOOLS)
        school = spells.SCHOOLS[g.element_index]
        self.command('confirm', element_view.CONFIRM.center)
        assert g.state == 'play' and g.school == school and not g.character_intro
        assert before == (g.player.level, g.coins)
        g.render()

    def walk(self, direction, spell='rest'):
        g = self.game
        if self.hand:
            if spell in COMBAT['drawings']:
                for samples in self.hand.draw(spell):
                    self.hand.feed_frame(samples, self.now, 640, 480)
                    self.tick()
                    if g.state != 'play':
                        break
                return
            self.hand.combat(direction, spell, self.now)
        else:
            if direction == 'interact':
                g.handle_mouse_click((round(g.campaign.npc_x-g.camera_x),165))
            else:
                target = g.player.x+6-g.camera_x + {'left':-50,'rest':0,'right':50}[direction]
                # Walk past the merchant by targeting the portal, not the NPC's sprite.
                if g.campaign.merchant_ready and direction == 'right':
                    target = g.portal_x-g.camera_x
                g.handle_mouse_click((max(1,min(478,round(target))),175))
            if spell != 'rest' and self.now >= self.next_click:
                pos = {'attack':(32,263), 'hp':(165,263), 'mp':(220,263)}.get(spell)
                if pos is None:
                    pos = m.training.slot_rect(spells.ACTIONS.index(spell)).center
                g.handle_mouse_click(pos)
                self.next_click = self.now + .2
        self.tick()

    def upgrade(self):
        g, p = self.game, self.game.player
        if self.hand:
            self.walk('rest')  # release the selection pose before interacting
            for _ in range(22):
                self.walk('interact')
                if g.state == 'upgrade':
                    break
        else:
            self.command(None, (304,263))
        assert g.state == 'upgrade'
        self.tick()
        g.render()
        if self.hand:
            for _ in range((2-g.upgrade_index) % 4):
                self.command('right', None)
        while p.skill_points:
            before = p.power
            self.command('confirm', (240,146))
            assert p.power == before + 1, (p.power, before, g.state)
        self.command('back', (240,216))
        assert g.state == 'play'

    def fight(self):
        g, p = self.game, self.game.player
        spawned = hit = dead = None
        while not g.campaign.merchant_ready:
            if g.boss:
                if spawned is None:
                    spawned = self.now
                    g.render()
                if hit is None and g.boss.hp < g.boss.max_hp:
                    hit = self.now
                if dead is None and g.boss.dead:
                    dead = self.now
                    g.render()
            if g.state == 'boss_finish':
                self.tick()
                continue
            assert g.state == 'play', g.state
            if p.skill_points and not g.boss:
                self.upgrade()
                continue
            foes = [e.x+e.w/2 for e in g.enemies if not e.dead and
                    (not getattr(e, 'respawned', False) or e.x+e.w/2 >= p.x-35)]
            if g.boss and not g.boss.dead:
                foes.append(g.boss.x+21)
            dx = min((x-p.x-6 for x in foes), key=abs, default=500)
            walk = 'rest'
            if abs(dx) > 46 or dx*p.facing < 0:
                walk = 'right' if dx > 0 else 'left'
            spell = 'rest'
            if p.hp <= p.max_hp-55 and p.potions_hp:
                spell = 'hp'
            elif (self.hand and p.hp <= p.max_hp-40 and p.mp >= ACTIONS['heal'].mana
                    and p.spell_cd.get('hand_RESTORE', 0) <= DT):
                spell = 'heal'
            elif g.souls.charge == m.SOUL_COST and not g.souls.ally and not g.souls.cooldown:
                spell = 'SOUL'
            elif p.mp < 52 and p.potions_mp:
                spell = 'mp'
            elif abs(dx) <= (178 if self.hand else 155) and dx*p.facing >= 0 and not p.attack_pending:
                for slot in (2, 1, 0):
                    key = spells.SLOTS[slot]
                    if (p.level >= m.cfg.SLOT_LEVELS[slot] and p.mp >= m.cfg.SLOT_MP[slot]
                            and p.spell_cd.get(key,0) <= 0):
                        spell = key
                        break
                else:
                    if abs(dx) <= 60 and p.attack_cd <= .1:
                        spell = 'attack'
            self.walk(walk, spell)
        assert spawned is not None and hit is not None and dead is not None
        return round(dead-spawned,2), round(dead-hit,2)

    def trade(self):
        g = self.game
        while not g.campaign.near_npc(g.player.x):
            self.walk('right')
        for _ in range(22):
            self.walk('interact')
            if g.campaign.shop_open:
                break
        assert g.campaign.shop_open
        self.tick()
        g.render()
        previous = g.coins
        if g.area_index == 0:
            start = g.market_index
            self.command('right', market_view.RIGHT.center)
            assert g.market_index == (start+1) % len(m.cfg.ITEMS)
            self.command('left', market_view.LEFT.center)
            assert g.market_index == start and g.coins == previous
        for _ in m.cfg.ITEMS:
            item = m.cfg.ITEMS[g.market_index]
            if not g.market.blocked(item, g.player, g.coins, g.area_index):
                break
            self.command('right', market_view.RIGHT.center)
        self.command('confirm', market_view.BUY.center)
        assert g.coins == previous-item['price'] >= 0, (previous,g.coins,item,g.market.reaction)
        self.command('back', market_view.CLOSE.center)
        assert not g.campaign.shop_open
        return item['id']

    def play(self):
        g = self.game
        self.tick()
        assert g.state == 'menu'
        g.render()
        self.command('confirm', m.MAIN_START_RECT.center)
        if g.state == 'lobby':
            self.command('confirm', (125,232))
        assert g.coins == 0
        for area in range(4):
            assert g.area_index == area and g.character_intro > 0
            self.story()
            self.choose(area)
            before = g.coins
            duration, combat = self.fight()
            income = g.coins-before
            item = self.trade()
            row = dict(stage=area+1, school=g.school, income=income, kills=g.quest_kills,
                       spawn_to_death=duration, first_hit_to_death=combat, purchase=item)
            self.rows.append(row)
            print(self.mode, row, flush=True)
            while g.state == 'play' and g.area_index == area:
                self.walk('right')
        assert g.state == 'ending', g.state
        self.story()
        assert g.state == 'victory' and g.finished and m.load_json()['finished']
        assert len(g.boss_relics_collected) == g.bosses_defeated == 4
        g.render()
        self.command('confirm', (240,225))
        assert g.state == 'menu'
        if self.hand:
            print('Recognized events', dict(self.hand.counts))
            assert self.hand.counts['story_next'] and self.hand.counts['interact'] >= 4
            assert self.hand.counts['menu_back'] >= 4 and self.hand.counts['Q']
            assert self.hand.counts['attack'] and self.hand.counts['potion_hp']
        print(f'{self.mode} victory and return to menu at {self.now:.1f}s, level {g.player.level}, {g.coins} coins')
        return self.rows


def play(mode):
    if mode not in ('mouse','hand'):
        raise ValueError(mode)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp, patch.object(m, 'SAVE_PATH', Path(tmp)/'save.json'):
        return Run(mode).play()


if __name__ == '__main__':
    for device in sys.argv[1:] or ('mouse','hand'):
        play(device)
