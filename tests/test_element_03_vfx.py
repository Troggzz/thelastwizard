import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame
import room_book
import room_vfx


class Element03Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def test_eight_03_silhouettes_are_distinct_without_color(self):
        masks = [{} for _ in range(3)]
        for school in room_book.SCHOOLS:
            key = f'{school}_03'
            spell = room_book.SPELLS[key]
            for index, beat in enumerate(spell.beats):
                frame = pygame.Surface((480, 270), pygame.SRCALPHA)
                room_vfx.draw(frame, key, 240, 200, beat, 1)
                # Pygame indexes alpha by (x, y). Omit the ground warning ring.
                mask = pygame.surfarray.array_alpha(frame)[80:400, 25:194] > 0
                self.assertGreater(mask.sum(), 45, (key, index))
                masks[index][key] = mask

        # Alpha-only masks are equivalent to the requested black-silhouette test.
        for index, silhouettes in enumerate(masks):
            for left, a in silhouettes.items():
                for right, b in silhouettes.items():
                    if left >= right:
                        continue
                    union = (a | b).sum()
                    difference = (a ^ b).sum() / max(1, union)
                    self.assertGreater(difference, .025, (left, right, index, difference))

    def test_03_hit_timing_and_range_inputs_are_unchanged(self):
        expected_offsets = (-35, 0, 35)
        for school, (_, _, _, clock, spread, _) in room_book.SCHOOLS.items():
            spell = room_book.SPELLS[f'{school}_03']
            expected_beats = tuple(round(t * clock, 2) for t in (.32, .50, .68))
            self.assertEqual(spell.beats, expected_beats, school)
            self.assertEqual(spell.offsets, tuple(round(x*spread) for x in expected_offsets), school)
            self.assertEqual(spell.radius, round(44*spread), school)
            self.assertEqual(spell.power, 1, school)
            self.assertEqual(spell.duration, round(expected_beats[-1] + .48, 2), school)

    def test_each_element_contact_marker_is_at_the_listed_hitpoint(self):
        for school in room_book.SCHOOLS:
            key = f'{school}_03'
            spell = room_book.SPELLS[key]
            for facing in (-1, 1):
                for beat, offset in zip(spell.beats, spell.offsets, strict=True):
                    frame = pygame.Surface((480, 270), pygame.SRCALPHA)
                    room_vfx.draw(frame, key, 240, 200, beat, facing)
                    x = 240 + facing * offset
                    self.assertGreater(frame.get_at((x, 188)).a, 0, (key, facing, beat))


if __name__ == '__main__':
    unittest.main()
