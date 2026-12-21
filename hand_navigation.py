"""Cần điều khiển cổ tay; bộ xử lý thuần để thử không cần webcam."""
import math

class HandNavigation:
    STEER_HOLD = .12
    DEADZONE = .045
    DASH_EDGE = .16
    DASH_RELEASE_RATIO = .75
    DASH_HOLD = .18
    DASH_COOLDOWN = .85
    PALM_RANGE = .22
    TRACK_GRACE = .16
    SMOOTH_TIME = .068
    EDGE_EPS = 1e-8
    HOLD_TIME = .7
    RELEASE_TIME = .08
    CENTER_DRIFT = .05
    SHOP_ACTIONS = {'one': 'buy_1', 'two': 'buy_2', 'three': 'buy_3',
                    'four': 'buy_4', 'thumb': 'close_shop', 'rock': 'close_shop'}

    def __init__(self):
        self.shop = False
        self.last_dash_at = -math.inf
        self.reset()

    def reset(self):
        self.needs_release = self.shop
        self.open_since = None
        self.raw = None
        self.since = 0.0
        self.fired = False
        self.hold_origin = None
        self._release_stick()

    def _release_stick(self):
        self.center = None
        self._vector = (0., 0.)
        self._sample_at = None
        self.jump_ready = True
        self.dash_side = 0
        self.dash_since = None
        self.dash_last = None
        self.dash_locked = False

    def suspend(self, now):
        """Stop immediately on tracking loss. Keep neutral and locks for short gaps."""
        if self.center is None or not 0 <= now - self._sample_at <= self.TRACK_GRACE:
            return None
        self._vector = (0., 0.)
        self.dash_since = None
        return dict(center=self.center, move=0., stick_y=0., action=None, pending=None,
                    progress=0., needs_release=False, dash_locked=self.dash_locked,
                    dash_progress=0.)

    def _smooth_vector(self, dx, dy, now):
        # Distances use the same unit on both axes. Keep the dash/jump thresholds
        # on the measured palm, independent of frame rate and visual smoothing.
        distance = math.hypot(dx, dy)
        if distance <= self.DEADZONE:
            return (0., 0.)
        power = min(1., (distance-self.DEADZONE)/(self.PALM_RANGE-self.DEADZONE))
        scale = power*power*(3-2*power) / distance
        alpha = 1 - math.exp(-max(0., now-self._sample_at) / self.SMOOTH_TIME)
        return tuple(prev + (axis*scale-prev)*alpha for prev, axis in zip(self._vector, (dx, dy)))

    def set_shop(self, active):
        if self.shop != active:
            self.shop = active
            self.reset()

    def _dash(self, dx, dy, now, result, *, edge):
        if abs(dx) < edge * (self.DASH_RELEASE_RATIO-self.EDGE_EPS):
            self.dash_locked = False
        if self.dash_last is None or not 0 <= now - self.dash_last <= .25:
            self.dash_since = None
        self.dash_last = now
        if (self.dash_locked or now - self.last_dash_at < self.DASH_COOLDOWN - 1e-9
                or abs(dx) < edge*(1-self.EDGE_EPS)
                or abs(dy) > abs(dx)*.5 + 1e-12 or result['action']):
            self.dash_since = None
            return
        side = 1 if dx > 0 else -1
        if self.dash_since is None or side != self.dash_side:
            self.dash_since, self.dash_side = now, side
        result['dash_progress'] = min(1., (now - self.dash_since) / self.DASH_HOLD)
        if now - self.dash_since >= self.DASH_HOLD - 1e-9:
            self.dash_locked = True
            self.last_dash_at = now
            result['dash_progress'] = 1.
            result['action'] = 'dash_right' if side > 0 else 'dash_left'

    def update(self, wrist, gesture, now, *, aspect=1.0, smooth=False, has_target=True, allow_upgrade=True):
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
            self.hold_origin = tuple(wrist)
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
            if gesture == 'one' and has_target:
                action = 'interact'
            elif gesture == 'pinky' and allow_upgrade:
                action = 'upgrade'
            elif gesture == 'pause_thumb':
                # Ngón cái trái tạm dừng chỉ nhận khi tay đứng yên tại chỗ.
                if self.hold_origin is not None and math.dist(wrist, self.hold_origin) > self.CENTER_DRIFT:
                    self.since = now
                    self.hold_origin = tuple(wrist)
                    action = None
                else:
                    action = 'cmd_pause'
            else:
                action = None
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
            self._sample_at = now
        dx, dy = wrist[0]-self.center[0], wrist[1]-self.center[1]
        result['center'] = self.center
        # Legacy wrist input uses width. Live palm steering measures both axes
        # in camera heights, so a widescreen camera needs the same reach.
        vertical = dy / aspect
        if smooth:
            # Filter while the grip settles. The hold gate suppresses output,
            # not tracking, so the first step isn't delayed by a second ramp.
            self._vector = self._smooth_vector(dx * aspect, dy, now)
        if now - self.since >= self.STEER_HOLD - 1e-9:
            if smooth:
                result['move'], result['stick_y'] = self._vector
            else:
                for field, distance in (('move', dx), ('stick_y', vertical)):
                    if abs(distance) > self.DEADZONE:
                        power = (abs(distance)-self.DEADZONE)/(self.DASH_EDGE-self.DEADZONE)
                        result[field] = math.copysign(1. if power >= 1-self.EDGE_EPS else power, distance)
        self._sample_at = now
        if dy < -.14 and self.jump_ready:
            result['action'] = 'jump'
            self.jump_ready = False
        elif dy > -.06:
            self.jump_ready = True
        if smooth:
            self._dash(dx * aspect, dy, now, result, edge=self.PALM_RANGE)
        else:
            self._dash(dx, vertical, now, result, edge=self.DASH_EDGE)
        result['dash_locked'] = self.dash_locked
        return result
