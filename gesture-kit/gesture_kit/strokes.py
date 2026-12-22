"""Orientation-aware template matching with an explicit two-hand confirm."""
import math
import json
from pathlib import Path

_CAMERA_DTW_WINDOW = 3
_CAMERA_MAX_DISTANCE = .125
_CAMERA_WIDTH_VARIANTS = (.70, 1.43)
_CAMERA_VARIANT_PENALTY = .012
_RIGHT_ARM_SECONDS = .20
_RIGHT_LOST_GRACE = .50
_CAMERA_MAX_REJOIN = .14  # Trong hệ pixel đã chia theo chiều cao ảnh.
_RIGHT_FIST_SECONDS = .12

def resample(points, count=32):
    lengths = [0.]
    for a, b in zip(points, points[1:]):
        lengths.append(lengths[-1] + math.dist(a, b))
    if len(points) < 2 or lengths[-1] < 1e-6:
        return None
    out, index = [], 1
    for n in range(count):
        target = lengths[-1] * n / (count - 1)
        while index < len(points) - 1 and lengths[index] < target:
            index += 1
        d = lengths[index] - lengths[index - 1]
        f = (target - lengths[index - 1]) / d if d else 0
        out.append(tuple(points[index - 1][a] * (1 - f) + points[index][a] * f for a in (0, 1)))
    lo = [min(p[a] for p in out) for a in (0, 1)]
    size = max(max(p[a] for p in out) - lo[a] for a in (0, 1))
    return [((p[0] - lo[0]) / size, (p[1] - lo[1]) / size) for p in out] if size else None


def _star_points():
    # 5-pointed single-stroke star matching gesture-library/09-extended-158/cards.js
    verts = []
    for k in range(6):
        ang = -math.pi / 2 + k * 2 * math.tau / 5
        verts.append((0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang)))
    return verts


def _infinity_points():
    # Horizontal figure-8 matching gesture-library/09-extended-158/cards.js
    return [(0.5 + 0.5 * math.sin(i * math.tau / 48),
             0.5 + 0.34 * math.sin(2 * i * math.tau / 48)) for i in range(49)]


def _c_points():
    # Open letter C facing right (open on right side)
    pts = []
    start, end = -0.22 * math.pi, -1.78 * math.pi
    for i in range(33):
        a = start + (end - start) * i / 32
        pts.append((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)))
    return pts


_ANGULAR_PATHS = {
    'Z': [(0, 0), (1, 0), (0, 1), (1, 1)],
    'V': [(0, 0), (.5, 1), (1, 0)],
    'CARET': [(0, 1), (.5, 0), (1, 1)],
    'DOUBLE_V': [(0, 0), (.25, 1), (.5, 0), (.75, 1), (1, 0)],
    'L': [(0, 0), (0, 1), (1, 1)],
}


def templates():
    shapes = {**_ANGULAR_PATHS, 'C': _c_points()}
    out = []
    for name, pts in shapes.items():
        out.extend([(name, resample(pts)), (name, resample(pts[::-1]))])

    # Closed shapes: star (5-point 1-stroke) and infinity (2-way)
    star = _star_points()
    for i in range(5):
        rot = star[i:5] + star[:i]
        rot = rot + [rot[0]]
        out.extend([('star', resample(rot)), ('star', resample(rot[::-1]))])

    inf = _infinity_points()
    inf_ring = inf[:-1]
    for i in range(0, len(inf_ring), 6):
        rot = inf_ring[i:] + inf_ring[:i] + [inf_ring[i]]
        out.extend([('infinity', resample(rot)), ('infinity', resample(rot[::-1]))])

    for polygon in [[(0, 0), (1, 0), (1, 1), (0, 1)], [(.5, 0), (1, 1), (0, 1)]]:
        for i in range(len(polygon)):
            pts = polygon[i:] + polygon[:i]
            pts = pts + [pts[0]]
            out.extend([('reject', resample(pts)), ('reject', resample(pts[::-1]))])

    for start in range(8):
        for direction in (-1, 1):
            pts = [(math.cos(start * math.pi / 4 + direction * j * math.tau / 40),
                    math.sin(start * math.pi / 4 + direction * j * math.tau / 40)) for j in range(41)]
            out.append(('O', resample(pts)))
    # Keep the original player's templates and the offline GestureKit variants.
    source = Path(__file__).with_name('game_samples.json')
    try:
        paths = json.loads(source.read_text(encoding='utf-8-sig'))['paths']
        for name, points in paths.items():
            if name in shapes or name in ('O', 'star', 'infinity'):
                for path in (points, points[::-1]):
                    normalized = resample(path)
                    if normalized:
                        out.append((name, normalized))
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        pass  # The built-in templates remain usable without the optional bundle.
    return out


TEMPLATES = templates()
# Thêm mẫu hẹp/bè cho camera, không kéo giãn nét người chơi hay thay mẫu cũ.
_CAMERA_TEMPLATES = tuple(
    (name, resample([(x * width, y) for x, y in path]))
    for name, vertices in _ANGULAR_PATHS.items()
    for width in _CAMERA_WIDTH_VARIANTS
    for path in (vertices, vertices[::-1])
)
BUILTINS = {'Z', 'V', 'O', 'CARET', 'DOUBLE_V', 'L', 'C', 'star', 'infinity'}


def _dtw_mean(points, template):
    """DTW 32 điểm, cửa sổ ±3 như game tham chiếu."""
    previous = [0.] + [math.inf] * len(template)
    for i, point in enumerate(points, 1):
        current = [math.inf] * len(previous)
        for j in range(max(1, i-_CAMERA_DTW_WINDOW), min(len(template), i+_CAMERA_DTW_WINDOW)+1):
            current[j] = math.dist(point, template[j-1]) + min(previous[j], current[j-1], previous[j-1])
        previous = current
    return previous[-1] / len(points)


def _camera_despike(points):
    """Bỏ một khung vọt rồi quay ngay về lân cận; không bo góc thật."""
    if len(points) < 6:
        return points
    cleaned = [points[0]]
    for current, following in zip(points[1:-1], points[2:]):
        previous = cleaned[-1]
        detour = min(math.dist(previous, current), math.dist(current, following))
        if detour >= .075 and math.dist(previous, following) < min(.055, detour * .35):
            continue
        cleaned.append(current)
    cleaned.append(points[-1])
    return cleaned


def recognize(points, templates=TEMPLATES, result=None, allowed=None, *, camera_fit=False):
    def reject(message):
        if camera_fit and result is not None:
            result.verdict = message
        return None

    if camera_fit:
        points = _camera_despike(points)
    if len(points) < (5 if camera_fit else 8) or max(
            max(p[a] for p in points) - min(p[a] for p in points) for a in (0, 1)
    ) < (.055 if camera_fit else .075):
        return reject('Nét quá ngắn')
    norm = resample(points)
    if norm is None:
        return reject('Nét quá ngắn')
    best_by_name = {}
    negative = math.inf
    for name, t in templates:
        d = _dtw_mean(norm, t) if camera_fit else sum(math.dist(a, b) for a, b in zip(norm, t)) / len(norm)
        if name == 'reject':
            if d < negative:
                negative = d
        else:
            if d < best_by_name.get(name, math.inf):
                best_by_name[name] = d
    if camera_fit and templates is TEMPLATES:
        for name, t in _CAMERA_TEMPLATES:
            distance = _dtw_mean(norm, t) + _CAMERA_VARIANT_PENALTY
            best_by_name[name] = min(best_by_name[name], distance)
    ranked = sorted((d, name) for name, d in best_by_name.items())
    if not ranked:
        return reject('Thiếu mẫu nét')
    distance, name = ranked[0]
    second = ranked[1][0] if len(ranked) > 1 else math.inf
    if distance > (_CAMERA_MAX_DISTANCE if camera_fit else .20):
        return reject('Không khớp mẫu')
    if negative - distance < .02 and name in BUILTINS:
        return reject('Hình nét chưa rõ')
    if second - distance < .015 and name in BUILTINS:
        return reject('Nét gần hai mẫu')
    if allowed is not None and name not in allowed:
        return reject(f'Nét {name} chưa gán')
    if result is not None:
        result.score = 1 - distance
        if camera_fit:
            result.verdict = f'Đã nhận nét {name}'
    return name


class AirDrawing:
    DEFAULT_DELAY = 0.4
    DEFAULT_CAMERA_ARM = 0.5

    def __init__(self, templates=TEMPLATES, *, legacy_fist=False, stroke_delay=DEFAULT_DELAY):
        self.templates = templates
        self.legacy_fist = legacy_fist
        self.stroke_delay = max(0.0, min(3.0, float(stroke_delay)))
        self.camera_arm_delay = self.DEFAULT_CAMERA_ARM
        self.allowed = None
        self.score = 0.
        self.wait_until = -math.inf
        self.reset()

    def set_delay(self, seconds):
        if not math.isfinite(seconds) or not 0.0 <= seconds <= 3.0:
            raise ValueError('Nghỉ giữa hai nét phải trong khoảng 0–3 giây')
        self.stroke_delay = float(seconds)

    def reset(self):
        self.points = []
        self.verdict = ''
        self._arming_points = []
        self._right_lost = False
        self.armed_at = self.confirm_at = self.closed_at = self.paused_at = None
        self.confirm_id = -1
        self.confirm_ready = False
        self.drawing = self.wait_release = self.saw_open = False
        self.last_seen = 0.
        self.message = 'Xòe trái + trỏ phải để vẽ'

    def cancel(self, now=None):
        self.reset()
        self.wait_release = not self.legacy_fist
        if now is not None:
            self.wait_until = now + self.stroke_delay
        self.message = 'Đã hủy nét · Hạ tay phải'

    @property
    def busy(self):
        return self.drawing or self.armed_at is not None or self.wait_release

    def finish(self, now=None, *, camera_aspect=None):
        points = self.points if camera_aspect is None else [(x * camera_aspect, y) for x, y in self.points]
        action = recognize(points, self.templates, self, allowed=self.allowed, camera_fit=camera_aspect is not None)
        verdict = self.verdict
        self.reset()
        self.verdict = verdict
        self.wait_release = camera_aspect is None and not self.legacy_fist
        if now is not None:
            self.wait_until = now + (max(.5, self.stroke_delay) if camera_aspect is not None else self.stroke_delay)
        self.message = ('Đã nhận nét' if action else 'Nét chưa rõ') + ' · Nhả chốt & hạ trỏ phải'
        return action

    def update(self, tip, pen, control, now, eyes_closed=None, *, confirm_finger=None, right_only=False,
               camera_aspect=None):
        if right_only:
            if self.wait_release:
                if tip is not None and not pen:
                    self.reset()
                return None
            if self.paused_at is not None and now - self.paused_at >= _RIGHT_LOST_GRACE:
                self.cancel(now)
                return None
            if tip is None or (self._right_lost and not pen):
                self.confirm_at = None
                if self.drawing or self.armed_at is not None:
                    if self.paused_at is None:
                        self.paused_at = now
                    self._right_lost = True
                    self.message = 'Mất dấu · Đưa trỏ lại khung'
                return None
            if (pen and self._right_lost and self.points and camera_aspect is not None
                    and math.hypot((tip[0] - self.points[-1][0]) * camera_aspect,
                                   tip[1] - self.points[-1][1]) > _CAMERA_MAX_REJOIN):
                self.message = 'Đưa trỏ về cuối nét'
                return None
            if pen:
                self._right_lost = False
            if not self.drawing:
                self.message = 'Trỏ phải để vẽ'
                if pen:
                    if self.paused_at is not None:
                        self.armed_at += now - self.paused_at
                    self.paused_at = None
                if not pen or now < self.wait_until:
                    self.armed_at = None
                    self._arming_points.clear()
                else:
                    if self.armed_at is None:
                        self.armed_at = now
                    elapsed = now - self.armed_at
                    if camera_aspect is not None:
                        # Bản mặc định chỉ ghi tọa độ sau khi báo sẵn sàng.
                        if elapsed >= self.camera_arm_delay - 1e-9:
                            self.drawing, self.points = True, [tip]
                            self.message = 'Đang vẽ · F / nắm'
                        else:
                            left = math.ceil((self.camera_arm_delay - elapsed) * 10) / 10
                            self.message = f'Giữ trỏ · {left:.1f}s'.replace('.', ',')
                        return None
                    if not self._arming_points or math.dist(tip, self._arming_points[-1]) > .004:
                        self._arming_points.append(tip)
                    if elapsed >= _RIGHT_ARM_SECONDS:
                        self.drawing, self.points = True, self._arming_points
                        self._arming_points = []
                        self.message = 'Nắm tay phải để chốt'
                return None
            if pen:
                self.confirm_at = None
                self.message = 'Đang vẽ · F / nắm' if camera_aspect is not None else 'Nắm tay phải để chốt'
                step = math.hypot((tip[0] - self.points[-1][0]) * (camera_aspect or 1.0),
                                  tip[1] - self.points[-1][1])
                # Tay/camera nhảy xa giữa hai khung: giữ nét, chờ tay về gần.
                if camera_aspect is not None and step > _CAMERA_MAX_REJOIN:
                    if self.paused_at is None:
                        self.paused_at = now
                    self._right_lost = True
                    self.message = 'Đưa trỏ về cuối nét'
                    return None
                self._right_lost = False
                self.paused_at = None
                if step > .004:
                    self.points.append(tip)
                    self.points = self.points[-512:]
            elif control == 'fist':
                self.message = 'Giữ nắm để chốt'
                if self.confirm_at is None:
                    self.confirm_at = now
                elif now - self.confirm_at >= _RIGHT_FIST_SECONDS:
                    action = self.finish(now) if camera_aspect is None else self.finish(now, camera_aspect=camera_aspect)
                    self.message = self.verdict or ('Đã nhận nét' if action else 'Nét chưa rõ')
                    return action
            else:
                self.confirm_at = None
                if self.paused_at is None:
                    self.paused_at = now
            return None
        # Fallback to legacy control=='thumb' when caller does not pass confirm_finger
        if confirm_finger is None:
            confirm_finger = 0 if control == 'thumb' else -1
        if self.wait_release:
            if (tip is None or not pen) and confirm_finger < 0 and eyes_closed is not True:
                self.reset()
            return None
        if tip is None:
            self.closed_at = self.confirm_at = None
            self.confirm_id = -1
            if now - self.last_seen > .2:
                self.reset()
            return None
        self.last_seen = now
        if not self.drawing:
            if now < self.wait_until:
                self.armed_at = None
                self.message = 'Đang nghỉ giữa hai nét'
                return None
            if pen and control in ('open', 'four'):
                if self.armed_at is None:
                    self.armed_at = now
                if now - self.armed_at >= .2:
                    self.drawing = True
                    self.points = [tip]
                    self.saw_open = eyes_closed is False
                    self.confirm_ready = confirm_finger < 0
                    self.message = 'Vẽ · 1 ngón trái bất kỳ / nhắm mắt để chốt'
            else:
                self.armed_at = None
            return None
        if self.legacy_fist and control == 'fist':
            return self.finish(now)
        if eyes_closed is False:
            self.saw_open = True
        if eyes_closed is True and self.saw_open:
            if self.closed_at is None:
                self.closed_at = now
            if now - self.closed_at >= .4:
                return self.finish(now)
        else:
            self.closed_at = None
        if confirm_finger < 0:
            self.confirm_ready = True
            self.confirm_id = -1
            self.confirm_at = None
        else:
            if confirm_finger != self.confirm_id:
                self.confirm_id = confirm_finger
                self.confirm_at = now if self.confirm_ready else None
            elif self.confirm_ready and self.confirm_at is None:
                self.confirm_at = now
            if self.confirm_at is not None and now - self.confirm_at >= .15:
                return self.finish(now)
        if self.closed_at is not None or self.confirm_at is not None:
            self.message = 'Giữ nhắm mắt…' if self.closed_at is not None else 'Giữ ngón chốt…'
            return None
        if control not in ('open', 'four') or not pen:
            if self.paused_at is None:
                self.paused_at = now
            self.message = 'Tạm dừng nét · 1 ngón trái / nhắm mắt để chốt'
            if now - self.paused_at > 1.2:
                self.cancel(now)
            return None
        self.paused_at = None
        self.message = ('Vẽ · 1 ngón trái / nhắm mắt để chốt' if eyes_closed is not None
                        else 'Vẽ · Giơ riêng 1 ngón trái 0,15s để chốt')
        if math.dist(tip, self.points[-1]) > .004:
            self.points.append(tip)
            self.points = self.points[-512:]
        return None
