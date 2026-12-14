import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame as pg
import balance_config as cfg
import room_book
import spell_fx
import storm_fx


SLOTS = {
    1: 'STORM_01', 2: 'STORM_02', 3: 'STORM_03', 4: 'STORM_04',
    8: 'STORM_08', 10: 'STORM_10', 13: 'STORM_13', 16: 'STORM_16',
}
COMBAT_CLOCKS = {
    'STORM_01': ((.31,), (0,), 60, 3, .79),
    'STORM_02': ((.36, .68), (32, -32), 61, 1, 1.16),
    'STORM_03': ((.29, .45, .61), (-37, 0, 37), 47, 1, 1.09),
    'STORM_04': ((.45,), (0,), 68, 3, .93),
    'STORM_08': ((.34,), (0,), 57, 4, .82),
    'STORM_10': ((.47, .70, .94, 1.17), (0, 0, 0, 0), 94, 1, 1.78),
    'STORM_13': ((.50, .76, 1.01), (-32, 37, 0), 63, 1, 1.62),
    'STORM_16': ((.61, 1.01, 1.40), (0, 0, 0), 104, 1, 2.01),
}
HIT_SCALES = {
    'STORM_01': (4,), 'STORM_02': (1, 2), 'STORM_03': (1, 1, 2),
    'STORM_04': (4,), 'STORM_08': (5,), 'STORM_10': (1, 1, 1, 2),
    'STORM_13': (1, 1, 2), 'STORM_16': (1, 1, 2),
}
SLOT_BALANCE = {
    'STORM_01': (7, .68, 1.5), 'STORM_02': (10, 1.2, 1.9),
    'STORM_03': (12, 1.5, 2.3), 'STORM_04': (20, 4., 3.8),
    'STORM_08': (23, 4.5, 4.2), 'STORM_10': (26, 5., 4.6),
    'STORM_13': (32, 6.5, 5.), 'STORM_16': (38, 8., 6.),
}


def render_travel(key, phase=.57, direction=1):
    surface = pg.Surface((481, 270), pg.SRCALPHA)
    slot = storm_fx.CAMPAIGN_VARIANTS[key]
    origin = 153 if direction > 0 else 327
    storm_fx.travel(surface, origin, 240, direction, phase, slot, 0, 2)
    return surface


def similarity(left, right):
    a = pg.mask.from_surface(left, 1)
    b = pg.mask.from_surface(right, 1)
    overlap = a.overlap_area(b, (0, 0))
    return overlap / max(1, a.count() + b.count() - overlap)


class StormVfxDistinctTests(unittest.TestCase):
    def test_campaign_roster_matches_selected_lore_and_slots(self):
        self.assertEqual(storm_fx.CAMPAIGN_SLOTS, SLOTS)
        self.assertEqual(set(storm_fx.CAMPAIGN_DESIGNS), set(SLOTS.values()))
        self.assertEqual(set(storm_fx.CAMPAIGN_VARIANTS.values()), set(SLOTS))

    def test_eight_spells_have_distinct_non_palette_silhouettes(self):
        keys = tuple(SLOTS.values())
        masks = {}
        for key in keys:
            surface = render_travel(key)
            masks[key] = pg.mask.from_surface(surface, 1)
            self.assertGreater(masks[key].count(), 180, key)
        for i, first in enumerate(keys):
            for second in keys[i + 1:]:
                a, b = masks[first], masks[second]
                overlap = a.overlap_area(b, (0, 0))
                union = a.count() + b.count() - overlap
                self.assertLess(overlap / max(1, union), .84, f'{first} resembles {second}')

    def test_each_move_changes_shape_as_it_advances(self):
        for key in SLOTS.values():
            with self.subTest(key=key):
                early = render_travel(key, .20)
                late = render_travel(key, .80)
                self.assertLess(similarity(early, late), .96)
                self.assertGreater(pg.mask.from_surface(late, 1).count(), 150)

    def test_all_eight_moves_mirror_cleanly_for_both_facings(self):
        for key in SLOTS.values():
            with self.subTest(key=key):
                right = render_travel(key, .63, 1)
                left = render_travel(key, .63, -1)
                mirrored = pg.transform.flip(right, True, False)
                self.assertEqual(pg.image.tobytes(mirrored, 'RGBA'), pg.image.tobytes(left, 'RGBA'))

    def test_game_routes_campaign_casts_to_the_authored_material_passes(self):
        game = SimpleNamespace(camera_x=0, fire=SimpleNamespace(reduced=True))
        for key in SLOTS.values():
            spell = room_book.SPELLS[key]
            sequence = {
                'key': key, 'age': spell.beats[0] * .75, 'next_hit': 0,
                'facing': 1, 'fire_source': 110, 'x': 240,
                'fire_beats': spell.beats,
            }
            surface = pg.Surface((481, 270), pg.SRCALPHA)
            with self.subTest(key=key), patch.object(storm_fx, 'travel', wraps=storm_fx.travel) as route:
                spell_fx.launch(game, surface, sequence)
                route.assert_called_once()
                self.assertEqual(route.call_args.args[5], storm_fx.CAMPAIGN_VARIANTS[key])
                self.assertGreater(pg.mask.from_surface(surface, 1).count(), 180)

    def test_impact_route_has_distinct_contact_marks(self):
        masks = {}
        for key in SLOTS.values():
            surface = pg.Surface((481, 270), pg.SRCALPHA)
            event = {'key': key, 'w': 2, 'd': 1, 'age': .12, 'stop': .04}
            spell_fx.impact(surface, event, 240, True)
            masks[key] = pg.mask.from_surface(surface, 1)
            self.assertGreater(masks[key].count(), 35, key)
        keys = tuple(masks)
        for i, first in enumerate(keys):
            for second in keys[i + 1:]:
                a, b = masks[first], masks[second]
                overlap = a.overlap_area(b, (0, 0))
                union = a.count() + b.count() - overlap
                self.assertLess(overlap / max(1, union), .92, f'{first} impact resembles {second}')

    def test_impact_marks_mirror_for_both_facings(self):
        for key in SLOTS.values():
            right = pg.Surface((481, 270), pg.SRCALPHA)
            left = pg.Surface((481, 270), pg.SRCALPHA)
            for surface, direction in ((right, 1), (left, -1)):
                event = {'key': key, 'w': 2, 'd': direction, 'age': .12, 'stop': .04}
                spell_fx.impact(surface, event, 240, True)
            with self.subTest(key=key):
                mirrored = pg.transform.flip(right, True, False)
                self.assertEqual(pg.image.tobytes(mirrored, 'RGBA'), pg.image.tobytes(left, 'RGBA'))

    def test_authored_vfx_does_not_change_gameplay_clock_or_hitbox(self):
        for key, expected in COMBAT_CLOCKS.items():
            spell = room_book.SPELLS[key]
            actual = (spell.beats, spell.offsets, spell.radius, spell.power, spell.duration)
            self.assertEqual(actual, expected, key)
            self.assertEqual(tuple(spell.damage_scale(i) for i in range(len(spell.beats))), HIT_SCALES[key], key)
            slot = tuple(SLOTS.values()).index(key)
            actual_balance = (cfg.SLOT_MP[slot], cfg.SLOT_CD[slot], cfg.SLOT_POWER[slot])
            self.assertEqual(actual_balance, SLOT_BALANCE[key], key)
        self.assertEqual(cfg.SLOT_IDS['STORM'], tuple(SLOTS))


if __name__ == '__main__':
    unittest.main()
