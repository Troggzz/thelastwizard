import os
import unittest

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')

import pygame as pg
import ice_fx
import room_book
import spell_fx


ICE_IDS = (1, 6, 8, 10, 13, 16, 19, 23)
EXPECTED_CLOCKS = {
    1: ((.36,), (0,), 52, 3, .84),
    6: ((.49, .98), (0, 0), 64, 1, 1.46),
    8: ((.43,), (0,), 64, 3, .96),
    10: ((.56, .83, 1.11, 1.39), (0, 0, 0, 0), 81, 1, 2.0),
    13: ((.60, .90, 1.20), (-27, 32, 0), 54, 1, 1.81),
    16: ((.73, 1.20, 1.67), (0, 0, 0), 89, 1, 2.28),
    19: ((.83,), (0,), 92, 7, 1.65),
    23: ((.94,), (0,), 98, 7, 1.76),
}


def render(stage, spell_id, *, u=.64, reduced=False, facing=1):
    surface = pg.Surface((480, 270), pg.SRCALPHA)
    if stage == 'charge':
        ice_fx.charge(surface, 240, 180, facing, u, spell_id)
    elif stage == 'travel':
        origin, target = ((110, 260) if facing > 0 else (369, 219))
        ice_fx.travel(surface, origin, target, facing, u, spell_id, 0, 2)
    elif stage == 'impact':
        ice_fx.impact(surface, 240, facing, .07, 2, spell_id, reduced)
    else:
        raise AssertionError(stage)
    return surface


def silhouette(surface):
    return pg.mask.from_surface(surface, 1)


def similarity(left, right):
    shared = left.overlap_area(right, (0, 0))
    union = left.count() + right.count() - shared
    return shared / max(1, union)


def horizontal_center(mask):
    outline = mask.outline()
    return sum(point[0] for point in outline) / max(1, len(outline))


class IceVfxDistinctTests(unittest.TestCase):
    def test_campaign_ice_ids_keep_their_authored_combat_clocks(self):
        for spell_id in ICE_IDS:
            with self.subTest(spell_id=spell_id):
                spell = room_book.SPELLS[f'ICE_{spell_id:02}']
                self.assertEqual((spell.beats, spell.offsets, spell.radius,
                                  spell.power, spell.duration), EXPECTED_CLOCKS[spell_id])
                module, slot = spell_fx.BY_KEY[f'ICE_{spell_id:02}']
                self.assertIs(module, ice_fx)
                self.assertEqual(slot, spell_id)

    def test_named_campaign_moves_have_distinct_monochrome_silhouettes(self):
        # Compare alpha masks so palette changes alone cannot satisfy this check.
        for stage in ('charge', 'travel', 'impact'):
            masks = {spell_id: silhouette(render(stage, spell_id)) for spell_id in ICE_IDS}
            for spell_id, mask in masks.items():
                self.assertGreater(mask.count(), 30, (stage, spell_id))
            for i, left_id in enumerate(ICE_IDS):
                for right_id in ICE_IDS[i+1:]:
                    with self.subTest(stage=stage, left=left_id, right=right_id):
                        self.assertLess(similarity(masks[left_id], masks[right_id]), .94)

    def test_travel_shapes_advance_in_both_facing_directions(self):
        for spell_id in ICE_IDS:
            with self.subTest(spell_id=spell_id):
                for facing in (1, -1):
                    early = silhouette(render('travel', spell_id, u=.28, facing=facing))
                    late = silhouette(render('travel', spell_id, u=.78, facing=facing))
                    self.assertGreater(early.count(), 30)
                    self.assertGreater(late.count(), 30)
                    self.assertLess(similarity(early, late), .97)
                    movement = horizontal_center(late) - horizontal_center(early)
                    self.assertGreater(facing * movement, 25,
                                       (spell_id, facing, movement))

    def test_reduced_impacts_keep_the_main_shape_and_cut_debris(self):
        for spell_id in (8, 10, 16, 19, 23):
            with self.subTest(spell_id=spell_id):
                full = silhouette(render('impact', spell_id, reduced=False))
                low = silhouette(render('impact', spell_id, reduced=True))
                self.assertGreater(low.count(), 30)
                self.assertLessEqual(low.count(), full.count())


if __name__ == '__main__':
    unittest.main()
