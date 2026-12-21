"""GestureKit 00-core/fingers.js, thứ tự cái → út trên ảnh gương."""
from math import dist, isfinite


def finger_state(points):
    if len(points) != 21 or not all(len(p) == 2 and all(map(isfinite, p)) for p in points):
        return None

    def d(a, b):
        return dist(points[a], points[b])

    size = d(0, 9)
    if size < 8 or d(5, 17) < .12 * size:
        return None

    def straight(i):
        return d(i-3, i) / max(.001, d(i-3, i-2) + d(i-2, i-1) + d(i-1, i))

    thumb = (straight(4) > .83 and d(4, 2) > size * .34 and d(4, 9) > size * .52
             and d(4, 17) > d(3, 17) + size * .04)
    fingers = [straight(i) > .85 and d(0, i) > d(0, i-2) + size * .12
               and d(i, i-3) > size * .36 for i in (8, 12, 16, 20)]
    return (thumb, *fingers)
