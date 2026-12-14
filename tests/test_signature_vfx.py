"""Exercise the two elemental finishers through both combat rendering passes."""
import os
from types import SimpleNamespace
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
import pygame as pg

import fire_vfx
import room_book
import room_vfx
import training


NEW = tuple(f'{school}_{slot}' for school in room_book.SCHOOLS for slot in (28, 29))


def frame(key, t, facing=1, confirmed=True):
    layer = pg.Surface((401, 244), pg.SRCALPHA)
    room_vfx.draw(layer, key, 200, 204, t, facing, confirmed=confirmed)
    return layer


class SignatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if pg.display.get_surface() is None:
            pg.display.set_mode((1, 1))  # Legacy familiars call convert_alpha().
            cls.addClassCleanup(pg.display.quit)

    def test_names_and_routing(self):
        names = [training.NAMES[key].strip().casefold() for key in room_book.SPELLS]
        self.assertEqual(len(names), len(set(names)))
        for key in NEW:
            self.assertIn(key, room_book.SPELLS)
            self.assertTrue(fire_vfx.active(key), key)
            self.assertEqual(fire_vfx.spell_fx.weight(key), 2, key)

    def test_contact_and_mirroring_without_a_legacy_sprite(self):
        self.enterContext(patch.object(room_vfx, '_draw_sprite', side_effect=AssertionError('old sheet')))
        self.enterContext(patch.object(room_vfx.room_ultimates, 'draw', side_effect=AssertionError('old art')))
        for key in NEW:
            spec = room_book.SPELLS[key]
            for t, dx in zip(spec.beats, spec.offsets, strict=True):
                with self.subTest(key=key, time=t):
                    right, left = frame(key, t), frame(key, t, -1)
                    self.assertGreater(right.get_at((200+dx, 192)).a, 0)
                    self.assertGreater(left.get_at((200-dx, 192)).a, 0)
                    self.assertEqual(pg.image.tobytes(pg.transform.flip(right, True, False), 'RGBA'),
                                     pg.image.tobytes(left, 'RGBA'))
            self.assertFalse(frame(key, spec.duration).get_bounding_rect())

    def test_distinct_silhouettes_without_color_or_ground_markers(self):
        masks = {}
        for key, spell in room_book.SPELLS.items():
            # Exclude the shared ground warning and the contact spark. Match
            # first impact time in each animation, independent of cast speed.
            img = frame(key, spell.beats[0], confirmed=False)
            masks[key] = pg.mask.from_surface(img.subsurface((0, 0, 401, 189)), 64)
        for key in NEW:
            a = masks[key]
            self.assertGreater(a.count(), 300, key)
            for other, b in masks.items():
                if other == key:
                    continue
                shared = a.overlap_area(b, (0, 0))
                similarity = shared / (a.count() + b.count() - shared)
                self.assertLess(similarity, .90, (key, other, similarity))

    def test_charge_flight_impact_and_expiry(self):
        screen = pg.Surface((480, 270), pg.SRCALPHA)
        for key in NEW:
            spec = room_book.SPELLS[key]
            for d in (-1, 1):
                for reduced in (True, False):
                    with self.subTest(key=key, facing=d, reduced=reduced):
                        fx = fire_vfx.FireFX()
                        fx.reduced = reduced
                        seq = dict(key=key, fire_beats=spec.beats, fire_source=257-110*d,
                                   facing=d, x=257, age=.04, next_hit=0)
                        game = SimpleNamespace(fire=fx, camera_x=17, projectiles=[],
                                               spell_sequences=[seq], presentation=SimpleNamespace(elapsed=0, numbers=[]))
                        screen.fill((0, 0, 0, 0))
                        fire_vfx.launch(game, screen)
                        self.assertTrue(screen.get_bounding_rect())
                        for i, (beat, dx) in enumerate(zip(spec.beats, spec.offsets, strict=True)):
                            seq.update(age=beat-.03, next_hit=i)
                            fire_vfx.launch(game, screen)
                            fx.hit(game, key, 257+d*dx, d, 0, final=i+1 == len(spec.beats))
                            screen.fill((0, 0, 0, 0))
                            fx.tick(.09)
                            fx.draw(screen, game.camera_x)
                            self.assertTrue(screen.get_bounding_rect())
                        fx.tick(.8)
                        self.assertFalse(any(fx.pool))
