"""Cần điều khiển cổ tay; bộ xử lý thuần để thử không cần webcam."""
import math

class HandNavigation:
    STEER_HOLD = .12
    DEADZONE = .045
    DASH_EDGE = .16
    DASH_RELEASE = .12
    DASH_HOLD = .18
    EDGE_EPS = 1e-8
    HOLD_TIME = .7
    RELEASE_TIME = .08
    SHOP_ACTIONS = {'one': 'buy_1', 'two': 'buy_2', 'three': 'buy_3',
                    'four': 'buy_4', 'thumb': 'close_shop', 'rock': 'close_shop'}

    def __init__(self):
        self.shop = False
        self.reset()

    def reset(self):
        self.needs_release = self.shop
        self.open_since = None
        self.raw = None
        self.since = 0.0
        self.fired = False
        self._release_stick()

    def _release_stick(self):
        self.center = None
        self.jump_ready = True
        self.dash_side = 0
        self.dash_since = None
        self.dash_last = None
        self.dash_locked = False

    def set_shop(self, active):
        if self.shop != active:
            self.shop = active
            self.reset()

    def _dash(self, dx, dy, now, result):
        if abs(dx) < self.DASH_RELEASE - self.DASH_EDGE*self.EDGE_EPS:
            self.dash_locked = False
        if self.dash_last is None or not 0 <= now - self.dash_last <= .25:
            self.dash_since = None
        self.dash_last = now
        if (self.dash_locked or abs(dx) < self.DASH_EDGE*(1-self.EDGE_EPS)
                or abs(dy) > abs(dx)*.5 + 1e-12 or result['action']):
            self.dash_since = None
            return
        side = 1 if dx > 0 else -1
        if self.dash_since is None or side != self.dash_side:
            self.dash_since, self.dash_side = now, side
        result['dash_progress'] = min(1., (now - self.dash_since) / self.DASH_HOLD)
        if now - self.dash_since >= self.DASH_HOLD - 1e-9:
            self.dash_locked = True
            result['dash_progress'] = 1.
            result['action'] = 'dash_right' if side > 0 else 'dash_left'

    def update(self, wrist, gesture, now, *, aspect=1.0):
        """Controller maps its driving fist to 'open'. Aspect is camera width / height."""
        result = {'move': 0.0, 'action': None, 'progress': 0.0, 'center': None,
                  'stick_y': 0.0,
                  'pending': None, 'needs_release': self.needs_release,
                  'dash_progress': 0.0, 'dash_locked': False}
        if (wrist is None or not all(map(math.isfinite, wrist))
                or not math.isfinite(aspect) or aspect <= 0):
            self.reset()
            result['needs_release'] = self.needs_release
            return result
        if self.shop or gesture != 'open':
            self._release_stick()
        if gesture != self.raw:
            self.raw, self.since, self.fired = gesture, now, False
        if self.shop:
            action = self.SHOP_ACTIONS.get(gesture)
            # Mỗi lần mua cần một lần xòe tay rõ ràng. Mất dấu hay đếm
            # lệch một khung không được coi là người chơi đã thả tay.
            if self.needs_release:
                if self.open_since is not None and now - self.open_since >= self.RELEASE_TIME:
                    self.needs_release = result['needs_release'] = False
                if gesture != 'open':
                    self.open_since = None
                elif self.open_since is None:
                    self.open_since = now
                if self.needs_release and action != 'close_shop':
                    return result
        else:
            action = 'interact' if gesture == 'one' else None
        if action:
            if not self.fired:
                result['pending'] = action
                result['progress'] = min(1.0, (now-self.since)/self.HOLD_TIME)
            if not self.fired and now >= self.since + self.HOLD_TIME:
                result['action'] = action
                self.fired = True
                if action.startswith('buy_'):
                    self.open_since = None
                    self.needs_release = result['needs_release'] = True
            return result
        if self.shop or gesture != 'open':
            return result
        if self.center is None:
            self.center = tuple(wrist)
        dx, dy = wrist[0]-self.center[0], wrist[1]-self.center[1]
        result['center'] = self.center
        # Both axes use width units for the HUD and the dash angle. Jump
        # thresholds remain fractions of camera height to preserve their feel.
        vertical = dy / aspect
        if now - self.since >= self.STEER_HOLD - 1e-9:
            for field, distance in (('move', dx), ('stick_y', vertical)):
                if abs(distance) > self.DEADZONE:
                    power = (abs(distance)-self.DEADZONE)/(self.DASH_EDGE-self.DEADZONE)
                    result[field] = math.copysign(1. if power >= 1-self.EDGE_EPS else power, distance)
        if dy < -.14 and self.jump_ready:
            result['action'] = 'jump'
            self.jump_ready = False
        elif dy > -.06:
            self.jump_ready = True
        self._dash(dx, vertical, now, result)
        result['dash_locked'] = self.dash_locked
        return result
