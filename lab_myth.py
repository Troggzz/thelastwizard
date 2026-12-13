"""Mythic training spells. Coordinates are relative to the target, +Y upwards."""
from math import cos, sin, pi

import pygame


_BEATS = {'KRAKEN': (.60, .96), 'SCARAB': (.76,), 'WOLF': (.48, .81), 'BELL': (.65, .98, 1.31)}
_IVORY = (255, 255, 228)
_GOLD = (255, 199, 53)
_BRONZE = (179, 82, 34)
_INK = (41, 21, 50)
_MINT = (99, 255, 222)


def _ramp(t, start, end):
    return max(0, min(1, (t-start)/(end-start)))


def _point(x, y):
    return 200+round(x), 181-round(y)


class _Canvas:
    def __init__(self, t):
        self.t = t
        self.s = pygame.Surface((401, 202), pygame.SRCALPHA)

    def poly(self, c, *points):
        pygame.draw.polygon(self.s, c, [_point(*pt) for pt in points])

    def line(self, c, w, *points):
        pygame.draw.lines(self.s, c, False, [_point(*pt) for pt in points], w)

    def oval(self, c, x, y, rx, ry, width=0):
        px, py = _point(x, y)
        rx, ry = max(1, round(rx)), max(1, round(ry))
        pygame.draw.ellipse(self.s, c, (px-rx, py-ry, 2*rx, 2*ry), width)

    def sparks(self, dt, color, height, span=90):
        for i in range(26):
            u = dt/(.48+i*13%25*.01)
            if not 0 < u < 1:
                continue
            d = -1 if i%2 else 1
            x = d*(u*span*(.44+i*7%17*.035)+5)
            y = (10+height*(i*23%27)/27)*4*u*(1-u)
            w = (1+i%4)*(1-u)
            self.poly(color if i%3 else _IVORY, (x-w, y), (x, y+2*w), (x+w, y), (x, y-2*w))

    def kraken(self):
        t = self.t
        cyan, purple, pink = (43, 226, 223), (103, 48, 168), (255, 119, 194)
        growth = (1-(1-_ramp(t, 0, .43))**2)*(1-_ramp(t, 1.23, 1.73)**2)
        self.oval((33, 11, 71), 0, 2, 91*growth, 10)
        self.oval(cyan, 0, 2, 91*growth, 10, 2)
        for i in range(14):
            a = i*pi/7+t*4
            self.oval(pink, 82*growth*cos(a), 2+8*sin(a), 3, 1)
        for side, beat in zip((-1, 1), _BEATS['KRAKEN']):
            dt = t-beat
            slam = _ramp(dt, -.19, 0)**2*(1-_ramp(dt, .07, .39))
            # A thick tapering spiral unfurls across the target as the arm whips down.
            path = []
            for j in range(27):
                u = growth*j/26
                curl = max(0, (u-.43)/.57)
                a = 4.9*curl
                xx = 57+19*sin(u*5.3+t*3+side)*sin(u*6)+31*(cos(a)-1)
                yy = 189*min(u,.43)+41*sin(a)+21*curl
                xx = xx*(1-slam)+slam*(68-102*u+10*sin(u*5))
                yy = yy*(1-slam)+slam*(29*sin(pi*u)+9*u)
                radius = max(1, 15*(1-.91*u)*growth)
                path.append((side*xx, yy, radius))

            def tube(scale, offset=0):
                a, b = [], []
                for k, (xx, yy, radius) in enumerate(path):
                    prev = path[max(0, k-1)]
                    nxt = path[min(len(path)-1, k+1)]
                    tx, ty = nxt[0]-prev[0], nxt[1]-prev[1]
                    length = max(1, (tx*tx+ty*ty)**.5)
                    nx, ny = -ty/length, tx/length
                    rr = radius*scale
                    a.append((xx+side*radius*offset+nx*rr, yy+ny*rr))
                    b.append((xx+side*radius*offset-nx*rr, yy-ny*rr))
                pygame.draw.polygon(self.s, color, [_point(*p) for p in a+b[::-1]])

            color = _INK; tube(1.12)
            color = purple; tube(.83)
            shine = [(xx-side*r*.28, yy+r*.40) for xx, yy, r in path[1:25:2]]
            self.line(cyan, 2, *shine)
            for xx, yy, r in path[3:26:4]:
                self.oval(_INK, xx-side*r*.68, yy, r*.58, r*.48)
                self.oval(pink, xx-side*r*.68, yy, r*.43, r*.37)
                self.oval(_IVORY, xx-side*r*.73, yy+1, r*.22, r*.2)
            for j in range(3):
                reach = (42+j*10)*growth
                pts = [(side*(9+reach*k/9), 8+reach*.48*sin(pi*k/9)+k*1.3) for k in range(10)]
                self.line((58, 30, 117), 3, *pts)
            if 0 <= dt < .31:
                for i in range(12):
                    a = pi*(i+.22)/12
                    r = (45+23*sin(21*i))*(1-dt/.31)
                    self.poly(cyan if i%2 else _IVORY, (-6, 1), (r*cos(a), 2+r*sin(a)), (6, 3))
            self.sparks(dt, pink, 57)

    def scarab(self):
        t = self.t
        dt = t-_BEATS['SCARAB'][0]
        lift = (1-(1-_ramp(t, 0, .37))**3)*(1-_ramp(dt, .2, .72))
        y = 25+41*lift+3*sin(t*9)
        wing = _ramp(t, .12, .60)**.7*(1-_ramp(dt, .16, .60))
        sun = 18*lift+50*_ramp(dt, 0, .3)
        core = sun*(1-_ramp(dt, .06, .37))
        self.oval((115, 42, 46), 0, y+39, core, core)
        self.oval(_GOLD, 0, y+39, sun, sun, 3)
        self.oval((255, 138, 37), 0, y+39, core*.77, core*.77)
        for i in range(24):
            a = i*pi/12+t*2
            dx, dy = cos(a), sin(a)
            inner, outer = sun+3, sun+lift*(9+7*(i%2))
            self.poly(_GOLD, (dx*inner-dy*2, y+39+dy*inner), (dx*outer,y+39+dy*outer),
                      (dx*inner+dy*2, y+39+dy*inner))
        for d in (-1, 1):
            for i in range(11):
                a = -.78+i*.141+.14*sin(8*t)
                length = (67+i*4)*wing
                dx, dy = d*cos(a), sin(a)
                w = (7+i*.25)*wing
                def q(u, v):
                    return d*13+length*u*dx-d*dy*w*v, y+10+length*u*dy+cos(a)*w*v
                self.poly(_INK, q(0, 0), q(.59, -1.2), q(.85, -.93), q(1.05, .2), q(.55, 1.25))
                self.poly((23, 145, 168), q(0, 0), q(.57, -1), q(.83, -.78), q(1, .17), q(.6, 1))
                self.poly(_MINT, q(.36, 0), q(.84, .63), q(1, .17), q(.67, -.12))
                self.poly(_GOLD, q(.05, 0), q(.45, -1), q(.74, 0), q(.55, .71))
                self.line(_IVORY, 1, q(.66, 0), q(1, .17))
            self.line(_INK, 8, (d*11, y+11), (d*34*wing, y+34*wing), (d*73*wing, y+63*wing))
            self.line(_GOLD, 5, (d*11, y+11), (d*34*wing, y+34*wing), (d*73*wing, y+63*wing))
            for h in (-1, 1):
                self.line(_GOLD, 3, (d*10, y+5*h), (d*24, y+16*h), (d*21, y+27*h))
                self.oval(_IVORY, d*21, y+27*h, 2, 2)
        self.oval(_INK, 0, y, 21, 31)
        self.oval(_BRONZE, 0, y, 18, 28)
        self.oval(_GOLD, 0, y, 16, 25)
        self.oval(_INK, 0, y+17, 14, 10)
        for d in (-1, 1):
            self.poly(_INK, (d*2, y+7), (d*17, y+12), (d*14,y-12), (d*2,y-25))
            self.poly((17, 143, 143), (d*4,y+4), (d*14,y+8), (d*11,y-10), (d*4,y-19))
            self.line(_MINT, 2, (d*5, y+2), (d*11,y+4), (d*9,y-5))
            self.oval(_MINT, d*6, y+18, 3, 2)
        self.poly(_IVORY, (-6, y+8), (0, y+15), (6, y+8), (0, y))
        if dt >= 0:
            p = _ramp(dt, 0, .52)
            for i in range(15):
                a = pi*i/14
                r = (81+i*37%48)*(1-p)
                self.poly(_GOLD if i%2 else _IVORY, (-5, 1), (r*cos(a), r*sin(a)), (5, 1))
            self.oval(_IVORY, 0, 3, 114*p, 15*p, 2)
            self.sparks(dt, _GOLD, 118, 124)

    def wolf(self):
        for index, beat in enumerate(_BEATS['WOLF']):
            dt = self.t-beat
            if dt < -.48 or dt > .82:
                continue
            if index:
                body, edge, light = (80, 39, 159), (195, 114, 255), (255, 187, 255)
            else:
                body, edge, light = (26, 65, 151), (65, 198, 255), _MINT
            p = _ramp(dt, -.44, 0)
            exit_t = _ramp(dt, .06, .48)
            x = -130+130*p+119*exit_t
            y = 24+(44+16*index)*sin(p*pi)+15*exit_t
            size = (.28+.72*_ramp(dt, -.48, -.25))*(1-exit_t**2)
            if size > .03:
                def point(u, v):
                    return x+u*size, y+(v+u*(.24-.48*p))*size
                def shape(color, *pts):
                    self.poly(color, *(point(*pt) for pt in pts))
                # Streaming tail, far legs, shoulders and the near extended forepaw.
                for i in range(6):
                    yy = 9-i*4
                    shape(edge if i%2 else body, (-20, yy), (-83+i*5, yy+7*sin(self.t*20+i)), (-12, yy-5))
                a = 15*sin(12*dt)
                shape(light, (-20, 7), (-49, 18+a), (-73, 19+a), (-58, 16+a), (-65, 9+a), (-38, 2), (-18, -4))
                shape(body, (-18, 5), (-55, 15+a), (-39, 6+a), (-25, -5))
                shape(body, (-12, 4), (-38, -14), (-50, -12), (-42, -8), (-29, 7))
                shape(body, (10, 6), (26, -6), (47, -5), (53, -10), (20, -13), (12, -8))
                shape(edge, (-31, -6), (-24, 12), (3, 14), (-4, 19), (12, 18), (24, 23),
                      (34, 12), (26, -3), (16, -12), (0, -5), (-17, -8), (-31, -22), (-52, -19), (-37, -15))
                shape(body, (-29, -5), (-24, 9), (0, 10), (18, 16), (11, -7), (1, -2), (-10, 1), (-25, -7))
                shape(light, (8, 4), (22, 3), (23, -9), (44, -12), (49, -17), (33, -17), (15, -14))
                shape(edge, (15, 1), (25, 0), (24, -7), (41, -12), (20, -10))
                shape(light, (2, 13), (-7, 23), (12, 21), (6, 30), (25, 24), (21, 36),
                      (34, 25), (39, 15), (53, 12), (46, 5), (33, 4), (25, -5), (12, -5), (17, 1), (2, 0), (9, 5), (-2, 7))
                shape(body, (11, 16), (30, 23), (38, 13), (48, 10), (36, 9), (25, 14), (13, 11))
                shape(edge, (12, 14), (7, 33), (24, 21), (20, 13))
                shape(_INK, (14, 18), (11, 28), (21, 21))
                shape(_IVORY, (24, 18), (34, 15), (29, 14))
                shape(_INK, (47, 13), (54, 12), (50, 8), (47, 9))
                jaw = 3+10*sin(pi*_ramp(dt, -.28, .04))
                shape(_INK, (32, 7), (47, 7), (47, 5-jaw), (33, 3))
                shape(light, (30, 4), (48, 5-jaw), (43, 1-jaw), (29, 1))
                shape(_IVORY, (41, 8), (46, 8), (43, 2))
                shape(_IVORY, (33, 8), (38, 8), (37, 4))
            if 0 <= dt < .43:
                f = 1-dt/.43
                for j in range(3):
                    k = 9*j-7
                    self.poly(edge, (k-34*f, 74*f), (k+6, 19*f), (k+22, 0), (k-5, 16*f))
                    self.line(_IVORY, 2, (k-28*f, 66*f), (k+2, 18*f), (k+19, 1))
            self.sparks(dt, edge, 53, 85)

    def bell(self):
        t = self.t
        dt = t-.65
        y = 2+66*(1-_ramp(t,.32,.65)**2)+51*_ramp(t, 1.43, 1.75)**2
        wobble = sum(5*sin((t-b)*45)*(1-_ramp(t,b,b+.28)) for b in _BEATS['BELL'] if t>b)
        deep, shadow, mid, face = (52, 29, 43), (92, 50, 42), (166, 92, 46), (241, 164, 67)
        def pt(x, h):
            return x+wobble*(1-h/100), y+h
        for j in range(2):
            self.oval((deep, face)[j], 0, y+91, 14-j*4, 15-j*4, 6-j*3)
        for d in (-1, 1):
            self.line(deep, 7, pt(0, 96), pt(d*17, 103), pt(d*20, 97), pt(d*11, 83))
            self.line(face, 3, pt(0, 96), pt(d*17, 103), pt(d*20, 97), pt(d*11, 83))
        for c, w in [(deep, 0), (mid, 3)]:
            self.poly(c, pt(-50+w, 2), pt(-36+w, 28), pt(-33+w, 65), pt(-26+w, 81),
                      pt(0, 87-w), pt(26-w, 81), pt(33-w, 65), pt(36-w, 28), pt(50-w, 2))
        self.poly(shadow, pt(14, 81), pt(30, 68), pt(34, 27), pt(46, 4), pt(17, 4))
        self.poly(face, pt(-18, 75), pt(-25, 56), pt(-30, 15), pt(-17, 18), pt(-10, 75))
        for h,w in [(10, 47), (20, 41), (64, 35), (73, 32)]:
            self.line(deep, 6, pt(-w, h), pt(w,h))
            self.line(face, 3, pt(-w, h+1), pt(w,h+1))
            self.line(_GOLD, 1, pt(-w, h+2), pt(5,h+2))
        for d in (-1, 1):
            for h in (31, 42, 53):
                self.oval(deep, *pt(25*d,h), 4, 4)
                self.oval(face, *pt(25*d-1,h+1), 2, 2)
            for i in range(3):
                self.line(deep, 2, pt(d*(7+i*11),15),pt(d*(12+i*11),20),pt(d*(17+i*11),15))
        self.oval(deep, *pt(0,42), 19, 19)
        self.oval(_GOLD, *pt(0,42), 17, 17, 2)
        for i in range(8):
            a = i*pi/4
            self.line(face, 2, pt(6*cos(a),42+6*sin(a)), pt(13*cos(a),42+13*sin(a)))
        self.oval(_MINT, *pt(0,42), 5, 5)
        self.oval(deep, *pt(0,4), 52, 7)
        self.oval(face, *pt(0,4), 50, 6, 2)
        for beat in _BEATS['BELL']:
            p = _ramp(t, beat, beat+.43)
            if beat <= t and p < 1:
                r = 43+89*(1-(1-p)**2)
                self.oval(_GOLD, 0, 3, r, 5+11*p, max(1, int(4*(1-p))))
                self.oval(_IVORY, 0, 3, r-7, 4+9*p, 1)
                for d in (-1, 1):
                    for j in range(3):
                        xx = d*(r-12*j)
                        self.line(_IVORY if j==0 else _GOLD, 2, (xx-d*11, 12), (xx, 28), (xx, 45), (xx-d*11, 62))
            self.sparks(t-beat, _GOLD, 42)


def draw(surface, key, x, y, age, facing):
    if key not in _BEATS or not 0 <= age < 1.75:
        return
    fx = _Canvas(age)
    getattr(fx, key.lower())()
    img = pygame.transform.flip(fx.s, True, False) if facing < 0 else fx.s
    fade = _ramp(age, 1.03, 1.63) if key == 'SCARAB' else _ramp(age, 1.32, 1.75)
    img.set_alpha(round(255*_ramp(age, 0, .1)*(1-fade)))
    surface.blit(img, (round(x)-200, round(y)-181))
