import unittest
from types import SimpleNamespace

import pygame as pg

import chapter_story
import element_view as view
import ending
import prologue
from story_pages import Pages


class PageTests(unittest.TestCase):
    def setUp(self):
        self.g = SimpleNamespace(state='play', area_index=0, character_intro=prologue.DURATION)
        self.pages = Pages()

    def test_held_key_and_mixed_input_advance_only_once(self):
        g, p = self.g, self.pages
        self.assertFalse(p.key(g, pg.K_a))
        self.assertFalse(p.click(g))
        self.assertFalse(p.key(g, pg.K_b))
        p.tick(g, .5)
        self.assertFalse(p.key(g, pg.K_a))
        self.assertAlmostEqual(g.character_intro, prologue.DURATION - prologue.SCENE)
        p.release(pg.K_a)
        p.key(g, pg.K_a)
        self.assertAlmostEqual(g.character_intro, prologue.DURATION - 2 * prologue.SCENE)

    def test_esc_must_be_continuous(self):
        g, p = self.g, self.pages
        for cancel in (lambda: p.release(pg.K_ESCAPE), p.blur):
            p.key(g, pg.K_ESCAPE)
            self.assertFalse(p.tick(g, .95))
            self.assertFalse(p.click(g))
            cancel()
            self.assertFalse(p.tick(g, .1))
        self.assertEqual(g.character_intro, prologue.DURATION)
        p.key(g, pg.K_ESCAPE)
        self.assertFalse(p.tick(g, .99))
        self.assertTrue(p.tick(g, .01))
        self.assertEqual(g.character_intro, 0.)

    def test_every_story_reaches_last_page_before_exit(self):
        for area, timeline in enumerate((prologue, chapter_story, chapter_story, chapter_story, ending)):
            g, p = self.g, self.pages
            p.reset()
            g.state = 'ending' if timeline is ending else 'play'
            g.area_index = area
            g.character_intro, g.ending_time = timeline.DURATION, 0.
            count = round(timeline.DURATION / timeline.SCENE)
            for step in range(count):
                self.assertEqual(p.click(g), step == count - 1, (area, step))
                p.tick(g, .4)


class ChoiceTests(unittest.TestCase):
    def test_wrap_motion_and_controls(self):
        g = SimpleNamespace(element_index=0, time=0.)
        self.assertEqual(view.click(g, view.PREV.center), 'move')
        self.assertEqual(g.element_index, 7)
        initial = {i: box for i, box, _ in view.cards(g)}
        self.assertEqual(initial[0].centerx, 240)
        g.time += .3
        final = {i: box for i, box, _ in view.cards(g)}
        self.assertEqual(final[7].centerx, 240)
        self.assertGreater(final[7].width, initial[7].width)
        self.assertLess(final[7].centery, initial[7].centery)
        self.assertEqual(view.click(g, final[0].center), 'move')
        self.assertEqual(g.element_index, 0)
        for button, action in ((view.TRY, 'try'), (view.BACK, 'back'), (view.CONFIRM, 'confirm')):
            self.assertEqual(view.click(g, button.center), action)
