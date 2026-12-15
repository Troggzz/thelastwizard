import os
import unittest
from unittest.mock import patch

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame as pg
from control_view import _font
from quick_view import BACK, NEXT, PAGE, PREV, QuickView, _row


class QuickViewTests(unittest.TestCase):
    def setUp(self):
        self.items = [(pg.K_ESCAPE, 'Tạm dừng', 'P')]
        self.items += [(pg.K_a+i, f'Lệnh {i+2}', f'F{i+1}') for i in range(24)]
        self.view = QuickView(self.items)

    def test_cancel_is_distinct_from_selecting_escape(self):
        self.assertEqual(self.view.key(pg.K_RETURN), pg.K_ESCAPE)
        self.assertEqual(self.view.click(_row(0).center), pg.K_ESCAPE)
        self.assertEqual(self.view.key(pg.K_ESCAPE), -1)
        self.assertEqual(self.view.click(BACK.center), -1)
        self.assertIsNone(self.view.key(pg.K_p))

    def test_swipe_keys_are_cyclic_across_all_pages(self):
        for move in (pg.K_RIGHT, pg.K_DOWN):
            for code, _, _ in self.items:
                self.assertEqual(self.view.key(pg.K_RETURN), code)
                self.assertIsNone(self.view.key(move))
        for move in (pg.K_LEFT, pg.K_UP):
            for code, _, _ in reversed(self.items):
                self.assertIsNone(self.view.key(move))
                self.assertEqual(self.view.key(pg.K_RETURN), code)

    def test_click_page_and_partial_page(self):
        self.assertIsNone(self.view.click(PREV.center))
        self.assertEqual(self.view.click(_row(3).center), self.items[-1][0])
        self.assertIsNone(self.view.click(_row(4).center))
        self.assertIsNone(self.view.click((236, 255)))
        self.assertIsNone(self.view.click(NEXT.center))
        self.assertEqual(self.view.click(_row(1).center), pg.K_a)
        self.assertIsNone(self.view.click(NEXT.center))
        self.assertEqual(self.view.key(pg.K_RETURN), self.items[PAGE][0])

    def test_single_page_ignores_hidden_page_buttons(self):
        view = QuickView(self.items[:5])
        view.key(pg.K_UP)
        view.click(NEXT.center)
        self.assertEqual(view.key(pg.K_RETURN), self.items[4][0])

    def test_render_bound_keys_and_reserve_hand_prompt(self):
        import main as m
        game = object.__new__(m.Game)
        with patch.object(m, 'TEXT_QUEUE', []), patch.object(m, 'CANVAS', pg.Surface((480,270))):
            self.view.draw(game)
            labels = [row[0] for row in m.TEXT_QUEUE]
            self.assertIn('LỆNH NHANH', labels)
            self.assertIn('P', labels)
            self.assertIn('1 / 4', labels)
            self.assertNotIn('Lệnh 8', labels)
            for text, x, y, _, height, center, _ in m.TEXT_QUEUE:
                w, h = _font(height).size(text)
                left = x - w/8 if center else x
                self.assertGreaterEqual(left, 63, text)
                self.assertLessEqual(left+w/4, 417, text)
                self.assertLessEqual(y+h/(8 if center else 4), 248, text)
