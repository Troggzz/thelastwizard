"""Secondary actions, accessible through the same navigation as other menus."""
import sys

import pygame as pg

from control_view import EDGE, GOLD, INK, MINT, MUTED, PANEL, WHITE, _fit


PAGE = 7
BACK = pg.Rect(331, 14, 75, 19)
PREV = pg.Rect(290, 215, 30, 20)
NEXT = pg.Rect(376, 215, 30, 20)


def _row(i):
    return pg.Rect(74, 41 + 24*i, 332, 22)


class QuickView:
    def __init__(self, items):
        self.items = tuple(items)
        self.index = 0
        self.pages = max(1, (len(self.items) + PAGE - 1) // PAGE)

    def _visible(self):
        start = self.index // PAGE * PAGE
        for i, item in enumerate(self.items[start:start+PAGE]):
            yield start+i, _row(i), item

    def key(self, key):
        # Closing is distinct from selecting an action bound to Escape.
        if key == pg.K_ESCAPE:
            return -1
        if not self.items:
            return
        if key in (pg.K_RETURN, pg.K_KP_ENTER):
            return self.items[self.index][0]
        if key in (pg.K_LEFT, pg.K_UP):
            self.index = (self.index - 1) % len(self.items)
        elif key in (pg.K_RIGHT, pg.K_DOWN):
            self.index = (self.index + 1) % len(self.items)

    def click(self, pos):
        if BACK.collidepoint(pos):
            return -1
        if self.pages > 1:
            for button, delta in ((PREV, -1), (NEXT, 1)):
                if button.collidepoint(pos):
                    self.index = ((self.index // PAGE + delta) % self.pages) * PAGE
                    return
        for index, rect, item in self._visible():
            if rect.collidepoint(pos):
                self.index = index
                return item[0]

    def draw(self, game):
        ui = sys.modules[type(game).__module__]
        s = ui.CANVAS

        def label(value, x, y, color=WHITE, font=ui.FONT_TINY, center=True):
            ui.draw_text(s, value, x, y, color, font, center, False)

        def button(rect, value):
            pg.draw.rect(s, PANEL, rect, border_radius=4)
            pg.draw.rect(s, EDGE, rect, 1, border_radius=4)
            label(value, *rect.center)

        s.fill(INK)
        ui.panel(s, pg.Rect(63, 5, 354, 238), (17, 23, 43), EDGE)
        pg.draw.polygon(s, GOLD, [(84, 15), (90, 24), (84, 33), (78, 24)], 1)
        pg.draw.circle(s, GOLD, (84, 24), 2)
        label('LỆNH NHANH', 99, 14, GOLD, ui.FONT_MED, False)
        button(BACK, 'Esc   Đóng')
        for index, rect, (_, name, key) in self._visible():
            active = index == self.index
            bg = (30, 68, 80) if active else PANEL
            pg.draw.rect(s, bg, rect, border_radius=3)
            if active:
                pg.draw.rect(s, MINT, rect, 1, border_radius=3)
                s.fill(MINT, (rect.x, rect.y+4, 3, 14))
            label(f'{index+1:02}', 92, rect.centery, MINT if active else MUTED)
            label(_fit(name, 202, ui.FONT_SMALL.get_height()), 109, rect.y+3,
                  WHITE if active else MUTED, ui.FONT_SMALL, False)
            cap = pg.Rect(318, rect.y+3, 82, 16)
            pg.draw.rect(s, MINT if active else INK, cap, border_radius=3)
            label(_fit(key or '—', 76, ui.FONT_TINY.get_height()), *cap.center,
                  INK if active else WHITE)
        label('Lướt hoặc nhấn ← → để chọn   ·   Enter để dùng', 179, 225, MUTED)
        if self.pages > 1:
            button(PREV, '←')
            button(NEXT, '→')
        label(f'{self.index//PAGE+1} / {self.pages}', 348, 225, GOLD)
