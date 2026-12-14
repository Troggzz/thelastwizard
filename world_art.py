"""Cached pixel landscapes. All scenery is behind the actors, with feet at y=200."""
import math
import random

import pygame
import day_cycle
import environment_layers as landscape

_CACHE = {}
CYCLE_SECONDS = day_cycle.CYCLE_SECONDS
# Day zenith, horizon, far ridge, masonry, shadow, road, sunlit edge.
_PALETTES = (
    ((34, 102, 129), (255, 227, 144), (75, 143, 137), (38, 95, 92), (13, 43, 51), (57, 91, 67), (171, 196, 99)),
    ((75, 66, 126), (255, 183, 124), (145, 103, 124), (83, 65, 93), (34, 30, 53), (88, 69, 79), (209, 148, 101)),
    ((45, 95, 158), (215, 250, 247), (111, 159, 193), (59, 99, 143), (23, 46, 78), (100, 142, 171), (224, 244, 249)),
    ((62, 31, 68), (255, 123, 55), (154, 66, 65), (86, 42, 55), (35, 22, 39), (76, 50, 59), (195, 101, 65)),
    ((37, 30, 76), (171, 152, 249), (91, 83, 151), (58, 54, 107), (22, 22, 53), (65, 61, 100), (178, 172, 244)),
)


def _mix(a, b, t):
    return tuple(round(u + (v-u)*t) for u, v in zip(a, b))


def _poly(s, c, pts):
    pygame.draw.polygon(s, c, [(int(x), int(y)) for x, y in pts])


def _sky(area, night):
    rng = random.Random(79 + area)
    top, horizon = _PALETTES[area][:2]
    if night:
        top = (11, 14, 42)
        horizon = ((62, 169, 177), (141, 117, 198), (93, 212, 215), (237, 68, 63), (162, 149, 241))[area]
    s = pygame.Surface((480, 200))
    for y in range(0, 200, 2):
        s.fill(_mix(top, horizon, min(1, y/142)**1.3), (0, y, 480, 2))
    if night:
        for i in range(111):
            x, y = rng.randrange(480), rng.randrange(115)
            c = _mix(top, (221, 249, 255), rng.uniform(.25, .94))
            s.fill(c, (x, y, 1, 1))
            if i % 13 == 0:
                s.fill(c, (x-1, y, 3, 1))
                s.fill(c, (x, y-2, 1, 5))
    if area == 4 and night:
        sx, sy = 238, 71
        light = (201, 244, 255)
        glow = pygame.Surface((480, 200), pygame.SRCALPHA)
        for r in range(74, 15, -2):
            pygame.draw.circle(glow, (*light, round(114*(1-r/74)**2)), (sx, sy), r)
        s.blit(glow, (0, 0))
        orb = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.circle(orb, light, (20, 20), 16)
        pygame.draw.circle(orb, (0, 0, 0, 0), (26, 15), 14)
        s.blit(orb, (sx-20, sy-20))
    clouds = pygame.Surface(s.get_size(), pygame.SRCALPHA)
    for _ in range(22):
        x, y = rng.randrange(-30, 460), rng.randrange(36, 125)
        c = (*horizon, rng.randrange(18, 45) if night else rng.randrange(32, 83))
        for i in range(rng.randrange(4, 10)):
            h = rng.randrange(2, 8)
            clouds.fill(c, (x+i*6, y-h, rng.randrange(12, 45), h))
        pygame.draw.ellipse(clouds, c, (x-5, y-5, rng.randrange(22, 64), 7))
    s.blit(clouds, (0, 0))
    return s


def _ridge(s, area, rng):
    if area == 1:
        landscape.cavern(s, rng)
        return
    _, horizon, far, wall, dark, _, edge = _PALETTES[area]
    for j in range(2):
        c = _mix(far, horizon, .38 if not j else .06)
        points = [(0, 200)]
        for x in range(0, s.get_width()+6, 6):
            y = 105+j*21+15*math.sin(x*.031-j*1.6)+8*math.sin(x*.081)+rng.randrange(-4, 5)
            points.append((x, y))
        _poly(s, c, points+[(s.get_width(), 200)])
    if area in (2, 3):
        for x, y in [(12, 80), (74, 50), (162, 108), (245, 78), (410, 43), (523, 87), (680, 62), (766, 85)]:
            stone = _mix(far, wall, rng.random()*.4)
            snow = (193, 223, 234) if area == 2 else (240, 102, 58)
            _poly(s, stone, [(x-97, 166), (x-34, y+41), (x-26, y+39), (x, y),
                             (x+19, y+22), (x+28, y+26), (x+92, 166)])
            _poly(s, _mix(stone, wall, .52), [(x, y), (x+12, y+39), (x+5, y+34),
                  (x+35, 158), (x+87, 158), (x+28, y+26), (x+20, y+22)])
            _poly(s, snow, [(x-48, y+57), (x-26, y+39), (x, y), (x+28, y+27),
                  (x+12, y+19), (x+18, y+37), (x-1, y+15), (x-10, y+33),
                  (x-11, y+26), (x-27, y+46), (x-23, y+38)])
            for d in range(5):
                xx, yy = x-rng.randrange(10, 41), y+55+rng.randrange(16)
                _poly(s, _mix(stone, snow, .4), [(xx, yy), (xx+12, yy-20), (xx-6, yy+5), (xx-18, yy+12)])
    else:
        for x in range(-5, s.get_width(), 11):
            y = int(126 + 9*math.sin(x*.04) + rng.randrange(-8, 8))
            c = _mix(far, wall, .31)
            if area == 0:
                _fir(s, x, 173, 190-y, c)
            else:
                s.fill(c, (x, y, 11, 60))
                if rng.random() < .28:
                    _poly(s, c, [(x-2, y), (x+5, y-rng.randrange(14, 38)), (x+13, y)])
                    s.fill(horizon, (x+4, y+4, 2, 4))
    water = _mix(far, wall, .38)
    s.fill(water, (0, 143, s.get_width(), 57))
    for _ in range(330):
        s.fill(_mix(water, horizon, rng.uniform(.04, .16)),
               (rng.randrange(s.get_width()), rng.randrange(144, 187), rng.randrange(2, 12), 1))


def _fir(s, x, y, h, c, frost=None):
    s.fill(c, (x-1, y-h+6, 3, h-6))
    for i in range(7):
        yy, w = y-h+i*h//9, int(h*(.048+i*.028))
        for side in (-1, 1):
            dx = side*w
            _poly(s, c, [(x, yy), (x+dx*.6, yy+h*.11), (x+dx*.44, yy+h*.1),
                         (x+dx, yy+h*.19), (x+dx*.6, yy+h*.17), (x+dx*.7, yy+h*.21), (x, yy+h*.16)])
            if frost:
                _poly(s, frost, [(x, yy), (x+dx*.75, yy+h*.13), (x+dx*.28, yy+h*.09),
                                 (x+dx*.4, yy+h*.14), (x, yy+h*.1)])


def _leaves(s, x, y, radius, base, sun, rng):
    landscape.spray(s, rng, x, y, radius, base, sun)


def _spire(s, area, x, y, w):
    _, horizon, far, wall, dark, _, edge = _PALETTES[area]
    body, trim = _mix(wall, far, .33), _mix(wall, edge, .5)
    light = ((167, 225, 163), (247, 177, 111), (255, 220, 146), (255, 121, 55), (137, 223, 255))[area]
    s.fill(body, (x-w, y, 2*w+1, 179-y))
    s.fill(wall, (x+2, y, w-1, 179-y))
    s.fill(trim, (x-w, y, 2, 179-y))
    _poly(s, dark, [(x-w-4, y), (x-w//2, y-w), (x, y-3*w), (x+w//2, y-w), (x+w+4, y)])
    _poly(s, wall, [(x-w-3, y-1), (x, y-3*w), (x-1, y)])
    s.fill(trim, (x-1, y-3*w-5, 2, 7))
    s.fill(light, (x-1, y-3*w-6, 2, 2))
    for yy in range(y+1, 156, 24):
        s.fill(dark, (x-w-2, yy, w*2+5, 3))
        s.fill(trim, (x-w-2, yy, w*2+5, 1))
        for xx in range(x-w+3, x+w-1, 6):
            s.fill(dark, (xx-1, yy+7, 4, 10))
            s.fill(light, (xx, yy+8, 2, 7))


def _vault(s, area, x, y, w):
    _, _, far, wall, dark, _, edge = _PALETTES[area]
    trim = _mix(far, edge, .34)
    for d in (-1, 1):
        p = x+d*w
        s.fill(wall, (p-7, y+29, 15, 164-y))
        s.fill(dark, (p+1, y+30, 6, 163-y))
        s.fill(trim, (p-6, y+30, 2, 163-y))
        for yy in range(y+39, 178, 18):
            s.fill(_mix(wall, dark, .48), (p-7, yy, 15, 1))
        for yy in (y+32, y+36, 169):
            s.fill(wall, (p-10, yy, 21, 4))
            s.fill(trim, (p-10, yy, 21, 1))
        for off, color in [(0, trim), (2, wall), (9, dark)]:
            _poly(s, color, [(x, y+off), (x+d*w*.77, y+17+off), (p+d*7, y+31+off),
                             (p-d*7, y+37+off), (x+d*w*.57, y+22+off), (x, y+11+off)])
    _poly(s, trim, [(x-5, y+1), (x, y-5), (x+5, y+1), (x, y+14)])
    if area == 1 and w > 40:
        cy = y+43
        for dx in (-16, 0, 16):
            s.fill(wall, (x+dx-1, cy+16, 3, 176-cy-16))
            s.fill(trim, (x+dx-1, cy+16, 1, 176-cy-16))
        pygame.draw.line(s, wall, (x, y+11), (x, cy), 3)
        for sign in (-1, 1):
            pygame.draw.line(s, wall, (x+sign*41, cy), (x+sign*17, cy), 4)
            pygame.draw.line(s, wall, (x+sign*41, cy+29), (x+sign*17, cy+12), 4)
        pygame.draw.circle(s, dark, (x, cy), 23)
        pygame.draw.circle(s, trim, (x, cy), 22, 1)
        for i in range(10):
            a = math.tau*i/10
            xx, yy = x+round(13*math.cos(a)), cy+round(13*math.sin(a))
            pygame.draw.circle(s, (187, 90, 88), (xx, yy), 4)
            pygame.draw.circle(s, (253, 175, 111), (xx, yy), 3, 1)
        pygame.draw.circle(s, (243, 166, 112), (x, cy), 7, 2)
        pygame.draw.circle(s, (255, 209, 156), (x, cy), 3)


def _landmarks(s, area, rng):
    _, horizon, far, wall, dark, _, edge = _PALETTES[area]
    for x in (187, 610, 1040):
        if area == 0:
            _vault(s, area, x, 68, 38)
            for d in (-1, 1):
                _leaves(s, x+d*32, 99, 16, wall, (146, 180, 77), rng)
                for i in range(7):
                    s.fill((61, 113, 73), (x+d*32+rng.randrange(-12, 12), 98, 2, rng.randrange(6, 25)))
            _leaves(s, x, 76, 19, wall, (139, 179, 81), rng)
            _poly(s, wall, [(x-65, 180), (x-57, 155), (x-55, 129), (x+55, 129),
                            (x+59, 150), (x+73, 175), (x+82, 182)])
            for side in (-1, 1):
                for dx in range(24, 53, 6):
                    s.fill(_mix(wall, dark, rng.uniform(.12, .56)),
                           (x+side*dx, 131, 5, rng.randrange(11, 41)))
            for dx in range(-54, 56, 11):
                _leaves(s, x+dx, 132, 9, wall, (91, 147, 76), rng)
            for dx in range(-18, 18, 2):
                c = _mix((48, 152, 162), (184, 255, 220), rng.uniform(.09, .55))
                s.fill(c, (x+dx, 129, 2, 43))
            s.fill((144, 210, 183), (x-18, 129, 36, 2))
            for i in range(22):
                pygame.draw.circle(s, (121, 202, 191), (x+rng.randrange(-22, 23), rng.randrange(169, 174)), rng.randrange(2, 5))
        elif area == 1:
            for d in (-1, 1):
                _spire(s, area, x+d*52, 76, 10)
                _vault(s, area, x+d*96, 87, 38)
                xx = x+d*96
                s.fill(wall, (xx, 102, 1, 33))
                pygame.draw.polygon(s, (247, 177, 111), [(xx, 133), (xx+4, 140), (xx, 147), (xx-4, 140)])
            _vault(s, area, x, 39, 49)
        elif area in (2, 3):
            cx = x+(132 if area == 2 else -15)
            if area == 3:
                landscape.citadel(s, rng, cx)
            else:
                for dx, yy, w in [(-63, 116, 8), (48, 105, 10), (-23, 90, 9), (16, 86, 8),
                                  (0, 75, 13), (-40, 114, 10), (32, 130, 12), (65, 122, 7)]:
                    _spire(s, area, cx+dx, yy, w)
            _poly(s, wall, [(cx-116, 183), (cx-74, 151), (cx-62, 149), (cx-53, 136),
                            (cx+35, 133), (cx+78, 152), (cx+111, 179)])
            for dx in range(-70, 70, 7):
                yy = 136+max(0, abs(dx)-40)//2+rng.randrange(8)
                _poly(s, _mix(wall, dark, rng.uniform(.16, .59)),
                      [(cx+dx, yy), (cx+dx+8, yy+2), (cx+dx+3, yy+37), (cx+dx-4, yy+18)])
            if area == 3:
                for d in (-1, 1):
                    px = cx+d*36
                    path = [(px, 135), (px+d*2, 150), (px+d*10, 153), (px+d*13, 173)]
                    for width, c in [(14, (147, 49, 41)), (9, (229, 74, 23)), (3, (255, 153, 37))]:
                        pygame.draw.lines(s, c, False, path, width)
                    s.fill((255, 182, 72), (px-6, 135, 12, 2))
        else:
            landscape.observatory(s, rng, x+51)
            for d in (-1, 1):
                _spire(s, area, x+51+d*110, 95, 12)
                _vault(s, area, x+51+d*158, 72, 42)
    if area == 2:
        for x in range(0, s.get_width(), 13):
            _fir(s, x, 187, rng.randrange(24, 46), wall, far)

def _foreground(s, area, rng):
    _, _, far, wall, dark, road, edge = _PALETTES[area]
    w = s.get_width()
    if area == 0:
        for x in (32, 434, 702, 1002, 1370, 1673, 1950):
            landscape.woodland(s, rng, x, 195)
    elif area == 2:
        for x in (42, 415, 746, 998, 1318, 1625, 1934):
            for dx, h in [(-35, 96), (38, 121), (0, 168)]:
                landscape.needles(s, rng, x+dx, 199, h+rng.randrange(-20, 19), dark, wall)
    else:
        for x in range(35, w, 396):
            s.fill(dark, (x-12, 0, 24, 200))
            for dx in (-10, -5, 6):
                s.fill(_mix(wall, dark, .42), (x+dx, 0, 2, 200))
            for y in (42, 49, 132, 175):
                s.fill(dark, (x-17, y, 34, 7))
                s.fill(wall, (x-17, y, 34, 2))
            if area == 1:
                for i in range(7):
                    s.fill((101, 65, 78), (x+rng.randrange(-17, 18), 61, 2, rng.randrange(16, 48)))
                _leaves(s, x, 63, 21, (54, 41, 67), (182, 93, 66), rng)
            else:
                c = (128, 39, 48) if area == 3 else (67, 59, 145)
                s.fill(wall, (x-8, 68, 51, 3))
                _poly(s, c, [(x+17, 71), (x+39, 71), (x+39, 127), (x+28, 119), (x+17, 127)])
                pygame.draw.polygon(s, edge, [(x+28, 77), (x+35, 92), (x+28, 107), (x+21, 92)], 1)
                s.fill(edge, (x+27, 87, 3, 10))
    # Dark bank masks the foot of the distant architecture, leaving the lane quiet.
    for x in range(-12, w, 15):
        y = rng.randint(170, 184)
        if area in (0, 2):
            _poly(s, dark, [(x-13, 200), (x, y), (x+9, y-3), (x+28, 200)])
            if area == 0:
                _leaves(s, x, 187, 11, dark, (34, 85, 68), rng)
        else:
            s.fill(dark, (x, 176, 15, 24))
            s.fill(wall, (x, 176, 14, 2))
            s.fill(dark, (x+4, 179, 6, 20))
            s.fill(_mix(wall, dark, .53), (x+2, 180, 2, 17))
    s.fill(dark, (0, 190, w, 10))
    landscape.stonework(s, area, rng, _PALETTES[area])
    if area != 0:
        return
    for x in range(0, w, 5):
        y = rng.randint(192, 199)
        pygame.draw.line(s, wall, (x, 199), (x+rng.randrange(-4, 6), y))


def _make(area):
    rng = random.Random(9387+area*311)
    # Widths cover the full 2800px world at each parallax speed.
    far, mid, near = (pygame.Surface((w, 200), pygame.SRCALPHA) for w in (768, 1248, 2016))
    _ridge(far, area, rng)
    _landmarks(mid, area, rng)
    _foreground(near, area, rng)
    mist = pygame.Surface((480, 54), pygame.SRCALPHA)
    for y in range(54):
        mist.fill((*_PALETTES[area][1], round(53*math.sin(y*math.pi/54))), (0, y, 480, 1))
    shade = pygame.Surface((480, 270))
    _CACHE[area] = _sky(area, False), _sky(area, True), far, mid, near, landscape.trail(area, rng, _PALETTES[area]), mist, shade
    return _CACHE[area]


def _band(surface, layer, camera, factor, y=0):
    width = layer.get_width()
    offset = int(camera*factor) % width
    surface.blit(layer, (-offset, y))
    if offset > width-480:
        surface.blit(layer, (width-offset, y))


_ACADEMY = {}


def draw_backdrop(surface, area, camera, time, day_time=None):
    """Draw a 480x270 biome. The academy (4) keeps steady moonlight for VFX tests."""
    area = max(0, min(4, int(area)))
    day, moon, far, mid, near, ground, mist, shade = _CACHE.get(area) or _make(area)
    if day_time is not None and area != 4:
        time = day_time
    phase,night,sunset,dawn = day_cycle.light(time) if area!=4 else (0.,1.,0.,0.)
    # The academy has fixed moonlight. Only its parallax bands depend on the camera.
    cache_key = tuple(int(camera*f) for f in (.12,.32,.65,1.)) if area == 4 else None
    if cache_key in _ACADEMY:
        surface.blit(_ACADEMY[cache_key],(0,0))
    else:
        surface.blit(day, (0, 0))
        moon.set_alpha(round(255*night))
        surface.blit(moon, (0, 0))
        if area!=4:
            if sunset or dawn:
                sky_color=(251,102,56) if sunset else (255,178,137)
                shade.fill(sky_color)
                shade.set_alpha(round(145*sunset+105*dawn))
                surface.blit(shade,(0,0),(0,0,480,200))
                shade.set_alpha(None)
            day_cycle.celestial(surface,area,phase,night)
        _band(surface, far, camera, .12)
        surface.blit(mist, (0, 111))
        _band(surface, mid, camera, .32)
        if area == 0:
            for x in (187, 610, 1040):
                for i in range(8):
                    xx = x-int(camera*.32)+(i*13)%34-17
                    surface.fill((136, 195, 181), (xx, 130+int(time*67+i*29)%33, 2, 3))
        surface.blit(mist, (0, 133))
        _band(surface, near, camera, .65)
        _band(surface, ground, camera, 1, 200)
        twilight = sunset+.4*dawn
        shade.fill((round(255-110*night), round(255-76*night-43*twilight), round(255-16*night-60*twilight)))
        surface.blit(shade, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        if area == 4:
            if len(_ACADEMY)>=12:_ACADEMY.pop(next(iter(_ACADEMY)))
            _ACADEMY[cache_key]=surface.copy()
    day_cycle.lanterns(surface,area,camera,time,night,sunset)
    for i in range(30 if area == 2 else 17):
        pulse = math.sin(time*1.8+i*2.399)
        x = int((i*79-camera*.43+time*(7 if area == 2 else 1.3)+3*pulse) % 490)-5
        y = int(52+(i*37+time*(15 if area == 2 else -4)) % 137)
        light = ((210, 244, 111), (255, 199, 119), (218, 238, 255), (255, 119, 42), (136, 229, 255))[area]
        c = _mix(_PALETTES[area][3], light, .68+.3*pulse)
        surface.fill(c, (x, y, 2 if area == 2 or pulse > .7 else 1, 2 if area == 3 or pulse > .7 else 1))
