"""Debounce page inputs on the game clock, independently from autoplay."""
import pygame as pg


class Pages:
    GAP = .32
    HOLD = 1.

    def __init__(self):
        self.reset()

    def reset(self):
        self.down = set()
        self.cooldown = self.held = 0.

    def blur(self):
        self.down.clear()
        self.held = 0.

    def release(self, key):
        self.down.discard(key)
        if key == pg.K_ESCAPE:
            self.held = 0.

    def key(self, g, key):
        if key in self.down:
            return False
        self.down.add(key)
        if key == pg.K_ESCAPE:
            return False
        return self.click(g)

    def click(self, g):
        if self.cooldown > 0 or pg.K_ESCAPE in self.down:
            return False
        self.cooldown = self.GAP
        if g.state == 'ending':
            import ending
            current = int((g.ending_time + 1e-9) / ending.SCENE)
            g.ending_time = min(ending.DURATION, (current + 1) * ending.SCENE)
            return g.ending_time >= ending.DURATION
        if g.area_index:
            import chapter_story
            g.character_intro = chapter_story.next_scene(g.character_intro)
        else:
            import prologue
            g.character_intro = max(0., int((g.character_intro - 1e-9) / prologue.SCENE) * prologue.SCENE)
        return g.character_intro == 0.

    def tick(self, g, dt):
        self.cooldown = max(0., self.cooldown - dt)
        if pg.K_ESCAPE not in self.down:
            return False
        self.held = min(self.HOLD, self.held + dt)
        if self.held < self.HOLD - 1e-9:
            return False
        if g.state == 'ending':
            import ending
            g.ending_time = ending.DURATION
        else:
            g.character_intro = 0.
        self.blur()
        return True


def hint(s, text, small, pages=None):
    fraction = pages.held / pages.HOLD if pages else 0.
    if fraction:
        text(s, 'Giữ Esc để bỏ qua', 247, 251, (255,225,149), small, True)
        s.fill((63,64,94), (313,249,142,4))
        s.fill((255,211,115), (313,249,round(142 * fraction),4))
    else:
        text(s, 'Phím / nhấp / giơ trỏ   ·   Tiếp      Giữ Esc 1 giây   ·   Bỏ qua',
             305, 251, (222,217,208), small, True)
