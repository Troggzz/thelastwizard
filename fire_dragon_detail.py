"""Ink details registered to the 96 px cells of the original FIRE_09 sheet."""
from math import cos, sin

import pygame


# Eye socket (sheet coordinates), head angle, size, shoulder, elbow, wrist.
# Cells 6–7 are embers only. Leave the disintegrating silhouette untouched.
_POSES = (
    (31, 52, -.45, .39, None),
    (36, 42, -.39, .60, ((33,53),(39,54),(42,49))),
    (55, 26, -.30, .91, ((50,41),(56,48),(66,43))),
    (70, 8, .04, 1., ((57,23),(63,33),(74,30))),
    (82, 46, .47, 1., ((64,49),(65,62),(73,64))),
    (83, 54, .24, .66, ((70,56),(71,63),(78,61))),
)
# One edge of the original fiery spine, followed from shoulder to tail.
_RIDGE = {
    1: ((32,47),(29,51),(32,56),(33,60),(28,64)),
    2: ((52,30),(48,34),(45,40),(46,46),(51,51),(53,56),
        (50,60),(43,64),(37,68),(35,73),(34,79)),
    3: ((65,12),(58,15),(53,19),(53,24),(56,29),(55,33),
        (49,36),(42,37),(35,40),(30,44),(28,49)),
    4: ((78,44),(71,44),(64,44),(59,48),(57,54),(56,58),
        (50,61),(44,59),(37,56),(30,56),(25,58)),
    5: ((80,53),(74,53),(69,56),(67,61),(62,64),(55,62),(49,61)),
}
_INK = (45, 11, 32)
_WINE = (111, 20, 38)
_RED = (198, 47, 25)
_COAL = (248, 87, 24)
_GOLD = (255, 163, 44)
_IVORY = (255, 223, 135)


def _phase(t, start, end):
    return max(0., min(1., (t-start)/(end-start)))


def _talon_wake(layer, xy, x, y, t, sweep):
    # The arcs narrow towards their trailing ends. Keep them under the jaw.
    for j in (-1, 0, 1):
        tip_x = x+7-abs(j)*2
        tip_y = y+3*j
        edge, back = [], []
        for i in range(9):
            u = i/8
            px = tip_x-(17+j*3)*u*u*sweep
            py = tip_y-(17+j*3)*u*sweep
            edge.append(xy(px,py))
            back.append(xy(px-(1+2*sin(u*3.14))*sweep,py+1))
        pygame.draw.polygon(layer, _RED, edge+back[::-1])
        pygame.draw.lines(layer, _GOLD, False, edge[:6])
        for k in (0, 1):
            age = (t*6+j*.3+k*.5)%1
            p = xy(tip_x-(9+j*2)*age,tip_y-(14+9*k)*age)
            pygame.draw.line(layer, _COAL if k else _GOLD,p,(p[0]-1,p[1]-2))


def draw(layer, index, rect, t):
    if not 0 <= index < len(_POSES):
        return
    ex, ey, angle, size, arm = _POSES[index]
    k = rect.width / 96
    unit = size*k
    # Coil the head and wrist back together, then let the claws lead the bite.
    sweep = 0.
    if index == 3:
        coil = sin(3.14159*_phase(t,.50,.69))
        lunge = _phase(t,.59,.72)**2
        ex += 5*lunge-4*coil
        ey += 6*lunge-2*coil
        angle += .54*lunge-.14*coil
        arm = (arm[0], (63-3*coil,33+3*lunge), (74-6*coil+5*lunge,30-5*coil+13*lunge))
        sweep = _phase(t,.65,.72)
    elif index == 4:
        snap = 1-(1-_phase(t,.72,.81))**3
        ex += 4*snap
        ey += 3*snap
        angle -= .23*snap
        arm = (arm[0], (65+3*snap,62), (75+7*snap,63+6*snap))
        sweep = 1-_phase(t,.75,.835)**2
    ca, sa = cos(angle), sin(angle)

    def xy(x, y):
        return rect.x + round(x*k), rect.y + round(y*k)

    def head(x, y):
        return xy(ex + size*(ca*x-sa*y), ey + size*(sa*x+ca*y))

    def fill(color, *points):
        pygame.draw.polygon(layer, color, [head(*p) for p in points])

    def line(color, *points, width=1):
        pygame.draw.lines(layer, color, False, [head(*p) for p in points], width)

    if arm:
        ridge = _RIDGE[index]
        for i, (a, b) in enumerate(zip(ridge,ridge[1:])):
            x,y = a
            dx,dy = b[0]-x,b[1]-y
            r = size*(1.4-.85*i/len(ridge))
            tip = xy(x-dy*r-dx*.5, y+dx*r-dy*.5)
            pygame.draw.polygon(layer, _INK, [xy(*a),tip,xy(*b)])
            pygame.draw.polygon(layer, _RED, [xy(*a),xy(x-dy*r*.74-dx*.35, y+dx*r*.74-dy*.35),xy(*b)])
            pygame.draw.line(layer, _COAL, xy(*a),tip)
            pygame.draw.line(layer, _WINE, xy(*a),xy(*b),max(1,round(unit)))
            # Overlapping plates on the cool edge leave the hot core visible.
            inner = xy(x+dx*.36+dy*.55, y+dy*.36-dx*.55)
            point = xy(x+dx*.95+dy*.34, y+dy*.95-dx*.34)
            pygame.draw.polygon(layer,_WINE,[xy(*a),inner,point,xy(*b)])
            pygame.draw.polygon(layer,_RED,[xy(*a),inner,point])
            pygame.draw.line(layer,_GOLD if sin(33*t+i*1.4)>.46 else _COAL,inner,point)
            if index in (2,3,4) and i%2 == 0:
                # Each scale sheds one coal into the slipstream.
                u = (t*3.8+i*.23)%1
                tx = tip[0]-round((8+2*i)*k*u)
                ty = tip[1]-round((12+4*sin(i))*k*u*u)
                pygame.draw.line(layer,_COAL if u>.4 else _GOLD,(tx,ty),
                                 (tx+round(4*(1-u)),ty+round(3*(1-u))))
        if sweep>.1:
            _talon_wake(layer,xy,*arm[-1],t,sweep)
        # A bent near elbow with three hooked claws breaks the smooth body arc.
        joints = [xy(*p) for p in arm]
        for color, width in ((_INK, 6), (_RED, 4), (_GOLD, 1)):
            pygame.draw.lines(layer, color, False, joints, max(1,round(unit*width)))
        wx, wy = arm[-1]
        bx, by = arm[1]
        pygame.draw.polygon(layer, _WINE, [xy(bx-3,by-4),xy(bx-4,by+4),
                            xy(wx+2,wy+1),xy(wx+2,wy-3),xy(bx+2,by-3)])
        pygame.draw.polygon(layer, _COAL, [xy(bx-2,by-2),xy(bx-3,by+2),
                            xy(wx-2,wy),xy(wx,wy-2)])
        pygame.draw.line(layer, _GOLD, xy(bx-2,by),xy(wx-2,wy-1),max(1,round(unit)))
        pygame.draw.line(layer, _RED, xy(bx,by),xy(bx+2,by+2),max(1,round(unit)))
        for j in (-1, 0, 1):
            h = (j*4 + (1 if index == 4 else -1))*size
            x, y = wx+size*(8-abs(j)*2), wy+h
            pygame.draw.polygon(layer, _INK, [xy(wx-2*size,wy),xy(x,y-2*size),
                                xy(x+size,y),xy(x-size,y+4*size),xy(x-size*2,y+size)])
            pygame.draw.lines(layer, _GOLD, False, [xy(wx,wy),xy(x,y)],max(1,round(unit)))
            pygame.draw.polygon(layer, _IVORY,[xy(x-2*size,y),xy(x,y),xy(x-size,y+3*size)])

    # Fire mane streaming behind the skull. The long tips lift out of phase.
    flick = 2*sin(31*t)
    if index in (2,3,4):
        for i in range(5):
            u = (4.1*t+i*.213)%1
            x = -12-24*u
            y = -2+5*sin(i*2.4+u*3)-8*u
            fill(_COAL if u>.35 else _GOLD,(x,y),(x+6*(1-u),y+2),(x+3*(1-u),y+2))
    fill(_INK, (-3,-5),(-17,-10),(-12,-5),(-24,-5+flick),(-13,1),
         (-21,5),(-13,4),(-17,11),(-6,7),(0,3))
    fill(_RED, (-3,-4),(-13,-8),(-8,-3),(-21,-4+flick),(-10,1),
         (-18,4),(-11,3),(-15,9),(-5,5))
    fill(_COAL, (-8,-2),(-18,-3+flick),(-10,1),(-14,3),(-6,2))
    fill(_GOLD, (-6,2),(-14,3),(-10,4),(-13,7))
    # Forked antlers, with the far tine slightly higher than the near one.
    fill(_INK, (-7,-3),(-4,-8),(4,-10),(5,-2),(2,0))
    fill(_RED, (-4,-4),(2,-8),(4,-3),(2,0))
    for dx, dy in ((5,-3),(-1,0)):
        pts = [(dx+x,dy+y) for x,y in ((-2,-3),(-10,-8),(-17,-17),
            (-10,-12),(-10,-18),(-7,-10),(-2,-7),(-4,-13),(1,-6))]
        fill(_INK, *pts)
        line(_GOLD, (dx-1,dy-5),(dx-9,dy-10),(dx-15,dy-15),width=max(1,round(unit)))
        line(_IVORY, (dx-8,dy-10),(dx-10,dy-16))
        line(_GOLD, (dx-1,dy-5),(dx-3,dy-10))

    # Dark negative space between the teeth opens wide, then snaps shut.
    gap = (5,6,8,11,12,5)[index]
    if index == 4:
        gap -= 8*_phase(t,.72,.78)
    fill(_INK, (-7,0),(-2,-5),(5,-2),(10,-2),(14,-4),(18,-2),(17,3),
         (13,4),(8,3),(12,gap),(16,gap-2),(15,gap+2),(5,gap+4),(-5,7))
    fill(_WINE, (0,4),(6,3),(12,gap+1),(6,gap+1))
    fill(_RED, (2,6),(9,gap),(5,gap))
    fill(_GOLD, (-3,5),(5,gap+1),(14,gap),(6,gap+3))
    fill(_IVORY, (11,gap+1),(13,gap-3),(13,gap+1))
    fill(_RED, (-8,-3),(-3,-4),(4,-1),(11,-1),(14,-3),(17,-1),
         (16,2),(8,1),(2,3),(-2,7),(-9,7),(-5,3),(-11,1))
    fill(_COAL, (-6,-3),(0,-3),(6,0),(12,0),(14,-2),(16,-1),
         (11,1),(4,1),(0,4),(-7,6),(-3,2))
    fill(_GOLD, (-9,-6),(1,-4),(6,0),(1,-1),(-3,-2))
    fill(_INK, (-6,-2),(4,0),(0,3),(-3,2))
    fill((146,251,228), (-3,0),(3,1),(0,2))
    line(_INK, (14,0),(16,-1))
    for x in (8,14):
        fill(_IVORY, (x,2),(x+2,2),(x+1,6 if x==14 else 4))
    # Only a fine amber thread sweeps back across the throat.
    if index >= 1:
        line(_GOLD, (15,1),(19,4),(16,9),(9,13),(1,14+flick),(-4,12),(-3,10))
        line(_COAL, (-5,5),(-9,9),(-16,12-flick),(-20,11))
