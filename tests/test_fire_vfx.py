import unittest
from types import SimpleNamespace
import pygame as pg
import fire_vfx
import room_vfx


class FireTest(unittest.TestCase):
    def campaign_surface(self, key, phase=.67, direction=1, beat=1):
        surface = pg.Surface((481, 270), pg.SRCALPHA)
        fire_vfx.campaign_attack(surface, key, 240, 185, direction, phase, beat)
        return surface

    def test_campaign_roster_uses_distinct_named_silhouettes(self):
        expected = {
            'FIRE_01': 'ash_crow', 'FIRE_05': 'cinder_bomb',
            'FIRE_07': 'red_core', 'FIRE_08': 'phoenix_fan',
            'FIRE_09': 'dragon_wake', 'FIRE_13': 'slag_rain',
            'FIRE_14': 'ember_chains', 'FIRE_16': 'young_sun',
        }
        self.assertEqual(fire_vfx.CAMPAIGN_DESIGNS, expected)
        masks = {}
        for key in expected:
            surface = self.campaign_surface(key)
            masks[key] = pg.mask.from_surface(surface)
            self.assertGreater(masks[key].count(), 250, key)
        keys = tuple(expected)
        for i, first in enumerate(keys):
            for second in keys[i + 1:]:
                a, b = masks[first], masks[second]
                overlap = a.overlap_area(b, (0, 0))
                union = a.count() + b.count() - overlap
                self.assertLess(overlap / union, .72, f'{first} resembles {second}')

    def test_campaign_silhouettes_move_and_read_in_both_directions(self):
        for key in fire_vfx.CAMPAIGN_DESIGNS:
            early = pg.mask.from_surface(self.campaign_surface(key, .24))
            late = pg.mask.from_surface(self.campaign_surface(key, .82))
            overlap = early.overlap_area(late, (0, 0))
            union = early.count() + late.count() - overlap
            self.assertLess(overlap / union, .8, key)
            right = self.campaign_surface(key, .67, 1)
            left = self.campaign_surface(key, .67, -1)
            right_bounds, left_bounds = right.get_bounding_rect(), left.get_bounding_rect()
            self.assertGreater(pg.mask.from_surface(right).count(), 250, key)
            self.assertGreater(pg.mask.from_surface(left).count(), 250, key)
            if key != 'FIRE_14':
                self.assertLess(right_bounds.centerx, left_bounds.centerx, key)

    def test_campaign_launch_routes_all_eight_selected_spells(self):
        for key in fire_vfx.CAMPAIGN_DESIGNS:
            spell = room_vfx.book.SPELLS[key]
            age = spell.beats[0] * (.19 + .81 * .67)
            sequence = {
                'key': key, 'age': age, 'next_hit': 0, 'facing': 1,
                'fire_source': 108, 'x': 240, 'fire_beats': spell.beats,
            }
            game = SimpleNamespace(spell_sequences=[sequence], camera_x=0, projectiles=[])
            surface = pg.Surface((480, 270), pg.SRCALPHA)
            fire_vfx.launch(game, surface)
            self.assertGreater(pg.mask.from_surface(surface).count(), 250, key)

    def test_campaign_contacts_have_keyed_marks_and_expire(self):
        for key in fire_vfx.CAMPAIGN_DESIGNS:
            full = pg.Surface((481, 270), pg.SRCALPHA)
            reduced = pg.Surface((481, 270), pg.SRCALPHA)
            expired = pg.Surface((481, 270), pg.SRCALPHA)
            fire_vfx.campaign_impact(full, key, 240, 185, 1, .12, 2, False)
            fire_vfx.campaign_impact(reduced, key, 240, 185, 1, .12, 2, True)
            fire_vfx.campaign_impact(expired, key, 240, 185, 1, .43, 2, False)
            self.assertGreater(pg.mask.from_surface(full).count(), 50, key)
            self.assertGreater(pg.mask.from_surface(reduced).count(), 20, key)
            self.assertEqual(pg.mask.from_surface(expired).count(), 0, key)

    def test_dragon_mirrors_once(self):
        for t in (.27, .44, .61, .72, .95):
            images = []
            for direction in (1, -1):
                s = pg.Surface((401, 244), pg.SRCALPHA)
                room_vfx.draw(s, 'FIRE_09', 200, 204, t, direction)
                self.assertGreater(s.get_bounding_rect().height, 40)
                images.append(s)
            self.assertEqual(pg.image.tobytes(pg.transform.flip(images[0], True, False), 'RGBA'),
                             pg.image.tobytes(images[1], 'RGBA'))

    def test_ring_and_expiry(self):
        fx = fire_vfx.FireFX()
        game = SimpleNamespace(presentation=SimpleNamespace(elapsed=0, numbers=[]))
        for i in range(80):
            fx.hit(game, 'FIRE_27', i, 1, 0)
        self.assertEqual(len(fx.pool), 24)
        self.assertAlmostEqual(fx.hold, .090)
        for key, seconds in (('FIRE_01', .060), ('FIRE_09', .075), ('FIRE_08', .090)):
            fx.hit(game, key, 120, 1, 0)
            self.assertAlmostEqual(fx.hold, seconds)
            self.assertAlmostEqual(fx.pool[fx.cursor - 1]['stop'], seconds)
        fx.tick(.8)
        self.assertFalse(any(fx.pool))
        self.assertEqual(fx.hold, 0)

    def test_scope(self):
        self.assertEqual(len(fire_vfx.PROFILES), 34)
        for key in room_vfx.book.SPELLS:
            if room_vfx.book.SPELLS[key].variant < 27:
                self.assertEqual(key in fire_vfx.PROFILES, key.startswith('FIRE_'))
            else:
                self.assertTrue(fire_vfx.active(key), key)
