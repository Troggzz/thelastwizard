"""Giữ giao diện nhận nét cũ cho game."""
from hand_actions import STROKES
from gesture_kit.strokes import AirDrawing as Pen, recognize as match, resample, templates, TEMPLATES


def recognize(points):
    return STROKES.get(match(points))


class AirDrawing(Pen):
    # API cũ cho bản phát lại. Webcam dùng trực tiếp Engine.
    def __init__(self):
        super().__init__(legacy_fist=True)

    def update(self, *args, **kwargs):
        return STROKES.get(super().update(*args, **kwargs))
