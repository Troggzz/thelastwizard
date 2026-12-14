"""Wind school. Open air cuts, spinning foliage and a breakaway paper kite."""
from math import cos, sin, pi, tau
import pygame as pg
from fx_brush import sweep, polar

SCHOOL = 'WIND'
EXTRAS = ('TEMPEST', 'GALE_REAPERS')
COLOR = (76, 241, 186)
WHITE = (236, 255, 224)
GOLD = (255, 212, 87)
TEAL = (14, 109, 123)
AIR = (TEAL, COLOR, WHITE)
SILK = ((27, 71, 102), (9, 162, 146), (117, 255, 192), WHITE)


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


def charge(s, x, y, d, u, n):
    for i in range(3):
        a = d*(u*3+i*tau/3)
        r = 24-16*u
        curl(s, x, y, r, r*.6, a, -1.3*d, 2)
        leaf(s, *polar(x, y, a, r), a+1, 6, n in (19, 21, 28))


def travel(s, origin, x, d, u, n, i, w):
    """One stroke per beat. The world-space kick runs separately on contact."""
    back = 1-u
    front = origin+(x-origin)*u
    lift = sin(pi*u)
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
        for j in range(3):
            curl(s, x, y, 29*k, 22*k, -12*t+j*tau/3, 1.7, 5*k)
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
        kite(s, x, t, k)


def impact(s, x, d, t, w, n, reduced):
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
