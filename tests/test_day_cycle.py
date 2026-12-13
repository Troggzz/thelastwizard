import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import day_cycle
import main
import pygame


class ClockTests(unittest.TestCase):
    def test_display_and_combat_follow_one_day(self):
        for t, label, strength in ((0, '06:00', 0), (45, '12:00', 0), (90, '18:00', 0),
                                    (99, '19:12', .5), (135, '00:00', 1),
                                    (171, '04:48', .5), (180, '06:00', 0)):
            self.assertEqual(day_cycle.clock_text(t), label)
            self.assertAlmostEqual(day_cycle.night_strength(t), strength)

    def test_sky_is_continuous_when_clock_wraps(self):
        for t in (0, 90, 108, 162, 180):
            before, after = day_cycle.light(t-.001), day_cycle.light(t+.001)
            for a,b in zip(before[1:], after[1:]):
                self.assertAlmostEqual(a,b,places=3)
        for t in range(0,1800):
            self.assertTrue(all(0 <= amount <= 1 for amount in day_cycle.light(t/10)))

    def test_night_mark_follows_monster_bonus_in_every_region(self):
        for area in range(4):
            with self.subTest(area=area):
                def intensity(t):
                    s = pygame.Surface((50,30))
                    day_cycle.enemy_aura(s,25,25,t,area)
                    return sum(pygame.image.tobytes(s,'RGB'))

                self.assertEqual(intensity(90),0)
                self.assertGreater(intensity(99),0)
                self.assertGreater(intensity(135),intensity(99))
                self.assertGreater(intensity(135),intensity(171))
                self.assertEqual(intensity(180),0)

    def test_regional_ambience_survives_night_and_stops_in_training(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(main,'SAVE_PATH',Path(folder)/'save.json'))
        g = main.Game()
        self.addCleanup(g.world_audio.stop)
        if g.gesture:
            self.addCleanup(g.gesture.stop)
        g.state, g.character_intro = 'play', 0
        for area in range(4):
            with self.subTest(area=area):
                g.area_index = area
                levels = []
                for t in (45,99,135):
                    g.day_time = t
                    g.world_audio.update(g)
                    levels.append(tuple(ch.get_volume() for ch in g.world_audio.layers))
                self.assertGreater(levels[0][0],levels[1][0])
                self.assertGreater(levels[1][0],levels[2][0])
                self.assertEqual(levels[2][0]>0,area!=0)
                self.assertLess(levels[0][1],levels[1][1])
                self.assertLess(levels[1][1],levels[2][1])
        g.training = True
        g.world_audio.update(g)
        self.assertFalse(g.world_audio.layers)

    def test_campaign_light_and_warning_match_while_training_keeps_its_own_sky(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(main, 'SAVE_PATH', Path(tmp)/'save.json'):
            g = main.Game()
            if g.gesture:
                self.addCleanup(g.gesture.stop)
            g.start_new_game()
            g.character_intro = 0
            canvas = pygame.Surface((480,270))

            def read_clock(seconds):
                g.day_time = seconds
                g.draw_background(canvas)
                light = pygame.transform.average_color(canvas, pygame.Rect(0,20,480,150))[:3]
                with patch.object(main, 'draw_text') as text:
                    g.draw_hud(canvas)
                return sum(light), [call.args[1] for call in text.call_args_list]

            for area in range(4):
                with self.subTest(area=area):
                    g.area_index = area
                    g.make_area()
                    day, day_labels = read_clock(45)
                    night, night_labels = read_clock(135)
                    self.assertLess(night, day)
                    self.assertIn('12:00', day_labels)
                    self.assertNotIn('Quái mạnh hơn', day_labels)
                    self.assertIn('00:00', night_labels)
                    self.assertIn('Quái mạnh hơn', night_labels)
            g.state = 'menu'
            g.handle_key(pygame.K_p)
            self.assertTrue(g.training)
            g.update(.1)
            self.assertEqual(g.day_time, 135)
            night, labels = read_clock(135)
            self.assertNotIn('Quái mạnh hơn', labels)
            self.assertEqual(read_clock(45)[0], night)
            g.handle_key(pygame.K_ESCAPE)
            self.assertEqual(g.day_time, 135)
