import math
from collections import Counter, deque
from dataclasses import dataclass
from typing import Optional, Sequence

POSES = {'open':'Xòe', 'fist':'Nắm', 'gun':'Tay súng', 'thumb':'Cái lên',
         'one':'Trỏ', 'two':'Hai ngón', 'three':'Ba ngón', 'four':'Bốn ngón',
         'rock':'Trỏ + út', 'ok':'OK', 'pinky':'Ngón út'}
SIGNS = {'0000':('fist','thumb'), '0001':('pinky',None), '1000':('one','gun'), '1100':('two','two'),
           '1110':('three','three'), '1111':('four','open'), '1001':('rock','rock')}

# Chỉ số điểm mốc của MediaPipe Hands.
WRIST = 0
THUMB_MCP, THUMB_IP, THUMB_TIP = 2, 3, 4
FINGERS = {  # (MCP, PIP, TIP)
    "index": (5, 6, 8),
    "middle": (9, 10, 12),
    "ring": (13, 14, 16),
    "pinky": (17, 18, 20),
}
INDEX_MCP, MIDDLE_MCP, PINKY_MCP = 5, 9, 17
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15),
    (15, 16), (13, 17), (17, 18), (18, 19), (19, 20), (0, 17),
]

Point = Sequence[float]


# -----------------------------------------------------------------------------
# Phân loại cử chỉ
# -----------------------------------------------------------------------------
def _dist(a: Point, b: Point) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


@dataclass(frozen=True)
class HandPose:
    gesture: Optional[str]      # fist | thumb | one | two | three | open | rock | None
    fingers: tuple              # (trỏ, giữa, nhẫn, út) duỗi hay không
    thumb_out: bool
    aim: int                    # -1 nghiêng trái, +1 nghiêng phải, 0 thẳng đứng


def classify_hand(pts: Sequence[Point], signs=SIGNS) -> Optional[HandPose]:
    """Phân loại cử chỉ từ 21 điểm (x, y) đã nhân theo kích thước ảnh.

    Dùng khoảng cách tới cổ tay nên không phụ thuộc hướng xoay của bàn tay.
    """
    if len(pts) < 21:
        return None
    wrist = pts[WRIST]
    palm = _dist(wrist, pts[MIDDLE_MCP])
    if palm < 1e-6:
        return None

    flags = []
    for mcp, pip, tip in FINGERS.values():
        reach_tip = _dist(pts[tip], wrist)
        reach_pip = _dist(pts[pip], wrist)
        flags.append(reach_tip > reach_pip * 1.10 and reach_tip > palm * 1.2)
    fingers = tuple(flags)

    # Ngón cái: tip xa cổ tay hơn khớp IP và đang tách khỏi phía ngón út.
    thumb_out = (
        _dist(pts[THUMB_TIP], wrist) > _dist(pts[THUMB_IP], wrist) * 1.12
        and _dist(pts[THUMB_TIP], pts[PINKY_MCP]) > _dist(pts[THUMB_IP], pts[PINKY_MCP])
    )
    # Ngón cái giơ lên: hướng từ MCP tới đầu ngón chủ yếu hướng lên trên ảnh.
    tdx = pts[THUMB_TIP][0] - pts[THUMB_MCP][0]
    tdy = pts[THUMB_TIP][1] - pts[THUMB_MCP][1]
    thumb_up = thumb_out and tdy < 0 and abs(tdx) < abs(tdy) * 1.2

    # Hướng nghiêng của bàn tay (cổ tay -> gốc ngón giữa), dùng để ngắm trái/phải.
    dx = pts[MIDDLE_MCP][0] - wrist[0]
    dy = pts[MIDDLE_MCP][1] - wrist[1]
    aim = 0
    if abs(dx) > abs(dy) * 1.19:  # lệch quá ~50 độ so với phương thẳng đứng
        aim = 1 if dx > 0 else -1

    # Tư thế OK: đầu ngón cái chạm đầu ngón trỏ và ít nhất 2 trong 3 ngón còn lại mở.
    gap = _dist(pts[THUMB_TIP], pts[8]) / palm
    if gap < 0.30 and max(_dist(pts[THUMB_TIP], wrist), _dist(pts[8], wrist)) > palm * 1.03:
        if sum(fingers[1:]) >= 2:
            return HandPose('ok', fingers, thumb_out, aim)
        return HandPose('pinch', fingers, thumb_out, aim)

    signature = ''.join(str(int(f)) for f in fingers)
    gesture = signs.get(signature, (None,None))[thumb_up if signature=='0000' else thumb_out]
    return HandPose(gesture, fingers, thumb_out, aim)


def raised_fingers(pose: Optional[HandPose]) -> tuple[bool, bool, bool, bool, bool]:
    """Trả về trạng thái 5 ngón (cái, trỏ, giữa, áp út, út) từ HandPose."""
    if pose is None:
        return (False, False, False, False, False)
    thumb = pose.gesture == 'thumb' or (pose.thumb_out and pose.gesture != 'fist')
    return (thumb, *pose.fingers)


def confirmation_finger(pose: Optional[HandPose]) -> int:
    """Trả về chỉ số 0..4 nếu đúng 1 ngón đang duỗi để chốt nét, ngược lại -1."""
    if pose is None:
        return -1
    if pose.gesture == 'thumb':
        return 0
    if pose.gesture in ('ok', 'pinch'):
        return -1
    up = raised_fingers(pose)
    return up.index(True) if sum(up) == 1 else -1


# -----------------------------------------------------------------------------
@dataclass(frozen=True)
class Rule:
    start: str
    motion: str

class Motion:
    def __init__(self, rules):
        self.rules = rules
        self.reset()

    def reset(self):
        self.pose = self.turn = self.release = None
        self.locked = False
        self.push = 0
        self.hint = 'Đưa tay vào nửa phải'

    def update(self, pose, point, now):
        if self.locked:
            self.hint = 'Hạ tay phải để làm lượt mới'
            if point is not None:
                self.release = None
            elif self.release is None:
                self.release = now
            elif now-self.release >= .20:
                self.reset()
            return None
        if not point or not pose:
            self.reset()
            return None
        x,y,size = point
        if self.pose and now-self.start > 1.5:
            self.reset()
        if self.pose:
            a,b,scale = self.origin
            elapsed = now-self.start
            if elapsed >= .22 and self.ready:
                self.hint = 'Đổi thế hoặc di chuyển rõ hơn'
                self.push = self.push+1 if size >= 1.2*scale else 0
                if self.turn is None and abs(x-a) >= .6*scale:
                    self.turn = x
                if self.turn is not None and (x-self.turn)*(self.turn-a)>0:
                    self.turn = x
                for ident, spec in self.rules.items():
                    if spec.start != self.pose: continue
                    m = spec.motion
                    if m not in ('up','hold','push','wave'):
                        match = pose == m
                    else:
                        match = pose == self.pose and (
                            (m=='up' and b-y >= .7*scale) or
                            (m=='hold' and elapsed >= .42) or
                            (m=='push' and self.push >= 2) or
                            (m=='wave' and self.turn is not None and abs(x-self.turn)>=.6*scale))
                    if match:
                        self.locked = True
                        self.hint = 'Hạ tay phải để làm lượt mới'
                        return ident
        if self.pose != pose:
            self.reset()
            self.pose, self.start, self.origin = pose, now, point
            self.ready = False
            self.hint = 'Giữ thế đầu khoảng 0,25 giây'
        elif now-self.start >= .15:
            self.ready = True
        return None



from .strokes import AirDrawing, TEMPLATES, resample

@dataclass(frozen=True)
class Event:
    name: str
    confidence: float
    hand: str
    timestamp: float
    kind: str


class Tracker:
    """Làm mượt theo nửa ảnh, chuẩn hóa tư thế theo chiều dài lòng bàn tay."""
    def __init__(self, signs=SIGNS, alpha=.8):
        self.signs, self.alpha = signs, alpha
        self.previous = {}

    def update(self, hands, width, height, *, handedness=None, smooth=True):
        samples, current = [], {}
        for i, h in enumerate(hands):
            if len(h) != 21 or not all(math.isfinite(v) for p in h for v in p):
                continue
            # Tách bộ lọc theo tay thật khi camera có nhãn (kể cả khi hai tay giao nhau).
            side = handedness[i] if handedness is not None else h[0][0] < .5
            # Phân loại trên hình tay thật, chỉ làm mượt quỹ đạo và kích thước.
            raw = [(x*width,y*height) for x,y in h]
            x,y = raw[0]
            scale = math.dist(raw[0],raw[9])
            if scale < 1e-6:
                continue
            pose = classify_hand([((a-x)/scale,(b-y)/scale) for a,b in raw], self.signs)
            old = self.previous.get(side) if side is not None else None
            if smooth and old and math.dist(h[0], old[0]) < .22:
                h = [tuple(b+self.alpha*(a-b) for a,b in zip(p,q)) for p,q in zip(h,old)]
            pts = [(x*width,y*height) for x,y in h]
            if pose:
                if side is not None:
                    current[side] = h
                samples.append((h,pose,pts))
        self.previous = current
        return samples


@dataclass(frozen=True)
class Hold:
    hold: float
    repeat: Optional[float] = None


class HoldTrigger:
    """Biến chuỗi cử chỉ từng khung hình thành sự kiện đã chống nhiễu.

    * Bỏ phiếu đa số trên vài khung gần nhất để loại khung nhận sai.
    * Phải giữ ổn định ``hold`` giây mới kích hoạt (tránh bắn nhầm khi đổi tay).
    * Một số cử chỉ lặp lại khi giữ; bình thuốc cần giữ lâu và chỉ một lần.
    """

    def __init__(self, bindings,
                 window: int = 6, min_votes: int = 4) -> None:
        self.bindings = bindings
        self.history: deque[Optional[str]] = deque(maxlen=window)
        self.min_votes = min_votes
        self.current: Optional[str] = None
        self.since = 0.0
        self.last_fire: Optional[float] = None
        self.progress = 0.0

    def reset(self) -> None:
        self.history.clear()
        self.current = None
        self.last_fire = None
        self.progress = 0.0

    def update(self, raw: Optional[str], now: float):
        if self.history and raw != self.history[-1]:
            self.reset()
        self.history.append(raw)
        value, votes = Counter(self.history).most_common(1)[0]
        stable = value if (value is not None and votes >= self.min_votes) else None
        if stable != self.current:
            self.current = stable
            self.since = now
            self.last_fire = None
            self.progress = 0.0
        binding = self.bindings.get(stable) if stable else None
        if binding is None:
            self.progress = 0.0
            return None
        if self.last_fire is None:
            held = now - self.since
            self.progress = min(1.0, held / binding.hold) if binding.hold else 1.0
            if held >= binding.hold:
                self.last_fire = now
                return binding
        elif binding.repeat:
            self.progress = min(1.0, (now - self.last_fire) / binding.repeat)
            if now - self.last_fire >= binding.repeat - 1e-9:
                self.last_fire = now
                return binding
        else:
            self.progress = 1.0
        return None


class Engine:
    def __init__(self, rules=None, *, signs=SIGNS, pairs=None, combos=None,
                 strokes=None, enabled=None, timeout=1.5, holds=None):
        self.tracker = Tracker(signs)
        self.trigger = HoldTrigger(holds or {})
        self.rules = dict(rules or {})
        self.motion = Motion(self.rules)
        self.pairs = pairs or {}
        self.combos = combos or {}
        self.timeout = timeout
        templates = list(TEMPLATES)
        for name, points in (strokes or {}).items():
            sample = resample(points)
            if sample is None:
                raise ValueError(name)
            templates.append((name,sample))
        self.templates = templates
        self.pen = AirDrawing(templates)
        self.set_enabled(enabled)

    def set_enabled(self, names):
        """Đổi danh sách sự kiện và hủy chuỗi đang dở."""
        self.enabled = None if names is None else set(names)
        needed = set(self.enabled or ())
        for name, steps in self.combos.items():
            if name in needed:
                needed.update(steps)
        self.motion.rules = {k:v for k,v in self.rules.items() if names is None or k in needed}
        self.pen.templates = [(k,t) for k,t in self.templates
                              if k == 'reject' or names is None or k in needed]
        self.use_pen = any(k != 'reject' for k,_ in self.pen.templates)
        self.reset()

    def reset(self):
        self.trigger.reset()
        self.tracker.previous.clear()
        self.motion.reset()
        self.pen.reset()
        self.history = {side: deque(maxlen=6) for side in ('left','right','both')}
        self.last = {}
        self.sequences = {name: deque(maxlen=len(steps)) for name,steps in self.combos.items()}
        self.poses = (None,None)
        self.time = None
        self.drawing = False

    def emit(self, name, kind, hand, now, confidence):
        event = Event(name,confidence,hand,now,kind)
        out = [event]
        for label, steps in self.combos.items():
            # Tư thế đệm không được chen vào chuỗi nét hoặc hành động.
            if not steps or (kind in ('pose','hold') and name not in steps):
                continue
            tail = self.sequences[label]
            tail.append(event)
            if [e.name for e in tail] == list(steps) and now-tail[0].timestamp <= self.timeout:
                owner = hand if all(e.hand == hand for e in tail) else 'both'
                out.append(Event(label,min(e.confidence for e in tail),owner,now,'combo'))
        return [e for e in out if self.enabled is None or e.name in self.enabled]

    def update(self, hands, now, width=640, height=480, *, eyes_closed=None):
        if self.time is not None and not 0 <= now-self.time <= .26:
            self.reset()
        self.time = now
        samples = self.tracker.update(hands,width,height)
        left = [s for s in samples if s[0][0][0]<.48]
        right = [s for s in samples if s[0][0][0]>.52]
        return self.process(left[0] if len(left)==1 else None, right[0] if len(right)==1 else None, now, eyes_closed=eyes_closed)

    def process(self, left, right, now, block=False, eyes_closed=None, *,
                allow_motions=True, allow_holds=True, hold_pose=None, right_only=False, camera_aspect=None):
        l = left[1].gesture if left else None
        r = right[1].gesture if right else None
        confirm = -1 if l in ('open', 'four') else (confirmation_finger(left[1]) if left else -1)
        self.poses = (l,r)
        busy = self.pen.busy
        pen_pose = r
        if camera_aspect is not None and r == 'pinch' and not any(right[1].fingers) and not right[1].thumb_out:
            pen_pose = 'fist'  # Đầu cái sát trỏ trong nắm tay không phải là nhả nét.
        stroke = self.use_pen and self.pen.update(
            right[0][8] if right else None, r in ('one','gun'),
            pen_pose if right_only else l, now, eyes_closed, confirm_finger=confirm, right_only=right_only,
            camera_aspect=camera_aspect,
        )
        self.drawing = busy or self.pen.busy
        if self.drawing or block:
            self.motion.reset()
            self.trigger.reset()
            self.last.clear()
            for history in self.history.values(): history.clear()
            if block and not self.drawing:
                for tail in self.sequences.values(): tail.clear()
            if stroke: return self.emit(stroke,'drawing','both',now,self.pen.score)
            return []
        events = []
        pair = next((k for k,v in self.pairs.items() if tuple(v)==(l,r)),None)
        for side, label in [('left',l),('right',r),('both',pair)]:
            history = self.history[side]
            history.append(label)
            if not label:
                self.last.pop(side,None)
                history.clear()
            elif history.count(label)>=4 and self.last.get(side)!=label:
                self.last[side] = label
                events.extend(self.emit(label,'pair' if side=='both' else 'pose',side,now,history.count(label)/6))
        if allow_motions:
            point = None
            if right:
                pts = right[2]
                point = (*pts[0], math.dist(pts[0],pts[9]))
            start = self.motion.pose
            action = self.motion.update(r,point,now)
            if action:
                score = sum(p in (start,r) for p in self.history['right'])/6
                events.extend(self.emit(action,'motion','right',now,score))
        else:
            self.motion.reset()
        hold = r if hold_pose is None else hold_pose
        if not allow_holds or self.motion.locked or hold not in self.trigger.bindings:
            self.trigger.reset()
        elif self.trigger.update(hold, now) and self.trigger.current == hold:
            stable = self.trigger.current
            score = self.history['right'].count(stable)/6 if hold == r else self.trigger.progress
            events.extend(self.emit(stable,'hold','right',now,score))
        return events
