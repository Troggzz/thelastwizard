"""Standalone single-hand joystick and spell input, independent of camera and game.

Pass one fresh sample per camera frame, with monotonic seconds and aspect=width/height.
Landmark x/y are normalized in display orientation (mirror upstream if needed).
The output's stroke uses (x * aspect, y); preview points use unscaled screen x/y.
"""

from math import dist, exp, isfinite


_PALM = (0, 5, 9, 13, 17)
_LONG_FINGERS = ((8, 6), (12, 10), (16, 14), (20, 18))
_MAX_GAP = .25
_PINCH_HOLD, _PINCH_RELEASE = .55, .12
_PINCH_IN, _PINCH_OUT = .24, .34
_FILTER_TIME = .068
_MOVE_IN, _MOVE_OUT = .075, .045
_JUMP_IN, _JUMP_OUT = .090, .045
_COUNT_HOLD, _ONE_HOLD, _FIST_HOLD = .16, .38, .10
_DRAW_START, _DRAW_STEP, _DRAW_NOISE = .035, .007, .10
_MAX_POINTS = 256

_MOVE_HINT = "Kéo tay để đi; kéo lên để nhảy. Giữ chụm để đổi chế độ."
_SPELL_HINT = "Giơ 1–5 ngón; di chuyển ngón trỏ để vẽ."


def _read_points(landmarks, aspect):
    try:
        if len(landmarks) != 21:
            return None
        points = tuple(
            (float(q.x) * aspect, float(q.y)) if hasattr(q, "x")
            else (float(q[0]) * aspect, float(q[1])) for q in landmarks
        )
        if all(isfinite(x) and isfinite(y) for x, y in points):
            size = dist(points[0], points[9])
            if isfinite(size) and size >= .012 and dist(points[5], points[17]) >= .12 * size:
                return points, size
    except (TypeError, ValueError, AttributeError, IndexError, KeyError, OverflowError):
        pass
    return None


def _pose(p, size):
    """Measure the legacy wrist/PIP extension and thumb/index contact in pixel geometry."""
    def wrist(i):
        return dist(p[0], p[i])

    fingers = tuple(wrist(tip) > max(1.10 * wrist(pip), 1.20 * size)
                    for tip, pip in _LONG_FINGERS)
    thumb = wrist(4) > 1.12 * wrist(3) and dist(p[4], p[17]) > dist(p[3], p[17])
    count = sum(fingers) + int(thumb)
    fist = count == 0 and all(wrist(tip) < 1.20 * size for tip, _ in _LONG_FINGERS)
    contact = (dist(p[4], p[8]) / size
               if max(wrist(4), wrist(8)) > 1.03 * size and wrist(8) > .85 * wrist(6)
               else float("inf"))
    # A deliberate pinch keeps the middle/ring/pinky down (unlike OK).
    return count if count or fist else None, count == 1 and fingers[0], contact, not any(fingers[1:])


class SoloHand:
    """Return held movement and one-frame jump, fingers and stroke edges.

    A stable different count (or fist) rearms a basic action. Losing tracking
    cancels in-progress input but preserves mode and any already-fired latch.
    Only reset() returns to the initial move mode and discards every latch.
    """

    def __init__(self):
        self.reset()

    def reset(self):
        self.mode = "move"
        self._cast = None
        self._pinch_locked = False
        self._clear_tracking()

    def _clear_tracking(self):
        self._last = self._aspect = self._pinch_since = self._release_since = None
        self._clear_stick()
        self._clear_spell()

    def _clear_stick(self):
        self._anchor = self._palm = None
        self._move = 0
        self._jump_ready = True

    def _clear_spell(self):
        self._candidate = self._candidate_since = self._origin = None
        self._line = []
        self._break_since = self._break_pose = None

    def _stick(self, p, dt, out):
        palm = tuple(sum(p[i][axis] for i in _PALM) / len(_PALM) for axis in (0, 1))
        if self._anchor is None:
            self._anchor = self._palm = palm
            return
        blend = 1 - exp(-dt / _FILTER_TIME)
        self._palm = tuple(old + (new - old) * blend for old, new in zip(self._palm, palm))
        dx = self._palm[0] - self._anchor[0]
        up = self._anchor[1] - self._palm[1]
        if abs(dx) >= _MOVE_IN:
            self._move = 1 if dx > 0 else -1
        elif self._move * dx <= _MOVE_OUT:
            self._move = 0
        out["move"] = self._move
        if self._jump_ready and up >= _JUMP_IN:
            out["jump"], self._jump_ready = True, False
        elif up <= _JUMP_OUT:
            self._jump_ready = True

    def _draw(self, count, pointing, tip, now, aspect, out):
        if pointing:
            self._break_since = self._break_pose = None
            if dist(self._line[-1], tip) >= _DRAW_STEP:
                if len(self._line) >= _MAX_POINTS:
                    self._line = self._line[::2] + [self._line[-1]]
                self._line.append(tip)
        else:
            fist = count == 0
            if self._break_pose != fist:
                self._break_pose, self._break_since = fist, now
            if now - self._break_since >= (_FIST_HOLD if fist else _DRAW_NOISE):
                if fist:
                    out["stroke"] = tuple(self._line)
                    self._cast = None
                self._clear_spell()
                return
        out["points"] = tuple((x / aspect, y) for x, y in self._line)
        out["hint"] = "Đang vẽ; nắm tay để chốt nét."

    def _spell(self, count, pointing, tip, now, aspect, out):
        if self._line:
            self._draw(count, pointing, tip, now, aspect, out)
            return
        # Keep a thumb-only "1" separate from an index-only writing candidate.
        pose = (count, pointing)
        if pose != self._candidate:
            self._candidate, self._candidate_since = pose, now
            self._origin = tip if pointing else None
        if count is None or count == self._cast:
            return
        if pointing and dist(self._origin, tip) >= _DRAW_START:
            self._line = [self._origin, tip]
            self._cast = 1  # An interrupted stroke cannot turn into a basic action.
            self._draw(count, pointing, tip, now, aspect, out)
            return
        hold = _FIST_HOLD if count == 0 else _ONE_HOLD if count == 1 else _COUNT_HOLD
        if now - self._candidate_since >= hold:
            self._cast = count or None
            out["fingers"] = count or None

    def update(self, landmarks, now, aspect=1.0):
        """Update from one 21-landmark sample, or None on tracking loss."""
        out = dict(move=0, jump=False, fingers=None, finger_count=None, stroke=None, mode=self.mode,
                   hint=_MOVE_HINT if self.mode == "move" else _SPELL_HINT, points=())
        try:
            now, aspect = float(now), float(aspect)
            hand = _read_points(landmarks, aspect) if isfinite(now) and isfinite(aspect) and aspect > 0 else None
        except (TypeError, ValueError, OverflowError):
            hand = None
        if hand is None:
            self._clear_tracking()
            out["hint"] = "Đưa một tay vào khung hình."
            return out
        if self._aspect != aspect or (self._last is not None and not 0 <= now - self._last <= _MAX_GAP):
            self._clear_tracking()
        dt = now - self._last if self._last is not None else 0
        self._last, self._aspect = now, aspect
        p, size = hand
        count, pointing, contact, spare_fingers_down = _pose(p, size)

        # Switching outranks actions, and contact cannot count as an action.
        if self._pinch_locked:
            if contact < _PINCH_OUT:
                self._release_since = None
            elif self._release_since is None:
                self._release_since = now
            elif now - self._release_since >= _PINCH_RELEASE:
                self._pinch_locked = False
            out["hint"] = "Thả chụm để tiếp tục."
            return out

        pinching = spare_fingers_down and contact < (
            _PINCH_OUT if self._pinch_since is not None else _PINCH_IN)
        if pinching:
            if self._pinch_since is None:
                self._pinch_since = now
                self._candidate = None
            elif now - self._pinch_since >= _PINCH_HOLD:
                self.mode = "spell" if self.mode == "move" else "move"
                self._pinch_locked, self._pinch_since, self._cast = True, None, None
                self._clear_stick()
                self._clear_spell()
                out["mode"] = self.mode
                out["hint"] = "Thả chụm để tiếp tục."
                return out
            out["hint"] = "Giữ chụm để đổi chế độ."
            if self._line:
                self._draw(None, False, p[8], now, aspect, out)
            return out
        self._pinch_since = None

        if self.mode == "move":
            self._stick(p, dt, out)
        else:
            if contact < _PINCH_OUT:
                count, pointing = None, False
            self._spell(count, pointing, p[8], now, aspect, out)
            out["finger_count"] = self._cast if self._cast == count and not self._line else None
        return out
