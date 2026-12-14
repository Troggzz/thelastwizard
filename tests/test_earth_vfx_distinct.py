import os
import unittest

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')

import pygame as pg
import earth_fx
import room_book
import spell_fx

EARTH_IDS = (1, 2, 3, 4, 8, 14, 16, 19)
EXPECTED_CLOCKS = {
    1: ((.38,), (0,), 54, 3, .86),
    2: ((.45, .85), (28, -28), 55, 1, 1.33),
    3: ((.36, .56, .76), (-33, 0, 33), 42, 1, 1.24),
    4: ((.56,), (0,), 61, 3, 1.04),
    8: ((.59,), (0,), 67, 5, 1.14),
    14: ((.62, 1.10), (0, 0), 72, 2, 1.71),
    16: ((.76, 1.25, 1.75), (0, 0, 0), 93, 1, 2.36),
    19: ((.87,), (0,), 96, 7, 1.69),
}


def render(stage, slot, *, u=.64, facing=1, reduced=False):
    surface = pg.Surface((481, 270), pg.SRCALPHA)
    if stage == 'charge':
        earth_fx.charge(surface, 240, 180, facing, u, slot)
    elif stage == 'travel':
        origin, target = ((110, 260) if facing > 0 else (370, 220))
        earth_fx.travel(surface, origin, target, facing, u, slot, 0, 2)
    elif stage == 'impact':
        earth_fx.impact(surface, 240, facing, .07, 2, slot, reduced)
    elif stage == 'seal':
        earth_fx.seal(surface, 240, 180, slot, .62, .85, .7)
    else:
        raise AssertionError(stage)
    return surface


def silhouette(surface):
    return pg.mask.from_surface(surface, 1)


def similarity(left, right):
    shared = left.overlap_area(right, (0, 0))
    return shared / max(1, left.count() + right.count() - shared)


def horizontal_center(mask):
    outline = mask.outline()
    return sum(point[0] for point in outline) / max(1, len(outline))


class EarthVfxDistinctTests(unittest.TestCase):
    def test_named_campaign_moves_route_without_changing_combat_clocks(self):
        self.assertEqual(set(earth_fx.CAMPAIGN_DESIGNS), set(EARTH_IDS))
        self.assertEqual(len(set(earth_fx.CAMPAIGN_DESIGNS.values())), len(EARTH_IDS))
        for slot in EARTH_IDS:
            key = f'EARTH_{slot:02}'
            with self.subTest(key=key):
                module, routed_slot = spell_fx.BY_KEY[key]
                self.assertIs(module, earth_fx)
                self.assertEqual(routed_slot, slot)
                spell = room_book.SPELLS[key]
                actual = (spell.beats, spell.offsets, spell.radius,
                          spell.power, spell.duration)
                self.assertEqual(actual, EXPECTED_CLOCKS[slot])

    def test_authored_moves_have_distinct_monochrome_silhouettes(self):
        for stage in ('charge', 'travel', 'impact', 'seal'):
            masks = {slot: silhouette(render(stage, slot)) for slot in EARTH_IDS}
            for slot, mask in masks.items():
                self.assertGreater(mask.count(), 30, (stage, slot))
            for i, left_slot in enumerate(EARTH_IDS):
                for right_slot in EARTH_IDS[i + 1:]:
                    with self.subTest(stage=stage, left=left_slot, right=right_slot):
                        self.assertLess(similarity(masks[left_slot], masks[right_slot]), .95)

    def test_travel_advances_and_mirrors_in_both_facing_directions(self):
        for slot in EARTH_IDS:
            with self.subTest(slot=slot):
                early = silhouette(render('travel', slot, u=.25))
                late = silhouette(render('travel', slot, u=.78))
                self.assertGreater(early.count(), 30)
                self.assertGreater(late.count(), 30)
                self.assertLess(similarity(early, late), .98)
                for facing in (1, -1):
                    first = render('travel', slot, u=.25, facing=facing).get_bounding_rect()
                    last = render('travel', slot, u=.78, facing=facing).get_bounding_rect()
                    self.assertGreater((last.centerx - first.centerx) * facing, 25)
                right = render('travel', slot, u=.64, facing=1)
                left = render('travel', slot, u=.64, facing=-1)
                mirrored = pg.transform.flip(right, True, False)
                self.assertGreater(similarity(silhouette(mirrored), silhouette(left)), .85)

    def test_reduced_impacts_keep_the_primary_move_and_cut_debris(self):
        for slot in EARTH_IDS:
            full = silhouette(render('impact', slot, reduced=False))
            reduced = silhouette(render('impact', slot, reduced=True))
            with self.subTest(slot=slot):
                self.assertGreater(reduced.count(), 30)
                self.assertLessEqual(reduced.count(), full.count())


if __name__ == '__main__':
    unittest.main()
