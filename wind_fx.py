"""Wind school. Open air cuts, spinning foliage and a breakaway paper kite."""
from math import cos, sin, pi, tau
import pygame as pg
from fx_brush import sweep, polar
from balance_config import SIGNATURE_STRIKES

SCHOOL = 'WIND'
EXTRAS = ('TEMPEST', 'GALE_REAPERS')
COLOR = (76, 241, 186)
WHITE = (236, 255, 224)
GOLD = (255, 212, 87)
TEAL = (14, 109, 123)
AIR = (TEAL, COLOR, WHITE)
SILK = ((27, 71, 102), (9, 162, 146), (117, 255, 192), WHITE)
CAMPAIGN_IDS = {1, 8, 10, 12, 18, 19, 21, 22}
DARK_AIR = (8, 52, 75)
AUTUMN = ((220, 91, 43), (250, 177, 65), (153, 211, 84), (253, 226, 146))

# Public slot 29 uses internal effect 31, after two legacy variants.
NEW_SPELL_ID = 'WIND_29'
NEW_SPELL_NAME = 'Tứ Dực Phi Luân'
NEW_SPELL_DURATION = 1.24
NEW_SPELL_BEATS = (.76,)
KITE_OFFSETS = SIGNATURE_STRIKES['WIND_28'][1]
SAIL_REACH = 88


def _petal(surface, x, y, angle, reach, breadth, palette, bend):
    """A curved, pointed sail with a separate spine, never a rectangular streak."""
    if reach < 2 or breadth < .5:
        return
    ca, sa = cos(angle), sin(angle)
    points = []
    spine = []
    for j in range(13):
        u = j/12
        curve = bend*sin(pi*u)
        cx, cy = x+ca*reach*u-sa*curve, y+sa*reach*u+ca*curve
        width = breadth*sin(pi*u)**.72
        points.extend(((cx-sa*width, cy+ca*width),))
        spine.append((cx, cy))
    for j in range(12, -1, -1):
        u = j/12
        curve = bend*sin(pi*u)
        cx, cy = x+ca*reach*u-sa*curve, y+sa*reach*u+ca*curve
        width = breadth*sin(pi*u)**.72
        points.append((cx+sa*width*.56, cy-ca*width*.56))
    pg.draw.polygon(surface, palette[0], points)
    side = [points[0], spine[3], spine[6], spine[9], points[12], points[13], points[18], points[25]]
    pg.draw.polygon(surface, palette[1], side)
    pg.draw.lines(surface, COLOR, True, points, max(1, round(breadth*.09)))
    pg.draw.lines(surface, palette[2], False, spine[1:], max(1, round(breadth*.14)))


def _wheel(surface, x, y, angle, scale, reduced=False):
    """A rotating four-sail vane; each blade curves into its own silhouette."""
    blades = ((0, 1.00, 1.00), (1, .94, .86), (2, .86, .89), (3, .94, .86))
    for j, reach, width in blades:
        a = angle+j*pi*.5
        palette = ((11, 92, 117), (12, 197, 154), WHITE)
        if j == 2:
            palette = ((18, 88, 120), (27, 169, 178), WHITE)
        _petal(surface, x, y, a, scale*reach*2.4, scale*width*.72, palette, -scale*.56)
        if scale > 20 and not reduced:
            curl(surface, x, y, scale*reach*2.4, scale*reach*2.4, a, -.86, 3)
    pg.draw.circle(surface, (12, 64, 93), (round(x), round(y)), max(3, round(.48*scale)))
    pg.draw.circle(surface, GOLD, (round(x), round(y)), max(2, round(.31*scale)))
    pg.draw.circle(surface, WHITE, (round(x-.1*scale), round(y-.1*scale)), max(1, round(.16*scale)))


def draw_new_spell(surface, source, target, age, facing, reduced=False):
    """Draw Tứ Dực Phi Luân at arbitrary time without changing gameplay state.

    Args:
        surface: transparent or opaque Pygame surface.
        source: (x,y) cast origin in surface coordinates.
        target: (x,y) authored hit point, shared by both facing directions.
        age: seconds since cast, clamped by the 1.24 s lifetime.
        facing: 1 or -1. The orbit curves in the corresponding direction.
        reduced: fewer residue leaves and no impact flash.

    Timing uses a .18 s spiral wind-up, .58 s corkscrew flight and a .48 s
    upward gust recovery. The flight reaches target exactly at age .76 s.
    """
    if not 0 <= age < NEW_SPELL_DURATION:
        return
    facing = 1 if facing >= 0 else -1
    sx, sy = source
    tx, ty = target
    if age < .18:
        u = age/.18
        # The vane unfolds while a pair of leaves circle a tightening eye.
        scale = .2+.8*(u*u*(3-2*u))
        _wheel(surface, sx, sy-10*sin(pi*u), pi/2+facing*(u-1)*pi,
               17*scale, reduced)
        if not reduced:
            for j in range(2):
                a = age*13*facing+j*pi
                leaf(surface, sx+27*cos(a), sy-9+15*sin(a), a+1, 5+4*u)
        return

    # The leading tip touches the floor. Keep the hub above the crowd.
    hub_y = ty-SAIL_REACH
    full = SAIL_REACH/2.4
    if age < .76:
        u = (age-.18)/.58
        def path(v):
            q = v*v*(3-2*v)
            return sx+(tx-sx)*q, sy+(hub_y-sy)*q+17*sin(tau*v)*sin(pi*v)
        x, y = path(u)
        rotation = pi/2 + facing*(2*tau*(u-1) - .5*sin(tau*u))
        scale = 17+(full-17)*sin(pi*u*.5)
        _wheel(surface, x, y, rotation, scale, reduced)
        if u > .2:
            count = 2 if reduced else 4
            for j in range(count):
                lag = .11+.075*j
                past = max(0., u-lag)
                px, py = path(past)
                leaf(surface, px, py+9+j*3, rotation+j*2,
                     max(2, 5-j*.6)*(1-.2*past), j%3 == 0)
        return

    residue = age-.76
    u = min(1., residue/.48)
    # Contact briefly folds the four sails, then throws their leaves upward.
    if residue < .21:
        fold = max(0., (residue-.045)/.165)
        _wheel(surface, tx, hub_y-27*fold, pi/2+facing*fold*3.3, full*(1-fold**2), reduced)
        if residue < .045:
            pg.draw.circle(surface, WHITE, (round(tx), round(ty)), 3)
        if not reduced:
            pg.draw.circle(surface, WHITE, (round(tx), round(ty)), max(1, round(12*(1-fold))), 1)
    if residue < .48:
        count = 7 if reduced else 13
        for j in range(count):
            a = tau*j/count+facing*residue*4
            radial = 10+u*(80+12*(j%3))
            rise = (1-(1-u)**3)*(96+12*(j%4))
            px = tx+cos(a)*radial
            py = ty-sin(a)*radial*.28-rise+12*u*u
            leaf(surface, px, py, a+residue*7, max(1, 14*(1-u)), j%3==0)
        if not reduced and residue < .28:
            curl(surface, tx, ty+7, 20+residue*100, 9+residue*26,
                 facing*residue*8, facing*2.5, 4*(1-residue/.28), -12)


def leaf(s, x, y, a, r, gold=False):
    if r < 1:
        return
    b = polar(x, y, a, -r)
    tip = polar(x, y, a, r)
    mid = polar(x, y, a+1.57, r*.5)
    pg.draw.polygon(s, GOLD if gold else COLOR, [b, mid, tip, polar(x, y, a-1.57, .33*r)])
    pg.draw.polygon(s, (217, 114, 48) if gold else TEAL, [b, mid, tip])
    pg.draw.line(s, WHITE, b, tip)


def curl(s, x, y, rx, ry, a, delta, w, tilt=0):
    if w < .5:
        return
    angles = (a+delta*i/16 for i in range(17))
    points = [(x+rx*cos(z), y+ry*sin(z)+tilt*cos(z)) for z in angles]
    sweep(s, AIR, points, w)


def _local(x, y, along, across, angle, facing=1):
    """Point in a directional basis, with an exact horizontal facing mirror."""
    return (x+facing*(along*cos(angle)-across*sin(angle)),
            y+along*sin(angle)+across*cos(angle))


def _leafblade(s, x, y, length, width, angle=0, facing=1, ink=COLOR):
    """Broad veined leaf sail used by the gliding-leaf spell."""
    if length < 2 or width < 1:
        return
    steps = (0, .12, .28, .48, .68, .86, 1)
    left = [_local(x, y, length*u, -width*sin(pi*u)**.78, angle, facing)
            for u in steps]
    right = [_local(x, y, length*u, width*.68*sin(pi*u)**.78, angle, facing)
             for u in steps]
    pg.draw.polygon(s, DARK_AIR, left+right[::-1])
    pg.draw.polygon(s, ink, left+[right[-1], right[-2], right[-3], right[-4]])
    spine = [_local(x, y, length*u, 0, angle, facing) for u in steps]
    pg.draw.lines(s, WHITE, False, spine, max(1, round(width*.11)))
    for u in (.30, .48, .66, .82):
        root = _local(x, y, length*u, 0, angle, facing)
        for side in (-1, 1):
            tip = _local(x, y, length*(u-.09), side*width*.68*sin(pi*u)**.78,
                         angle, facing)
            pg.draw.line(s, TEAL if side < 0 else WHITE, root, tip, 1)


def _feather(s, x, y, length, width, angle=0, facing=1, gold=False):
    """Tapered feather with a visible shaft and cut barbs."""
    if length < 2 or width < 1:
        return
    steps = (0, .16, .36, .58, .78, .93, 1)
    left = [_local(x, y, length*u, -width*sin(pi*u)**.72, angle, facing)
            for u in steps]
    right = [_local(x, y, length*u, width*.62*sin(pi*u)**.72, angle, facing)
             for u in steps]
    fill = GOLD if gold else COLOR
    pg.draw.polygon(s, DARK_AIR, left+right[::-1])
    pg.draw.polygon(s, fill, left+[right[-1], right[-2], right[-3], right[-4]])
    shaft = [_local(x, y, length*u, 0, angle, facing) for u in steps]
    pg.draw.lines(s, WHITE, False, shaft, max(1, round(width*.12)))
    for u in (.28, .44, .60, .76, .88):
        root = _local(x, y, length*u, 0, angle, facing)
        for side in (-1, 1):
            tip = _local(x, y, length*(u-.075), side*width*.76*sin(pi*u)**.72,
                         angle, facing)
            pg.draw.line(s, TEAL if side < 0 else WHITE, root, tip, 1)


def _eagle(s, x, y, scale, facing=1, flap=0):
    """Compact eagle silhouette with a hooked beak, spread wings and talons."""
    if scale <= 0:
        return
    def p(dx, dy):
        return x+facing*dx*scale, y+dy*scale
    for side in (-1, 1):
        wing = [p(-12, -2), p(-4, side*11), p(-13, side*(28+flap*9)),
                p(-2, side*(23+flap*5)), p(8, side*(34+flap*10)),
                p(12, side*15), p(24, side*8), p(15, side*1)]
        pg.draw.polygon(s, DARK_AIR, wing)
        pg.draw.polygon(s, COLOR, [wing[0], wing[1], wing[2], wing[3], wing[5]])
        for j in range(3):
            start = p(-3+j*5, side*(13+flap*4))
            end = p(4+j*5, side*(26+flap*8))
            pg.draw.line(s, WHITE if j == 1 else TEAL, start, end, max(1, round(2*scale)))
    body = [p(-24, 0), p(-10, -7), p(9, -6), p(19, -1), p(8, 6), p(-12, 7)]
    pg.draw.polygon(s, DARK_AIR, body)
    pg.draw.polygon(s, (18, 137, 139), [body[1], body[2], body[3], body[4], body[5]])
    pg.draw.circle(s, WHITE, tuple(round(v) for v in p(17, -5)), max(1, round(2*scale)))
    pg.draw.polygon(s, GOLD, [p(20, -3), p(33, 0), p(20, 2)])
    for j in range(2):
        base = p(4+j*6, 6)
        pg.draw.lines(s, GOLD, False, [base, p(8+j*6, 12), p(12+j*6, 10)],
                      max(1, round(2*scale)))
    tail = [p(-18, -2), p(-34, -9), p(-29, 0), p(-34, 8), p(-17, 3)]
    pg.draw.polygon(s, DARK_AIR, tail)
    pg.draw.line(s, WHITE, p(-20, 0), p(-31, 0), max(1, round(scale)))


def _tornado(s, x, base, scale, phase, facing=1, reduced=False):
    """Broad cloud funnel twisting down into a narrow, leaf-filled foot."""
    if scale <= .02:
        return
    height = 92*scale
    left, right = [], []
    for j in range(13):
        u = j/12
        y = base-height*(1-u)
        width = (8+43*u)*scale
        drift = 7*scale*sin(phase+u*tau)*u
        center = x+facing*drift
        left.append((center-width, y))
        right.append((center+width, y))
    pg.draw.polygon(s, DARK_AIR, left+right[::-1])
    pg.draw.polygon(s, (21, 145, 151), left[2:]+right[-3::-1])
    pg.draw.lines(s, WHITE, False, left[1::3], max(1, round(2*scale)))
    # Two rising helixes make the funnel visibly rotate instead of reading as a cone.
    for strand in range(1 if reduced else 2):
        points = []
        for j in range(37):
            u = j/36
            radius = (8+43*(1-u))*scale
            center = x+facing*7*scale*sin(phase+u*tau)*u
            a = phase+facing*(u*tau*2.35+strand*pi)
            points.append((center+facing*radius*cos(a), base-height*u))
        pg.draw.lines(s, WHITE if strand == 0 else (78, 232, 203), False,
                      points, max(1, round((2 if reduced else 3)*scale)))
    count = 3 if reduced else 6
    for j in range(count):
        u = (j+.5)/count
        cy = base-height*(1-u)
        radius = (9+41*u)*scale
        cx = x+facing*7*scale*sin(phase+u*tau)*u
        a = phase+facing*u*tau*2.35
        leaf(s, cx+facing*radius*cos(a), cy, a, 8*scale, j%2==0)
    pg.draw.ellipse(s, (10, 83, 101),
                    (round(x-12*scale), round(base-4*scale),
                     max(2, round(24*scale)), max(2, round(8*scale))))


def _crescent(s, x, y, radius, angle, facing=1, width=.36):
    """Heavy crescent blade with a hollow inner edge and bright cutting rim."""
    if radius < 2:
        return
    outer, inner = [], []
    for j in range(25):
        a = -1.12+j*2.24/24+angle
        outer.append((x+facing*radius*cos(a), y+radius*sin(a)))
    inner_radius = radius*(1-width)
    for j in range(24, -1, -1):
        a = -1.12+j*2.24/24+angle
        inner.append((x+facing*(inner_radius*cos(a)-radius*.27*cos(angle)),
                      y+inner_radius*sin(a)-radius*.27*sin(angle)))
    pg.draw.polygon(s, DARK_AIR, outer+inner)
    pg.draw.polygon(s, (24, 171, 163), outer[2:]+inner[2:-2])
    pg.draw.lines(s, WHITE, False, outer, max(1, round(radius*.045)))
    tip_a = angle
    tip = (x+facing*radius*cos(tip_a), y+radius*sin(tip_a))
    pg.draw.circle(s, GOLD, (round(tip[0]), round(tip[1])), max(1, round(radius*.045)))


def _fan(s, x, y, scale, facing=1, rotation=0):
    """Open ceremonial fan with curved leaf panels, ribs and a long grip."""
    if scale <= .02:
        return
    pivot = (x-facing*16*scale, y+5*scale)
    radius = 68*scale
    angles = [-1.16+i*2.32/12+rotation for i in range(13)]
    tips = [(pivot[0]+facing*radius*cos(a), pivot[1]+radius*sin(a)) for a in angles]
    pg.draw.polygon(s, DARK_AIR, [pivot]+tips)
    panels = ((24, 158, 158), (92, 211, 150), (231, 177, 64), (24, 158, 158))
    for j in range(12):
        pg.draw.polygon(s, panels[j%len(panels)], [pivot, tips[j], tips[j+1]])
        pg.draw.line(s, WHITE if j%3==0 else TEAL, pivot, tips[j+1],
                     max(1, round(1.5*scale)))
    pg.draw.lines(s, GOLD, False, tips, max(2, round(3*scale)))
    grip_end = (pivot[0]-facing*25*scale, pivot[1]+8*scale)
    pg.draw.line(s, DARK_AIR, pivot, grip_end, max(3, round(7*scale)))
    pg.draw.line(s, GOLD, pivot, grip_end, max(1, round(2*scale)))
    pg.draw.circle(s, WHITE, (round(pivot[0]), round(pivot[1])), max(2, round(5*scale)))


def _tree(s, x, base, height, facing, phase, index):
    """One stylized autumn tree with a forked trunk and clustered leaf crown."""
    width = max(2, height*.075)
    trunk = [(x-width, base), (x-width*.52, base-height*.45),
             (x-width*.30, base-height), (x+width*.30, base-height),
             (x+width*.58, base-height*.40), (x+width, base)]
    pg.draw.polygon(s, DARK_AIR, trunk)
    pg.draw.line(s, GOLD, (round(x), round(base-3)),
                 (round(x-facing*2), round(base-height*.82)), max(1, round(width*.28)))
    crown_x = x-facing*height*.10
    crown_y = base-height*.80
    clusters = ((-1, -.15), (0, -.36), (1, -.12), (-.55, .08), (.55, .10))
    for j, (dx, dy) in enumerate(clusters):
        cx = crown_x+facing*dx*height*.27
        cy = crown_y+dy*height*.34
        rx = height*(.20 if j != 1 else .25)
        ry = height*(.12 if j != 1 else .15)
        ink = AUTUMN[(j+index)%len(AUTUMN)]
        pg.draw.ellipse(s, DARK_AIR, (round(cx-rx-2), round(cy-ry-2),
                                      round(2*rx+4), round(2*ry+4)))
        pg.draw.ellipse(s, ink, (round(cx-rx), round(cy-ry),
                                 round(2*rx), round(2*ry)))
        for leaf_i in range(4):
            a = phase+leaf_i*tau/4+j*.7
            leaf(s, *polar(cx, cy, a, rx*.64), a+pi/2, max(3, height*.10),
                 (j+leaf_i)%3==0)


def _grove(s, x, base, scale, facing, phase, reduced=False):
    """A small stand of individually forked trees shedding autumn leaves."""
    if scale <= .02:
        return
    trees = ((-32, 60, 0), (-8, 87, 1), (20, 72, 2), (42, 52, 3))
    if reduced:
        trees = trees[:3]
    for dx, height, index in trees:
        _tree(s, x+facing*dx*scale, base, height*scale, facing, phase+index*.43, index)
    count = 4 if reduced else 9
    for j in range(count):
        a = phase*1.3+j*tau/count
        radius = scale*(37+8*(j%3))
        px = x+facing*cos(a)*radius
        py = base-scale*(42+23*sin(a))+12*sin(phase+j)
        leaf(s, px, py, a+phase, max(3, 8*scale), j%2==0)


def _seed(s, x, y, size, angle, facing=1):
    """Floating seed pod beneath a ribbed, parachute-like tuft."""
    if size < 2:
        return
    def p(along, across):
        return _local(x, y, along*size, across*size, angle, facing)
    hub = p(-.16, 0)
    pod = [p(.12, -.13), p(.48, -.09), p(.58, 0), p(.45, .11), p(.12, .10)]
    pg.draw.polygon(s, DARK_AIR, pod)
    pg.draw.polygon(s, GOLD, [pod[0], pod[1], pod[2], pod[3]])
    pg.draw.line(s, WHITE, pod[0], pod[2], max(1, round(size*.055)))
    for j in range(9):
        across = (j/8-.5)*1.35
        tip = p(-.48+abs(j-4)*.035, across)
        pg.draw.line(s, WHITE if j%2 else COLOR, hub, tip, max(1, round(size*.035)))
        pg.draw.circle(s, GOLD if j%3==0 else WHITE, (round(tip[0]), round(tip[1])),
                       max(1, round(size*.045)))
    pg.draw.line(s, TEAL, hub, p(.17, 0), max(1, round(size*.035)))


def _campaign_charge(s, x, y, facing, u, n):
    """Authored wind-up silhouettes for the eight campaign wind spells."""
    if n == 1:
        length = 26+28*u
        _leafblade(s, x-facing*length*.46, y-5, length, 8+5*u, -.12, facing)
        for j in range(2):
            a = facing*(u*2.4+j*pi)
            leaf(s, x-facing*19*cos(a), y+10*sin(a), a, 6+2*u, j==1)
    elif n == 8:
        _eagle(s, x, y-3, .74+.16*u, facing, sin(u*tau*.5))
        curl(s, x-facing*17, y+15, 24+7*u, 8, -.4, 1.1, 2)
    elif n == 10:
        _tornado(s, x, y+24, .43+.25*u, u*tau, facing, reduced=True)
    elif n == 12:
        _crescent(s, x, y, 24+17*u, -.32+.18*u, facing, .40)
        curl(s, x-facing*5, y+4, 15+8*u, 5, .4, 1.6, 2)
    elif n == 18:
        for j in range(3):
            _feather(s, x-facing*(22+8*j), y+(j-1)*10, 24+12*u, 4+u,
                     -.12+(j-1)*.18, facing, j==1)
    elif n == 19:
        _fan(s, x, y-1, .43+.18*u, facing, -.06+u*.12)
    elif n == 21:
        _grove(s, x, y+30, .48+.14*u, facing, u*2, reduced=True)
    elif n == 22:
        for j in range(5):
            a = j*tau/5+u*1.8
            sx = x+facing*cos(a)*(14+7*u)
            sy = y+sin(a)*(13+5*u)
            _seed(s, sx, sy, 11+3*u, -.85+a*.16, facing)


def _campaign_travel(s, origin, x, facing, u, n, i, w):
    """Distinct flight paths that advance from caster to the authored hitpoint."""
    front = origin+(x-origin)*u
    lift = sin(pi*u)
    if n == 1:
        length = 76+12*lift
        _leafblade(s, front-facing*length*.52, 153-27*lift, length, 18, -.18, facing)
        for j in range(4):
            age = max(0, u-j*.13)
            px = origin+(x-origin)*age-facing*(15+8*j)
            leaf(s, px, 174+4*(j%2), facing*.2+u*2+j, 8-0.8*j, j==2)
    elif n == 8:
        _eagle(s, front, 155-24*lift, 1.24, facing, sin(u*tau*1.5))
        for j in range(2):
            cx = front-facing*(31+16*j)
            curl(s, cx, 173-12*lift+j*7, 29+8*lift, 8, .1+u*1.4+j, 1.3, 3)
    elif n == 10:
        _tornado(s, front, 194, .78+.18*lift, facing*u*tau*1.4, facing)
    elif n == 12:
        _crescent(s, front-facing*8, 163-23*lift, 40+15*lift,
                  -.15+facing*.22*sin(pi*u), facing, .34)
        for j in range(2):
            curl(s, front-facing*(20+13*j), 164-23*lift, 52+8*j, 8,
                 .3+j*.25, 1.1, 3-j)
    elif n == 18:
        for j in range(3):
            _feather(s, front-facing*(53+8*j), 164+(j-1)*13, 57-4*j,
                     10-1.5*j, -.10+(j-1)*.10, facing, j==1)
    elif n == 19:
        for j in range(3):
            curl(s, front-facing*(43+14*j), 172+j*7, 32+8*j, 8,
                 -.1+u*1.7+j*.4, 1.1, 4-j)
        _fan(s, front, 166-14*lift, .90, facing, -.16+.24*sin(pi*u))
    elif n == 21:
        _grove(s, front, 193, .68, facing, u*2.6, reduced=True)
        for j in range(4):
            px = front-facing*(35+12*j)
            leaf(s, px, 152+17*j-12*lift, u*5+j, 9, j%2==0)
    elif n == 22:
        for j in range(7):
            phase = j*1.7+u*tau
            radius = 16+6*j
            sx = front+facing*cos(phase)*radius
            sy = 155+sin(phase)*19-j*5
            _seed(s, sx, sy, 15-0.7*j, -1.05+.2*sin(phase), facing)
        curl(s, front-facing*28, 181, 37, 11, u*2, facing*1.2, 3)


def _campaign_impact(s, x, facing, t, w, n, reduced):
    """Material-specific contact poses, retaining the spell's main silhouette."""
    u = min(1., max(0., t/.68))
    scale = 1-u
    if n == 1:
        length = 62*scale
        _leafblade(s, x-facing*39*scale, 174+11*u, length, 17*scale,
                   -.12+facing*.10*sin(pi*u), facing)
        for j in range(2 if reduced else 4):
            px = x-facing*(30+17*j)*scale
            leaf(s, px, 188+3*(j%2), facing*.18+j*.8+t*3, 8*scale, j==2)
        if not reduced:
            curl(s, x-facing*25, 184, 36*scale, 7*scale, t*2, facing*1.2, 3*scale)
    elif n == 8:
        _eagle(s, x-facing*4, 168+16*u, .92-.28*u, facing, 1-u)
        for side in ((-1,) if reduced else (-1, 1)):
            curl(s, x+facing*side*21, 189, 23+12*scale, 8+4*scale,
                 side*.3, facing*1.3, 3*scale)
    elif n == 10:
        _tornado(s, x, 197, .76-.35*u, facing*(.7+u*2), facing, reduced)
    elif n == 12:
        _crescent(s, x-facing*(9+u*18), 177, (50+15*scale)*scale,
                  -.9+u*.55, facing, .31)
        if not reduced:
            _crescent(s, x+facing*18, 184, 28*scale, 1.35-u*.4, facing, .42)
    elif n == 18:
        count = 3 if reduced else 5
        for j in range(count):
            a = j*tau/count+facing*.15
            start_x = x+facing*cos(a)*13
            start_y = 184+sin(a)*5
            _feather(s, start_x, start_y, (42+10*(j%2))*scale,
                     9*scale, a, facing, j%3==0)
    elif n == 19:
        _fan(s, x, 181, .88-.25*u, facing, -.30+u*.24)
        if not reduced:
            for j in range(3):
                curl(s, x-facing*(32+15*j), 184+j*5, 39+8*j, 7,
                     facing*t*2+j*.5, 1.1, 3)
    elif n == 21:
        _grove(s, x, 201, .60-.18*u, facing, t*3, reduced)
    elif n == 22:
        count = 4 if reduced else 8
        for j in range(count):
            a = j*tau/count+t*4
            radius = 17+scale*(28+4*(j%3))
            sx = x+facing*cos(a)*radius
            sy = 174+sin(a)*radius*.48-12*scale
            _seed(s, sx, sy, (13+4*(j%2))*scale, a-pi*.55, facing)


def charge(s, x, y, d, u, n):
    if n in CAMPAIGN_IDS:
        _campaign_charge(s, x, y, d, max(0., min(1., u)), n)
        return
    for i in range(3):
        a = d*(u*3+i*tau/3)
        r = 24-16*u
        curl(s, x, y, r, r*.6, a, -1.3*d, 2)
        leaf(s, *polar(x, y, a, r), a+1, 6, n in (19, 21, 28))


def travel(s, origin, x, d, u, n, i, w):
    """One stroke per beat. The world-space kick runs separately on contact."""
    if n in CAMPAIGN_IDS:
        _campaign_travel(s, origin, x, d, max(0., min(1., u)), n, i, w)
        return
    back = 1-u
    front = origin+(x-origin)*u
    lift = sin(pi*u)
    if n == 31:
        return  # The complete figure-eight flight is drawn by seal().
    if n == 1:
        for j in range(3):
            a = j*tau/3+d*u*6
            leaf(s, *polar(front, 183-22*lift, a, 13), a+1, 11)
    elif n == 2:
        curl(s, x, 190-58*u, 26*u, 11, u*10, 4*d, 5, -7*d)
    elif n == 3:
        for j in range(5):
            f = max(0, u*u-j*.06)
            leaf(s, x-d*(1-f)*(61-31*i), 188-(1-f)*88, .9*d, 13-2*j)
    elif n == 4:
        for j in range(3):
            curl(s, x, 56+127*u-j*10, 18+j*14, 9, 7*u+j, -4*d, 3)
    elif n == 5:
        curl(s, front, 178-37*lift, d*26, 19, 8*u, 3, 6)
    elif n == 6:
        for j in range(3):
            r = back*(52+13*j)
            curl(s, x, 180, r, r*.28, u*3+j*2, 1.65, 4, 15*back)
    elif n == 7:
        for j in range(9):
            leaf(s, front-d*j*6, 194-17*abs(sin(5*u+j)), j+u*6, 5, True)
    elif n == 8:
        for side in (-1, 1):
            curl(s, x+side*49, 179-86*back, 42*side, 20, 2.6, 2, 4, -25)
    elif n == 9:
        curl(s, x-46*d, 157, 67*d, 57, 4.4+u, 1.3*u, 5)
    elif n == 10:
        for j in range(9):
            f = (j/9+u)%1
            leaf(s, x+cos(13*f)*f*58*d, 187-115*f, 6*f, 6, j%3==0)
    elif n == 11:
        for j in (0, pi):
            curl(s, x, 149, 50, 44, j+d*u*5, 2.2, 4)
    elif n == 12:
        curl(s, front, 153, 24*d, 43, -1.4, 2.8, 7, -11)
    elif n == 13:
        a = u*4+2*i
        curl(s, *polar(x, 182-61*back, a, 47*back), d*32, 22, a, 2.7, 5)
    elif n == 14:
        for side in (-1, 1):
            leaf(s, x+side*93*back, 183-62*lift, side*4*u, 13, True)
    elif n == 15:
        for j in range(4):
            leaf(s, front+(-1)**i*j*7, 186-(57-j*9)*back, .8*d, 9)
    elif n == 16:
        curl(s, x, 184-(105-23*i)*back, 72, 14, u*5, 5.6, 5)
    elif n == 17:
        curl(s, x, 181, 54*d*(-1)**i, 39, pi+pi*u, -2*u, 6)
    elif n == 18:
        for j in range(3):
            leaf(s, x-d*(j+1)*21*back, 189-(131-14*j)*back, 1.2*d, 14)
    elif n == 19:
        for j in range(7):
            a = 2.9+u+j*.24
            leaf(s, *polar(x, 187, a, back*81), a, 23*lift, j==3)
    elif n == 20:
        for side in (-1, 1):
            curl(s, x+side*42, 183-44*lift, 36*side, 22, 3, 2.6, 5, -11)
    elif n == 21:
        for j in range(9):
            leaf(s, x+back*61*cos(j+u*4), 184-back*(53+j*10), j+u*9, 8, True)
    elif n == 22:
        for j in range(9):
            b = polar(x, 135, j*tau/9, 55*u)
            pg.draw.circle(s, WHITE, b, 3)
            pg.draw.line(s, COLOR, b, polar(*b, j*tau/9, -9))
    elif n == 23:
        curl(s, x+21*d*sin(6*u), 129+56*u, 70*u, 31*u, .3, 2.6, 5)
    elif n == 24:
        for j in range(3):
            curl(s, x+back*42*d, 186-(91+j*15)*back, 19+j*7, 11, u*9+j, 3, 3, 11*d)
    elif n == 25:
        curl(s, x, 192, 89*back, 87*back, pi, pi, 4)
    elif n == 26:
        for j in (-1, 0, 1):
            curl(s, x+46*j*back, 180-30*lift, 26, 8, j-u*9, 4, 4, j*17)
    elif n == 27:
        a = 3.4+i*.8
        for j in range(4):
            leaf(s, *polar(x, 178, a+j*.08, back*99+j*6), a, 11-j*2, j==1)
    elif n == 28:
        # The kite itself is drawn on the target layer. Loose knots fall away here.
        for j in range(5):
            leaf(s, front-8*j*d, 183-70*lift+7*sin(j+u*8), j+u*3, 5, True)
    elif n == 29:
        curl(s, x, 130, 83*back, 56, u*10, 4.2, 6)
    elif n == 30:
        for side in (-1, 1):
            curl(s, x+90*side*back, 147, -side*33, 48, -1.6, 3, 4)


def kite(s, x, t, k):
    # Strike, rebound, dive again, then break free. x tracks each contact.
    if t < .36:
        u = t/.36
        cx = x-117*(1-u)**1.65
        cy = 95-25*sin(pi*u)+69*u**3
        a = -.64+1.04*u
    elif t < .67:
        u = (t-.36)/.31
        cx, cy = x+46*sin(pi*u), 164-100*sin(pi*u)
        a = .4-1.17*sin(pi*u)-.82*u
    else:
        u = min(1., (t-.67)/.59)
        cx, cy = x-97*u, 164-140*u+64*u*u
        a = -.42-2.9*u
    # Anchor the lower tip exactly on the collision marker on each beat.
    cx -= 31*k*sin(a)
    cy += 28-31*k*cos(a)

    def pt(dx, dy):
        return (cx+k*(dx*cos(a)+dy*sin(a)), cy+k*(dy*cos(a)-dx*sin(a)))
    for side in (-1, 1):
        tail = [pt(side*(16+8*sin(t*21-i*.3)), 8-3*i) for i in range(16)]
        sweep(s, SILK, tail, k*4)
        for j in (5, 11, 15):
            leaf(s, *tail[j], t*10+j, 5*k, True)
    top, left, bottom, right = pt(0, -30), pt(-35, -6), pt(0, 31), pt(35, -6)
    center = pt(0, -6)
    corners = [top, left, bottom, right]
    for j, ink in enumerate([COLOR, TEAL, GOLD, WHITE]):
        pg.draw.polygon(s, ink, [corners[j], corners[j-1], center])
    pg.draw.lines(s, (18, 54, 91), True, corners, 3)
    pg.draw.lines(s, WHITE, True, corners)
    pg.draw.line(s, WHITE, left, right, 2)
    pg.draw.line(s, WHITE, top, bottom, 2)
    pg.draw.circle(s, TEAL, center, round(9*k))
    pg.draw.circle(s, GOLD, center, round(6*k))
    if t < .36:
        pg.draw.lines(s, WHITE, False, [(80, 185), (cx-65, cy+31), center])
    elif t < .61:
        f = (t-.36)*4
        pg.draw.lines(s, WHITE, False, [(80, 185), (117-24*f, 163+22*f), (180-80*f, 177+8*f)])
        pg.draw.lines(s, WHITE, False, [center, pt(-25, 16), pt(-36, 7+19*f)])


def seal(s, x, y, n, t, k, p):
    if n == 1:
        # A broad leaf sail circles the target, banking as its wind eye tightens.
        radius = (31+12*p)*k
        for j in range(3):
            a = -t*1.8+j*tau/3
            cx = x+radius*cos(a)
            cy = y+radius*.38*sin(a)
            _leafblade(s, cx-21*cos(a), cy-8*sin(a), 45*k, 11*k,
                       a+.25, 1, AUTUMN[j] if j==2 else COLOR)
        pg.draw.circle(s, DARK_AIR, (round(x), round(y)), max(2, round(9*k)))
        pg.draw.circle(s, WHITE, (round(x), round(y)), max(1, round(4*k)))
    elif n == 10:
        # A rotating funnel keeps its narrow foot planted on the damage mark.
        _tornado(s, x, y+31*k, .90*k, t*2.8, 1)
    elif n == 21:
        # The autumn grove rises from one shared root while leaves orbit its crown.
        _grove(s, x, y+40*k, .88*k, 1, t*1.8, reduced=False)
    elif n == 3:
        for j in range(3):
            a = j*tau/3+3*t
            leaf(s, *polar(x, y, a, 28*k), a+.8, 17*k)
    elif n == 6:
        for j in range(3):
            r = k*(18+13*j+14*p)
            curl(s, x, 174, r, r*.39, j+5*t, 4.2, 4*k, (j-1)*16*k)
    elif n == 10:
        # Several hollow, off-axis turns with a narrow foot at the damage point.
        for j in range(6):
            r = (14+j*12+9*p)*k
            a = 9*t-1.2*j
            cx = x+j*4*cos(5*t)
            h = 188-22*j*k
            curl(s, cx, h, r, 5+j*2, a, 5.2, (5+j)*k, 8*sin(3*t))
            leaf(s, cx+r*cos(a), h+(5+j*2)*sin(a), a, 8*k, j%2==1)
    elif n == 14:
        for side in (-1, 1):
            points = []
            for j in range(49):
                a = t*5+j*.126
                points.append((x+side*(89-38*p)*k*sin(a), 138+42*k*sin(a*2)+side*11*k))
            sweep(s, SILK, points, (9+5*p)*k)
            for j in (9, 26, 43):
                leaf(s, *points[j], t*4+j, 10*k, True)
    elif n == 20:
        for side in (-1, 1):
            a = side*(.5+t*4)
            for j in range(5):
                leaf(s, x+side*(36+14*j)*k, 147+30*sin(a+j), a+j, 10*k)
    elif n == 27:
        for j in range(13):
            a = pi+(j+.5)*pi/13+.25*sin(7*t)
            r = k*(87-22*p+10*(j%2))
            tip = polar(x, 177, a, r)
            sweep(s, SILK, [(x, 177), polar(x, 177, a+.15, r*.68), tip], k*5)
            leaf(s, *tip, a, 17*k)
            pg.draw.circle(s, GOLD, tip, round(5*k))
            pg.draw.circle(s, TEAL, tip, round(3*k))
    elif n == 28:
        # The room passes the centre, not an interpolated impact position.
        u = max(0., min(1., (t-.36)/.31))
        a, b = KITE_OFFSETS
        kite(s, x+a+(b-a)*u*u*(3-2*u), t, 1.18*k)
    elif n == 31:
        draw_new_spell(s, (x-115, 140), (x, 192), t, 1, reduced=True)


def impact(s, x, d, t, w, n, reduced):
    if n == 31:
        if t < .36:
            for j in range(2 if reduced else 4):
                a = j*pi/2+d*t*7
                leaf(s, *polar(x, 179-t*130, a, 10+130*t), a+1, 15*(1-t/.36), True)
        return
    if n in CAMPAIGN_IDS:
        if t < .68:
            _campaign_impact(s, x, d, t, w, n, reduced)
        return
    if t > .68:
        return
    drift = 1-(1-t/.68)**3
    k = max(0, 1-t/.21)
    if not reduced and k:
        if n in (3, 9, 12, 15, 17, 18, 28, 30):
            curl(s, x-34*d, 182, d*(52-14*k), 43, -1.3, 1.82, k*(4+w), -15)
        elif n in (4, 6, 7, 16, 19, 23, 25):
            r = 18+drift*(69+15*w)
            curl(s, x, 193, r, 9, n*.9, 4.1, k*5)
    for j in range((5 if reduced else 11)+3*w):
        life = .26+.042*((j*7+n)%11)
        u = t/life
        if u >= 1:
            continue
        a = j*2.4+n*.7+u*5
        r = (11+3*j)*drift+12
        if n in (2, 4, 8, 10, 11, 21, 24, 26, 29):
            px = x+d*r*cos(a)
            py = 184-u*(47+j*5)+7*sin(a)
        else:
            px = x+d*(r*cos(a)+drift*(27+j*2))
            py = 186-(j*4+9)*sin(pi*u)+8*sin(a)
        leaf(s, px, py, a*2, (1-u)*(4+j%5), (n+j)%4==0 or n in (21, 28))
