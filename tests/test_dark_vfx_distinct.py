import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame as pg
import dark_fx
import room_book
import spell_fx

DARK_SLOTS = {
    2: 'DARK_02', 3: 'DARK_03', 4: 'DARK_04', 5: 'DARK_05',
    8: 'DARK_08', 9: 'DARK_09', 10: 'DARK_10', 12: 'DARK_12',
}
EXPECTED_CLOCKS = {
    'DARK_02': ((.44, .83), (26, -26), 51, 1, 1.31),
    'DARK_03': ((.35, .55, .74), (-31, 0, 31), 39, 1, 1.22),
    'DARK_04': ((.55,), (0,), 56, 3, 1.03),
    'DARK_05': ((.39, .68, .96), (-48, 48, 0), 40, 1, 1.44),
    'DARK_08': ((.72,), (0,), 92, 3, 1.22),
    'DARK_09': ((.48, .78), (0, 0), 57, 1, 1.26),
    'DARK_10': ((.57, .85, 1.13, 1.42), (0, 0, 0, 0), 78, 1, 2.03),
    'DARK_12': ((.52, .76, 1.0, 1.24), (-57, -18, 22, 62), 41, 1, 1.85),
}


def render(stage, slot, *, u=.63, facing=1, reduced=False):
    surface = pg.Surface((481, 270), pg.SRCALPHA)
    if stage == 'charge':
        dark_fx.charge(surface, 240, 190, facing, u, slot)
    elif stage == 'travel':
        origin = 153 if facing > 0 else 327
        dark_fx.travel(surface, origin, 240, facing, u, slot, 0, 2)
    elif stage == 'impact':
        dark_fx.impact(surface, 240, facing, .12, 2, slot, reduced)
    elif stage == 'seal':
        dark_fx.seal(surface, 240, 172, slot, .62, .85, .7)
    else:
        raise AssertionError(stage)
    return surface


def mask(surface):
    return pg.mask.from_surface(surface, 1)


def similarity(left, right):
    a, b = mask(left), mask(right)
    shared = a.overlap_area(b, (0, 0))
    return shared / max(1, a.count() + b.count() - shared)


def horizontal_center(image):
    outline = mask(image).outline()
    return sum(point[0] for point in outline) / max(1, len(outline))


class DarkVfxDistinctTests(unittest.TestCase):
    def test_selected_roster_routes_without_changing_combat_clocks(self):
        self.assertEqual(set(dark_fx.CAMPAIGN_DESIGNS), set(DARK_SLOTS))
        self.assertEqual(len(set(dark_fx.CAMPAIGN_DESIGNS.values())), len(DARK_SLOTS))
        for slot, key in DARK_SLOTS.items():
            with self.subTest(key=key):
                module, routed_slot = spell_fx.BY_KEY[key]
                self.assertIs(module, dark_fx)
                self.assertEqual(routed_slot, slot)
                spell = room_book.SPELLS[key]
                actual = (spell.beats, spell.offsets, spell.radius,
                          spell.power, spell.duration)
                self.assertEqual(actual, EXPECTED_CLOCKS[key])

    def test_move_shapes_are_not_palette_variants(self):
        for stage in ('charge', 'travel', 'impact', 'seal'):
            images = {slot: render(stage, slot) for slot in DARK_SLOTS}
            for slot, image in images.items():
                self.assertGreater(mask(image).count(), 45, (stage, slot))
            slots = tuple(images)
            for i, left_slot in enumerate(slots):
                for right_slot in slots[i + 1:]:
                    with self.subTest(stage=stage, left=left_slot, right=right_slot):
                        self.assertLess(similarity(images[left_slot], images[right_slot]), .92)

    def test_travel_advances_and_mirrors_cleanly(self):
        for slot in DARK_SLOTS:
            with self.subTest(slot=slot):
                early = render('travel', slot, u=.20)
                late = render('travel', slot, u=.80)
                self.assertGreater(mask(early).count(), 45)
                self.assertGreater(mask(late).count(), 45)
                self.assertLess(similarity(early, late), .97)
                for direction in (1, -1):
                    first = render('travel', slot, u=.20, facing=direction).get_bounding_rect()
                    last = render('travel', slot, u=.80, facing=direction).get_bounding_rect()
                    self.assertGreater((last.centerx-first.centerx)*direction, 25)
                right = render('travel', slot, u=.63, facing=1)
                left = render('travel', slot, u=.63, facing=-1)
                self.assertGreater(similarity(pg.transform.flip(right, True, False), left), .70)

    def test_material_launch_and_impact_use_the_authored_slot(self):
        game = SimpleNamespace(camera_x=0, fire=SimpleNamespace(reduced=True))
        for slot, key in DARK_SLOTS.items():
            spell = room_book.SPELLS[key]
            sequence = {
                'key': key, 'age': spell.beats[0]*.75, 'next_hit': 0,
                'facing': 1, 'fire_source': 153, 'x': 240,
                'fire_beats': spell.beats,
            }
            surface = pg.Surface((481, 270), pg.SRCALPHA)
            with self.subTest(key=key), patch.object(dark_fx, 'travel', wraps=dark_fx.travel) as routed:
                spell_fx.launch(game, surface, sequence)
                routed.assert_called_once()
                self.assertEqual(routed.call_args.args[5], slot)
                self.assertGreater(mask(surface).count(), 45)

            surface = pg.Surface((481, 270), pg.SRCALPHA)
            event = {'key': key, 'w': 2, 'd': 1, 'age': .15, 'stop': .04}
            with self.subTest(key=key), patch.object(dark_fx, 'impact', wraps=dark_fx.impact) as routed:
                spell_fx.impact(surface, event, 240, True)
                routed.assert_called_once()
                self.assertEqual(routed.call_args.args[5], slot)
                self.assertGreater(mask(surface).count(), 35)

    def test_impact_shapes_mirror_and_reduced_effects_keep_the_glyph(self):
        for slot in DARK_SLOTS:
            full = render('impact', slot, reduced=False)
            reduced = render('impact', slot, reduced=True)
            with self.subTest(slot=slot):
                self.assertGreater(mask(reduced).count(), 35)
                bounds = reduced.get_bounding_rect()
                self.assertGreaterEqual(bounds.width, 55)
                self.assertGreaterEqual(bounds.height, 70)
                self.assertGreater(mask(full).count(), mask(reduced).count())
                self.assertLessEqual(mask(reduced).count(), mask(full).count())
                right = render('impact', slot, facing=1)
                left = render('impact', slot, facing=-1)
                self.assertGreater(similarity(pg.transform.flip(right, True, False), left), .70)


if __name__ == '__main__':
    unittest.main()
