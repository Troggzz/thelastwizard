"""Local-space pixel effects for the four nature spells in the training room.

The ground is (0, 0), positive Y goes up. All contact beats occur at .55s,
with a second wave at .85s. Damage and control live in the game simulation.
"""
from math import cos, sin, pi

import pygame

_WHITE = (253, 255, 238)
_COLORS = {
    'THORNS': ((23, 37, 39), (29, 111, 60), (126, 212, 49), (244, 255, 109)),
    'TIDAL': ((18, 46, 124), (17, 104, 201), (31, 217, 234), (182, 255, 255)),
    'QUAKE': ((53, 28, 37), (135, 62, 38), (228, 137, 54), (255, 221, 92)),
    'FROST': ((43, 37, 131), (63, 91, 222), (82, 201, 255), (209, 255, 255)),
}


def _ramp(t, start, end):
    return max(0, min(1, (t-start)/(end-start)))


def _point(x, y):
    return 112+round(x), 166-round(y)


class _Effect:
    def __init__(self, key, age):
        self.s = pygame.Surface((224, 180), pygame.SRCALPHA)
        self.key = key
        self.t = age
        self.dark, self.mid, self.lit, self.edge = _COLORS[key]

    def poly(self, color, *pts):
        pygame.draw.polygon(self.s, color, [_point(*p) for p in pts])

    def line(self, color, width, *pts):
        pygame.draw.lines(self.s, color, False, [_point(*p) for p in pts], width)

    def dot(self, color, x, y, r):
        pygame.draw.circle(self.s, color, _point(x, y), round(r))

    def ground(self):
        r = 78*(1-(1-_ramp(self.t, 0, .38))**3)
        if r < 2:
            return
        pygame.draw.ellipse(self.s, (*self.mid, 95), (112-r, 160, r*2, 12))
        pygame.draw.ellipse(self.s, self.lit, (112-r, 160, r*2, 12), 1)
        for i in range(16):
            a = i*pi/8+self.t*3
            x, y = r*cos(a), 6*sin(a)
            self.line(self.edge, 1, (x, y), (x, y+2+3*(i%2)))

    def burst(self, beat):
        t = self.t-beat
        if not 0 <= t < .76:
            return
        strength = max(0, 1-t/.16)
        if strength:
            rays = 9 if self.key == 'THORNS' else 14
            for i in range(rays):
                a = pi*(i+.3)/rays
                dx, dy = cos(a), sin(a)
                r = (32+(i*29)%41)*strength
                self.poly(self.edge if i%3 else _WHITE, (-dy*5, 4), (dx*r, 5+dy*r), (dy*5, 4))
            self.poly(_WHITE, (-85*strength, 1), (0, 10), (85*strength, 1), (0, -3))
        for i in range(33):
            p = t/(.39+.34*((i*37)%31)/31)
            if p >= 1:
                continue
            d = (-1 if i%2 else 1)
            x = d*(9+(i*17)%45+p*(21+(i*11)%34))
            y = 4*p*(1-p)*(18+(i*53)%74)
            w = 1+(i%4)*(1-p)
            self.poly(self.lit if i%3 else self.edge, (x-w, y), (x, y+w*2), (x+w, y+w), (x, y-w))

    def thorns(self):
        # Tendrils grow outwards and coil in towards the trapped target.
        t = self.t
        life = 1-_ramp(t, 1.04, 1.39)**2
        for d in (-1, 1):
            growth = (1-(1-_ramp(t, .04 if d < 0 else .1, .48))**2)*life
            if growth < .04:
                continue
            bite = _ramp(t, .44, .55)*(1-_ramp(t, .68, .96))
            stem = []
            for i in range(25):
                u = i/24*growth
                x = d*(21+44*sin(u*2.45)+6*sin(9*u+t*8)*u-23*bite*u**3)
                y = (112 if d < 0 else 83)*u-41*bite*u**4
                stem.append((x, y))
                if i%4 == 1:
                    self.poly(self.lit, (x, y-5), (x+d*16*growth, y+12*growth), (x, y+5))
            self.line(self.dark, 14, *stem)
            self.line(self.mid, 10, *stem)
            self.line(self.lit, 3, *((xx+d*3, yy) for xx, yy in stem))
            for i in range(3, 22, 4):
                xx, yy = stem[i]
                self.line(self.edge, 1, (xx-d*4, yy+3), (xx+d*4, yy-2))
            # Hinged jaws close on contact. The lower head snaps up from the right.
            dx, dy = stem[-1]
            jaw = 16-13*bite+3*sin(t*14)
            def p(u, v):
                return dx-d*u*growth, dy+(v-.32*u)*growth
            self.dot(self.dark, dx, dy, 15*growth)
            self.dot((132, 33, 72), dx, dy, 12*growth)
            for sign in (-1, 1):
                for j in (7, 15, 23):
                    z = sign*jaw*j/30
                    self.poly(_WHITE, p(j-3, z), p(j+4, z), p(j+1, z-sign*8))
                self.poly((118, 23, 69), p(-10, 0), p(3, sign*20), p(22, sign*(jaw+8)),
                          p(32, sign*jaw), p(12, sign*jaw*.4), p(0, 0))
                self.poly((255, 59, 95), p(-8, sign*3), p(4, sign*17), p(24, sign*(jaw+5)),
                          p(14, sign*(jaw*.55+4)), p(3, sign*7))
                self.line((255, 167, 119), 2, p(-4, sign*10), p(5, sign*17), p(22, sign*(jaw+6)))
                self.poly(self.lit, p(-2, 0), p(-21, sign*16), p(-7, sign*13))
            self.dot(self.edge, dx, dy+6, 3*growth)
        for j in range(3):
            r = _ramp(t, .36+j*.055, .55+j*.04)*life
            if r > .01:
                pts = [(i*3, r*(12+j*11+7*sin(i*.28+j*2+t*7))) for i in range(-17, 18)]
                self.line(self.dark, 7, *pts)
                self.line(self.lit, 3, *pts)
                for xx, yy in pts[::5]:
                    self.poly(self.edge, (xx-3, yy), (xx+5, yy+9*r), (xx+2, yy))

    def tidal(self):
        for beat, d, scale in [(.55, 1, 1), (.85, -1, .82)]:
            t = self.t-beat
            start = -.55 if d > 0 else -.32
            h = sin(pi*.5*_ramp(t, start, -.16))*(1-_ramp(t, -.13, .14)**1.7)*scale
            if h < .01:
                continue
            run = _ramp(t, -.28, .15)
            def p(x, y):
                return d*(x+(run-.53)*44*(y/110)), y*h
            # A curling wall, hollow at its core, folds over and crashes down.
            crest = [(-78, 1), (-62, 37), (-54, 76), (-35, 101), (-6, 114), (22, 111),
                     (44, 99), (57, 79), (55, 63), (40, 50), (45, 68), (31, 76),
                     (14, 72), (4, 60), (1, 44), (9, 23), (38, 12), (78, 2)]
            self.poly(self.dark, *(p(*q) for q in crest))
            for j in range(4):
                path = [p(x+j*5, y-j*3) for x, y in crest[1:7]]
                path.insert(0, p(-74+j*6, 3))
                self.line([self.lit, self.mid, self.lit, self.mid][j], 10-j*2, *path)
            self.line(self.mid, 7, *(p(x-3, y) for x,y in crest[11:-1]))
            self.line(self.lit, 3, *(p(*q) for q in crest[10:]))
            for i in range(7):
                pts = []
                for j in range(18):
                    a = j/17*pi*.8+.3
                    r = 32+6*i
                    pts.append(p(21-r*sin(a)+4*sin(t*20+j*.4), max(3, 48-r*cos(a)*.86)))
                self.line(self.mid if i%3 else self.lit, (1, 3, 6)[i%3], *pts)
            for i in range(12):
                u = (t*1.9+i*.437) % 1
                xx, yy = -56+88*u, 26+68*sin(u*2.3)
                self.line(self.edge, 1, p(xx-4, yy-6), p(xx, yy), p(xx+4, yy+3))
            for i in range(40):
                k = 2+i//5
                u = i%5*.2
                xx, yy = [a+(b-a)*u for a,b in zip(crest[k],crest[k+1])]
                xx += 4*sin(i*17+t*16)
                yy += 5*cos(i*2+t*21)
                self.dot(self.edge, *p(xx, yy), 3+i%5)
                self.dot(_WHITE, *p(xx, yy+4), 1+i%4)
                if i%3 == 1:
                    self.dot(_WHITE, *p(xx+7, yy+13+i%9), 1+i%2)
            for i in range(25):
                x = -72+i*6
                self.dot(self.lit, x, 3+i%4, 3+i%6)
                self.dot(_WHITE, x+3, 6+5*sin(i+t*24), 2+i%3)


    def quake(self):
        t = self.t
        fall = _ramp(t, .33, .55)**2
        y = (64+8*sin(t*6))*(1-fall)+77*_ramp(t, .84, 1.32)**2
        scale = _ramp(t, .02, .28)*(1-_ramp(t, .91, 1.34))
        if scale > 0:
            def p(x, z):
                return x*scale, y+z*scale
            # Forearm, segmented brass cuff and rocky knuckles.
            self.poly(self.dark, p(-28, 42), p(-18, 86), p(22, 86), p(31, 43))
            for x in (-16, 2, 17):
                self.poly(self.mid, p(x-5, 48), p(x, 82), p(x+6, 83), p(x+8, 48))
            self.poly(self.lit, p(-34, 40), p(-31, 62), p(32, 62), p(36, 40))
            self.poly(self.dark, p(-33, 43), p(-31, 58), p(32, 58), p(35, 43))
            for x in range(-24, 31, 12):
                self.line(self.edge, 2, p(x-4, 51), p(x, 55), p(x+4, 51), p(x, 47), p(x-4, 51))
            self.poly(self.dark, p(-36, 7), p(-40, 36), p(-28, 47), p(28, 47), p(42, 28), p(37, 6))
            for i in range(4):
                x, z = -36+i*18, (7, 1, 0, 5)[i]
                self.poly(self.mid, p(x, z+3), p(x+2, 38), p(x+14, 42), p(x+16, z+5), p(x+12, z))
                self.poly(self.lit, p(x+1, z+4), p(x+2, z+15), p(x+14, z+17), p(x+16, z+5), p(x+12, z))
                self.line(self.edge, 2, p(x, z+5), p(x+10, z+2), p(x+16, z+5))
                self.line(self.dark, 2, p(x+7, z+31), p(x+4, z+24), p(x+9, z+20))
            self.poly(self.dark, p(-47, 28), p(-37, 46), p(-8, 37), p(-4, 28), p(-8, 18), p(-40, 12))
            self.poly(self.lit, p(-44, 28), p(-36, 41), p(-10, 35), p(-8, 25), p(-33, 16))
            self.line(self.edge, 2, p(-44, 26), p(-34, 17), p(-11, 24))
        for i in range(18):
            d = -1 if i%2 else 1
            xx = d*(42+i*7%36)
            h = (12+(i*19)%33)*(_ramp(t,.52,.61)*(1-_ramp(t,.71,1.22)))
            if h > 0:
                self.poly(self.dark, (xx-9, 0), (xx+d*4, h), (xx+d*11, h-3), (xx+11, 0))
                self.poly(self.lit, (xx-d*8, 0), (xx+d*4, h), (xx+d*11, h-3), (xx+d*3, h-7))
            if .31 < t < .55:
                self.line(self.edge, 1, (xx, y+i%4*12), (xx, y+10+i%4*15))

    def frost(self):
        t = self.t
        for i, (x, dx, height, w) in enumerate([
                (-51, -29, 55, 12), (49, 33, 62, 13), (-28, -27, 99, 19),
                (24, 33, 95, 19), (0, -5, 142, 22), (-16, -18, 47, 12), (15, 9, 55, 15)]):
            start = .26+(4-i)*.028 if i < 5 else .45
            growth = 1-(1-_ramp(t, start, .54+abs(i-4)*.018))**2
            melt = _ramp(t, .82+.03*i, 1.29+.015*i)**2
            h = height*growth*(1-melt)
            if h < 1:
                continue
            tx, k = x+dx*growth, x+dx*.52*growth
            shoulder = h*.57
            self.poly(self.dark, (x-w, 0), (k-w, shoulder), (tx, h), (k+w, shoulder), (x+w, 0))
            self.poly(self.mid, (x-w, 1), (k-w, shoulder), (k+3, shoulder-9), (x+4, 0))
            self.poly(self.lit, (k-w, shoulder), (tx, h), (k+3, shoulder-9), (x-w, 6))
            self.poly(self.edge, (tx, h), (k+w, shoulder), (k+3, shoulder-9))
            self.line(_WHITE, 2, (k-w, shoulder), (tx, h), (k+3, shoulder-9), (x+5, 2))
            self.poly(self.lit, (x+w, 0), (k+w, shoulder), (x+9, 6))
            if h > 22:
                self.line(self.edge, 1, (k-w, shoulder), (k+3, shoulder-9), (k+w, shoulder))
                self.line(self.edge, 1, (k+5, shoulder-7), (k+2, shoulder-15), (k+7, shoulder-21))
        for i in range(16):
            x = 71*cos(i*18.7)
            y = (t*72+i*31)%126
            r = int(4*max(0, sin(t*9+i*11)))
            self.poly(_WHITE, (x-r, y), (x, y+2*r), (x+r, y), (x, y-2*r))


def draw(surface, key, x, y, age, facing):
    if key not in _COLORS or not 0 <= age < 1.4:
        return
    fx = _Effect(key, age)
    fx.ground()
    getattr(fx, key.lower())()
    fx.burst(.55)
    if key == 'TIDAL':
        fx.burst(.85)
    img = pygame.transform.flip(fx.s, True, False) if facing < 0 else fx.s
    img.set_alpha(round(255*(1-_ramp(age, 1.02, 1.4))))
    surface.blit(img, (round(x)-112, round(y)-166))
