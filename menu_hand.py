"""Menu controls for mirrored, normalized wrist samples. No camera required."""
from collections import deque
from math import ceil, hypot, pi, tau


class MenuHand:
    POINT = .24
    RELEASE = .12
    BACK = 1.
    CONFIRM = 3.
    GAP = .25
    COOLDOWN = .28
    SWIPE = .145
    RETURN = .055

    def __init__(self):
        self.history = deque()
        self.reset()

    def reset(self, held=None):
        self.owner = self.last = self.raw = self.waiting = None
        self.held = held
        self.since = self.ready_at = 0.
        self.deadline = None
        self.history.clear()

    def _info(self, now, story, action=None, progress=0.):
        remains = max(0., self.deadline-now) if self.deadline else 0.
        if self.owner is None:
            prompt = 'Đưa tay vào khung hình'
        elif self.raw == 'open' and not story and self.held != 'open':
            prompt = 'Giữ tay xòe 1 giây để quay lại'
        elif self.waiting:
            prompt = 'Đưa tay về giữa'
        elif self.held:
            prompt = 'Hạ ngón tay' if self.held == 'one' else 'Nắm tay để tiếp tục'
        elif story:
            prompt = 'Giơ ngón trỏ để lật trang'
        elif remains:
            prompt = 'Giơ trỏ lần nữa để xác nhận'
        else:
            prompt = 'Lướt để đổi · Giơ trỏ để chọn · Xòe để về'
        if remains and self.raw != 'open':
            prompt += f'  {ceil(remains)}s'
        return {'hand': self.owner is not None, 'action': action, 'prompt': prompt,
                'progress': min(1., max(0., progress)), 'pending': bool(remains),
                'remaining': remains, 'gesture': self.raw}

    def _swipe(self, wrist, now):
        if self.waiting:
            # A full return to the departure point never counts as a second swipe.
            start_x, direction = self.waiting
            if (wrist[0]-start_x)*direction <= self.RETURN:
                self.waiting = None
                self.ready_at = max(self.ready_at, now + .14)
            return None
        # A swipe can cancel a selection even during the point cooldown.
        # Otherwise only the return stroke might be seen and reverse direction.
        if now < self.ready_at and not self.deadline:
            return None
        self.history.append((now, wrist))
        while self.history and now-self.history[0][0] > .44:
            self.history.popleft()
        if len(self.history) < 3:
            return None
        start, (x, y) = self.history[0]
        dx, dy = wrist[0]-x, wrist[1]-y
        if now-start >= .07 and abs(dx) >= self.SWIPE and abs(dx) > 2*abs(dy):
            self.waiting = (x, 1 if dx > 0 else -1)
            self.history.clear()
            self.deadline = None
            self.ready_at = now + self.COOLDOWN
            return 'menu_right' if dx > 0 else 'menu_left'
        return None

    def update(self, hands, now, story=False):
        """Consume (wrist x, wrist y, pose) tuples from either hand, once per frame."""
        if self.last is not None and not 0 <= now-self.last <= self.GAP:
            self.reset(self.held)
        if self.deadline and now >= self.deadline:
            self.deadline = None
        if self.owner:
            x, y = self.owner
            # Keep one hand in charge even when detector order changes.
            hands = [h for h in hands if hypot(h[0]-x, h[1]-y) < .23]
            hands = sorted(hands, key=lambda h: hypot(h[0]-x, h[1]-y))
        else:
            hands = sorted(hands, key=lambda h: (h[2] != 'fist', h[0]))
        if not hands:
            # Losing the hand cannot substitute for lowering the index finger.
            self.raw = None
            self.history.clear()
            data = self._info(now, story)
            data.update(hand=False, prompt='Đưa tay vào khung hình')
            return data
        x, y, pose = hands[0]
        self.owner = (x, y)
        self.last = now
        if pose != self.raw:
            self.raw, self.since = pose, now
        held_for = now-self.since
        if pose == 'fist' and held_for >= self.RELEASE:
            self.held = None
        if not story:
            movement = self._swipe(self.owner, now)
            if movement or (self.waiting and pose != 'open'):
                if pose != 'fist':
                    self.since = now
                return self._info(now, story, movement)
        if self.held and (pose != 'open' or self.held == 'open'):
            return self._info(now, story)
        if now < self.ready_at:
            return self._info(now, story)
        action, progress = None, 0.
        if pose == 'one':
            progress = held_for / self.POINT
            if progress >= 1.:
                if story:
                    action = 'story_next'
                elif self.deadline:
                    action, self.deadline = 'menu_confirm', None
                else:
                    action, self.deadline = 'menu_select', now+self.CONFIRM
        elif pose == 'open' and not story:
            progress = held_for / self.BACK
            if progress >= 1.:
                action, self.deadline, self.waiting = 'menu_back', None, None
        if action:
            self.ready_at = now + self.COOLDOWN
            self.held = pose
            self.history.clear()
            if action == 'menu_select':
                self.history.append((now, self.owner))
        return self._info(now, story, action, progress)


def draw(surface, info, draw_text, font, y=258):
    """Draw the active menu hint in the game's 480 × 270 coordinate system."""
    if not info:
        return
    import pygame as pg
    color = (246, 194, 93) if info['pending'] else (107, 228, 200)
    if not info['hand']:
        color = (172, 180, 205)
    pg.draw.rect(surface, (10, 18, 34), (121, y-10, 238, 20), border_radius=6)
    pg.draw.rect(surface, (56, 76, 98), (121, y-10, 238, 20), 1, border_radius=6)
    pg.draw.circle(surface, (56, 76, 98), (135, y), 6, 2)
    if info['progress'] > 0:
        pg.draw.arc(surface, color, (129, y-6, 13, 13), pi/2-tau*info['progress'], pi/2, 2)
    pg.draw.circle(surface, color, (135, y), 2)
    draw_text(surface, info['prompt'], 249, y, color, font, True)
