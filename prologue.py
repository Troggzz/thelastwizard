"""Four short, skippable memories for the 480 x 270 story canvas."""
from math import cos, sin, tau

import pygame

from campaign import MEMORIES
from ending import NIGHT, GOLD, CREAM, _ease, _glow, _mix, _spark, _valley, _pupil

SCENE = 2.5
DURATION = (len(MEMORIES) + 1) * SCENE
SEALS = ((108, 250, 172), (198, 140, 255), (112, 224, 255), (255, 119, 72))


def _sky(s, high, low):
    for y in range(0, 270, 3):
        s.fill(_mix(high, low, min(1, y / 180)), (0, y, 480, 3))


def _mage(s, frames, x, foot, height, t):
    src = frames[int(t * 4) % 2]
    w = round(src.get_width() * height / src.get_height())
    s.blit(pygame.transform.scale(src, (w, height)), (x - w // 2, foot - height))


def _embers(s, t, n):
    for i in range(n):
        x = round((i * 139 + 21 * t + 11 * sin(i + t * 4)) % 480)
        y = round(198 - (i * 73 + t * (28 + i % 31)) % 208)
        s.fill(GOLD if i % 4 else CREAM, (x, y, 1 + i % 2, 1 + i % 3))


def _fall(s, t, villain):
    blast = _ease((t - .50) / .94)
    _sky(s, (22, 12, 41), (255, 88, 41))
    _glow(s, 240, 94, 130, (130, 54, 18))
    # The guild spires frame the four broken seals.
    for d in (-1, 1):
        for i in range(7):
            x = 240 + d * (75 + 29 * i)
            y = (137, 82, 109, 98, 58, 102, 64)[i] + round(blast * (i * 7 % 26))
            w = 16 + 4 * (i % 3)
            color = (58 - i * 5, 21, 45)
            s.fill(color, (x - w, y, 2 * w, 204 - y))
            pygame.draw.polygon(s, color, ((x - w - 5, y), (x, y - 49 - i % 2 * 19), (x + w + 5, y)))
            s.fill((164, 54, 42), (x - d * w, y, 2, 195 - y))
            for v in range(y + 7, 183, 21):
                for u in range(x - w + 7, x + w - 3, 10):
                    s.fill((248, 104 + int(44 * sin(u + t * 6)), 40), (u, v, 3, 9))
    for i in range(23):
        x = i * 23
        h = int(11 + 21 * (1 + sin(i + t * 5)))
        pygame.draw.polygon(s, (191, 53, 35), ((x - 20, 196), (x + 7, 194 - h), (x + 14, 196)))
    s.blit(villain, (240 - villain.get_width() // 2, 178 - villain.get_height() + round(3 * sin(t * 4))))
    pygame.draw.ellipse(s, NIGHT, (112, 174, 256, 46))
    for i, color in enumerate(SEALS):
        angle = tau * (i / 4 + .125) + .09 * sin(t * 3)
        for k in range(20):
            spread = blast * (1 - k / 20)
            x = round(240 + cos(angle) * (53 + 131 * spread))
            y = round(93 + sin(angle) * (42 + 52 * spread))
            pygame.draw.circle(s, _mix(NIGHT, color, 1 - k / 20), (x, y), max(1, 4 - k // 4))
        x = round(240 + cos(angle) * (53 + 131 * blast))
        y = round(93 + sin(angle) * (42 + 52 * blast))
        _glow(s, x, y, 34, tuple(v // 2 for v in color))
        pygame.draw.polygon(s, color, ((x, y - 14), (x + 9, y), (x, y + 14), (x - 9, y)))
        _spark(s, x, y, 6, CREAM)
    _embers(s, t, 74)


def _door(s, t, frames):
    _sky(s, (25, 23, 49), (82, 55, 76))
    for i in range(12):
        for j in range(10):
            s.fill((43 + (i + j) % 4 * 4, 35, 58), (j * 54 - 27 * (i % 2), i * 18, 52, 16))
    for radius, color in ((91, NIGHT), (87, (121, 83, 79)), (79, NIGHT), (73, (192, 56, 34))):
        pygame.draw.circle(s, color, (151, 75), radius)
        s.fill(color, (151 - radius, 75, radius * 2, 121))
    for i in range(12):
        x = 79 + i * 12
        h = 77 + 37 * sin(i * 5 + t * 5)
        pygame.draw.polygon(s, (254, 136, 41), ((x, 190), (x + 9, 175 - h), (x + 12, 190)))
    _glow(s, 150, 95, 144, (180, 64, 13))
    s.fill(NIGHT, (0, 179, 480, 22))
    for i in range(3):
        s.fill((74 - 12 * i, 50 - 7 * i, 67), (23 - i * 8, 180 + 6 * i, 412 + i * 16, 5))
    # Elder's shield faces the burning door. The other hand passes the staff.
    center = (161, 109)
    for r in (64, 69):
        pygame.draw.circle(s, CREAM, center, r, 1)
    for i in range(8):
        a = t * .6 + tau * i / 8
        b = a + tau * 3 / 8
        start = (161 + 64 * cos(a), 109 + 64 * sin(a))
        pygame.draw.line(s, GOLD, start, (161 + 64 * cos(b), 109 + 64 * sin(b)))
        _spark(s, *start, 5, CREAM)
    # Lean into the ward. Keep the pupil's own staff attached to his sprite.
    transfer = _ease((t - .25) / 1.3)
    pupil = 295 + round(26 * transfer)
    x = 207 + round(2 * sin(t * 6))
    def poly(c, *pts):
        pygame.draw.polygon(s, c, [(x + u, y) for u, y in pts])
    def arm(pts):
        for col, width, dy in ((NIGHT, 22, 0), ((29, 65, 92), 17, 0),
                               ((51, 115, 123), 12, -2), ((112, 178, 163), 3, -6)):
            pygame.draw.lines(s, col, False, [(u, y + dy) for u, y in pts], width)
        u, y = pts[-1]
        pygame.draw.circle(s, NIGHT, (u, y), 8)
        pygame.draw.circle(s, GOLD, (u, y), 7)
        pygame.draw.circle(s, (229, 159, 109), (u, y), 5)
        s.fill(CREAM, (u - 3, y - 4, 5, 2))
    arm(((x, 107), (176, 119), (157, 93)))
    poly(NIGHT, (-17, 94), (11, 86), (30, 100), (47, 138), (73, 174),
         (46, 170), (52, 182), (2, 186), (-12, 181), (-33, 184), (-5, 140))
    poly((29, 57, 83), (-14, 96), (10, 89), (27, 102), (43, 138), (67, 171),
         (37, 164), (48, 180), (7, 182), (-8, 178), (-28, 181), (-2, 139))
    poly((37, 99, 113), (-12, 96), (20, 100), (31, 136), (42, 177), (11, 181),
         (7, 150), (-8, 172), (-24, 179), (0, 140))
    poly((90, 152, 145), (-9, 97), (8, 103), (17, 136), (7, 153), (-15, 173), (2, 136))
    poly((23, 49, 75), (24, 124), (40, 167), (30, 162), (36, 177), (19, 151))
    poly(GOLD, (-13, 96), (-8, 93), (14, 144), (23, 176), (47, 174), (48, 177), (20, 180))
    poly((112, 60, 62), (-2, 132), (32, 125), (35, 132), (0, 139))
    poly(GOLD, (8, 130), (15, 126), (21, 132), (14, 138))
    poly(NIGHT, (-21, 85), (-14, 62), (0, 57), (17, 68), (19, 87), (42, 95), (19, 105), (-13, 96))
    poly((168, 96, 74), (-18, 74), (7, 71), (6, 91), (-17, 93))
    poly((244, 168, 109), (-17, 77), (-4, 73), (-8, 89), (-23, 86), (-17, 83))
    poly((149, 161, 175), (-22, 77), (-17, 63), (-7, 55), (12, 57), (24, 71), (20, 83), (37, 96),
         (15, 92), (21, 99), (1, 91), (-1, 71))
    poly(CREAM, (-22, 76), (-17, 62), (-6, 55), (11, 57), (19, 63), (8, 62),
         (19, 73), (3, 66), (3, 76), (-5, 70))
    poly((210, 218, 212), (7, 69), (22, 77), (16, 80), (28, 91), (11, 84))
    poly((128, 153, 175), (-20, 87), (-9, 90), (3, 80), (8, 98), (-11, 117), (-15, 124), (-20, 114), (-25, 117))
    poly(CREAM, (-19, 87), (-8, 89), (-4, 85), (-12, 103), (-13, 97), (-23, 111))
    poly((208, 215, 219), (-2, 87), (4, 91), (0, 101), (-14, 118))
    s.fill(NIGHT, (x - 16, 80, 6, 3))
    s.fill(CREAM, (x - 17, 77, 8, 2))
    arm(((x + 16, 105), (x + 35, 130), (pupil - 25, 126)))
    _glow(s, 157, 93, 46, (90, 168, 179))
    _spark(s, 157, 93, 8, CREAM)
    _mage(s, frames, pupil, 184, 78, t)
    _glow(s, pupil - 24, 124, 23, (92, 42, 126))
    _spark(s, pupil - 24, 124, 4, CREAM)
    _pupil(s, t, escaping=True)
    _embers(s, t, 34)


def _regret(s, t, frames):
    _valley(s, 1, t)
    s.fill((97, 119, 179), special_flags=pygame.BLEND_RGB_MULT)
    pygame.draw.circle(s, (184, 209, 230), (311, 52), 26)
    _glow(s, 311, 52, 63, (48, 47, 31))
    pygame.draw.polygon(s, NIGHT, ((0, 112), (92, 140), (248, 171), (316, 199), (0, 199)))
    _mage(s, frames, 196, 162, 103, t)
    # The lantern dies in the rain, leaving a trail of smoke.
    x, y = 262, 157
    pygame.draw.circle(s, NIGHT, (x, y - 14), 6, 2)
    s.fill(NIGHT, (x - 10, y - 10, 20, 28))
    light = 1 - _ease((t - .43) / 1.27)
    s.fill(_mix((51, 56, 83), GOLD, light), (x - 7, y - 7, 14, 20))
    _glow(s, x, y, 62, tuple(round(c * light) for c in (201, 116, 36)))
    for i in range(16):
        a = (i * 5 + 28 * t) % 73
        u = x + round(4 * sin(i + 2 * t) + .4 * a)
        s.fill((151, 162, 194), (u, y - 20 - a, 2 + i % 4, 1))
    for i in range(121):
        u = (i * 97 - 84 * t) % 480
        v = (i * 61 + t * (166 + i % 14)) % 203
        pygame.draw.line(s, (103, 131, 169), (u, v), (u - 3, v + 6))


def _reveal(s, t, frames):
    _sky(s, (9, 14, 29), (26, 49, 68))
    _glow(s, 348, 140, 139, (49, 46, 90))
    for radius in (76, 81):
        pygame.draw.circle(s, (141, 123, 114), (348, 121), radius, 1)
    for i in range(24):
        a = tau * i / 24 + t * .16
        _spark(s, 348 + 81 * cos(a), 121 + 81 * sin(a), 2 if i % 6 else 6, GOLD)
    _mage(s, frames, 348, 204, 158, t)
    fog = pygame.Surface((480, 270), pygame.SRCALPHA)
    for i in range(48):
        x = (i * 71 + (10 + i % 6) * t) % 639 - 148
        y = 168 + (i * 31) % 57 + 4 * sin(i + t) - (1 - _ease(t / 1.1)) * 80
        pygame.draw.ellipse(fog, (146, 186, 203, 23 + i % 8 * 5), (x, y, 154, 29))
    s.blit(fog, (0, 0))
    s.fill(NIGHT, (0, 222, 480, 48))
    pygame.draw.line(s, GOLD, (36, 120), (87, 120), 2)


def draw(s, elapsed, game, text, title_font, normal, small):
    scene = min(len(MEMORIES), int((elapsed + 1e-9) / SCENE))
    t = max(0., elapsed - scene * SCENE)
    frames = game.skin_frames_left[game.equipped_skin]
    if scene == 0:
        _fall(s, t, game.boss_sprites['fire'][0])
    elif scene == 1:
        _door(s, t, frames)
    elif scene == 2:
        _regret(s, t, game.skin_frames[game.equipped_skin])
    else:
        _reveal(s, t, frames)
    if scene < len(MEMORIES):
        heading, line = MEMORIES[scene]
        s.fill(NIGHT, (0, 194, 480, 76))
        s.fill((139, 103, 81), (0, 194, 480, 1))
        text(s, heading, 240, 208, GOLD, small, True)
        text(s, line, 240, 226, CREAM, normal, True)
    else:
        text(s, 'HỌC TRÒ CUỐI CÙNG CỦA HỘI', 36, 65, GOLD, small)
        text(s, 'ELANDOR', 34, 82, CREAM, title_font)
        text(s, '“Con sẽ tìm đủ bốn mảnh.”', 36, 134, CREAM, normal)
    # Brief fades affect the drawing only so text stays readable on every frame.
    shade = round(255 * (.45 + .55 * _ease(t / .18)))
    if shade < 255:
        s.fill((shade,) * 3, special_flags=pygame.BLEND_RGB_MULT)
    for i in range(len(MEMORIES) + 1):
        x = 20 + i * 31
        s.fill((68, 65, 90), (x, 250, 27, 2))
        if i <= scene:
            s.fill(GOLD, (x, 250, 27 if i < scene else round(27 * t / SCENE), 2))
    text(s, 'Enter / Space / Nhấp chuột   ·   Bỏ qua', 367, 251, (207, 200, 187), small, True)
