"""Gọi Hồn and Vạn Kiếm. Pure drawing on the caller's surface and clock."""
from math import cos, hypot, pi, sin

import pygame as pg

from spell_specs import SWORD_HIT_TIMES, SPELL_DURATIONS

INK = (10, 34, 55)
JADE = (8, 144, 132)
MINT = (96, 255, 201)
PEARL = (232, 255, 215)


def _ease(t):
    t = min(1., max(0., t))
    return t*t*(3-2*t)


def summon(surface, x, t, slot, reduced=False):
    """A jade mask rises from its seal before the ally becomes visible at t=.25."""
    if not 0 < t < 1:
        return
    scale = (.54 if slot else 1.) * _ease(t/.18) * (1-_ease((t-.57)/.43))
    r = round(42*scale)
    if r < 2 or not -r-14 < x < surface.get_width()+r+14:
        return
    ring = pg.Rect(0, 0, 2*r, max(2, r//2))
    ring.center = x, 199
    pg.draw.ellipse(surface, INK, ring)
    pg.draw.ellipse(surface, JADE, ring, 2)
    pg.draw.ellipse(surface, MINT, ring.inflate(-r//3, 0), 1)
    y = 195 - scale*(67 + 34*_ease(t/.24) + 3*sin(t*13))
    # Curl the tail up from a fixed point on the ground. The head remains
    # clear of the health bar and sprite after the companion materializes.
    for side in (-1, 1):
        path = []
        for i in range(15):
            u = i/14
            a = t*7 + pi*u
            width = (11+14*sin(pi*u))*scale
            path.append((x+side*width*cos(a), 198+(y-198)*u))
        pg.draw.polygon(surface, JADE, path+[(px+side*6*scale*sin(i*pi/14), py)
                                             for i,(px,py) in reversed(list(enumerate(path)))])
        pg.draw.lines(surface, MINT, False, path)
    if not reduced:
        for j in range(4 if slot else 9):
            u = (t*1.42 + j*.37)%1
            a = j*2.4 + t*5
            px = x + (1.05-.42*u)*r*cos(a)
            py = 198 + (y-198)*u + .22*r*sin(a)
            pg.draw.polygon(surface, PEARL if j%2 else MINT,
                            [(px, py-5), (px+2, py), (px, py+2), (px-2, py)])
    if slot:
        # Secondary seals can be only 39 pixels apart.
        pg.draw.circle(surface, JADE, (x, round(y)), max(1, r//3))
        pg.draw.circle(surface, PEARL, (x, round(y)), max(1, r//6))
        return
    def shape(color, points, side=1):
        pg.draw.polygon(surface, color, [(round(x+side*dx*scale), round(y+dy*scale))
                                         for dx, dy in points])
    for side in (-1, 1):
        flare = 4*sin(t*14)
        shape(INK, [(0,-14),(12,-16),(24,-29+flare),(22,-8),(17,1),
                    (32,-4),(20,10),(0,23)], side)
        shape(JADE, [(0,-13),(12,-14),(22,-24+flare),(16,-2),
                     (26,0),(17,9),(0,20)], side)
        shape(MINT, [(0,-10),(10,-9),(19,-19+flare),(13,-3),
                     (18,4),(0,18)], side)
        shape(INK, [(2,3),(16,-4),(10,5),(4,7)], side)
        shape(PEARL, [(5,4),(12,0),(8,4)], side)
    shape(PEARL, [(0,-19),(5,-9),(0,0),(-5,-9)])
    shape(INK, [(-4,9),(4,9),(0,13)])


def _relic(layer, x, y, dx, dy, alpha, length, final):
    """Faceted blade, split gold quillons, inset jewel and diamond pommel."""
    w = 9 if final else 5
    def point(l, h):
        return round(x-dx*l-dy*h), round(y-dy*l+dx*h)
    def facet(color, points):
        pg.draw.polygon(layer, (*color, alpha), [point(l, h) for l, h in points])
    L = length
    facet(INK, [(0,0),(w*2,-w),(L-4,-w),(L,-2),(L+17,-2),
                (L+17,2),(L,2),(L-4,w),(w*2,w)])
    facet((39,127,184), [(2,0),(w*2,-w+1),(L,-w+1),(L,w-1),(w*2,w-1)])
    facet((211,254,255), [(1,0),(w*2,-w+1),(L,-w+1),(L,0)])
    facet((79,229,255), [(w,0),(L-8,-2),(L,0),(L-8,2)])
    for side in (-1, 1):
        tip = side*w*2.4
        facet(INK, [(L-7,0),(L-10,tip),(L+4,tip*.74),(L+7,0)])
        facet((246,163,52), [(L-5,0),(L-7,tip*.91),(L+2,tip*.66),(L+5,0)])
        facet((255,244,159), [(L-5,0),(L-7,tip*.91),(L,tip*.42)])
    facet((14,60,116), [(L-8,0),(L,-w),(L+5,0),(L,w)])
    facet((139,249,255), [(L-5,0),(L,-w*.6),(L+3,0),(L,w*.6)])
    facet((255,210,99), [(L+12,0),(L+16,-4),(L+20,0),(L+16,4)])


def _contact(layer, x, y, age, final, reduced):
    u = age/.31
    fade = round(255*(1-u)**1.5)
    size = 1.48 if final else 1.
    for side in (-1, 1):
        width = side*size*(13+32*u**.45)
        cracks = [(x,y), (x+width*.4,y-3), (x+width*.6,y+1), (x+width,y-2)]
        pg.draw.lines(layer, (*INK,fade), False, cracks, 3)
        pg.draw.lines(layer, (118,231,255,fade), False, cracks)
        if not reduced:
            for j in range(6 if final else 4):
                dx = side*(6+u**.65*(12+6*j))*size
                dy = (6+(j*17%28+9)*4*u*(1-u)-13*u*u)*size
                px, py = x+dx, y-dy
                pg.draw.polygon(layer, (255,211,100,fade),
                                [(px,py),(px-.27*dx-2,py+.43*dy),(px-.27*dx+2,py+.43*dy)])
    if age < .085:
        r = size*(1-age/.085)*(12 if reduced else 25)
        pg.draw.polygon(layer, (255,250,196,fade), [(x,y-1.6*r),(x+4,y-9),
                        (x+r,y-11),(x+3,y-5),(x,y+3),(x-3,y-5),(x-r,y-11),(x-4,y-9)])


def sword_rain(layer, x, y, t, facing, reduced=False):
    """Seven blades fan out and strike in pairs of opposing arcs. The eighth seals the center."""
    if not 0 <= t < SPELL_DURATIONS['SWORDS']:
        return
    for i, hit in enumerate(SWORD_HIT_TIMES):
        dt = t-hit
        if dt >= .31:
            continue
        final = i == len(SWORD_HIT_TIMES)-1
        side = facing*(-1 if i%2 == 0 else 1)
        target = x if final else x+side*(51-i*6)
        if dt >= 0:
            _contact(layer, target, y, dt, final, reduced)
        appear = hit-.47 if final else .035*i
        if t <= appear or dt > .22:
            continue
        open_fan = _ease((t-appear)/.23)
        alpha = round(255*_ease((t-appear)/.09)*(1-_ease(dt/.22)))
        reach = 0 if final else side*(108-i*15)*open_fan
        ox = x+reach
        oy = y-(84 if final else 105)+abs(reach)*.48 + 17*(1-open_fan) + 3*sin(t*9+i)
        dx, dy = target-ox, y-5-oy
        length = hypot(dx, dy)
        u = min(1,max(0,1+dt/.17))**3
        px, py = ox+dx*u, oy+dy*u
        dx, dy = dx/length, dy/length
        size = 68 if final else 39
        if u > 0 and not reduced:
            spread = 15 if final else 7
            pg.draw.polygon(layer, (48,193,255,alpha//2),
                            [(px,py),(px-dx*size-dy*spread,py-dy*size+dx*spread),
                             (ox-dx*size,oy-dy*size),(px-dx*size+dy*spread,py-dy*size-dx*spread)])
        _relic(layer, px, py, dx, dy, alpha, size, final)
