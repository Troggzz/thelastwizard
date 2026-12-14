"""Campaign Wind spells keep their authored clocks and distinctive silhouettes."""
import os
import unittest

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')

import pygame as pg
import room_book
import room_vfx
import spell_fx
import wind_fx


WIND_IDS = (1, 8, 10, 12, 18, 19, 21, 22)
EXPECTED_CLOCKS = {
    1: ((.32,), (0,), 67, 3, .80),
    8: ((.39,), (0,), 78, 3, 1.06),
    10: ((.49, .73, .98, 1.22), (0, 0, 0, 0), 105, 1, 1.83),
    12: ((.45, .66, .86, 1.07), (-77, -24, 30, 83), 55, 1, 1.68),
    18: ((.62, .90, 1.18), (-59, 0, 59), 63, 1, 1.79),
    19: ((.73,), (0,), 119, 7, 1.55),
    21: ((.58, .75, .92, 1.09, 1.26), (-71, -35, 0, 35, 71), 63, 1, 2.08),
    22: ((.70, 1.11), (0, 0), 117, 3, 1.93),
}


def render(stage, spell_id, *, u=.64, reduced=False, facing=1):
    surface = pg.Surface((480, 270), pg.SRCALPHA)
    if stage == 'charge':
        wind_fx.charge(surface, 240, 180, facing, u, spell_id)
    elif stage == 'travel':
        origin, target = ((110, 260) if facing > 0 else (369, 219))
        wind_fx.travel(surface, origin, target, facing, u, spell_id, 0, 2)
    elif stage == 'impact':
        wind_fx.impact(surface, 240, facing, .07, 2, spell_id, reduced)
    elif stage == 'seal':
        wind_fx.seal(surface, 240, 165, spell_id, .64, .85, .7)
    else:
        raise AssertionError(stage)
    return surface


def silhouette(surface):
    return pg.mask.from_surface(surface, 1)


def similarity(left, right):
    shared = left.overlap_area(right, (0, 0))
    union = left.count()+right.count()-shared
    return shared/max(1, union)


def horizontal_center(mask):
    outline = mask.outline()
    return sum(point[0] for point in outline)/max(1, len(outline))


class WindVfxDistinctTests(unittest.TestCase):
    def test_campaign_slots_keep_authored_clocks_and_material_routes(self):
        for spell_id in WIND_IDS:
            key = f'WIND_{spell_id:02}'
            with self.subTest(key=key):
                spell = room_book.SPELLS[key]
                self.assertEqual((spell.beats, spell.offsets, spell.radius,
                                  spell.power, spell.duration), EXPECTED_CLOCKS[spell_id])
                module, slot = spell_fx.BY_KEY[key]
                self.assertIs(module, wind_fx)
                self.assertEqual(slot, spell_id)

    def test_named_moves_have_distinct_monochrome_silhouettes(self):
        # Alpha masks ensure that palette changes alone cannot distinguish spells.
        for stage in ('charge', 'travel', 'impact'):
            masks = {spell_id: silhouette(render(stage, spell_id)) for spell_id in WIND_IDS}
            for spell_id, mask in masks.items():
                self.assertGreater(mask.count(), 100, (stage, spell_id))
            for index, left_id in enumerate(WIND_IDS):
                for right_id in WIND_IDS[index+1:]:
                    with self.subTest(stage=stage, left=left_id, right=right_id):
                        self.assertLess(similarity(masks[left_id], masks[right_id]), .90)

    def test_signature_seals_match_the_leaf_vortex_and_grove_names(self):
        ids = (1, 10, 21)
        masks = {spell_id: silhouette(render('seal', spell_id)) for spell_id in ids}
        for spell_id, mask in masks.items():
            self.assertGreater(mask.count(), 400, spell_id)
        for index, left_id in enumerate(ids):
            for right_id in ids[index+1:]:
                self.assertLess(similarity(masks[left_id], masks[right_id]), .90,
                                (left_id, right_id))

    def test_travel_advances_and_renders_in_both_directions(self):
        for spell_id in WIND_IDS:
            for facing in (-1, 1):
                with self.subTest(spell_id=spell_id, facing=facing):
                    early = silhouette(render('travel', spell_id, u=.28, facing=facing))
                    late = silhouette(render('travel', spell_id, u=.78, facing=facing))
                    self.assertGreater(early.count(), 100)
                    self.assertGreater(late.count(), 100)
                    self.assertLess(similarity(early, late), .97)
                    movement = horizontal_center(late)-horizontal_center(early)
                    self.assertGreater(facing*movement, 25, movement)

    def test_reduced_impacts_preserve_the_main_shape_and_reduce_detail(self):
        for spell_id in WIND_IDS:
            with self.subTest(spell_id=spell_id):
                full = silhouette(render('impact', spell_id, reduced=False))
                reduced = silhouette(render('impact', spell_id, reduced=True))
                self.assertGreater(reduced.count(), 100)
                self.assertLess(reduced.count(), full.count())

    def test_room_renderer_reaches_campaign_signature_seals(self):
        for spell_id in (1, 10, 21):
            key = f'WIND_{spell_id:02}'
            spell = room_book.SPELLS[key]
            for facing in (-1, 1):
                with self.subTest(key=key, facing=facing):
                    surface = pg.Surface((480, 270), pg.SRCALPHA)
                    room_vfx.draw(surface, key, 240, 204,
                                  spell.beats[0]+.12, facing, confirmed=False)
                    self.assertGreater(silhouette(surface).count(), 500)


if __name__ == '__main__':
    unittest.main()
