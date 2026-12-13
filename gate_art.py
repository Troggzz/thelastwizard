"""Pixel art for the four cleared gates, anchored at the floor."""
from math import cos, sin, pi

import pygame


INK = (18, 15, 37)
BRASS = (177, 104, 50)
GOLD = (255, 203, 94)
IVORY = (255, 245, 203)
SKIN = (247, 181, 119)
PALETTE = (
    ((17, 44, 49), (36, 124, 90), (127, 242, 151)),
    ((40, 22, 65), (112, 64, 167), (222, 149, 255)),
    ((23, 41, 78), (65, 132, 182), (153, 242, 255)),
    ((67, 28, 53), (193, 64, 49), (255, 176, 70)),
)


def _lamp(s, x, y):
    pygame.draw.circle(s, INK, (x, y-5), 3, 1)
    s.fill(INK, (x-4, y-4, 9, 10))
    s.fill(BRASS, (x-3, y-3, 7, 8))
    s.fill((255, 140, 35), (x-2, y-2, 5, 6))
    s.fill(IVORY, (x-1, y-2, 3, 5))
    s.fill(GOLD, (x-4, y-4, 9, 1))
    s.fill(GOLD, (x-3, y+4, 7, 1))


def portal(surface, area_index, x, ground_y, time):
    x, y = round(x), round(ground_y)
    if x < -32 or x > surface.get_width()+32:
        return
    dark, mid, light = PALETTE[area_index]
    # The nested arches leave a continuous stone rim around the whirlpool.
    for radius, color in ((26, INK), (24, (80, 66, 91)), (22, (132, 114, 129)),
                          (21, dark), (19, light), (18, mid), (16, dark)):
        pygame.draw.circle(surface, color, (x, y-43), radius)
        surface.fill(color, (x-radius, y-43, radius*2+1, 42))
    for arm in range(3):
        pts = []
        for i in range(38):
            r = i/37
            a = time*2.4+arm*2*pi/3+r*5.25
            pts.append((x+round(16*r*cos(a)), y-30+round(26*r*sin(a))))
        pygame.draw.lines(surface, mid, False, pts, 3)
        pygame.draw.lines(surface, light, False, pts[3:28])
    pulse = round(2+sin(time*5))
    pygame.draw.circle(surface, light, (x, y-30), pulse+1)
    pygame.draw.circle(surface, IVORY, (x, y-30), pulse)
    for d in (-1, 1):
        def facet(c, *pts):
            pygame.draw.polygon(surface, c, [(x+d*u, y-v) for u, v in pts])

        for j in range(4):
            a = (j+.45)*pi/8
            u, v = round(23*cos(a)), 43+round(23*sin(a))
            facet(INK, (u-2,v), (u,v+3), (u+2,v), (u,v-3))
            surface.fill(GOLD, (x+d*u, y-v-1, 1, 3))
        col = x+22*d
        for h in (7, 22, 39):
            surface.fill(INK, (col-5, y-h-3, 11, 6))
            surface.fill(BRASS, (col-4, y-h-2, 9, 4))
            surface.fill(GOLD, (col-4, y-h-2, 9, 1))
        if area_index == 0:
            for i, v in enumerate((13, 27, 41, 50, 57)):
                u = 20 if i < 4 else 14
                sway = round(2*sin(3*time+i))
                facet(dark, (u,v), (u+1,v+8), (u+8,v+10+sway), (u+7,v+3))
                facet(mid, (u,v), (u+2,v+7), (u+8,v+10+sway), (u+4,v+3))
                facet(light, (u,v), (u+2,v+5), (u+7,v+9+sway))
        elif area_index == 1:
            xx = col+round(2*sin(time*3+d))
            pygame.draw.line(surface, GOLD, (col,y-55), (xx,y-40))
            _lamp(surface, xx, y-34)
        elif area_index == 2:
            for u, v, h in ((21, 5, 22), (25, 6, 13), (22, 43, 20), (15, 59, 12)):
                facet(mid, (u-4,v+3), (u+2,v+h), (u+4,v+5), (u,v))
                facet(light, (u-4,v+3), (u+2,v+h), (u,v+5))
                facet(IVORY, (u+2,v+h), (u+3,v+6), (u+1,v+10))
        else:
            for u,v in ((22,8), (22,42), (14,56)):
                a = round(3*sin(time*8+u+d))
                facet(mid,(u,v),(u-5,v+5),(u-2,v+10),(u+2+a,v+16),(u+2,v+7),(u+5,v+10),(u+4,v+2))
                facet(light,(u,v),(u-3,v+5),(u+1,v+11+a),(u+3,v+3))
                facet(IVORY,(u,v),(u-1,v+4),(u+1,v+6),(u+1,v+1))
        facet(INK, (0,76), (8,67), (0,57))
        facet(GOLD, (0,74), (6,67), (0,59))
        facet(mid if d==1 else light, (0,72), (4,67), (0,61))
    for i in range(12):
        u = round(15*sin(i*17+time))
        v = round((i*37+time*15)%46)
        surface.fill(IVORY if i%3==0 else light, (x+u,y-v-5,1,2))
    surface.fill(INK, (x-28,y-5,56,6))
    surface.fill((117, 94, 106), (x-27,y-4,54,3))
    surface.fill(light, (x-18,y-4,37,1))


def merchant(surface, area_index, x, ground_y, time):
    x, floor = round(x), round(ground_y)
    if x < -28 or x > surface.get_width()+28:
        return
    dark, mid, light = PALETTE[area_index]
    y = floor-round(.55+.55*sin(time*3))

    def box(c, u, v, w, h):
        surface.fill(c, (x+u, y-v, w, h))

    def poly(c, *pts):
        pygame.draw.polygon(surface, c, [(x+u,y-v) for u,v in pts])

    pygame.draw.ellipse(surface, INK, (x-13,floor-3,28,5))
    for u in (-7, 2):
        surface.fill(INK, (x+u-1,floor-10,7,11))
        surface.fill((123,67,51), (x+u,floor-7,5,6))
        surface.fill(BRASS, (x+u,floor-5,5,1))
    # Mantle, cross-body strap and belt shared by the travelling guild.
    w = 13 if area_index==2 else 9
    poly(INK,(-w-4,5),(-w-2,22),(-5,30),(6,30),(w+3,23),(w+4,4),(0,6))
    poly(dark,(-w-2,7),(-w,23),(-5,28),(7,28),(w+1,21),(w+2,6),(0,8))
    poly(mid,(-w,9),(-6,26),(5,27),(w,8),(1,10),(-2,15),(-4,9))
    poly(light,(-w,9),(-6,24),(-6,14))
    poly(BRASS,(-6,26),(-3,26),(7,15),(4,15))
    box(INK,-8,17,16,4)
    box(GOLD,-3,17,5,3)
    box(BRASS,-2,16,3,1)
    box(INK,-9,38,18,12)
    box((169,83,62),-8,36,14,9)
    box(SKIN,-8,35,11,7)
    eyes = 1 if time%4.3 < .13 else 3
    for u in (-7,-2):
        box(INK,u,34,2,eyes)
    box((130,54,52),-5,29,3,1)
    if area_index == 0:
        poly(INK,(-13,35),(-6,42),(8,46),(6,42),(15,38),(8,34),(-5,36))
        poly(mid,(-11,36),(-5,41),(6,45),(4,42),(12,38),(6,35),(-3,38))
        poly(light,(-11,36),(-5,41),(6,45),(-1,40))
        poly((115,57,40),(1,36),(8,38),(10,24),(6,19),(3,26))
        for v in (32,28,24):
            box((210,115,53),5,v,4,2)
        box(GOLD,5,21,3,2)
        box((230,79,62),6,40,4,4)
        box(IVORY,7,39,2,2)
        box(INK,5,19,8,9)
        box(BRASS,6,18,6,7)
        box(GOLD,6,17,6,2)
        pygame.draw.line(surface, INK,(x-16,floor),(x-14,y-32),4)
        pygame.draw.line(surface, BRASS,(x-16,floor-1),(x-14,y-32),2)
        poly(mid,(-14,32),(-20,34),(-21,39),(-15,36))
        poly(light,(-14,32),(-13,38),(-10,39))
        box(mid,-14,23,7,5)
        box(SKIN,-16,23,4,4)
    elif area_index == 1:
        poly(INK,(-12,24),(-11,36),(-5,43),(5,46),(12,36),(13,23),(4,20),(-3,25))
        poly(mid,(-11,26),(-9,36),(-4,42),(4,44),(10,36),(11,25),(6,23),(1,25))
        poly(light,(-10,32),(-8,38),(3,44),(-3,38))
        poly(dark,(3,42),(10,36),(11,26),(5,24),(6,34))
        poly(INK,(-10,29),(-7,35),(-2,37),(4,33),(4,28),(-1,25))
        for u in (-7,-2):
            box(GOLD,u,32,2,eyes)
        box(GOLD,0,25,4,3)
        box(mid,-16,24,9,5)
        box(SKIN,-17,25,4,4)
        u = x-16+round(3*sin(time*2.8))
        pygame.draw.line(surface,GOLD,(x-16,y-22),(u,y-19))
        _lamp(surface,u,y-12)
    elif area_index == 2:
        poly(INK,(-11,35),(-9,41),(-2,45),(7,43),(11,38),(11,33))
        poly(mid,(-10,36),(-8,41),(-2,44),(6,42),(9,36))
        box(light,-10,38,20,2)
        box(IVORY,-4,43,3,6)
        box(GOLD,-4,38,3,3)
        for d in (-1,1):
            u = 11*d
            box(INK,u-5,27,10,8)
            box(mid,u-4,26,8,6)
            box(light,u-4,26,8,2)
            box(GOLD,u-1,24,2,2)
        poly(INK,(-10,30),(-5,31),(0,30),(7,34),(9,24),(1,14),(-6,15),(-11,23))
        poly((143,166,195),(-9,29),(-5,30),(0,29),(6,32),(7,24),(0,16),(-6,17),(-9,23))
        for u in (-7,-2,3):
            for j in range(3):
                v = 28-4*j
                poly(IVORY,(u,v),(u+3,v-1),(u+1,v-4),(u-1,v-2))
            box(GOLD,u,18,3,2)
        box(INK,-18,32,4,24)
        box(BRASS,-17,32,2,23)
        box(INK,-23,34,14,9)
        box(mid,-22,33,12,7)
        box(light,-22,33,12,2)
        box(IVORY,-22,33,2,6)
        box(GOLD,-18,32,4,6)
        box(SKIN,-18,19,5,4)
    else:
        flutter = round(2*sin(time*3))
        poly(INK,(4,33),(12,26),(16,13),(21,6+flutter),(8,4),(0,9))
        poly((203,171,149),(4,33),(11,25),(15,12),(19,7+flutter),(8,6),(0,9))
        poly(IVORY,(4,33),(8,26),(10,14),(17,7+flutter),(7,9),(0,24))
        poly(IVORY,(-8,27),(-12,7),(-6,9),(0,23),(4,8),(9,7),(5,27))
        poly(GOLD,(-9,26),(-12,7),(-10,8),(-7,22),(0,19),(7,24),(7,27),(0,22))
        poly(IVORY,(-9,36),(-1,39),(8,38),(10,25),(5,19),(2,29),(3,34),(-1,36))
        poly(INK,(-10,37),(-11,45),(-5,41),(-1,46),(4,41),(9,45),(7,37))
        poly(GOLD,(-9,38),(-10,43),(-5,39),(-1,45),(4,39),(8,43),(6,38))
        box(BRASS,-9,38,17,2)
        box(GOLD,-8,38,15,1)
        box(mid,-3,40,4,4)
        box(IVORY,-2,40,2,2)
        box(SKIN,-15,21,6,3)
        v = 28+round(2*sin(time*3.8))
        poly(GOLD,(-13,v+6),(-11,v+1),(-8,v),(-12,v-2),(-13,v-5),(-15,v-1),(-18,v),(-14,v+1))
        box(IVORY,-14,v+2,3,4)
