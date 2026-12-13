"""Exercise the delivered sprite sheets through the training renderer without a save."""
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pygame
import room_book
import room_vfx


PACK = tuple(f'{school}_{slot:02}' for school in room_book.SCHOOLS
             for slot in (*range(1, 8), 9, *range(19, 28)))


class VfxPackTests(unittest.TestCase):
    def test_sheets_keep_pixel_order_and_contact_anchor(self):
        self.assertEqual(len(PACK), 136)
        for key in PACK:
            with self.subTest(key=key):
                data = room_vfx.frames(key)
                self.assertIsNotNone(data)
                frames, center, floor = data
                self.assertEqual(len(frames), 8)
                image = pygame.image.load(str(ROOT / 'assets/vfx/elemental' / f'{key}.png'))
                for n, cell in enumerate(frames):
                    self.assertEqual(cell.get_width(), cell.get_height())
                    tile = image.subsurface((96*(n%4), 96*(n//4), 96, 96))
                    crisp = pygame.transform.scale(tile, cell.get_size())
                    self.assertTrue(pygame.image.tobytes(cell, 'RGBA') ==
                                    pygame.image.tobytes(crisp, 'RGBA'), (key, n))
                rect = frames[4].get_bounding_rect()
                self.assertAlmostEqual(center, rect.centerx, delta=1)
                self.assertAlmostEqual(floor, rect.bottom, delta=1)

    def test_every_hit_moves_and_mirrors_with_the_cast_without_fallback(self):
        # Compare translated, reflected pixels, including the warning and impact.
        right = pygame.Surface((480, 270), pygame.SRCALPHA)
        left = right.copy()
        for module in (room_vfx.room_quick, room_vfx.room_ultimates):
            self.enterContext(patch.object(module, 'draw', side_effect=AssertionError('fallback')))
        for key in PACK:
            spell = room_book.SPELLS[key]
            for beat, offset in zip(spell.beats, spell.offsets, strict=True):
                with self.subTest(key=key, beat=beat):
                    frame, dx, elapsed = room_vfx.pose(spell, beat)
                    self.assertIn(frame, (2, 3, 4))
                    self.assertEqual((dx, elapsed), (offset, 0))
                    for surface, x, y, facing in ((right, 212, 205, 1), (left, 264, 221, -1)):
                        surface.fill((0, 0, 0, 0))
                        room_vfx.draw(surface, key, x, y, beat, facing)
                        self.assertGreater(surface.get_at((x + facing*offset, y-12)).a, 0)
                    a = right.subsurface((12, 1, 401, 244))
                    b = left.subsurface((64, 17, 401, 244))
                    mirrored = pygame.transform.flip(a, True, False)
                    self.assertTrue(pygame.image.tobytes(mirrored, 'RGBA') ==
                                    pygame.image.tobytes(b, 'RGBA'))

    def test_outside_lifetime_leaves_no_pixels(self):
        surface = pygame.Surface((480, 270), pygame.SRCALPHA)
        for key in PACK:
            duration = room_book.SPELLS[key].duration
            for age in (-.01, duration, duration + .05):
                room_vfx.draw(surface, key, 240, 200, age, 1)
                self.assertFalse(surface.get_bounding_rect(), (key, age))


if __name__ == '__main__':
    unittest.main()
