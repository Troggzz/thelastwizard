"""Điều khiển chiêu thức bằng cử chỉ tay qua webcam.

Dùng MediaPipe Hand Landmarker (Tasks API) để lấy 21 điểm mốc của bàn tay,
phân loại cử chỉ bằng hình học thuần (không cần huấn luyện), rồi phát ra các
sự kiện hành động (đánh thường, phép Q/E/R, bình HP/MP) cho game.

Thiết kế:
  * Mọi thứ chạy ở luồng nền, game chính chỉ gọi ``poll()`` mỗi khung hình.
  * Nếu thiếu opencv/mediapipe hoặc không có webcam, game vẫn chạy bình thường
    bằng bàn phím; ``GestureController.status`` cho biết lý do.
  * Phần phân loại và chống nhiễu (``classify_hand`` / ``GestureTrigger``) là
    hàm thuần, không phụ thuộc camera nên kiểm thử được.
"""
from __future__ import annotations

import math
import shutil
import sys
import threading
import time
import urllib.request
from collections import Counter, deque
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence
from hand_navigation import HandNavigation
from menu_hand import MenuHand
from air_drawing import AirDrawing

try:  # Thư viện nặng: cho phép game chạy tiếp nếu chưa cài.
    import cv2
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision as mp_vision
    IMPORT_ERROR: Optional[str] = None
except Exception as exc:  # noqa: BLE001 - mọi lỗi import đều phải được bắt
    cv2 = mp = mp_python = mp_vision = None  # type: ignore[assignment]
    IMPORT_ERROR = f"{type(exc).__name__}: {exc}"

MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
             "hand_landmarker/float16/1/hand_landmarker.task")
MODEL_NAME = "hand_landmarker.task"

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


def classify_hand(pts: Sequence[Point]) -> Optional[HandPose]:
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

    gesture: Optional[str] = None
    if fingers == (False, False, False, False):
        gesture = "thumb" if thumb_up else "fist"  # ngón cái chìa ngang vẫn là nắm đấm
    elif fingers == (True, False, False, False):
        gesture = "one"
    elif fingers == (True, True, False, False):
        gesture = "two"
    elif fingers == (True, True, True, False):
        gesture = "three"
    elif fingers == (True, True, True, True):
        gesture = "open" if thumb_out else "four"
    elif fingers == (True, False, False, True):
        gesture = "rock"

    # Hướng nghiêng của bàn tay (cổ tay -> gốc ngón giữa), dùng để ngắm trái/phải.
    dx = pts[MIDDLE_MCP][0] - wrist[0]
    dy = pts[MIDDLE_MCP][1] - wrist[1]
    aim = 0
    if abs(dx) > abs(dy) * 1.19:  # lệch quá ~50 độ so với phương thẳng đứng
        aim = 1 if dx > 0 else -1
    return HandPose(gesture, fingers, thumb_out, aim)


# -----------------------------------------------------------------------------
# Ánh xạ cử chỉ -> hành động và chống nhiễu
# -----------------------------------------------------------------------------
@dataclass(frozen=True)
class Binding:
    action: str                 # attack | Q | E | R | SOUL | potion_hp | potion_mp
    label: str                  # tên hiển thị trong game
    hold: float                 # thời gian giữ ổn định trước khi kích hoạt (giây)
    repeat: Optional[float]     # nếu giữ tiếp, lặp lại sau bao lâu (None = một lần)


BINDINGS: dict[str, Binding] = {
    "four": Binding("R", "4 ngón: phép R", 0.18, 1.20),
    "fist":  Binding("attack", "Nắm đấm: đánh thường", 0.12, 0.45),
    "one":   Binding("Q", "1 ngón: phép Q", 0.12, 0.40),
    "two":   Binding("SOUL", "2 ngón: Gọi Hồn", 0.30, None),
    "three": Binding("E", "3 ngón: phép E", 0.15, 1.00),
    "open":  Binding("R", "Xòe tay: phép R", 0.18, 1.20),
    "thumb": Binding("potion_hp", "Ngón cái: bình máu", 0.60, None),
    "rock":  Binding("potion_mp", "Trỏ + út: bình năng lượng", 0.60, None),
}


@dataclass(frozen=True)
class GestureEvent:
    action: str
    gesture: str
    aim: int = 0


class GestureTrigger:
    """Biến chuỗi cử chỉ từng khung hình thành sự kiện đã chống nhiễu.

    * Bỏ phiếu đa số trên vài khung gần nhất để loại khung nhận sai.
    * Phải giữ ổn định ``hold`` giây mới kích hoạt (tránh bắn nhầm khi đổi tay).
    * Một số cử chỉ lặp lại khi giữ; bình thuốc cần giữ lâu và chỉ một lần.
    """

    def __init__(self, bindings: dict[str, Binding] = BINDINGS,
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

    def update(self, raw: Optional[str], now: float) -> Optional[Binding]:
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
            self.progress = min(1.0, held / binding.hold)
            if held >= binding.hold:
                self.last_fire = now
                return binding
        elif binding.repeat:
            self.progress = min(1.0, (now - self.last_fire) / binding.repeat)
            if now - self.last_fire >= binding.repeat:
                self.last_fire = now
                return binding
        else:
            self.progress = 1.0
        return None


# -----------------------------------------------------------------------------
# Bộ điều khiển chạy nền
# -----------------------------------------------------------------------------
class GestureController:
    """Mở webcam ở luồng nền và phát ``GestureEvent`` cho game."""

    PREVIEW_W, PREVIEW_H = 320, 240

    def __init__(self, camera_index: int = 0, model_dir: Optional[Path] = None) -> None:
        self.camera_index = camera_index
        self.model_path = (model_dir or Path(__file__).with_name("assets")) / MODEL_NAME
        self.available = IMPORT_ERROR is None
        self.state = "off"          # off | loading | running | error
        self.status = "Điều khiển cử chỉ đang tắt"
        if not self.available:
            self.state = "error"
            self.status = ("Thiếu thư viện (" + (IMPORT_ERROR or "").split(":")[-1].strip()
                           + "). Chạy: python -m pip install -r requirements.txt")
        self._thread: Optional[threading.Thread] = None
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self._events: deque[GestureEvent] = deque(maxlen=16)
        self._preview: Optional[tuple[bytes, int, int]] = None
        self._gesture: Optional[str] = None
        self._progress = 0.0
        self._hand = False
        self._aim = 0
        self._fps = 0.0
        self._move = 0.0
        self._nav_info = {}
        self._drawing_info = {}
        self._updated_at = 0.0
        self._shop_mode = False
        self._menu = None
        self._menu_hand = MenuHand()
        self._menu_info = {}
        self._carry_pose = None
        self._active = False
        self._context_version = 0

    # --- API cho game --------------------------------------------------------
    @property
    def enabled(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        if not self.available:
            return
        if self.enabled:
            return
        self._stop.clear()
        self.state = "loading"
        self.status = "Đang mở webcam..."
        self._thread = threading.Thread(target=self._run, name="gesture", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        thread = self._thread
        if thread is not None and thread.is_alive():
            thread.join(timeout=2.0)
        self._thread = None
        with self._lock:
            self._events.clear()
            self._preview = None
            self._menu_hand.reset()
            self._menu_info = {}
            self._carry_pose = None
            self._gesture = None
            self._progress = 0.0
            self._hand = False
            self._move = 0.0
            self._nav_info = {}
            self._drawing_info = {}
        if self.available:
            self.state = "off"
            self.status = "Điều khiển cử chỉ đang tắt"

    def toggle(self) -> None:
        if self.enabled:
            self.stop()
        else:
            self.start()

    def poll(self) -> list[GestureEvent]:
        with self._lock:
            events = list(self._events)
            self._events.clear()
        return events

    def _clear_menu(self):
        held = self._menu_hand.held
        if self._menu_hand.raw in ('one', 'open'):
            held = self._menu_hand.raw
        self._menu_hand.reset(held)
        self._menu_info = {}
        return held

    def reset_menu(self) -> None:
        """Cancel a pending confirmation when a different input device takes over."""
        with self._lock:
            if self._menu:
                self._clear_menu()
                self._events.clear()
                self._context_version += 1

    def set_context(self, active: bool, shop: bool = False, *, menu=None) -> None:
        if shop:
            menu = menu or 'market'
        if menu:
            active = False
        with self._lock:
            if (active, shop, menu) != (self._active, self._shop_mode, self._menu):
                held = self._clear_menu()
                if self._menu and not menu:
                    self._carry_pose = held
                    self._menu_hand.reset()
                elif not self._menu and menu and self._active:
                    # Opening the counter with a raised index must not arm a purchase.
                    self._menu_hand.reset('one' if menu == 'market' else None)
                self._active, self._shop_mode, self._menu = active, shop, menu
                self._context_version += 1
                self._events.clear()
                self._move = 0.0
                self._nav_info = {}
                self._drawing_info = {}
                self._gesture = None
                self._progress = 0.0

    def feed_menu_frame(self, hands, now, *, version=None) -> None:
        """Same input for recorded wrist samples and live, classified landmarks."""
        with self._lock:
            if not self._menu or (version is not None and version != self._context_version):
                return
            info = self._menu_hand.update(hands, now, story=self._menu == 'story')
            self._menu_info = info
            self._hand = info['hand']
            self._gesture = info['gesture']
            self._progress = info['progress']
            if info['action']:
                self._events.append(GestureEvent(info['action'], 'menu'))

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "state": self.state, "status": self.status, "hand": self._hand,
                "gesture": self._gesture, "progress": self._progress,
                "aim": self._aim, "fps": self._fps, "preview": self._preview,
                "move": self._move if time.monotonic()-self._updated_at < .25 and self.enabled else 0.0,
                "navigation": self._nav_info,
                "menu": self._menu_info,
                "drawing": self._drawing_info,
            }

    # --- luồng nền -----------------------------------------------------------
    def _ensure_model(self) -> bool:
        if self.model_path.exists() and self.model_path.stat().st_size > 1_000_000:
            return True
        self.status = "Đang tải mô hình bàn tay (~8 MB, chỉ lần đầu)..."
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.model_path.with_suffix(".part")
        try:
            with urllib.request.urlopen(MODEL_URL, timeout=30) as resp, open(tmp, "wb") as out:
                shutil.copyfileobj(resp, out)
            tmp.replace(self.model_path)
            return True
        except Exception as exc:  # noqa: BLE001
            tmp.unlink(missing_ok=True)
            self._fail("Không tải được mô hình. Tải thủ công file "
                       f"{MODEL_NAME} (xem README) vào thư mục assets. ({type(exc).__name__})")
            return False

    def _open_camera(self):
        backends = [cv2.CAP_DSHOW, cv2.CAP_ANY] if sys.platform == "win32" else [cv2.CAP_ANY]
        for backend in backends:
            cap = cv2.VideoCapture(self.camera_index, backend)
            if cap.isOpened():
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                return cap
            cap.release()
        return None

    def _fail(self, message: str) -> None:
        self.state = "error"
        self.status = message

    def _run(self) -> None:
        cap = None
        try:
            if not self._ensure_model():
                return
            cap = self._open_camera()
            if cap is None:
                self._fail(f"Không mở được webcam số {self.camera_index}")
                return
            options = mp_vision.HandLandmarkerOptions(
                base_options=mp_python.BaseOptions(model_asset_path=str(self.model_path)),
                running_mode=mp_vision.RunningMode.VIDEO,
                num_hands=2,
                min_hand_detection_confidence=0.6,
                min_hand_presence_confidence=0.5,
                min_tracking_confidence=0.5,
            )
            trigger = GestureTrigger()
            navigation = HandNavigation()
            drawing = AirDrawing()
            context_version = -1
            last_ts = -1
            frame_times: deque[float] = deque(maxlen=20)
            failures = 0
            with mp_vision.HandLandmarker.create_from_options(options) as landmarker:
                self.state = "running"
                self.status = "Webcam đang hoạt động"
                while not self._stop.is_set():
                    ok, frame = cap.read()
                    if not ok:
                        failures += 1
                        if failures > 60:
                            self._fail("Mất kết nối webcam")
                            return
                        time.sleep(0.02)
                        continue
                    failures = 0
                    frame = cv2.flip(frame, 1)  # gương: tay phải của bạn ở bên phải màn hình
                    height, width = frame.shape[:2]
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    ts = max(int(time.monotonic() * 1000), last_ts + 1)
                    last_ts = ts
                    result = landmarker.detect_for_video(
                        mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts)
                    now = time.monotonic()
                    pose = None
                    pts = None
                    with self._lock:
                        active, shop, version = self._active, self._shop_mode, self._context_version
                        menu, carry = self._menu, self._carry_pose
                    if version != context_version:
                        trigger.reset()
                        navigation.reset()
                        navigation.set_shop(shop)
                        drawing.reset()
                        context_version = version
                    if menu:
                        samples = []
                        for lm in result.hand_landmarks:
                            recognized = classify_hand([(p.x*width, p.y*height) for p in lm])
                            if recognized:
                                samples.append((lm[0].x, lm[0].y, recognized.gesture))
                        self.feed_menu_frame(samples, now, version=version)
                        continue
                    nav_lm = None
                    # Vai cố định theo nửa ảnh gương: trái đi, phải phép. Không đổi vai khi mất tay.
                    for lm in result.hand_landmarks:
                        if lm[0].x < .48:
                            nav_lm = lm
                        elif lm[0].x > .52:
                            pts = [(p.x * width, p.y * height) for p in lm]
                            pose = classify_hand(pts)
                    nav_pose = classify_hand([(p.x*width,p.y*height) for p in nav_lm]) if nav_lm else None
                    nav_gesture = nav_pose.gesture if nav_pose else None
                    if carry:
                        # A menu confirmation is not an attack or another shop interaction.
                        repeated = False
                        if nav_gesture == carry:
                            nav_gesture, repeated = None, True
                        if pose and pose.gesture == carry:
                            pose, repeated = None, True
                        if not repeated:
                            with self._lock:
                                if version == self._context_version:
                                    self._carry_pose = None
                    tip=(pts[8][0]/width,pts[8][1]/height) if pts else None
                    drawing_action = drawing.update(tip, bool(pose and pose.gesture=='one'),
                                                    nav_gesture if active and not shop else None,now)
                    drawing_busy=drawing.drawing or drawing.armed_at is not None
                    if not shop and nav_gesture == 'four':
                        nav_gesture = 'open'
                    navigating = active and nav_lm and not drawing_busy and not drawing_action
                    wrist = (nav_lm[0].x, nav_lm[0].y) if navigating else None
                    nav = navigation.update(wrist, nav_gesture, now)
                    if active and not shop and not drawing_busy and not drawing_action:
                        binding = trigger.update(pose.gesture if pose else None, now)
                    else:
                        trigger.reset()
                        binding = None
                    frame_times.append(now)
                    fps = 0.0
                    if len(frame_times) > 1 and frame_times[-1] > frame_times[0]:
                        fps = (len(frame_times) - 1) / (frame_times[-1] - frame_times[0])
                    preview = self._make_preview(rgb, result.hand_landmarks,nav,drawing)
                    with self._lock:
                        # An in-flight frame may belong to a closed shop, a
                        # paused game or the previous level. Discard it whole.
                        if version != self._context_version or self._stop.is_set():
                            continue
                        self._preview = preview
                        self._hand = pose is not None
                        self._gesture = trigger.current
                        self._progress = trigger.progress
                        self._aim = pose.aim if pose else 0
                        self._fps = fps
                        self._move = nav['move'] if active and not shop else 0.0
                        self._updated_at = now
                        self._nav_info = nav
                        self._drawing_info = {'active':drawing.drawing,'message':drawing.message,'hands':len(result.hand_landmarks)}
                        if drawing_action and active and not shop:
                            self._events.append(GestureEvent(drawing_action,'drawing',pose.aim if pose else 0))
                        if nav['action'] and active:
                            self._events.append(GestureEvent(nav['action'], 'navigation'))
                        if binding is not None and pose is not None:
                            self._events.append(GestureEvent(binding.action, trigger.current or "", pose.aim))
        except Exception as exc:  # noqa: BLE001
            self._fail(f"Lỗi cử chỉ: {type(exc).__name__}: {exc}")
        finally:
            if cap is not None:
                cap.release()
            if self.state == "running":
                self.state = "off"
                self.status = "Điều khiển cử chỉ đang tắt"

    def _make_preview(self, rgb, hands, navigation, drawing) -> tuple[bytes, int, int]:
        small = cv2.resize(rgb, (self.PREVIEW_W, self.PREVIEW_H), interpolation=cv2.INTER_AREA)
        cv2.line(small,(160,0),(160,240),(220,220,220),1)
        cv2.putText(small,'MOVE / SHOP',(5,18),cv2.FONT_HERSHEY_SIMPLEX,.4,(100,255,180),1)
        cv2.putText(small,'DRAW / MAGIC',(165,18),cv2.FONT_HERSHEY_SIMPLEX,.4,(255,195,100),1)
        for landmarks in hands:
            pts = [(int(p.x * self.PREVIEW_W), int(p.y * self.PREVIEW_H)) for p in landmarks]
            color=(100,255,180) if landmarks[0].x<.5 else (255,195,100)
            for a, b in HAND_CONNECTIONS:
                cv2.line(small, pts[a], pts[b], color, 2, cv2.LINE_AA)
            for x, y in pts:
                cv2.circle(small, (x, y), 3, (255, 220, 90), -1, cv2.LINE_AA)
        center=navigation.get('center')
        if center:
            c=(int(center[0]*320),int(center[1]*240))
            locked = navigation['dash_locked']
            color = (255,195,100) if locked else (100,255,180)
            cv2.circle(small,c,25,color,1,cv2.LINE_AA)
            for side in (-1,1):
                a, b = (30, 10) if locked else (19, 32)
                cv2.arrowedLine(small, (c[0]+side*a,c[1]), (c[0]+side*b,c[1]), color, 2, cv2.LINE_AA, tipLength=.45)
            if navigation['dash_progress']:
                cv2.ellipse(small,c,(25,25),-90,0,360*navigation['dash_progress'],(255,230,125),3,cv2.LINE_AA)
            cv2.circle(small,(c[0]+round(navigation['move']*22),c[1]),5,color,-1)
        trail=[(round(x*320),round(y*240)) for x,y in drawing.points]
        for a,b in zip(trail,trail[1:]):cv2.line(small,a,b,(255,230,125),3,cv2.LINE_AA)
        return small.tobytes(), self.PREVIEW_W, self.PREVIEW_H
