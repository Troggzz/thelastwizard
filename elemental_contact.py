"""Short material reactions on the floor of the supplied spell sheets."""
from math import sin, pi
import pygame


def draw(s, x, age, spell, final):
    school = spell.school
    duration = .41 if final else .21
    if not 0 <= age < duration:
        return
    u = age / duration
    spread = 1 - (1-u)**3
    strength = (1. if final else .66) * (1 + spell.tier * .11)
    radius = min(84, spell.radius) * strength
    a = round(246 * min(1., (1-u)*1.85))
    # Keep debris to the sides. On multi-hit sheets a new beat replaces the
    # last reaction, so that a fast combo never accumulates a wash of color.
    for sign in (-1, 1):
        def point(d, h):
            return (round(x + sign*d), round(201 - h*strength))

        def stroke(rgb, width, *pts):
            pygame.draw.lines(s, (*rgb, a), False, [point(*p) for p in pts], width)

        def shape(rgb, *pts):
            pygame.draw.polygon(s, (*rgb, a), [point(*p) for p in pts])

        d = radius * (.21 + .79*spread)
        rise = 4*u*(1-u)
        if school == 'FIRE':
            # Tearing tongues of orange flame and arcing pieces of charcoal.
            for j in range(4):
                p = d*(.43+j*.21)
                h = (10+(17*j+sign*6+spell.variant*3)%29)*(1-u)**1.6
                lean = 7 + 5*sin(j+u*12)
                shape((143,35,33),(p-8,0),(p+3,h*.6),(p+lean,h+4),(p+6,h*.4),(p+11,0))
                shape((255,100,22),(p-6,0),(p+lean,h),(p+3,h*.38),(p+7,1))
                shape((255,210,78),(p-2,1),(p+4,h*.48),(p+3,1))
                b = (19+j*9)*rise+6
                stroke((249,143,45),2,(p+1,b),(p+4,b+5-10*u))
        elif school == 'ICE':
            for j in range(3):
                p = d*(.49+j*.23)
                h = (16 + (j*13+spell.variant)%22)*(.4+.6*rise)*(1-u**4)
                tip = p+(.28+j*.15)*h
                shape((24,72,142),(p-8,0),(p-2,h*.55),(tip,h+3),(p+8,h*.21),(p+6,0))
                shape((63,169,233),(p-5,1),(p,h*.53),(tip,h),(p+3,0))
                shape((179,244,255),(p,1),(tip,h),(p+5,h*.23))
        elif school == 'STORM':
            for j in range(2):
                p = d*(.75+j*.25)
                h = (16+31*j)*(1-u)**1.4
                z = 5*sin(38*u+sign+j)
                arc = [(1,3),(p*.42,7+z),(p*.36,3),(p,6),(p-8+z,h*.60),(p+6,h*.58),(p+z,h)]
                stroke((70,47,173),5,*arc)
                stroke((155,118,255),3,*arc)
                stroke((186,241,255),1,*arc)
        elif school == 'WATER':
            for j in range(3):
                p = d*(.74+j*.18)
                h = (15+j*5)*(1-u**2)
                shape((19,100,185),(p-21,0),(p-6,h*.44),(p,h),(p+6,h-3),(p+2,3),(p+10,0))
                stroke((69,212,249),3,(p-18,1),(p-6,h*.41),(p,h),(p+5,h-2))
                stroke((183,240,244),2,(p-3,h-3),(p,h),(p+5,h-2))
                pygame.draw.circle(s,(123,239,255,a),point(p+6+j,5+rise*(24+j*9)),2)
        elif school == 'WIND':
            for j in range(3):
                arc = [(d*(1-v*.78), (3+12*j+25*u)*v + 6*sin(v*pi)) for v in (i/10 for i in range(11))]
                stroke((31,152,139),3,*arc)
                stroke((163,252,204),1,*arc)
                p,h = arc[-1]
                shape((89,210,137),(p,h),(p+7,h+5),(p+4,h))
        elif school == 'EARTH':
            stroke((52,27,35),4,(0,0),(d*.39,4),(d*.56,0),(d,3))
            stroke((248,137,54),1,(0,0),(d*.39,4),(d*.56,0),(d,3))
            for j in range(4):
                p = d*(.4+j*.22)
                h = 4+rise*(12+(j*11+spell.variant)%25)
                w = 3+(j*7+sign)%5
                shape((62,39,43),(p-w,h),(p-2,h+w),(p+w,h+2),(p+2,h-w),(p-w,h-2))
                shape((161,87,52),(p-w+2,h),(p-2,h+w),(p+w,h+2),(p,h-2))
                stroke((255,188,101),2,(p-w+2,h),(p-2,h+w),(p+w,h+2))
        elif school == 'LIGHT':
            for j in range(3):
                p = d*(.46+.24*j)
                h = 5+(1-u)**2*(21+18*(j==1))
                shape((255,175,41),(p-4,4),(p,h),(p+4,4),(p,0))
                stroke((255,240,166),2,(p,3),(p,h))
                stroke((255,217,97),1,(p-7,h*.42),(p+7,h*.42))
        else:  # Shadow pulls shards into a collapsing slit.
            p = radius*(1-spread*.92)
            for j in range(4):
                h = (9+9*j)*(1-u)
                b = p*(.6+.17*j)+3
                shape((32,13,60),(b+11,h+6),(b-6,h),(b-12,0),(b+5,h*.6))
                stroke((192,74,244),2,(b+11,h+6),(b-6,h),(b-12,0))
            stroke((122,45,178),3,(0,0),(p,2),(p+8,0))
