from pathlib import Path
import time
import sys
from types import SimpleNamespace
from typing import Optional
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


def blink_state(result):
    if len(result.face_blendshapes) != 1:
        return None
    scores = {c.category_name: c.score for c in result.face_blendshapes[0]}
    pair = [scores.get('eyeBlink'+side) for side in ('Left','Right')]
    if None in pair:
        return None
    if min(pair) >= .60:
        return True
    if max(pair) <= .35:
        return False
    return None


def open_face(path):
    options = mp_vision.FaceLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=str(path)),
        running_mode=mp_vision.RunningMode.VIDEO, num_faces=1,
        output_face_blendshapes=True)
    return mp_vision.FaceLandmarker.create_from_options(options)


def pick_hand(hands, prefer=None, handedness=None):
    """Chọn tay theo nhãn MediaPipe; dự phòng theo vị trí trên ảnh đã lật gương."""
    hands = list(hands or ())
    if not hands or not prefer:
        return hands[:1] if prefer else hands
    labels = []
    for group in handedness or ():
        if group:
            labels.append(str(group[0].category_name).lower())
    wanted = prefer.lower()
    chosen = [hand for hand, label in zip(hands, labels) if label == wanted]
    if chosen:
        return chosen[:1]
    if wanted == "right":
        return ([hand for hand in hands if hand[0].x >= .5] or
                [max(hands, key=lambda hand: hand[0].x)])[:1]
    if wanted == "left":
        return ([hand for hand in hands if hand[0].x < .5] or
                [min(hands, key=lambda hand: hand[0].x)])[:1]
    return hands[:1]


class Camera:
    def __init__(self, camera_index=0, *, num_hands=2, face_tracking=True, prefer_hand=None,
                 mirror_preview_only=False):
        self.camera_index = camera_index
        self.num_hands = num_hands
        self.face_tracking = face_tracking
        self.prefer_hand = prefer_hand
        self.mirror_preview_only = mirror_preview_only
        self.handedness = ()
        self.eyes_closed = None
        self.eye_error = None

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

    def frames(self, model_path, stop, version=lambda: 0, watch_eyes=lambda: False, track_hands=lambda: True):
        """Trả ảnh gương RGB và mốc, luôn nhả camera khi kết thúc."""
        if IMPORT_ERROR:
            raise RuntimeError(IMPORT_ERROR)
        cap = self._open_camera()
        if cap is None:
            raise RuntimeError(f'Không mở được webcam số {self.camera_index}')
        face = None
        try:
            if self.face_tracking:
                try:
                    face = open_face(Path(model_path).with_name('face_landmarker.task'))
                except Exception as exc:
                    self.eye_error = str(exc)
            options = mp_vision.HandLandmarkerOptions(
                base_options=mp_python.BaseOptions(model_asset_path=str(model_path)),
                running_mode=mp_vision.RunningMode.VIDEO,
                num_hands=self.num_hands,
                min_hand_detection_confidence=0.6,
                min_hand_presence_confidence=0.5,
                min_tracking_confidence=0.5,
            )
            last_ts = -1
            failures = 0
            with mp_vision.HandLandmarker.create_from_options(options) as landmarker:
                while not stop.is_set():
                    frame_id = version()
                    ok, frame = cap.read()
                    if not ok:
                        yield frame_id, None, [], time.monotonic()
                        failures += 1
                        if failures > 60:
                            raise RuntimeError("Webcam đã ngắt kết nối")
                            return
                        time.sleep(0.02)
                        continue
                    failures = 0
                    if not self.mirror_preview_only:
                        frame = cv2.flip(frame, 1)
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    ts = max(int(time.monotonic() * 1000), last_ts + 1)
                    last_ts = ts
                    result = (landmarker.detect_for_video(
                        mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts)
                        if track_hands() else None)
                    hands = pick_hand(result.hand_landmarks if result else (),
                                      self.prefer_hand,
                                      getattr(result, 'handedness', None))
                    # Nhãn khớp thứ tự landmark; không đổi tuple mà frames() trả về.
                    groups = getattr(result, 'handedness', ()) or ()
                    self.handedness = tuple(
                        groups[i][0].category_name if i < len(groups) and groups[i] else None
                        for i in range(len(hands))
                    ) if not self.prefer_hand else ()
                    if self.mirror_preview_only:
                        # Giữ nhãn tay từ ảnh gốc; chỉ lật ảnh hiển thị và tọa độ.
                        rgb = cv2.flip(rgb, 1)
                        hands = [[SimpleNamespace(x=1-p.x, y=p.y, z=p.z) for p in hand]
                                 for hand in hands]
                    self.eyes_closed = None
                    if face is not None and watch_eyes():
                        try:
                            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                            self.eyes_closed = blink_state(face.detect_for_video(image, ts))
                        except Exception as exc:
                            self.eye_error = str(exc)
                            face.close()
                            face = None
                    now = time.monotonic()
                    yield frame_id, rgb, hands, now
        finally:
            cap.release()
            if face is not None:
                face.close()
