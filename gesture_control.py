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
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Optional, Sequence
from hand_navigation import HandNavigation
from menu_hand import MenuHand
from hand_actions import Binding, BINDINGS, ACTIONS, STROKES, CONFIG, PAIRS, CONFIG_ERROR, POSES
from gesture_kit import Engine, HoldTrigger, HandPose, classify_hand
from gesture_kit.camera import Camera, cv2, IMPORT_ERROR, MODEL_NAME, MODEL_URL

# Ánh xạ cử chỉ -> hành động và chống nhiễu
# -----------------------------------------------------------------------------
@dataclass(frozen=True)
class GestureEvent:
    action: str
    gesture: str
    aim: int = 0
    token: str = field(default='', compare=False)


class GestureTrigger(HoldTrigger):
    def __init__(self, bindings=BINDINGS, window=CONFIG['window'], min_votes=CONFIG['hold_votes']):
        super().__init__(bindings, window, min_votes)


# -----------------------------------------------------------------------------
# Bộ điều khiển chạy nền
# -----------------------------------------------------------------------------
class GestureController:
    """Mở webcam ở luồng nền và phát ``GestureEvent`` cho game."""

    PREVIEW_W, PREVIEW_H = 320, 240
    COMMAND_HOLD = .45
    DEFAULT_POSES = {key: key for key in ('fist', 'one', 'two', 'open', 'thumb')}

    def __init__(self, camera_index: int = 0, model_dir: Optional[Path] = None) -> None:
        self.camera_index = camera_index
        self.hand_fx_level = 1
        self.reduced_motion = False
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
        self._carry_release = None
        self._poses = self.DEFAULT_POSES.copy()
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
        self._stick_wrist = self._right_wrist = None
        self._right_was_present = False
        self._command = self._left_raw = None
        self._command_fired = False
        self._progress = 0.
        self.history.clear()
        self._nav_info = {}
        self._drawing_info = {}
        self.mode = 'Menu' if not self._active else 'Hành động'
        self.hint = 'Chờ tay'
        self._updated_at = self._move = 0.
        self._gesture = None
        self._hand = False

    def set_poses(self, mapping):
        """Map physical left-hand poses to roles. The right hand keeps its own binds."""
        with self._lock:
            if self._poses != mapping:
                self._poses = dict(mapping)
                if self._active:
                    self.cancel_input()

    def set_menu_poses(self, mapping):
        with self._lock:
            previous = self._menu_hand.poses
            self._menu_hand.set_poses(mapping)
            if self._menu and self._menu_hand.poses != previous:
                self._context_version += 1
                self._events.clear()
                self._menu_info = {}

    def _split_hands(self, samples):
        # A drag may cross the camera's midline. Follow the closest wrist until
        # the grip is released, excluding the other hand if it is already known.
        left = [s for s in samples if s[0][0][0] < .48]
        if self.nav.center is not None and self._stick_wrist is not None:
            nearby = []
            for row in samples:
                wrist = row[0][0]
                distance = math.dist(wrist, self._stick_wrist)
                if distance > .24:
                    continue
                if (wrist[0] > .52 and self._right_wrist is not None
                        and math.dist(wrist, self._right_wrist) < distance):
                    continue
                nearby.append((distance, row))
            if nearby:
                left = [min(nearby, key=lambda pair: pair[0])[1]]
        l = left[0] if len(left) == 1 else None
        right = [s for s in samples if s is not l and s[0][0][0] > .52]
        r = right[0] if len(right) == 1 else None
        self._right_wrist = r[0][0] if r else None
        return l, r, bool(right)

    def _left_pose(self, sample):
        if not sample:
            return None
        _, pose, pts = sample
        raw = pose.gesture
        # One partly exposed knuckle can look like an extended middle/ring/little
        # finger. Exclude intentional pointing and thumbs-up, especially mid-stroke.
        uncertain = raw is None or raw == 'one' and self.nav.center is not None
        if (uncertain and sum(pose.fingers) == 1 and not pose.thumb_out
                and self._poses.get('fist') == 'fist'):
            tip = 8 + 4 * pose.fingers.index(True)
            reach = 1.4 if raw is None else 1.25
            if math.dist(pts[tip], pts[0]) < reach * math.dist(pts[tip-2], pts[0]):
                raw = 'fist'
        if raw not in self._poses:
            raw = {'gun': 'one', 'four': 'open'}.get(raw, raw)
        return raw

    def _command_frame(self, control, now):
        if (not control and self._command and self._command_fired
                and now - self._command_seen < self.nav.TRACK_GRACE):
            return True
        if not control or not control.startswith('cmd_') or self.pen.busy:
            self._command = None
            return False
        self._command_seen = now
        if control != self._command:
            self._command, self._command_at, self._command_fired = control, now, False
            self.history.clear()
        self.motion.reset()
        self.trigger.reset()
        self.pair_trigger.reset()
        self.nav.reset()
        self._move, self._nav_info, self._drawing_info = 0., {}, {}
        self._fist_at = None
        self._hand = True
        self._gesture = self._left_raw
        self.history.append(self._gesture)
        self._progress = min(1., (now-self._command_at) / self.COMMAND_HOLD)
        if not self._command_fired and self._progress >= 1.-1e-9:
            self._events.append(GestureEvent(control, 'navigation'))
            self._command_fired = True
        self.mode = 'Lệnh'
        self.hint = 'Hạ tay trái' if self._command_fired else 'Giữ tay trái để xác nhận'
        return True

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
                self._events.append(GestureEvent(binding.action, 'pair', self._aim, 'pair.'+pose))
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
            # The kit filters per image half. On a drag, both hands can share a
            # half. Filter the stick vector instead of blending their landmarks.
            if self.nav.center is not None:
                self.engine.tracker.previous.clear()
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
            l, r, right_visible = self._split_hands(samples)
            self._left_raw = self._left_pose(l)
            control = self._poses.get(self._left_raw)
            pose = r[1].gesture if r else None
            if self._carry_pose:
                physical_left = l[1].gesture if l else None
                carried = {self._carry_pose, 'gun'} if self._carry_pose == 'one' else {self._carry_pose}
                if physical_left in carried or self._left_raw in carried:
                    control = None
                if pose in carried:
                    pose = None
                if any(s[1].gesture in carried for s in samples) or self._left_raw in carried:
                    self._carry_release = None
                elif any(s[1].gesture for s in samples):
                    # A definite change of pose releases immediately. Only a
                    # missing or unclassified hand needs the dropout grace.
                    self._carry_pose = self._carry_release = None
                elif self._carry_release is None:
                    self._carry_release = now
                elif now - self._carry_release >= .12:
                    self._carry_pose = self._carry_release = None
            self._aim = r[1].aim if r else 0
            if self._command_frame(control, now):
                return
            if self._pair_frame(control, pose, right_visible, now):
                return
            # A newly raised right hand replaces steering immediately. A hand
            # already visible during steering must not cast on a tracking gap.
            if control is None and self.nav.center is not None and (not r or self._right_was_present):
                paused = self.nav.suspend(now)
                if paused:
                    self._nav_info, self._move = paused, 0.
                    self._gesture, self._hand = None, bool(samples)
                    self.hint = 'Đưa tay trái trở lại'
                    self.history.append(None)
                    return
            if control and l[1].gesture != control:
                l = (l[0], replace(l[1], gesture=control), l[2])
            burst_ready = self._burst_ready(pose, r[0][0] if r else None, now)
            events = self.engine.process(l if control else None, r if pose or (self.pen.drawing and r and not r[1].gesture) else None, now,
                                         block=control in ('fist','one'), eyes_closed=eyes_closed)
            busy = self.engine.drawing
            stroke = next((e.name for e in events if e.kind=='drawing' and e.name in STROKES),None)
            moving = not busy and control in ('fist','one')
            palm = None
            if moving:
                # Match the halo and the control point even as the wrist rotates.
                palm = tuple(sum(l[0][i][axis] for i in (0, 5, 9, 13, 17)) / 5
                             for axis in (0, 1))
            self._stick_wrist = l[0][0] if moving and control == 'fist' else None
            self._right_was_present = right_visible
            nav = self.nav.update(palm, 'open' if control == 'fist' else control, now,
                                  aspect=width / height, smooth=True)
            self._nav_info, self._move = nav, nav['move']
            self._drawing_info = dict(active=self.pen.drawing,message=self.pen.message,hands=len(hands))
            current = self._left_raw if moving or not r else pose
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
                if busy:
                    confirm = next((k for k,v in self._poses.items() if v == 'thumb'), 'thumb')
                    if confirm != 'thumb':
                        self.hint = self.pen.message.replace('giơ cái trái', 'cái trái').replace('ngón cái trái', 'cái trái')
                        self.hint = self.hint.replace('cái trái', POSES.get(confirm, confirm).lower()+' trái')
                        self._drawing_info['message'] = self.hint
                if stroke: self._events.append(GestureEvent(STROKES[stroke],'drawing',self._aim,'draw.'+stroke))
                if nav['action']: self._events.append(GestureEvent(nav['action'],'navigation'))
                return
            self.mode = 'Hành động'
            action = next((e.name for e in events if e.kind=='motion'), None)
            self.hint = self.motion.hint
            if action == 'burst' and not burst_ready:
                self.hint = 'Nắm ngắn, giữ yên rồi xòe'
                return
            if action: self._events.append(GestureEvent(action,'motion',self._aim,'motion.'+action))
            for event in events:
                if event.kind == 'hold':
                    binding = BINDINGS[event.name]
                    self._events.append(GestureEvent(binding.action,event.name,self._aim,'hold.'+event.name))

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
        held = self._menu_hand.carry_pose()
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
                    self._carry_release = None
                    self._menu_hand.reset()
                elif not self._menu and menu and self._active:
                    # Opening the counter with a raised index must not arm a purchase.
                    guard = self._left_raw if self._command or menu == 'market' else None
                    self._menu_hand.reset(guard or ('one' if menu == 'market' else None))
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
            live = time.monotonic() - self._updated_at < .25 and self.enabled
            return {
                "tracking_live": live,
                "mode":self.mode, "hint":self.hint, "confidence":self.history.count(self._gesture)/self.history.maxlen if self._gesture else 0.,
                "state": self.state, "status": self.status, "hand": self._hand,
                "gesture": self._gesture, "progress": self._progress,
                "aim": self._aim, "fps": self._fps, "preview": self._preview,
                "move": self._move if live else 0.0,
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
                preview = self._make_preview(rgb, self.pen.points, hands)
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

    @staticmethod
    def _hand_light(image, center, radius, color, angle, opacity, *, pen=False):
        # Limit the translucent layers to a small patch around the hand.
        x, y = center
        h, w = image.shape[:2]
        pad = radius + 9
        left, top = max(0, x-pad), max(0, y-pad)
        if left >= w or top >= h or x+pad <= 0 or y+pad <= 0:
            return
        patch = image[top:y+pad+1, left:x+pad+1]
        origin = (x-left, y-top)
        layer = patch.copy()
        cv2.circle(layer, origin, radius, color, 10, cv2.LINE_AA)
        cv2.addWeighted(layer, .20, patch, .80, 0, dst=layer)
        cv2.circle(layer, origin, radius, (28, 31, 51), 3, cv2.LINE_AA)
        cv2.circle(layer, origin, radius, color, 2, cv2.LINE_AA)
        if pen:
            cv2.circle(layer, origin, 4, (255, 253, 233), -1, cv2.LINE_AA)
        else:
            inner = round(radius * .71)
            cv2.ellipse(layer, origin, (inner, inner), angle, 0, 275, color, 1, cv2.LINE_AA)
            for i in range(12):
                a = math.radians(angle + 30*i)
                dx, dy = math.cos(a), math.sin(a)
                start, end = radius + 3, radius + (7 if i % 3 == 0 else 5)
                cv2.line(layer, (round(origin[0]+start*dx), round(origin[1]+start*dy)),
                         (round(origin[0]+end*dx), round(origin[1]+end*dy)), color, 1, cv2.LINE_AA)
        cv2.addWeighted(layer, opacity, patch, 1-opacity, 0, dst=patch)

    def _make_preview(self, rgb, points, hands=()) -> tuple[bytes, int, int]:
        src_h, src_w = rgb.shape[:2]
        scale = min(self.PREVIEW_W / src_w, self.PREVIEW_H / src_h)
        w, h = max(1, round(src_w * scale)), max(1, round(src_h * scale))
        small = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_AREA)
        trail = [(round(x*(w-1)), round(y*(h-1))) for x, y in points]
        level = max(0, min(3, self.hand_fx_level))
        opacity = (0., .30, .55, .85)[level]
        reduced = self.reduced_motion
        now = 0. if reduced else time.monotonic()
        angle = (now * 36) % 360
        pen_active = False
        for hand in hands if level else ():
            if len(hand) != 21 or not all(math.isfinite(p.x) and math.isfinite(p.y) for p in hand):
                continue
            palm = [hand[i] for i in (0, 5, 9, 13, 17)]
            # The camera is already mirrored. Use the same side as feed_frame.
            left = hand[0].x < .5
            if trail and not left:
                pen_active = True
                continue
            center = (round(sum(p.x for p in palm) * (w-1)/5),
                      round(sum(p.y for p in palm) * (h-1)/5))
            span = math.hypot((hand[0].x-hand[9].x)*w, (hand[0].y-hand[9].y)*h)
            radius = max(10, min(21, round(span * .62)))
            pose = classify_hand([(p.x*w, p.y*h) for p in hand])
            closed = pose is not None and pose.gesture == 'fist'
            if closed:
                radius = round(radius * .65)
            color = (80, 248, 221) if left else (255, 184, 74)
            self._hand_light(small, center, radius, color, angle if left else -angle, opacity)
            if level == 3 and not reduced and pose and not closed:
                for i, raised in enumerate(pose.fingers):
                    if raised:
                        tip = hand[8 + i*4]
                        phase = (now * 1.5 + i*.29) % 1
                        pixel = (round(tip.x*(w-1) + 2*math.sin(phase*math.tau)),
                                 round(tip.y*(h-1) - 9*phase))
                        cv2.circle(small, pixel, 1, color, -1, cv2.LINE_AA)
        # Keep the ink above both halos and align the nib with the filtered tip.
        if trail:
            for color, width in (((27, 19, 43), 7), ((255, 230, 125), 3)):
                if len(trail) == 1:
                    cv2.circle(small, trail[0], width//2, color, -1, cv2.LINE_AA)
                for a, b in zip(trail, trail[1:]):
                    cv2.line(small, a, b, color, width, cv2.LINE_AA)
            if pen_active:
                self._hand_light(small, trail[-1], 7, (255, 184, 74), 0, opacity, pen=True)
        return small.tobytes(), w, h
