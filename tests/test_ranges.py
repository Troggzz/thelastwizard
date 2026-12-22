"""Campaign attack limits, measured from actor centers at cast time."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main


class CampaignRangeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        save = patch.object(main, 'SAVE_PATH', Path(tmp.name) / 'save.json')
        save.start()
        cls.addClassCleanup(save.stop)
        cls.game = main.Game()
        if cls.game.gesture:
            cls.addClassCleanup(cls.game.gesture.stop)

    def arena(self, area=0, facing=1):
        g = self.game
        g.training = False
        g.start_new_game()
        if area:
            g.area_index = area
            g.make_area()
        g.character_intro = 0
        g.campaign.intro_safe = False
        g.enemies.clear()
        g.time = 0
        g.day_time = 45
        g.player.x = 994  # player center = 1000
        g.player.facing = facing
        g.player.hp = g.player.max_hp = 5000
        g.player.mp = g.player.max_mp = 5000
        return g

    def target(self, dx, *, width=16, kind='goblin', speed=0):
        e = main.Enemy(1000+dx-width/2, 182, kind, 5000, 5000, speed, 11, w=width)
        self.game.enemies.append(e)
        return e

    def boss(self, dx, move=0):
        g = self.game
        g.spawn_boss()
        b = g.boss
        b.x = 1000+dx-21
        b.attack_timer = 60
        b.attack_index = move
        return b

    def advance(self, seconds):
        for _ in range(round(seconds*60)):
            self.game.update(1/60)

    def test_campaign_spells_respect_cast_origin_for_monsters_and_bosses(self):
        # Each spell has a reachable control target so a disabled cast cannot pass.
        distances = {'Q': 178, 'E': 178, 'R': 55, 'GRAVITY': 105,
                     'SWORDS': 145, 'METEOR': 145, 'DRAGON': 175, 'CHAINS': 120}
        for key, near in distances.items():
            for side in (-1, 1):
                with self.subTest(spell=key, facing=side):
                    g = self.arena(facing=side)
                    first = self.target(side*near)
                    outside = self.target(side*191, width=22)
                    boss = self.boss(side*191)
                    g.cast_spell(key)
                    g.player.x += side*45
                    self.advance(2.6)
                    self.assertLess(first.hp, first.max_hp)
                    self.assertEqual(outside.hp, outside.max_hp)
                    self.assertEqual(boss.hp, boss.max_hp)

    def test_lightning_and_fireball_cannot_hit_a_lone_distant_target(self):
        for key in ('Q', 'E'):
            for enemy in (True, False):
                for side in (-1, 1):
                    with self.subTest(spell=key, enemy=enemy, facing=side):
                        g = self.arena(facing=side)
                        target = self.target(side*191, width=22) if enemy else self.boss(side*191)
                        g.cast_spell(key)
                        g.player.x += side*45
                        self.advance(2.6)
                        self.assertEqual(target.hp, target.max_hp)

    def test_bosses_do_not_start_either_attack_beyond_reach(self):
        for area in range(4):
            for move in (0, 1):
                for side in (-1, 1):
                    with self.subTest(area=area, move=move, side=side):
                        g = self.arena(area)
                        b = self.boss(side*211, move)
                        b.attack_timer = 0
                        g.boss_update(1/120)
                        self.assertFalse(g.projectiles)
                        self.assertFalse(g.boss_hazards)
                        self.assertEqual(b.attack_anim, 0)

    def test_each_boss_move_hits_a_stationary_player_near_and_at_limit(self):
        for area in range(4):
            for move in (0, 1):
                for dx in (-210, -95, 95, 210):
                    with self.subTest(area=area, move=move, dx=dx):
                        g = self.arena(area)
                        b = self.boss(dx, move)
                        b.attack_timer = .5
                        self.advance(.6)
                        self.assertEqual(b.attack_index, move+1)
                        b.attack_timer = 60  # only the selected attack can cause damage
                        self.advance(2.7)
                        self.assertLess(g.player.hp, g.player.max_hp)

    def test_first_boss_hit_uses_map_damage_for_either_attack(self):
        for area, damage in enumerate((13, 17, 21, 25)):
            for move in (0, 1):
                with self.subTest(area=area, move=move):
                    g = self.arena(area)
                    g.player.defense = 0
                    b = self.boss(95, move)
                    b.attack_timer = 0
                    g.boss_update(1/60)
                    b.attack_timer = 60
                    for _ in range(180):
                        self.advance(1/60)
                        if g.player.hp < g.player.max_hp:
                            break
                    self.assertEqual(g.player.max_hp - g.player.hp, damage)

    def test_fire_and_poison_must_touch_before_exploding(self):
        for area in (1,3):
            g = self.arena(area)
            b = self.boss(95)
            b.attack_timer = 0
            g.boss_update(1/60)
            shot, = g.projectiles
            shot.x, shot.y, shot.vx, shot.vy = 1020, 188, -60, 0
            self.advance(.05)
            self.assertEqual(g.player.hp, g.player.max_hp)
            self.advance(.10)
            self.assertLess(g.player.hp, g.player.max_hp)
            self.assertTrue(any(f.kind=='contact' and abs(f.x-1000)<=13 for f in g.spell_effects))

    def test_summon_cannot_attack_a_boss_from_outside_player_reach(self):
        for side in (-1,1):
            g = self.arena(facing=side)
            b = self.boss(side*191)
            g.souls.charge = 3
            g.souls.imprint = ('goblin',42,8,55,14,18)
            g.cast_spell('SOUL')
            self.advance(3.)
            self.assertEqual(b.hp,b.max_hp)
            g.player.x += side*2
            self.advance(3.5)
            self.assertLess(b.hp,b.max_hp)

    def test_running_out_of_boss_range_evades_projectiles_and_ground_damage(self):
        for area in range(4):
            for move in (0, 1):
                with self.subTest(area=area, move=move):
                    g = self.arena(area)
                    b = self.boss(-205, move)
                    b.attack_timer = 0
                    g.boss_update(1/120)
                    self.assertTrue(g.projectiles or g.boss_hazards)
                    b.attack_timer = 60
                    # Still within the blast or telegraph, but over 210 from its source.
                    g.player.x += 11
                    with patch.object(g, 'boss_update', return_value=None):
                        self.advance(3.4)
                    self.assertEqual(g.player.hp, g.player.max_hp)

    def test_monster_night_bonus_respects_training_and_base_stats(self):
        runs = {}
        for training in (False, True):
            for seconds in (45, 135):
                g = self.arena()
                g.training, g.sparring = training, True
                g.day_time = seconds
                enemy = self.target(95, speed=40)
                start = enemy.x
                self.advance(.1)
                chase = start-enemy.x
                self.assertGreater(chase, 0)
                enemy.x = 1015-enemy.w/2
                with patch.object(g, 'hit_player', wraps=g.hit_player) as hit:
                    self.advance(.4)
                    hit.assert_called_once()
                    damage = hit.call_args.args[0]
                self.assertEqual((enemy.speed, enemy.damage), (40, 11))
                runs[training, seconds] = chase, damage
        day, night = runs[False, 45], runs[False, 135]
        self.assertEqual(day[1], 11)
        self.assertEqual(night[1], round(11*1.25))
        self.assertAlmostEqual(night[0], day[0]*1.15)
        self.assertEqual(runs[True, 135], runs[True, 45])
        self.assertEqual(runs[True, 135][1], 11)

    def test_skeleton_ranged_damage_uses_the_same_night_bonus(self):
        for training, seconds, expected in ((False, 45, 11), (False, 135, 14),
                                             (True, 135, 11)):
            with self.subTest(training=training, seconds=seconds):
                g = self.arena(area=1)
                g.training, g.sparring = training, True
                g.day_time = seconds
                self.target(95, kind='skeleton')
                self.advance(.32)
                self.assertEqual([p.damage for p in g.projectiles if p.owner=='enemy'],
                                 [expected])
