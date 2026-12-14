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
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Sequence
from hand_navigation import HandNavigation
from menu_hand import MenuHand
from hand_actions import Binding, BINDINGS, ACTIONS, STROKES, CONFIG, PAIRS, CONFIG_ERROR
from gesture_kit import Engine, HoldTrigger, HAND_CONNECTIONS, HandPose, classify_hand
from gesture_kit.camera import Camera, cv2, IMPORT_ERROR, MODEL_NAME, MODEL_URL

# Ánh xạ cử chỉ -> hành động và chống nhiễu
# -----------------------------------------------------------------------------
@dataclass(frozen=True)
class GestureEvent:
    action: str
    gesture: str
    aim: int = 0


class GestureTrigger(HoldTrigger):
    def __init__(self, bindings=BINDINGS, window=CONFIG['window'], min_votes=CONFIG['hold_votes']):
        super().__init__(bindings, window, min_votes)


# -----------------------------------------------------------------------------
# Bộ điều khiển chạy nền
# -----------------------------------------------------------------------------
class GestureController:
    """Mở webcam ở luồng nền và phát ``GestureEvent`` cho game."""

    PREVIEW_W, PREVIEW_H = 320, 240

    def __init__(self, camera_index: int = 0, model_dir: Optional[Path] = None) -> None:
        self.camera_index = camera_index
        self.model_path = (model_dir or Path(__file__).with_name("assets")) / MODEL_NAME
        self.available = IMPORT_ERROR is None and not CONFIG_ERROR
        self.state = "off"          # off | loading | running | error
        self.status = "Điều khiển cử chỉ đang tắt"
        if CONFIG_ERROR:
            self.state, self.status = 'error', CONFIG_ERROR
        elif not self.available:
            self.state = "error"
            self.status = ("Thiếu thư viện (" + (IMPORT_ERROR or "").split(":")[-1].strip()
                           + "). Chạy: python -m pip install -r requirements.txt")
        self._thread: Optional[threading.Thread] = None
        self._stop = threading.Event()
        self._lock = threading.RLock()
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
        for key, value in CONFIG['menu'].items():
            if key.isupper() and hasattr(MenuHand, key):
                setattr(self._menu_hand, key, value)
        self._menu_info = {}
        self._carry_pose = None
        self._active = False
        self._context_version = 0
        self.engine = Engine(ACTIONS, holds=BINDINGS)
        self.motion, self.nav, self.pen = self.engine.motion, HandNavigation(), self.engine.pen
        self.nav.STEER_HOLD = CONFIG['navigation']['hold']
        self.nav.DEADZONE = CONFIG['navigation']['deadzone']
        self.trigger = self.engine.trigger = GestureTrigger()
        self.pair_trigger = GestureTrigger(PAIRS)
        self.history = deque(maxlen=CONFIG['window'])
        self.reset_input()

    def reset_input(self):
        self.engine.reset()
        self.nav.reset()
        self.trigger.reset()
        self.pair_trigger.reset()
        self._pair_locked = False
        self._release_at = None
        self._fist_at = None
        self._progress = 0.
        self.history.clear()
        self._nav_info = {}
        self._drawing_info = {}
        self.mode = 'Menu' if not self._active else 'Hành động'
        self.hint = 'Chờ tay'
        self._updated_at = self._move = 0.
        self._gesture = None
        self._hand = False

    def _pair_frame(self, control, pose, right_visible, now):
        # Keep the modifier latched when the left hand drops first. Otherwise
        # releasing B/N/Z would cast Q/X/E from the remaining right hand.
        active = control == CONFIG['pair']['left'] and not self.pen.busy
        if self._pair_locked:
            if right_visible:
                self._release_at = None
            elif self._release_at is None:
                self._release_at = now
            elif now - self._release_at >= CONFIG['pair']['release']:
                self._pair_locked = False
                self._release_at = None
        if not active:
            if self.pair_trigger.history and right_visible:
                self._pair_locked = True
            self.pair_trigger.reset()
        if not (active or self._pair_locked) or control in ('fist', 'one') or self.pen.busy:
            return False
        self.motion.reset()
        self.trigger.reset()
        self.nav.reset()
        self._move, self._nav_info = 0., {}
        self._fist_at = None
        if self.mode != 'Hai tay':
            self.history.clear()
        self.mode = 'Hai tay'
        self._gesture = pose
        self.history.append(pose)
        self._hand = active or right_visible
        if not self._pair_locked:
            binding = self.pair_trigger.update(pose, now) if pose in PAIRS else None
            if pose not in PAIRS:
                self.pair_trigger.reset()
            if binding:
                self._events.append(GestureEvent(binding.action, 'pair', self._aim))
                self._pair_locked = True
                self.pair_trigger.reset()
        self._progress = self.pair_trigger.progress
        self.hint = ('Hạ tay phải để làm lượt mới' if self._pair_locked else
                     PAIRS[pose].label if pose in PAIRS else 'Giữ 2 ngón trái, chọn bằng tay phải')
        return True

    def _burst_ready(self, pose, wrist, now):
        # Check the full path, not just the offset at the instant of opening.
        limits = CONFIG['burst']
        if pose == 'fist' and self._fist_at is None:
            self._fist_at, self._fist_origin, self._dragged = now, wrist, False
        if self._fist_at is None:
            return False
        if wrist is not None and math.dist(self._fist_origin, wrist) > limits['max_drift']:
            self._dragged = True
        age = now - self._fist_at
        if pose != 'fist':
            self._fist_at = None
        return (pose == 'open' and not self._dragged and
                limits['min_seconds'] <= age <= limits['max_seconds'])

    def feed_frame(self, hands, now, width, height, version=None, *, eyes_closed=None):
        if CONFIG_ERROR:
            return
        with self._lock:
            if version is not None and (version != self._context_version or self._stop.is_set()): return
            if not 0 <= now-self._updated_at <= .26: self.reset_input()
            self._updated_at = now
            samples = self.engine.tracker.update(hands,width,height)
            if self._menu:
                self.feed_menu_frame([(*h[0],'one' if p.gesture=='gun' else p.gesture) for h,p,_ in samples],now)
                self.hint = 'Menu khóa phép'
                self.history.append(self._gesture)
                return
            if not self._active:
                self.hint = 'Đang dừng nhận phép'
                self._hand = bool(samples)
                self._gesture = samples[0][1].gesture if samples else None
                self.history.append(self._gesture)
                return
            left = [row for row in samples if row[0][0][0]<.48]
            right = [row for row in samples if row[0][0][0]>.52]
            l = left[0] if len(left)==1 else None
            r = right[0] if len(right)==1 else None
            control = l[1].gesture if l else None
            pose = r[1].gesture if r else None
            if self._carry_pose:
                if self._carry_pose not in (control,pose): self._carry_pose=None
                if self._carry_pose==control: control=None
                if self._carry_pose==pose: pose=None
            self._aim = r[1].aim if r else 0
            if self._pair_frame(control, pose, bool(right), now):
                return
            burst_ready = self._burst_ready(pose, r[0][0] if r else None, now)
            events = self.engine.process(l if control else None, r if pose or (self.pen.drawing and r and not r[1].gesture) else None, now,
                                         block=control in ('fist','one'), eyes_closed=eyes_closed)
            busy = self.engine.drawing
            stroke = next((STROKES.get(e.name) for e in events if e.kind=='drawing'),None)
            moving = not busy and control in ('fist','one')
            nav = self.nav.update(l[0][0] if moving else None,'open' if control=='fist' else control,now)
            self._nav_info, self._move = nav, nav['move']
            self._drawing_info = dict(active=self.pen.drawing,message=self.pen.message,hands=len(hands))
            current = control if moving or not r else pose
            if self.mode != ('Vẽ' if busy else 'Di chuyển' if moving else 'Hành động'):
                self.history.clear()
            self._gesture = current
            self._hand = bool(samples)
            self.history.append(self._gesture)
            self._progress = self.trigger.progress
            if busy or moving:
                self._fist_at = None
                self.motion.reset()
                self.trigger.reset()
                self.mode = 'Vẽ' if busy else 'Di chuyển'
                self.hint = self.pen.message if busy else 'Thả tay trái để dùng phép'
                if stroke: self._events.append(GestureEvent(stroke,'drawing',self._aim))
                if nav['action']: self._events.append(GestureEvent(nav['action'],'navigation'))
                return
            self.mode = 'Hành động'
            action = next((e.name for e in events if e.kind=='motion'), None)
            self.hint = self.motion.hint
            if action == 'burst' and not burst_ready:
                self.hint = 'Nắm ngắn, giữ yên rồi xòe'
                return
            if action: self._events.append(GestureEvent(action,'motion',self._aim))
            for event in events:
                if event.kind == 'hold':
                    binding = BINDINGS[event.name]
                    self._events.append(GestureEvent(binding.action,event.name,self._aim))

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
            self.reset_input()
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

    def cancel_input(self):
        with self._lock:
            self._context_version += 1
            self._events.clear()
            self.reset_input()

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
                self.reset_input()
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
                "mode":self.mode, "hint":self.hint, "confidence":self.history.count(self._gesture)/self.history.maxlen if self._gesture else 0.,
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

    def _fail(self, message: str) -> None:
        self.state = "error"
        self.status = message

    def _run(self) -> None:
        try:
            if not self._ensure_model():
                return
            frame_times = deque(maxlen=20)
            camera = Camera(self.camera_index)
            for version,rgb,hands,now in camera.frames(self.model_path,self._stop,lambda: self._context_version, lambda: self.pen.drawing):
                if rgb is None:
                    self.cancel_input()
                    continue
                self.state = 'running'
                self.status = 'Mắt chưa sẵn sàng · Dùng cái trái' if camera.eye_error else 'Webcam đang hoạt động'
                height,width = rgb.shape[:2]
                self.feed_frame([[(p.x,p.y) for p in h] for h in hands],now,width,height,version,eyes_closed=camera.eyes_closed)
                frame_times.append(now)
                preview = self._make_preview(rgb,hands,self._nav_info,self.pen)
                with self._lock:
                    if version == self._context_version and not self._stop.is_set():
                        self._preview = preview
                        if len(frame_times)>1:
                            self._fps = (len(frame_times)-1)/(now-frame_times[0])
        except Exception as exc:  # noqa: BLE001
            self._fail(f"Lỗi cử chỉ: {type(exc).__name__}: {exc}")
        finally:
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
