"""Eight original, phase-timed ultimate spell studies for the training room."""
from math import cos, pi, sin, tau

import pygame


DURATION = 1.65
_BEATS = {
    "FIREWAVE": (.48, .68, .88),
    "FROSTLANCE": (.74,),
    "THUNDERCLAP": (.54, .78, 1.02),
    "GROUNDBREAK": (.44, .62, .80, .98),
    "HOLYSMITE": (.72,),
    "SHADOWRIFT": (.50, .80),
    "BLADESTORM": (.48, .66, .84, 1.02),
    "SPIRITBARRAGE": (.40, .58, .76, .94, 1.12),
}
_PALE = (255, 250, 222)
_INK = (15, 14, 30)


def _sat(value):
    return max(0., min(1., value))


def _ease(value):
    value = _sat(value)
    return 1 - (1 - value) ** 3


def _at(x, y):
    return 200 + round(x), 204 - round(y)


def _poly(surface, color, *points):
    pygame.draw.polygon(surface, color, [_at(x, y) for x, y in points])


def _line(surface, color, width, *points):
    if len(points) > 1:
        pygame.draw.lines(surface, color, False, [_at(x, y) for x, y in points], max(1, round(width)))


def _oval(surface, color, x, y, rx, ry, width=0):
    px, py = _at(x, y)
    rect = (px - round(rx), py - round(ry), max(1, round(rx * 2)), max(1, round(ry * 2)))
    pygame.draw.ellipse(surface, color, rect, max(0, round(width)))


def _star(surface, color, x, y, radius):
    outer = max(1, radius)
    _poly(surface, color, (x, y + outer), (x + 2, y + 2), (x + outer, y),
          (x + 2, y - 2), (x, y - outer), (x - 2, y - 2), (x - outer, y), (x - 2, y + 2))


def _impact(surface, x, age, color, size=76):
    if not 0 <= age < .38:
        return
    p = _ease(age / .24)
    radius = 8 + size * p
    _oval(surface, color, x, 3, radius, 8 * (1 - age / .45), max(1, 4 * (1 - age / .38)))
    _oval(surface, _PALE, x, 3, radius * .68, 4 * (1 - age / .40), 1)
    for i in range(11):
        a = tau * i / 11 + .19
        d = radius * (1 - age / .48)
        _poly(surface, color if i % 2 else _PALE, (x + 4 * cos(a), 6 + 4 * sin(a)),
              (x + d * cos(a), 5 + d * .42 * sin(a)),
              (x + (d + 12) * cos(a + .05), 2 + (d + 12) * .42 * sin(a + .05)))
    if age < .075:
        _star(surface, _PALE, x, 14, round(20 * (1 - age / .075)))


def _firewave(surface, t):
    fire, ember, gold = (190, 35, 23), (255, 94, 25), (255, 214, 92)
    for index, beat in enumerate(_BEATS["FIREWAVE"]):
        p = _ease((t - (beat - .46)) / .46)
        x = -146 + p * 150
        if -160 < x < 24:
            width = 40 + 20 * sin(p * pi)
            points = [(x - width, 0), (x - width * .72, 19), (x - width * .64, 40),
                      (x - width * .39, 29), (x - width * .26, 69), (x - width * .04, 45),
                      (x + width * .12, 87), (x + width * .31, 51), (x + width * .62, 65),
                      (x + width * .55, 32), (x + width, 0)]
            _poly(surface, fire, *points)
            _line(surface, ember, 5, *[(x + u * width, v * (1 - .1 * index))
                                       for u, v in [(-1, 2), (-.62, 27), (-.25, 36), (.12, 72), (.42, 47), (.82, 50)]])
            _line(surface, gold, 2, (x - width * .46, 4), (x - width * .17, 24),
                  (x + width * .12, 58), (x + width * .35, 36))
            _oval(surface, (255, 119, 28, 125), x, 10, 38, 12)
        _impact(surface, 0, t - beat, gold, 64 + index * 7)
    for i in range(19):
        phase = (t * 2.2 + i * .173) % 1
        x = -155 + i * 17 + 12 * sin(t * 4 + i)
        y = 8 + phase * 76
        _poly(surface, ember if i % 2 else gold, (x - 2, y), (x, y + 9), (x + 3, y - 1), (x + 1, y - 7))


def _frostlance(surface, t):
    ice, edge, deep = (42, 130, 214), (126, 230, 255), (27, 67, 144)
    hit = _BEATS["FROSTLANCE"][0]
    travel = _ease(t / hit)
    px = -135 + 135 * travel
    py = 23 + 9 * sin(travel * pi)
    for i in range(7):
        a = i * tau / 7 + t * 5
        r = 22 + 10 * sin(t * 9 + i)
        _poly(surface, edge if i % 2 else ice, (px + r * cos(a), py + r * sin(a)),
              (px + (r + 11) * cos(a + .13), py + (r + 11) * sin(a + .13)),
              (px + (r + 2) * cos(a + .34), py + (r + 2) * sin(a + .34)))
    trail = [(px - 135 * i / 12, py - 4 * sin(i * .7 + t * 7)) for i in range(13)]
    _line(surface, deep, 12, *trail)
    _line(surface, ice, 7, *trail)
    _line(surface, edge, 2, *trail)
    _poly(surface, deep, (px - 29, py - 11), (px + 13, py - 8), (px + 34, py),
          (px + 13, py + 8), (px - 29, py + 11), (px - 19, py))
    _poly(surface, ice, (px - 23, py - 7), (px + 12, py - 5), (px + 31, py),
          (px + 11, py + 4), (px - 23, py + 7))
    _poly(surface, _PALE, (px + 8, py - 2), (px + 29, py), (px + 8, py + 2))
    for i in range(8):
        a = i * tau / 8 + t * 3
        _line(surface, edge, 2, (0 + 14 * cos(a), 14 + 8 * sin(a)),
              (0 + 35 * cos(a), 14 + 18 * sin(a)), (0 + 48 * cos(a), 12 + 12 * sin(a)))
    _impact(surface, 0, t - hit, edge, 90)
    if t > hit:
        p = _sat((t - hit) / .52)
        for i in range(13):
            a = tau * i / 13 + i * .07
            r = 22 + 105 * p + (i % 3) * 9
            cx, cy = r * cos(a), 4 + r * .42 * sin(a)
            _poly(surface, edge if i % 2 else ice, (cx, cy + 10), (cx + 5 * cos(a), cy),
                  (cx - 3 * sin(a), cy - 17), (cx - 5 * cos(a), cy))


def _thunderclap(surface, t):
    gold, blue = (255, 214, 95), (88, 190, 255)
    _oval(surface, (35, 58, 111), 0, 132, 70, 18)
    for i in range(7):
        x = -55 + i * 18 + 4 * sin(t * 7 + i)
        y = 135 + 5 * sin(t * 9 + i * 2)
        _oval(surface, (77, 105, 166), x, y, 20, 10)
        _oval(surface, (163, 200, 255), x - 3, y + 4, 7, 3)
    for index, beat in enumerate(_BEATS["THUNDERCLAP"]):
        age = t - beat
        tx = (-58, 7, 59)[index]
        if -.42 < age < .32:
            travel = _ease((age + .42) / .42)
            end_y = 122 - 117 * travel
            pts = [(tx, 126), (tx - 18, 104), (tx + 9, 91), (tx - 12, 70),
                   (tx + 13, 54), (tx - 4, 36), (tx + 8, end_y)]
            _line(surface, (26, 91, 180), 11, *pts)
            _line(surface, blue, 6, *pts)
            _line(surface, _PALE, 2, *pts)
            for branch in (-1, 1):
                _line(surface, gold, 2, (tx + 3, 63), (tx + branch * 19, 52), (tx + branch * 24, 41))
        _impact(surface, tx, age, gold, 49)
    if .48 < t < 1.28:
        a = _sat((t - .48) / .8)
        _oval(surface, (87, 180, 255), 0, 4, 36 + 72 * a, 8 + 8 * a, 2)


def _groundbreak(surface, t):
    rock, molten, gold = (107, 68, 48), (211, 108, 53), (255, 209, 121)
    for index, beat in enumerate(_BEATS["GROUNDBREAK"]):
        p = _ease((t - (beat - .43)) / .43)
        end = -149 + p * 149
        _line(surface, (53, 37, 47), 9, (-150, 2), (end - 40, 2), (end - 18, 9), (end, 0))
        _line(surface, molten, 3, (-150, 2), (end - 41, 2), (end - 19, 8), (end, 0))
        for i in range(6):
            x = -138 + i * 25
            reach = _sat((end - x + 20) / 34)
            h = (18 + 8 * (i % 3)) * reach
            _poly(surface, rock, (x - 11, 0), (x - 8, h * .55), (x - 4, h),
                  (x + 1, h * .47), (x + 9, h * .72), (x + 12, 0))
            _poly(surface, gold if i % 3 == 0 else molten, (x - 3, h * .2), (x - 3, h * .75),
                  (x, h * .91), (x + 4, h * .42))
        for i in range(8):
            x = end - 18 + i * 5
            _poly(surface, rock if i % 2 else gold, (x, 4), (x + 3, 8 + i % 4 * 3), (x + 8, 3))
        _impact(surface, 0, t - beat, gold, 62 + index * 6)


def _holysmite(surface, t):
    gold, pale, amber = (255, 202, 83), (255, 253, 223), (210, 139, 35)
    drop = _ease(t / .72)
    y = 168 - 134 * drop
    for i in range(16):
        a = tau * i / 16 + t * 1.6
        r = 43 + 8 * sin(t * 8 + i)
        _poly(surface, gold if i % 3 else pale, (r * cos(a), 128 + r * .34 * sin(a)),
              ((r + 14) * cos(a + .08), 128 + (r + 14) * .34 * sin(a + .08)),
              ((r + 2) * cos(a + .21), 128 + (r + 2) * .34 * sin(a + .21)))
    _oval(surface, gold, 0, 128, 56, 18, 2)
    _oval(surface, pale, 0, 128, 43, 12, 1)
    if t < 1.18:
        width = 11 + 37 * _ease((t - .5) / .23)
        _poly(surface, (112, 77, 31), (-width, 146), (-width * .62, y + 16),
              (width * .62, y + 16), (width, 146))
        _poly(surface, gold, (-width * .7, 146), (-width * .40, y + 15),
              (width * .38, y + 15), (width * .72, 146))
        _poly(surface, pale, (-width * .23, 146), (-width * .13, y + 15),
              (width * .14, y + 15), (width * .24, 146))
        for i in range(9):
            x = -width + i * width / 4
            _line(surface, (255, 240, 166), 1, (x, y + 20), (x * 1.16, 146))
    _impact(surface, 0, t - _BEATS["HOLYSMITE"][0], pale, 98)
    for i in range(17):
        a = tau * i / 17 - t * 1.1
        r = 64 + 44 * ((t * .76 + i * .13) % 1)
        _star(surface, gold if i % 2 else pale, r * cos(a), 16 + r * .40 * sin(a), 3 + i % 3)


def _shadowrift(surface, t):
    violet, red, pink = (100, 44, 177), (241, 48, 105), (255, 151, 206)
    _oval(surface, (28, 11, 52, 150), 0, 54, 73, 48)
    for side, beat in zip((-1, 1), _BEATS["SHADOWRIFT"]):
        age = t - beat
        if -.48 < age < .48:
            p = _ease((age + .48) / .48)
            x = side * (85 - 92 * p)
            tilt = 19 * sin(t * 10 + side)
            points = [(x - 36, -18), (x - 13 + tilt, 13), (x + 6, 54),
                      (x + 23 - tilt, 82), (x + 34, 112)]
            _line(surface, (35, 10, 70), 18, *points)
            _line(surface, violet, 11, *points)
            _line(surface, red, 5, *points)
            _line(surface, pink, 1, *points)
            for i in range(5):
                y = -3 + i * 20
                _line(surface, violet, 2, (x - 25, y), (x - 8, y + 7), (x + 18, y - 4))
        _impact(surface, side * 3, age, pink, 71)
    for i in range(12):
        a = tau * i / 12 + t * 2.5
        r = 38 + 14 * sin(t * 8 + i)
        _poly(surface, pink if i % 3 == 0 else violet, (r * cos(a), 51 + r * sin(a)),
              ((r + 13) * cos(a + .07), 51 + (r + 13) * sin(a + .07)),
              ((r + 2) * cos(a + .21), 51 + (r + 2) * sin(a + .21)))


def _bladestorm(surface, t):
    steel, blue, white = (49, 100, 174), (91, 205, 255), (233, 251, 255)
    for i in range(12):
        a = tau * i / 12 + t * 5.5
        r = 28 + 41 * _ease(t / .42)
        x, y = r * cos(a), 43 + r * .42 * sin(a)
        dx, dy = cos(a + pi / 2), sin(a + pi / 2)
        tip = (x + dx * 28, y + dy * 28)
        tail = (x - dx * 21, y - dy * 21)
        _poly(surface, _INK, (tail[0] - dy * 5, tail[1] + dx * 5), tip,
              (tail[0] + dy * 5, tail[1] - dx * 5), (x, y))
        _poly(surface, steel, (tail[0] - dy * 3, tail[1] + dx * 3), tip,
              (tail[0] + dy * 2, tail[1] - dx * 2), (x, y))
        _line(surface, white, 1, (x, y), (tip[0] - dx * 5, tip[1] - dy * 5))
    for index, beat in enumerate(_BEATS["BLADESTORM"]):
        age = t - beat
        if -.30 < age < .24:
            p = _ease((age + .30) / .30)
            r = 18 + p * 88
            points = [(r * cos(a), 43 + r * .43 * sin(a)) for a in [tau * i / 48 for i in range(49)]]
            _line(surface, (32, 70, 130), 9, *points)
            _line(surface, blue, 4, *points)
            _line(surface, white, 1, *points)
        _impact(surface, 0, age, blue, 52 + index * 4)


def _spiritbarrage(surface, t):
    mint, teal, violet = (121, 255, 221), (35, 173, 165), (124, 106, 244)
    beats = _BEATS["SPIRITBARRAGE"]
    for i, beat in enumerate(beats):
        side = -1 if i % 2 == 0 else 1
        age = t - beat
        if -.4 < age < .4:
            p = _ease((age + .4) / .4)
            x = side * (147 - 145 * p)
            y = 30 + 13 * sin((p + i * .17) * pi)
            _oval(surface, (19, 51, 87, 170), x, y + 1, 20, 22)
            _oval(surface, teal, x, y + 3, 15, 18)
            _poly(surface, mint, (x - 13, y + 7), (x - 20, y + 23), (x - 3, y + 16),
                  (x, y + 11), (x + 4, y + 17), (x + 21, y + 22), (x + 13, y + 4))
            _oval(surface, _INK, x, y + 8, 8, 5)
            _oval(surface, _PALE, x - 4, y + 8, 2, 3)
            _oval(surface, _PALE, x + 4, y + 8, 2, 3)
            for j in range(4):
                yy = y - j * 9
                _line(surface, violet if j % 2 else mint, 3 - j // 2,
                      (x - 8 + j * 3, yy - 10), (x + 8 - j * 4, yy - 23))
        _impact(surface, 0, age, mint, 49 + i * 4)
    for i in range(18):
        a = tau * i / 18 + t * 1.7
        r = 45 + 24 * sin(t * 7 + i)
        _star(surface, mint if i % 2 else violet, r * cos(a), 34 + r * .38 * sin(a), 2 + i % 3)


_DRAW = {
    "FIREWAVE": _firewave, "FROSTLANCE": _frostlance,
    "THUNDERCLAP": _thunderclap, "GROUNDBREAK": _groundbreak,
    "HOLYSMITE": _holysmite, "SHADOWRIFT": _shadowrift,
    "BLADESTORM": _bladestorm, "SPIRITBARRAGE": _spiritbarrage,
}


def draw(surface, key, x, y, age, facing):
    """Draw a phase-synchronized spell around its impact point."""
    if key not in _DRAW or not 0 <= age < DURATION:
        return
    layer = pygame.Surface((401, 228), pygame.SRCALPHA)
    _DRAW[key](layer, age)
    fade = min(_sat(age / .08), _sat((DURATION - age) / .25))
    layer.set_alpha(round(255 * fade))
    if facing < 0:
        layer = pygame.transform.flip(layer, True, False)
    surface.blit(layer, (round(x) - 200, round(y) - 204))
