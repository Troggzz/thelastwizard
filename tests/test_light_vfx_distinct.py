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
import light_fx

SLOTS = {
    1: 'LIGHT_01', 2: 'LIGHT_02', 5: 'LIGHT_05', 7: 'LIGHT_07',
    8: 'LIGHT_08', 15: 'LIGHT_15', 18: 'LIGHT_18', 19: 'LIGHT_19',
}
EXPECTED_CLOCKS = {
    'LIGHT_01': ((.33,), (0,), 59, 3, .81),
    'LIGHT_02': ((.39, .74), (31, -31), 60, 1, 1.22),
    'LIGHT_05': ((.35, .61, .86), (-57, 57, 0), 48, 1, 1.34),
    'LIGHT_07': ((.39, .57, .74, .92), (-57, -21, 16, 52), 43, 1, 1.40),
    'LIGHT_08': ((.67,), (0,), 80, 4, 1.26),
    'LIGHT_15': ((.49, .84, 1.20), (-47, 47, 0), 69, 1, 1.81),
    'LIGHT_18': ((.65, .94, 1.23), (-52, 0, 52), 55, 1, 1.84),
    'LIGHT_19': ((.76,), (0,), 105, 7, 1.58),
}
EXPECTED_HITS = {
    'LIGHT_01': (4,), 'LIGHT_02': (1, 2), 'LIGHT_05': (1, 1, 2),
    'LIGHT_07': (1, 1, 1, 2), 'LIGHT_08': (5,),
    'LIGHT_15': (1, 1, 2), 'LIGHT_18': (1, 1, 2), 'LIGHT_19': (10,),
}


def render(stage, slot, phase=.64, facing=1, reduced=False):
    surface = pg.Surface((481, 270), pg.SRCALPHA)
    if stage == 'charge':
        light_fx.charge(surface, 240, 180, facing, phase, slot)
    elif stage == 'travel':
        origin, target = ((110, 260) if facing > 0 else (370, 220))
        light_fx.travel(surface, origin, target, facing, phase, slot, 0, 2)
    elif stage == 'impact':
        light_fx.impact(surface, 240, facing, .07, 2, slot, reduced)
    elif stage == 'seal':
        light_fx.seal(surface, 240, 172, slot, phase, 1, .7)
    else:
        raise AssertionError(stage)
    return surface


def similarity(left, right):
    a, b = pg.mask.from_surface(left, 1), pg.mask.from_surface(right, 1)
    shared = a.overlap_area(b, (0, 0))
    return shared / max(1, a.count() + b.count() - shared)


class LightVfxDistinctTests(unittest.TestCase):
    def test_campaign_roster_has_named_geometry_and_correct_routes(self):
        self.assertEqual(light_fx.CAMPAIGN_SLOTS, SLOTS)
        self.assertEqual(set(light_fx.CAMPAIGN_DESIGNS), set(SLOTS.values()))
        self.assertEqual(set(light_fx.CAMPAIGN_DESIGNS.values()), {
            'sunrise_lance', 'dawn_wings', 'sun_butterfly', 'golden_cross',
            'celestial_stag', 'soul_mirror', 'descending_angel', 'justice_scales',
        })
        self.assertEqual(tuple(cfg.SLOT_IDS['LIGHT']), tuple(SLOTS))
        for slot, key in SLOTS.items():
            module, routed_slot = spell_fx.BY_KEY[key]
            with self.subTest(key=key):
                self.assertIs(module, light_fx)
                self.assertEqual(routed_slot, slot)

    def test_charge_travel_seal_and_impact_have_distinct_monochrome_silhouettes(self):
        for stage in ('charge', 'travel', 'seal', 'impact'):
            images = {slot: render(stage, slot) for slot in SLOTS}
            for slot, image in images.items():
                with self.subTest(stage=stage, slot=slot):
                    self.assertGreater(pg.mask.from_surface(image, 1).count(), 80)
            slots = tuple(images)
            for i, first in enumerate(slots):
                for second in slots[i+1:]:
                    with self.subTest(stage=stage, first=first, second=second):
                        self.assertLess(similarity(images[first], images[second]), .94)

    def test_travel_evolves_and_all_directional_passes_mirror(self):
        for slot in SLOTS:
            with self.subTest(slot=slot):
                early = render('travel', slot, .24)
                late = render('travel', slot, .78)
                self.assertGreater(pg.mask.from_surface(late, 1).count(), 80)
                self.assertLess(similarity(early, late), .985)
                for stage in ('charge', 'travel', 'impact'):
                    right = render(stage, slot, .61, 1)
                    left = render(stage, slot, .61, -1)
                    with self.subTest(slot=slot, stage=stage):
                        self.assertEqual(
                            pg.image.tobytes(pg.transform.flip(right, True, False), 'RGBA'),
                            pg.image.tobytes(left, 'RGBA'))

    def test_reduced_impact_keeps_emblem_and_uses_fewer_sparks(self):
        for slot in SLOTS:
            full = pg.mask.from_surface(render('impact', slot, reduced=False))
            reduced = pg.mask.from_surface(render('impact', slot, reduced=True))
            with self.subTest(slot=slot):
                self.assertGreater(reduced.count(), 80)
                self.assertLess(reduced.count(), full.count())

    def test_live_launch_and_contact_use_the_authored_passes(self):
        game = SimpleNamespace(camera_x=0, fire=SimpleNamespace(reduced=True))
        for slot, key in SLOTS.items():
            spell = room_book.SPELLS[key]
            sequence = {
                'key': key, 'age': spell.beats[0]*.75, 'next_hit': 0,
                'facing': 1, 'fire_source': 110, 'x': 240,
                'fire_beats': spell.beats,
            }
            surface = pg.Surface((481, 270), pg.SRCALPHA)
            with self.subTest(key=key), patch.object(
                    light_fx, 'travel', wraps=light_fx.travel) as route:
                spell_fx.launch(game, surface, sequence)
                route.assert_called_once()
                self.assertEqual(route.call_args.args[5], slot)
                self.assertGreater(pg.mask.from_surface(surface, 1).count(), 80)

            surface = pg.Surface((481, 270), pg.SRCALPHA)
            event = {'key': key, 'w': 2, 'd': 1, 'age': .12, 'stop': .04}
            with self.subTest(key=key), patch.object(
                    light_fx, 'impact', wraps=light_fx.impact) as route:
                spell_fx.impact(surface, event, 240, True)
                route.assert_called_once()
                self.assertEqual(route.call_args.args[5], slot)
                self.assertGreater(pg.mask.from_surface(surface, 1).count(), 80)

    def test_visual_authoring_does_not_change_combat_clock_or_damage(self):
        for key, expected in EXPECTED_CLOCKS.items():
            spell = room_book.SPELLS[key]
            actual = (spell.beats, spell.offsets, spell.radius,
                      spell.power, spell.duration)
            with self.subTest(key=key):
                self.assertEqual(actual, expected)
                self.assertEqual(tuple(spell.damage_scale(i)
                                       for i in range(len(spell.beats))),
                                 EXPECTED_HITS[key])


if __name__ == '__main__':
    unittest.main()
