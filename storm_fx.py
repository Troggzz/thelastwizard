"""Stepped leaders, branching corona and short-lived residual arcs."""
from math import sin,cos,pi,tau
import pygame as pg
import fx_brush as fx

SCHOOL = 'STORM'
EXTRAS = 'Q DRAGON THUNDERCLAP STORM_CAGE THUNDER_ROOT PLASMA_RIFT'.split()
COLOR = (173,126,255)
GOLD = (255,220,63)
WHITE = (255,255,230)
INK = (38,20,92)
DEEP = (48,30,115)
VIOLET = (124,80,225)
CYAN = (175,232,255)
CAMPAIGN_SLOTS = {
    1: 'STORM_01', 2: 'STORM_02', 3: 'STORM_03', 4: 'STORM_04',
    8: 'STORM_08', 10: 'STORM_10', 13: 'STORM_13', 16: 'STORM_16',
}
CAMPAIGN_VARIANTS = {key: slot for slot, key in CAMPAIGN_SLOTS.items()}
CAMPAIGN_DESIGNS = {
    'STORM_01': 'stair_spark', 'STORM_02': 'reverse_spear',
    'STORM_03': 'relay_triangle', 'STORM_04': 'sky_verdict',
    'STORM_08': 'cloud_tiger', 'STORM_10': 'broken_circuit',
    'STORM_13': 'charged_eye', 'STORM_16': 'black_drum',
}
_MIRROR_ANCHOR = 128
_MIRROR_LAYERS = {}


def _mirror_layer(height):
    source = _MIRROR_LAYERS.get(height)
    if source is None:
        source = pg.Surface((_MIRROR_ANCHOR * 2 + 1, height), pg.SRCALPHA)
        _MIRROR_LAYERS[height] = source
    source.fill((0, 0, 0, 0))
    return source


def _paint_mirrored(s, x, y, painter, *args):
    source = _mirror_layer(s.get_height())
    painter(source, _MIRROR_ANCHOR, y, 1, *args)
    s.blit(pg.transform.flip(source, True, False), (round(x) - _MIRROR_ANCHOR, 0))


def _p(x, y, d, point):
    return round(x + d * point[0]), round(y + point[1])


def _line(s, color, x, y, d, points, width=1):
    pts = [_p(x, y, d, point) for point in points]
    if len(pts) > 1:
        pg.draw.lines(s, color, False, pts, max(1, round(width)))


def _poly(s, color, x, y, d, points, width=0):
    pg.draw.polygon(s, color, [_p(x, y, d, point) for point in points], width)


def _circle(s, color, x, y, d, point, radius, width=0):
    pg.draw.circle(s, color, _p(x, y, d, point), max(1, round(radius)), max(0, round(width)))


def _ellipse(s, color, x, y, d, point, size, width=0):
    cx, cy = _p(x, y, d, point)
    w, h = map(lambda value: max(1, round(value)), size)
    w += 1 - w % 2
    h += 1 - h % 2
    pg.draw.ellipse(s, color, (cx - w // 2, cy - h // 2, w, h), max(0, round(width)))


def _arc(s, x, y, d, start, end, seed, weight=1):
    """Draw a jagged lightning leader in mirrored local coordinates."""
    ax, ay = start
    bx, by = end
    dx, dy = bx - ax, by - ay
    points = [start]
    for i in range(1, 7):
        u = i / 7
        offset = (sin(seed * 1.7 + i * 8.3) * 4 + sin(seed + i * 15.1) * 2)
        points.append((ax + dx * u - dy * offset / 35, ay + dy * u + dx * offset / 35))
    points.append(end)
    _line(s, DEEP, x, y, d, points, 5 + 2 * weight)
    _line(s, COLOR, x, y, d, points, 3 + weight)
    _line(s, GOLD, x, y, d, points, 2)
    _line(s, WHITE, x, y, d, points, 1)


def _travel_stair(s, x, y, d, u, weight):
    # Four charged beads hop upward along a stepped diagonal.
    for i in range(4):
        px = (-48 + i * 31) * (1 - .16 * u)
        py = 26 - i * 20 - (6 + 7 * (i % 2)) * sin(pi * u)
        if i:
            prev = ((-48 + (i - 1) * 31) * (1 - .16 * u), 26 - (i - 1) * 20 - (6 + 7 * ((i - 1) % 2)) * sin(pi * u))
            _arc(s, x, y, d, prev, (px, py), i + round(u * 8), weight)
        radius = 5 + 2 * sin(pi * u + i)
        _circle(s, INK, x, y, d, (px, py), radius + 3)
        _circle(s, GOLD if i == 3 else CYAN, x, y, d, (px, py), radius)
        _circle(s, WHITE, x, y, d, (px + 1, py - 1), 2)


def _travel_spear(s, x, y, d, u, weight):
    # A single upward-driving lance, with a barbed tail and a rising wake.
    lift = 64 * u
    _poly(s, INK, x, y, d, [(-8, 13), (0, -lift - 20), (8, 13), (3, -lift + 1), (0, -lift + 8), (-3, -lift + 1)])
    _arc(s, x, y, d, (0, 15), (0, -lift - 17), round(u * 17), weight)
    _poly(s, GOLD, x, y, d, [(-5, -lift - 8), (0, -lift - 22), (5, -lift - 8), (0, -lift - 12)])
    for side in (-1, 1):
        _line(s, CYAN, x, y, d, [(side * 11, 11), (side * 16, -lift * .42), (side * 8, -lift * .68)], 2)
        _circle(s, WHITE, x, y, d, (side * 12, 4), 2)


def _travel_triangle(s, x, y, d, u, weight):
    # Three relay nodes continually stretch a triangular circuit.
    spread = 20 + 18 * sin(pi * u)
    top = -37 - 13 * u
    nodes = [(-spread, 15), (spread, 15), (0, top)]
    for i in range(3):
        _arc(s, x, y, d, nodes[i], nodes[(i + 1) % 3], i + round(u * 21), weight)
    for i, point in enumerate(nodes):
        radius = (6, 6, 8)[i]
        _circle(s, INK, x, y, d, point, radius + 4)
        _circle(s, GOLD if i == 2 else CYAN, x, y, d, point, radius)
        _circle(s, WHITE, x, y, d, (point[0], point[1] - 1), 2)


def _travel_verdict(s, x, y, d, u, weight):
    # A dense storm shelf sends one heavy trunk down, then forks across the ground.
    cloud_y = -57 + 11 * u
    _poly(s, INK, x, y, d, [(-43, cloud_y + 8), (-34, cloud_y - 8), (-15, cloud_y - 11), (-7, cloud_y - 20), (7, cloud_y - 15), (18, cloud_y - 7), (36, cloud_y - 6), (44, cloud_y + 7), (29, cloud_y + 15), (-28, cloud_y + 14)])
    _ellipse(s, COLOR, x, y, d, (0, cloud_y + 3), (69, 21), 2)
    _arc(s, x, y, d, (0, cloud_y + 11), (0, 22), round(u * 29), weight + 1)
    reach = 24 + 23 * u
    for side in (-1, 1):
        _arc(s, x, y, d, (0, 12), (side * reach, 25), round(u * 31) + side, weight)
        _line(s, GOLD, x, y, d, [(side * reach, 25), (side * (reach + 9), 23), (side * (reach + 13), 26)], 2)


def _travel_tiger(s, x, y, d, u, weight):
    # The storm tiger pounces head-first with a visible jaw, stripes, paws and tail.
    leap = 9 + 12 * sin(pi * u)
    body_y = -5 - 16 * sin(pi * u)
    _poly(s, INK, x, y, d, [(-34, body_y - 4), (-23, body_y - 15), (2, body_y - 13), (16, body_y - 23), (31, body_y - 17), (39, body_y - 7), (31, body_y + 2), (14, body_y + 5), (1, body_y + 12), (-21, body_y + 9), (-34, body_y + 3)])
    _poly(s, VIOLET, x, y, d, [(-30, body_y - 3), (-20, body_y - 10), (3, body_y - 9), (17, body_y - 17), (29, body_y - 12), (35, body_y - 6), (27, body_y - 1), (10, body_y + 1), (0, body_y + 7), (-18, body_y + 5)])
    _poly(s, INK, x, y, d, [(23, body_y - 17), (27, body_y - 27), (32, body_y - 18), (37, body_y - 24), (39, body_y - 13)])
    _poly(s, GOLD, x, y, d, [(32, body_y - 9), (42, body_y - 7), (36, body_y - 3)])
    _circle(s, CYAN, x, y, d, (31, body_y - 12), 2)
    for i in range(3):
        xx = -16 + i * 10
        _line(s, GOLD, x, y, d, [(xx, body_y - 8), (xx + 5, body_y + 1), (xx + 1, body_y + 7)], 2)
    for side in (-1, 1):
        _arc(s, x, y, d, (side * 18, body_y + 4), (side * (31 + leap), 18 + side * 4), round(u * 33) + side, weight)
        _poly(s, GOLD, x, y, d, [(side * (29 + leap), 15 + side * 4), (side * (37 + leap), 18 + side * 4), (side * (30 + leap), 22 + side * 4)])
    _arc(s, x, y, d, (-31, body_y), (-48, body_y - 13 - 7 * u), round(u * 37), 1)


def _travel_circuit(s, x, y, d, u, weight):
    # Two separated pylons fail in sequence, then jump their broken center gap.
    gap = 14 + 13 * sin(pi * u)
    for side in (-1, 1):
        px = side * (34 - 5 * u)
        _poly(s, INK, x, y, d, [(px - 7, 4), (px + 7, 4), (px + 7, -25), (px - 7, -25)])
        _poly(s, VIOLET, x, y, d, [(px - 3, 0), (px + 3, 0), (px + 3, -20), (px - 3, -20)])
        _circle(s, GOLD, x, y, d, (px, -28), 5)
        _arc(s, x, y, d, (side * gap, -8), (side * 31, -23), round(u * 41) + side, weight)
    _arc(s, x, y, d, (-gap, -8), (gap, -8), round(u * 43), weight)
    _circle(s, WHITE, x, y, d, (-gap, -8), 3)
    _circle(s, WHITE, x, y, d, (gap, -8), 3)


def _travel_eye(s, x, y, d, u, weight):
    # A charged eye opens around a contracting iris as its orbit widens.
    radius = 21 + 28 * u
    _ellipse(s, INK, x, y, d, (0, 0), (radius * 2, radius * 1.08), 7)
    _ellipse(s, VIOLET, x, y, d, (0, 0), (radius * 1.58, radius * .74), 3)
    _poly(s, INK, x, y, d, [(-radius, 0), (-radius * .46, -radius * .42), (0, -radius * .56), (radius * .46, -radius * .42), (radius, 0), (radius * .46, radius * .42), (0, radius * .56), (-radius * .46, radius * .42)])
    iris = max(4, 12 - 6 * u)
    _circle(s, GOLD, x, y, d, (0, 0), iris + 3)
    _circle(s, CYAN, x, y, d, (0, 0), iris)
    _circle(s, INK, x, y, d, (0, 0), max(2, iris * .4))
    for side in (-1, 1):
        _arc(s, x, y, d, (side * radius * .65, -radius * .13), (side * radius * 1.22, -radius * .58), round(u * 47) + side, 1)


def _travel_drum(s, x, y, d, u, weight):
    # A broad thunder drum rocks and drives two resonant bolts into the floor.
    radius = 25 + 16 * sin(pi * u)
    wobble = 3 * sin(u * tau * 2)
    _ellipse(s, INK, x, y, d, (0, -7 + wobble), (radius * 2.2, radius * 1.18))
    _ellipse(s, VIOLET, x, y, d, (0, -8 + wobble), (radius * 1.72, radius * .9), 4)
    _ellipse(s, GOLD, x, y, d, (0, -8 + wobble), (radius * .98, radius * .56), 2)
    _ellipse(s, CYAN, x, y, d, (0, -8 + wobble), (radius * .55, radius * .3))
    for side in (-1, 1):
        _poly(s, INK, x, y, d, [(side * radius * .56, 3), (side * radius * .83, 8), (side * radius * .72, 17), (side * radius * .52, 11)])
        _arc(s, x, y, d, (side * 7, 2), (side * radius * .83, 34 + 7 * sin(u * tau)), round(u * 53) + side, weight + 1)
    wave = 17 + 22 * u
    for side in (-1, 1):
        _line(s, GOLD, x, y, d, [(side * wave, -36), (side * (wave + 7), -25), (side * wave, -14)], 2)


_CAMPAIGN_PAINTERS = {
    1: _travel_stair, 2: _travel_spear, 3: _travel_triangle,
    4: _travel_verdict, 8: _travel_tiger, 10: _travel_circuit,
    13: _travel_eye, 16: _travel_drum,
}


def _campaign_travel(s, key, origin, x, d, u, beat, weight):
    p = max(0., min(1., u))
    cx = origin + (x - origin) * p
    cy = 183
    variant = CAMPAIGN_VARIANTS[key]
    painter = _CAMPAIGN_PAINTERS[variant]
    if d > 0:
        painter(s, round(cx), cy, 1, p, weight)
        return
    # Rasterize one canonical pose, then mirror it to avoid line-rasterization
    # asymmetry between left- and right-facing Pygame strokes.
    _paint_mirrored(s, cx, cy, painter, p, weight)


def _campaign_impact(s, x, d, t, weight, variant, reduced):
    p = max(0., min(1., t / .48))
    fade = 1 - p
    if variant == 1:
        for i in range(3):
            xx = (-27 + i * 27) * fade
            _ellipse(s, GOLD if i == 2 else CYAN, x, 190, d, (xx, 0), (12 + 8 * fade, 5 + 3 * fade), 1)
            if i:
                _arc(s, x, 190, d, ((-27 + (i - 1) * 27) * fade, 0), (xx, 0), i, 1)
    elif variant == 2:
        height = 19 + 40 * fade
        _poly(s, INK, x, 188, d, [(-10, 10), (0, -height), (10, 10), (4, -height + 4), (0, -height + 14), (-4, -height + 4)])
        if not reduced:
            for side in (-1, 1):
                _line(s, GOLD, x, 188, d, [(side * 5, 5), (side * 13, -height * .45), (side * 4, -height * .7)], 2)
    elif variant == 3:
        size = 13 + 24 * fade
        nodes = [(-size, 6), (size, 6), (0, -size)]
        for i in range(3):
            _arc(s, x, 188, d, nodes[i], nodes[(i + 1) % 3], i + round(t * 29), 1)
        for point in nodes:
            _circle(s, GOLD, x, 188, d, point, max(2, 5 * fade))
    elif variant == 4:
        spread = 19 + 36 * fade
        _arc(s, x, 190, d, (0, -43 * fade), (0, 4), round(t * 31), weight)
        for side in (-1, 1):
            _arc(s, x, 190, d, (0, 2), (side * spread, 10), round(t * 37) + side, 1)
        _ellipse(s, GOLD, x, 196, d, (0, 0), (spread * 2, 5 + 7 * fade), 2)
    elif variant == 8:
        for i in (-1, 0, 1):
            start = (i * 5, -26 * fade)
            end = ((34 + i * 5) * fade, 10 + i * 6)
            middle = ((start[0] + end[0]) * .5, (start[1] + end[1]) * .5)
            _line(s, INK, x, 188, d, [start, middle, end], 5)
            _line(s, GOLD, x, 188, d, [start, end], 2)
    elif variant == 10:
        gap = 12 + 25 * fade
        for side in (-1, 1):
            _poly(s, INK, x, 190, d, [(side * gap, -4), (side * (gap + 8), -4), (side * (gap + 8), 12), (side * gap, 12)])
            _arc(s, x, 190, d, (side * gap, 0), (side * 45 * fade, -20 * fade), round(t * 41) + side, 1)
        if not reduced:
            _arc(s, x, 190, d, (-gap, 2), (gap, 2), round(t * 43), 1)
    elif variant == 13:
        radius = 15 + 32 * fade
        _ellipse(s, INK, x, 188, d, (0, 0), (radius * 2, radius), 5)
        _ellipse(s, GOLD, x, 188, d, (0, 0), (radius * 1.05, radius * .55), 2)
        _circle(s, CYAN, x, 188, d, (0, 0), 5 * fade + 1)
    elif variant == 16:
        radius = 16 + 34 * fade
        for i in range(3 if not reduced else 1):
            r = radius + i * 8
            _ellipse(s, GOLD if i == 0 else VIOLET, x, 190, d, (0, 0), (r * 2, r * .64), 2)
        _line(s, WHITE, x, 190, d, [(-9, 0), (0, -8 * fade), (9, 0)], 2)
    return True


def _paint_campaign_impact(s, x, d, t, weight, variant, reduced):
    if d > 0:
        return _campaign_impact(s, x, 1, t, weight, variant, reduced)
    source = _mirror_layer(s.get_height())
    _campaign_impact(source, _MIRROR_ANCHOR, 1, t, weight, variant, reduced)
    s.blit(pg.transform.flip(source, True, False), (round(x) - _MIRROR_ANCHOR, 0))


def bolt(s,a,b,phase,w=1):
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    pts=[a]
    for i in range(1,14):
        u=i/14
        j=sin(i*11+phase)*.087+sin(i*23+phase*4)*.042
        h=u+.043*cos(i*5+phase)
        pts.append((x+dx*h-dy*j,y+dy*h+dx*j))
    pts.append(b)
    for i in (4,8,11):
        a,c=pts[i]
        k=(-1)**i*.22
        pg.draw.lines(s,COLOR,False,[(a,c),(a+k*dy,c-k*dx),(a+k*dy-4,c-k*dx+6),(a+dy*k*1.6+dx*.2,c-dx*k*1.6+dy*.2)],1)
    for col,thick in [((86,37,187),w*3+2),(COLOR,2*w+1),(GOLD,w+1),(WHITE,w)]:
        pg.draw.lines(s,col,False,pts,thick)


def charge(s,x,y,d,u,n):
    for j in range(3):bolt(s,fx.polar(x,y,j*tau/3+u*d,24-16*u),(x,y),int(u*6)+j)


def travel(s,origin,x,d,u,n,i,w):
    if n in CAMPAIGN_SLOTS:
        _campaign_travel(s, CAMPAIGN_SLOTS[n], origin, x, d, u, i, w)
        return
    phase=int(u*8)+n+i
    if n in (2,4,10,13,16,19,21,22,24,28,30):
        a=x+sin(n+i)*37
        bolt(s,(a,56),(x+24*(1-u)*cos(phase),62+124*u**1.6),phase,2+w)
    elif n in (5,6,11,14,15,17,23,25,26,31):
        for sign in (-1,1):
            a=x+sign*(58+10*sin(n))*(1-u)
            bolt(s,(x+sign*64,110+24*sin(n+u*7)),(a,183),phase+sign,2)
    else:
        h=abs(sin(pi*u*(1+n%4)))*(18+n%6*7)
        a=origin+(x-origin)*u
        bolt(s,(origin,183),(a,184-h),phase,2+w)


def seal(s,x,y,n,t,k,p):
    phase=int(t*19)
    if n==10:
        for i in range(11):
            a,b=x+(i-5)*14*k,76+sin(i*41+t*9)*8
            r=int((23-abs(i-5)*2)*k)
            for j,c in enumerate(((71,38,135),(145,88,227),(58,33,123))):
                pg.draw.circle(s,c,(a,b-3*j),r)
        for i in (-1,0,1):
            bolt(s,(x+i*51*k,78),(x+i*(40-32*p),191),phase+i,4 if not i else 1)
    elif n==14:
        for sign in (-1,1):
            pts=[(x+sign*(56-24*p+31*cos(j*.2))*k,114+41*k*sin(j*.2)) for j in range(-9,20)]
            fx.sweep(s,[(59,29,115),COLOR,GOLD,WHITE],pts,11*k)
            bolt(s,pts[-1],(x,188),phase+sign,2)
            bolt(s,pts[0],(x,99),phase-sign,1)
    elif n in (1,3,6):
        m={1:4,3:3,6:7}[n]
        pts=[(x+(27+4*m)*cos(t*5+j*tau/m)*k,153+34*sin(t*5+j*tau/m)*k) for j in range(m)]
        for j,b in enumerate(pts):
            bolt(s,b,pts[j-1] if n==3 else (x,y),phase+j,1)
            pg.draw.circle(s,WHITE,b,3)
    elif n==20:
        for i in (-1,1): bolt(s,(x-i*89,151+i*17),(x,188),phase+i,2)
    elif n==27:
        for i in range(4):
            a=i*1.57+t*8
            bolt(s,fx.polar(x,132,a,71*k),(x,162),phase+i,2)


def impact(s,x,d,t,w,n,reduced):
    if n in CAMPAIGN_SLOTS:
        if t >= .48:
            return
        _paint_campaign_impact(s, x, d, t, w, n, reduced)
        return
    phase=int(t*27)+n
    k=max(0,1-t/.56)
    for sign in (-1,1):
        if k>0:bolt(s,(x,196),(x+sign*(56+w*14)*k,198),phase,1)
        if t<.20 and not reduced:
            bolt(s,(x+sign*(20+17*w)*k,134+15*sin(n+sign)),(x,187),phase+sign,2+w)
    for a,b,j,f in fx.flecks(x,d,t,w,n,reduced):
        pg.draw.lines(s,GOLD if j%2 else WHITE,False,[(a-5*d*f,b-4*f),(a,b),(a-2*d*f,b+f),(a+5*d*f,b+3*f)],1)
