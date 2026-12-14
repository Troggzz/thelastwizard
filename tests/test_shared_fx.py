"""Render both shared slots through the same entry points as a campaign."""
import os
import random
from types import SimpleNamespace
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame as pg
from presentation import Presentation
import shared_fx
from soul_magic import Souls
from spell_specs import SWORD_HIT_TIMES, SPELL_DURATIONS


def canvas():
    return pg.Surface((481, 270), pg.SRCALPHA)


class SharedEffects(unittest.TestCase):
    def test_seal_appears_before_ally_at_the_original_world_position(self):
        a = SimpleNamespace(x=302, w=18, summon_x=324)
        g = SimpleNamespace(camera_x=84, fire=SimpleNamespace(reduced=True))
        souls = Souls(allies=[a], seal=.68)
        layer = canvas()
        souls.draw(g, layer)
        bounds = layer.get_bounding_rect()
        self.assertAlmostEqual(bounds.centerx, 240, delta=2)
        self.assertGreater(bounds.height, 80)
        self.assertEqual(souls.seal, .68)

    def test_soul_seal_rises_then_fades_and_scales_for_extra_allies(self):
        for reduced in (True, False):
            frames = []
            for t in (0, .09, .32, .9, 1):
                layer = canvas()
                shared_fx.summon(layer, 240, t, 0, reduced)
                frames.append(layer.get_bounding_rect())
            self.assertFalse(frames[0])
            self.assertFalse(frames[-1])
            self.assertLess(frames[2].top, frames[1].top)
            self.assertGreater(frames[2].width, frames[3].width)
            small = canvas()
            shared_fx.summon(small, 240, .32, 4, reduced)
            self.assertLess(small.get_bounding_rect().width, frames[2].width)

    def test_every_hit_uses_authoritative_time_and_finishes_on_target(self):
        for facing in (-1, 1):
            for reduced in (True, False):
                for i, beat in enumerate(SWORD_HIT_TIMES):
                    layer = canvas()
                    with patch.object(shared_fx, '_contact', wraps=shared_fx._contact) as contacts:
                        shared_fx.sword_rain(layer, 240, 200, beat, facing, reduced)
                    event = contacts.call_args.args
                    self.assertEqual(event[2:], (200, 0., i == 7, reduced))
                    self.assertLessEqual(abs(event[1]-240), 68)
                    if i == 7:
                        self.assertEqual(event[1], 240)
                    self.assertGreater(layer.get_at((event[1], 200)).a, 0)
                expired = canvas()
                shared_fx.sword_rain(expired, 240, 200, SPELL_DURATIONS['SWORDS'], facing, reduced)
                self.assertFalse(expired.get_bounding_rect())

    def test_full_and_reduced_sequences_keep_fan_and_game_state(self):
        p = Presentation.__new__(Presentation)
        p._sequence_layer = p._sequence_size = None
        p.sequences = [dict(key='SWORDS', age=.35, facing=1, x=320, y=200)]
        state = random.getstate()
        for reduced in (True, False):
            layer = canvas()
            p.draw_sequences(layer, 80, reduced)
            self.assertGreater(layer.get_bounding_rect().width, 210)
            self.assertGreater(pg.mask.from_surface(layer).count(), 2100)
            self.assertEqual(p.sequences[0]['age'], .35)
            shared_fx.summon(layer, 240, .38, 0, reduced)
            self.assertEqual(random.getstate(), state)
