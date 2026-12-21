"""Camera một tay của game; DTW chạy ngoài luồng Pygame và ngoài khóa."""
from types import SimpleNamespace
import time

from gesture_control import Camera, GestureController, GestureEvent, IMPORT_ERROR
from v41_air_spells import recognize_spell
from v41_solo_hand import SoloHand


class SoloGestureController(GestureController):
    one_hand = True

    def __init__(self, camera_index=0, model_dir=None):
        self.solo = SoloHand()
        self._solo_snapshot = {}
        self._result_until = 0.
        super().__init__(camera_index, model_dir)
        # Các thiết lập bộ cử chỉ cũ không chi phối chế độ một tay.
        self.available = IMPORT_ERROR is None
        if self.available:
            self.state, self.status = "off", "Camera đang tắt (G để bật)"

    def reset_input(self):
        self.solo.reset()
        self.pen = SimpleNamespace(busy=False)
        self._updated_at = self._move = self._result_until = 0.
        self._solo_snapshot = {"solo_mode": "move", "solo_hint": "Đưa tay phải vào khung"}

    def set_context(self, active, shop=False, *, menu=None, training=None, has_target=None):
        active = bool(active and not shop and not menu)
        with self._lock:
            if self._active != active:
                self._active = active
                self.cancel_input()

    def cancel_drawing(self):
        with self._lock:
            if not self.pen.busy:
                return False
            self.cancel_input()
            return True

    def report_result(self, text):
        with self._lock:
            self._solo_snapshot["solo_result"] = text
            self._result_until = time.monotonic() + 1.8

    def feed_frame(self, hands, now, width, height, version=None, **_):
        """Nhận tối đa một tay; giữ mã phiên để hủy kết quả khi game đổi cảnh."""
        with self._lock:
            epoch = self._context_version
            if not self._active or (version is not None and version != epoch):
                return
            # Không giữ cạnh nhảy/niệm từ trước khi mất tay hoặc khựng camera.
            if len(hands) != 1 or now - self._updated_at >= .25:
                self._events.clear()
            data = self.solo.update(hands[0] if len(hands) == 1 else None, now, width / height)
            self._updated_at, self._move = now, data["move"]
            self.pen.busy = bool(data.get("points"))
            self._solo_snapshot.update(solo_mode=data["mode"], solo_hint=data["hint"],
                                       solo_points=data.get("points", ()),
                                       solo_fingers=data.get("finger_count"))
            if data["jump"]:
                self._events.append(GestureEvent("jump", "solo"))
            if data["fingers"]:
                self.report_result(f"Đã nhận {data['fingers']} ngón")
                self._events.append(GestureEvent(f"slot:{data['fingers']}", "solo"))
        if data["stroke"] is None:
            return
        label = recognize_spell(data["stroke"])
        with self._lock:
            if epoch != self._context_version or not self._active or self._stop.is_set():
                return
            if label is None:
                self.report_result("Không nhận ra nét — không tung phép")
            else:
                self._events.append(GestureEvent(f"rune:{label}", "solo"))

    def poll(self):
        with self._lock:
            if not self._active or time.monotonic() - self._updated_at >= .25:
                self._events.clear()
            return super().poll()

    def snapshot(self):
        with self._lock:
            live = self.enabled and self._active and time.monotonic() - self._updated_at < .25
            result = dict(self._solo_snapshot, move=self._move if live else 0,
                          tracking_live=live, state=self.state, status=self.status, preview=self._preview)
            if not live:
                result.update(solo_points=(), solo_fingers=None)
                if self.state != "running":
                    result["solo_hint"] = self.status
                elif self._active:
                    result["solo_hint"] = "Chờ tay phải · đưa tay phải vào khung"
            if not live or time.monotonic() >= self._result_until:
                result.pop("solo_result", None)
            return result

    def _run(self):
        try:
            if not self._ensure_model():
                return
            camera = Camera(self.camera_index, num_hands=1, face_tracking=False, prefer_hand='right')
            for epoch, rgb, hands, now in camera.frames(
                    self.model_path, self._stop, lambda: self._context_version,
                    track_hands=lambda: self._active):
                if rgb is None:
                    self.cancel_input()
                    continue
                self.state, self.status = "running", "Webcam tay phải đang hoạt động"
                height, width = rgb.shape[:2]
                self.feed_frame(hands, now, width, height, epoch)
                # Preview nhỏ cho giao diện (chỉ tay phải).
                draw = SimpleNamespace(points=list(self._solo_snapshot.get('solo_points', ())))
                preview = self._make_preview(rgb, draw.points, hands)
                with self._lock:
                    if epoch == self._context_version and not self._stop.is_set():
                        self._preview = preview
        except Exception as exc:
            self._fail(f"Lỗi webcam: {exc}")
        finally:
            if self.state == "running":
                self.state, self.status = "off", "Camera đang tắt"
            self.cancel_input()