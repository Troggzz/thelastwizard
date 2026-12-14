import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame as pg
import room_book
import spell_fx
import water_fx

WATER_SPELLS = {
    1: 'WATER_01', 2: 'WATER_02', 5: 'WATER_05', 7: 'WATER_07',
    8: 'WATER_08', 13: 'WATER_13', 16: 'WATER_16', 18: 'WATER_18',
}
EXPECTED_CLOCKS = {
    'WATER_01': ((.35,), (0,), 64, 3, .83),
    'WATER_02': ((.42, .79), (34, -34), 65, 1, 1.27),
    'WATER_05': ((.37, .64, .92), (-62, 62, 0), 52, 1, 1.40),
    'WATER_07': ((.42, .60, .79, .98), (-62, -22, 17, 56), 46, 1, 1.46),
    'WATER_08': ((.76,), (0,), 89, 5, 1.37),
    'WATER_13': ((.58, .87, 1.16), (-34, 39, 0), 66, 1, 1.77),
    'WATER_16': ((.71, 1.16, 1.62), (0, 0, 0), 110, 1, 2.23),
    'WATER_18': ((.69, 1.0, 1.31), (-56, 0, 56), 59, 1, 1.92),
}


def render(stage, slot, *, u=.64, facing=1, reduced=False):
    surface = pg.Surface((481, 270), pg.SRCALPHA)
    if stage == 'charge':
        water_fx.charge(surface, 240, 180, facing, u, slot)
    elif stage == 'travel':
        origin, target = ((110, 260) if facing > 0 else (370, 220))
        water_fx.travel(surface, origin, target, facing, u, slot, 0, 2)
    elif stage == 'impact':
        water_fx.impact(surface, 240, facing, .07, 2, slot, reduced)
    else:
        raise AssertionError(stage)
    return surface


def similarity(left, right):
    shared = left.overlap_area(right, (0, 0))
    union = left.count() + right.count() - shared
    return shared / max(1, union)


class WaterVfxDistinctTests(unittest.TestCase):
    def test_authored_water_slots_route_to_water_material_without_clock_changes(self):
        self.assertEqual(water_fx.CAMPAIGN_DESIGNS, {
            1: 'flying_koi_wake', 2: 'rolling_waterwheel',
            5: 'bubble_prison', 7: 'shorebreaker',
            8: 'whale_breach_wake', 13: 'bouncing_pearl',
            16: 'deep_resonance_bell', 18: 'three_leviathans',
        })
        for slot, key in WATER_SPELLS.items():
            with self.subTest(key=key):
                module, routed_slot = spell_fx.BY_KEY[key]
                self.assertIs(module, water_fx)
                self.assertEqual(routed_slot, slot)
                spell = room_book.SPELLS[key]
                actual = (spell.beats, spell.offsets, spell.radius,
                          spell.power, spell.duration)
                self.assertEqual(actual, EXPECTED_CLOCKS[key])

    def test_campaign_casts_route_to_the_authored_water_passes(self):
        game = SimpleNamespace(camera_x=0, fire=SimpleNamespace(reduced=True))
        for slot, key in WATER_SPELLS.items():
            spell = room_book.SPELLS[key]
            sequence = {
                'key': key, 'age': spell.beats[0] * .75, 'next_hit': 0,
                'facing': 1, 'fire_source': 110, 'x': 240,
                'fire_beats': spell.beats,
            }
            surface = pg.Surface((481, 270), pg.SRCALPHA)
            with self.subTest(key=key), patch.object(
                    water_fx, 'travel', wraps=water_fx.travel) as travel:
                spell_fx.launch(game, surface, sequence)
                travel.assert_called_once()
                self.assertEqual(travel.call_args.args[5], slot)
                self.assertGreater(pg.mask.from_surface(surface, 1).count(), 30)

            surface = pg.Surface((481, 270), pg.SRCALPHA)
            event = {'key': key, 'w': 2, 'd': 1, 'age': .12, 'stop': .04}
            with self.subTest(key=key), patch.object(
                    water_fx, 'impact', wraps=water_fx.impact) as impact:
                spell_fx.impact(surface, event, 240, True)
                impact.assert_called_once()
                self.assertEqual(impact.call_args.args[5], slot)
                self.assertGreater(pg.mask.from_surface(surface, 1).count(), 30)

    def test_charge_travel_and_impact_have_distinct_monochrome_silhouettes(self):
        for stage in ('charge', 'travel', 'impact'):
            masks = {slot: pg.mask.from_surface(render(stage, slot))
                     for slot in WATER_SPELLS}
            for slot, mask in masks.items():
                with self.subTest(stage=stage, slot=slot):
                    self.assertGreater(mask.count(), 30)
            slots = tuple(masks)
            for i, left_slot in enumerate(slots):
                for right_slot in slots[i + 1:]:
                    with self.subTest(stage=stage, left=left_slot, right=right_slot):
                        self.assertLess(similarity(masks[left_slot], masks[right_slot]),
                                        .95)

    def test_travel_shapes_advance_and_face_both_directions(self):
        for slot in WATER_SPELLS:
            with self.subTest(slot=slot):
                early = pg.mask.from_surface(render('travel', slot, u=.25))
                late = pg.mask.from_surface(render('travel', slot, u=.78))
                self.assertGreater(early.count(), 30)
                self.assertGreater(late.count(), 30)
                self.assertLess(similarity(early, late), .98)
                if slot != 5:  # Prison forms at the target instead of flying there.
                    for facing in (1, -1):
                        first = render('travel', slot, u=.25, facing=facing).get_bounding_rect()
                        last = render('travel', slot, u=.78, facing=facing).get_bounding_rect()
                        self.assertGreater((last.centerx-first.centerx)*facing, 20)

    def test_reduced_impacts_retain_the_spell_shape_while_cutting_spray(self):
        for slot in WATER_SPELLS:
            full = pg.mask.from_surface(render('impact', slot, reduced=False))
            reduced = pg.mask.from_surface(render('impact', slot, reduced=True))
            with self.subTest(slot=slot):
                self.assertGreater(reduced.count(), 30)
                self.assertLessEqual(reduced.count(), full.count())


if __name__ == '__main__':
    unittest.main()
