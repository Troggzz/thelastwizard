"""Menu controls for mirrored, normalized wrist samples. No camera required."""
from collections import deque
from math import ceil, hypot, pi, tau


class MenuHand:
    COMMAND = .55
    DEFAULTS = {'one':'one', 'open':'open', 'fist':'fist', 'pinky':'back'}
    LABELS = {'one':'Trỏ', 'open':'Xòe', 'fist':'Nắm', 'two':'2 ngón', 'three':'3 ngón',
              'four':'4 ngón', 'thumb':'Ngón cái', 'rock':'Trỏ + út', 'pinky':'Ngón út', 'ok':'OK'}
    COMMAND_LABELS = {'cmd_settings':'Cài đặt', 'cmd_try':'Thử chiêu', 'cmd_save':'Lưu',
                      'cmd_quit':'Thoát', 'cmd_alt':'Tùy chọn'}
    POINT = .24
    RELEASE = .12
    BACK = .7
    CONFIRM = 3.
    GAP = .25
    COOLDOWN = .28
    SWIPE = .145
    RETURN = .055

    def __init__(self):
        self.history = deque()
        self.poses = self.DEFAULTS.copy()
        self.reset()

    @staticmethod
    def _normalize(pose):
        return 'one' if pose == 'gun' else pose

    def carry_pose(self):
        """Return a physical pose so a context change cannot fire a held action."""
        if self.poses.get(self.raw) not in (None, 'fist'):
            return self.raw
        return self.held

    def set_poses(self, mapping):
        """Install a complete physical-to-menu map, keeping identical updates inert."""
        poses = {self._normalize(k): v for k, v in mapping.items()}
        if poses != self.poses:
            # The new layout may turn the current rest pose into a command.
            held = self.raw if poses.get(self.raw) not in (None, 'fist') else self.carry_pose()
            self.reset(held)
            self.poses = poses

    def _label(self, action):
        return next((self.LABELS.get(p, p) for p, role in self.poses.items() if role == action), '—')

    def reset(self, held=None):
        self.owner = self.last = self.raw = self.waiting = None
        self.held = self._normalize(held)
        self.since = self.ready_at = 0.
        self.deadline = None
        self.history.clear()

    def _info(self, now, story, action=None, progress=0.):
        remains = max(0., self.deadline-now) if self.deadline else 0.
        role = self.poses.get(self.raw, '')
        point = self._label('one')
        back = self._label('back') if 'back' in self.poses.values() else self._label('open')
        if self.owner is None:
            prompt = 'Đưa tay trái vào khung hình'
        elif role == 'back' and not story and self.held != self.raw and (not self.held or self.poses.get(self.held) == 'one'):
            prompt = f'Giữ {back.lower()} {self.BACK:g} giây để quay lại'
        elif self.waiting:
            prompt = 'Đưa tay về giữa'
        elif self.held:
            prompt = f'{self._label("fist")} để tiếp tục'
        elif story:
            prompt = f'{point} để lật trang'
        elif remains:
            prompt = f'{point} lần nữa để xác nhận'
        elif role.startswith('cmd_'):
            prompt = f'Giữ {self._label(role).lower()} · {self.COMMAND_LABELS.get(role, "Lệnh phụ")}'
        else:
            prompt = f'Lướt đổi · {point} chọn · {back} về'
        if remains and role != 'back':
            prompt += f'  {ceil(remains)}s'
        return {'hand': self.owner is not None, 'action': action, 'prompt': prompt,
                'progress': min(1., max(0., progress)), 'pending': bool(remains),
                'remaining': remains, 'gesture': self.raw}

    def _swipe(self, wrist, now, vertical=False):
        if self.waiting:
            # A full return to the departure point never counts as a second swipe.
            axis, start_pos, direction = self.waiting
            if (wrist[axis]-start_pos)*direction <= self.RETURN:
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
        if now-start >= .07:
            if abs(dx) >= self.SWIPE and abs(dx) > 2*abs(dy):
                self.waiting = (0, x, 1 if dx > 0 else -1)
                self.history.clear()
                self.deadline = None
                self.ready_at = now + self.COOLDOWN
                return 'menu_right' if dx > 0 else 'menu_left'
            if vertical and abs(dy) >= self.SWIPE and abs(dy) > 2*abs(dx):
                self.waiting = (1, y, 1 if dy > 0 else -1)
                self.history.clear()
                self.deadline = None
                self.ready_at = now + self.COOLDOWN
                return 'menu_down' if dy > 0 else 'menu_up'
        return None

    def update(self, hands, now, story=False, *, vertical=False):
        """Consume (wrist x, wrist y, pose) tuples from left hand, once per frame."""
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
            hands = sorted(hands, key=lambda h: (self.poses.get(self._normalize(h[2])) != 'fist', h[0]))
        if not hands:
            # Losing the hand cancels a pending selection and cannot release held index.
            self.raw = None
            self.deadline = None
            self.history.clear()
            data = self._info(now, story)
            data.update(hand=False, prompt='Đưa tay trái vào khung hình')
            return data
        x, y, raw = hands[0]
        raw = self._normalize(raw)
        pose = self.poses.get(raw, '')
        self.owner = (x, y)
        self.last = now
        if raw != self.raw:
            self.raw, self.since = raw, now
        held_for = now-self.since
        if pose == 'fist' and held_for >= self.RELEASE:
            self.held = None
        if not story:
            # Recentring after a shortcut is not a menu swipe. A pending
            # selection can still be cancelled, and a swipe can still return.
            if (self.held and not self.deadline and not self.waiting) or pose == 'back':
                self.history.clear()
                movement = None
            else:
                movement = self._swipe(self.owner, now, vertical=vertical)
            # A shortcut attempted while confirming or swiping must not become
            # a delayed command after timeout or when the wrist returns.
            if pose.startswith('cmd_') and (movement or self.waiting or self.deadline):
                self.held = raw
            if movement or (self.waiting and pose != 'back'):
                if pose != 'fist':
                    self.since = now
                return self._info(now, story, movement)
        if self.held and not (pose == 'back' and self.poses.get(self.held) == 'one'):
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
        elif pose == 'back' and not story:
            progress = held_for / self.BACK
            if progress >= 1.:
                action, self.deadline, self.waiting = 'menu_back', None, None
        elif pose.startswith('cmd_') and not story:
            progress = held_for / self.COMMAND
            if progress >= 1.:
                action = pose
        if action:
            self.ready_at = now + self.COOLDOWN
            self.held = raw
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
