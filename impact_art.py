"""Local pixel accents. Only emit these at a confirmed hit, in screen space."""
from functools import lru_cache
from math import cos, hypot, sin, tau

import pygame


# Lifetime in 30 Hz frames; the flurry clears before the next sword arrives.
_FRAMES = dict(J=6, Q=8, E=10, R=11, GRAVITY=11, SWORDS=4, METEOR=11, DRAGON=11, CHAINS=10)
_FRAMES['PLAYER_HIT'] = 6
_HALF = 70
_INK = (25, 16, 45)
_HOT = (255, 248, 206)
_ICE = (230, 255, 255)


def draw(surface, key, x, y, age, facing):
    frame = int(age * 30)
    if age < 0 or frame >= _FRAMES.get(key, 0):
        return
    if not (-_HALF < x < surface.get_width() + _HALF and -_HALF < y < surface.get_height() + _HALF):
        return
    image, ox, oy = _frame(key, frame, facing < 0)
    surface.blit(image, (round(x) + ox, round(y) + oy))


@lru_cache(maxsize=168)
def _frame(key, frame, mirror):
    if mirror:
        image, ox, oy = _frame(key, frame, False)
        return pygame.transform.flip(image, True, False), 1 - ox - image.get_width(), oy
    canvas = pygame.Surface((2 * _HALF + 1, 2 * _HALF + 1), pygame.SRCALPHA)
    t = frame / _FRAMES[key]
    burst = 1 - (1 - t) ** 3
    fade = 1 - t * t

    def at(x, y):
        return (_HALF + round(x), _HALF + round(y))

    def facet(color, *points):
        pygame.draw.polygon(canvas, color, [at(*p) for p in points])

    def streak(color, x, y, dx, dy, width, core=None):
        # Unequal tapered ends create a brushstroke, even at 1x resolution.
        norm = max(.001, hypot(dx, dy))
        nx, ny = -dy * width / norm, dx * width / norm
        mx, my = x + dx * .33, y + dy * .33
        facet(color, (x, y), (mx + nx, my + ny), (x + dx, y + dy), (mx - nx, my - ny))
        if core and width > 1:
            pygame.draw.line(canvas, core, at(x, y), at(x + dx * .8, y + dy * .8))

    if key == 'J':
        # Forward knock; thin gold splinters leave the contact point first.
        for dx, dy, width in [(32,-14,4),(18,8,2),(11,-21,2),(-9,13,1.5),(-8,-7,1)]:
            streak((239,142,65), dx*burst, dy*burst, dx*fade, dy*fade, width*fade, _HOT)
        if frame < 3:
            streak(_HOT, -10, 4, 28, -11, 2)
            streak(_HOT, -4, -9, 8, 18, 2)
    elif key == 'Q':
        # The conducting branches flick apart in discrete steps.
        for side, rise in [(-1,-1),(1,-1),(-1,.47),(1,.56)]:
            h = (frame // 2 + side) % 3
            nodes = [(side*x*(.74+.6*burst), rise*y) for x,y in
                     [(1,0),(12,7+h),(9,13),(24,14+h*2),(21,19),(34+h*3,29-h*3)]]
            points = [at(*p) for p in nodes[frame//2:]]
            if frame < 4:
                pygame.draw.lines(canvas, (62,122,243), False, points, 3)
            pygame.draw.lines(canvas, _ICE, False, points)
            if frame < 3:
                pygame.draw.line(canvas,(134,230,255),at(*nodes[3]),at(31*side,rise*9))
    elif key == 'E':
        # Torn tongues of flame lift clear, with a brighter windward edge.
        for side, lift, reach in [(-1,24,14),(1,30,19),(1,12,29),(-1,10,25),(1,40,6)]:
            x, y = side * reach * (.34 + .84*burst), -lift*burst + 4
            w = side * (5 - 3*t)
            h = lift * .71 * fade
            facet((219,58,38), (x-2*w,y), (x+w,y-4), (x+.5*w,y-h*.65),
                  (x+1.7*w,y-h), (x-w,y-h*.58), (x-w,y-h*.3))
            facet((255,178,37), (x-2*w,y), (x+w,y-4), (x,y-h*.64), (x-.6*w,y-h*.26))
            if frame < 5:
                streak(_HOT, x-2*w, y, 2*w, -h*.47, 1.8)
    elif key == 'R':
        # Jagged negative-space cracks tear around a hollow center.
        for i in range(7):
            angle = tau*i/7 - .25
            c, s = cos(angle), sin(angle)*.83
            near = 3 + burst*22
            far = near + (32 if i%2 else 19)*fade
            m = near + (far-near)*.32
            w = 6*fade
            facet((211,84,191), (near*c,near*s), (m*c-s*w,m*s+c*w), (far*c,far*s),
                  ((m+4)*c,(m+4)*s), (m*c+s*w,m*s-c*w))
            streak(_INK,near*c,near*s,(far-near)*c,(far-near)*s,w*.62)
            pygame.draw.line(canvas,(255,204,239),at(m*c-s*w,m*s+c*w), at(far*c,far*s))
    elif key == 'GRAVITY':
        # Three asymmetric hooked ribbons collapse inward on the final pulse.
        for i in range(3):
            outer, inner = [], []
            for n in range(17):
                u = n/16
                angle = i*tau/3 - 3.2*t + 2.55*u
                r = (44-29*u)*(1-t)**.65 + 3
                width = sin(u*3.14159)*6*fade
                c, s = cos(angle), sin(angle)*.72
                outer.append(at(c*r,s*r))
                inner.append(at(c*(r-width),s*(r-width)))
            pygame.draw.polygon(canvas,(113,52,204),outer+inner[::-1])
            pygame.draw.lines(canvas,(217,155,255),False,outer,2)
            pygame.draw.lines(canvas,(254,232,255),False,outer[4:12])
    elif key == 'SWORDS':
        # A glint crossing the blade, not another copy of the blade itself.
        streak((43,163,227), 9,-34, -13,48, 2.5*fade, _ICE)
        streak(_ICE, -18*fade, -4*fade, 36*fade, 8*fade, 1.5)
        for side in (-1,1):
            streak((130,244,255), 13*side*burst, -17*burst, side*12*fade, -13*fade, 2*fade, _ICE)
    elif key == 'METEOR':
        # Skipping rocks have independent ballistic arcs and a hot fracture face.
        for side in (-1,1):
            streak((255,124,38), side*(5+35*burst), 2, side*24*fade, -3, 3*fade, _HOT)
            for i, (reach, lift) in enumerate([(39,26),(55,11),(23,40)]):
                x = side * (6+reach*burst)
                y = -lift*(.28+2.9*t*(1-t)) + 23*t*t + side*i
                w = (6-i)*fade
                facet((80,39,54), (x-w,y), (x-w*.5,y-w), (x+w,y-w*.7), (x+w*.4,y+w))
                facet((224,87,32), (x-w,y), (x+w*.3,y-w*.2), (x+w*.4,y+w))
                pygame.draw.line(canvas,(255,196,70),at(x-w,y),at(x+w*.4,y+w))
                if frame < 5:
                    streak((255,123,42),x-side*w,y+w,-x*.42,-y*.6,1.4,_HOT)
    elif key == 'DRAGON':
        # The jaw stays in view. Branching current escapes along the floor.
        for side in (-1, 1):
            reach = side*(.52+.48*burst)
            path = [at(reach*x, y) for x,y in
                    ((2,6),(14,9),(26,6),(22,10),(42,8),(58,2))]
            pygame.draw.lines(canvas,(14,39,81),False,path,4)
            pygame.draw.lines(canvas,(48,176,211),False,path,2)
            if frame < 5:
                pygame.draw.lines(canvas,(162,244,247),False,path[:4])
            for i in range(3):
                x = reach*(18+i*15)
                y = 7-(8+i*6)*4*t*(1-t)
                streak((35,127,173), x,y,side*(8+i)*fade,-(13-i*4)*fade,2*fade,(117,229,239))
    elif key == 'CHAINS':
        # A pair of opposed iron jaws slam in, leaving small brass filings.
        for side in (-1,1):
            x = side * (10 + 13*max(0,1-frame/2) + 4*t)
            pts = [(x+side*dx,dy) for dx,dy in [(10,-18),(0,-10),(0,10),(10,18),(5,8),(5,-8)]]
            facet((163,75,53),*pts)
            pygame.draw.lines(canvas,(255,193,85),False,[at(*p) for p in pts[:4]],2)
            for i in (-1,1):
                streak(_HOT,x+side*burst*17,i*(8+burst*9),15*side*fade,12*i*fade,2*fade)
                streak((252,152,53),x+side*burst*23,i*6,14*side*fade,2*i,1)
    elif key == 'PLAYER_HIT':
        # Hai vệt gấp khép về tâm người chơi, khác với đốm cam của đòn đánh ra.
        for x, y, dx, dy in [(-19,-13,28,17),(-19,12,28,-15)]:
            streak(_INK, x, y, dx, dy, 4)
            streak((248, 82, 106), x+2, y, dx-5, dy, 2, (255, 219, 223))
    if key in ('J', 'E') and frame < 3:
        # Dấu chạm ngắn, có viền tối và nghiêng theo hướng đòn; không chớp màn hình.
        # Giữ tại điểm va chạm, để bụi/tàn lửa sẵn có diễn tả phần bật ra.
        edge = (255, 142, 48) if key == 'E' else (235, 188, 113)
        facet(_INK, (-12, 1), (3, -7), (28, -7), (15, 0),
              (24, 3), (4, 9), (-1, 5))
        facet(edge, (-8, 1), (4, -5), (23, -6), (11, 0),
              (19, 3), (4, 6), (0, 3))
        streak(_HOT, -5, 1, 19, -4, 1.6)
    elif frame < 2 and key not in ('SWORDS', 'DRAGON', 'PLAYER_HIT'):
        streak(_HOT, -9,-2, 22,4, 2)
        streak(_HOT, -2,7, 4,-17, 2)
    bounds = canvas.get_bounding_rect()
    image = canvas.subsurface(bounds).copy()
    if t > .5:
        image.set_alpha(round(255 * (1-t) * 2))
    return image, bounds.x - _HALF, bounds.y - _HALF
