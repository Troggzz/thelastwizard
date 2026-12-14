"""Bộ nhận độc lập cho các tab webcam. Không truyền nhãn đích vào bộ phân loại."""
from collections import deque
from importlib import import_module
from importlib.util import find_spec
from math import isfinite

from .lab_poses import Palm, hand

_GROUPS = {}
CARDS = []
for _group, _file in enumerate(('lab_poses','lab_actions','lab_objects','lab_pairs'),1):
    if find_spec('.'+_file, __package__):
        _module = import_module('.'+_file, __package__)
        _GROUPS[_group] = _module.detect
        CARDS.extend(_module.CARDS)


class Detector:
    def __init__(self,group,enabled=None):
        self.group = group
        self.set_enabled(enabled)

    def set_enabled(self,names):
        self.enabled = None if names is None else set(names)
        self.reset()

    def reset(self):
        self.history = deque(maxlen=220)
        self.locked = None
        self.released = None

    def update(self,hands,now):
        if not isfinite(now) or (self.history and not 0 <= now-self.history[-1][0] <= .30):
            self.reset()
            if not isfinite(now):
                return None
        try:
            palms = sorted((Palm(h) for h in hands),key=lambda p:p.x)
        except (TypeError,ValueError):
            palms = []
        if len(palms) != (2 if self.group==4 else 1):
            self.history.clear()
            if self.released is None:
                self.released = now
            if now-self.released >= .15:
                self.reset()
            return None
        if self.released is not None and now-self.released >= .15:
            self.reset()
        self.released = None
        self.history.append((now,palms))
        while now-self.history[0][0] > 1.8:
            self.history.popleft()
        if self.locked and self.group!=1:
            return None
        match = _GROUPS[self.group](self.history)
        if match is None or self.locked == match:
            return None
        if self.enabled is None or match in self.enabled:
            self.locked = match
            return match
