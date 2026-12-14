"""Hỏa Long Thăng. The room renderer mirrors the whole pose once."""
from functools import lru_cache
from math import cos, sin, pi, radians
from pathlib import Path
import pygame as pg

ART = Path(__file__).resolve().parent / 'assets/vfx/elemental'


@lru_cache(maxsize=3)
def part(name):
    return pg.image.load(str(ART / f'long_{name}.png'))


@lru_cache(maxsize=128)
def pose(name, angle):
    return pg.transform.rotate(part(name), -angle)


def phase(t, start, end):
    u = min(1., max(0., (t-start)/(end-start)))
    return u*u*(3-2*u)


def draw_reference(layer, t, beats):
    first, last = beats
    rise = phase(t, .13, first)
    curl = phase(t, first, last-.09)
    dive = phase(t, first+.09, last)
    ashes = phase(t, last+.045, last+.44)
    # The neck stays tangent to the skull. The two bends trail the dive.
    angle = 48*curl + 108*dive + 19*ashes
    a = radians(angle)
    x = 200-14*(1-rise)-39*curl+30*dive+13*ashes
    y = 226-132*rise-3*curl+85*dive-16*ashes
    joints = [(x,y), (x-24*sin(a),y+24*cos(a)),
              (174-28*curl+5*dive,203-64*rise-33*curl-17*dive),
              (193-35*curl-10*dive,210-54*rise-33*curl-43*dive),
              (226-26*curl-10*dive,213-57*rise-31*curl-48*dive),
              (221+4*curl-17*dive,220-42*rise-35*curl-40*dive),
              (194+30*curl+5*dive,226-38*rise-33*curl-37*dive)]
    if t < .15:
        pg.draw.ellipse(layer,(255,124,21),(171,197,58,7),2)
        return
    points=[]
    knots=[joints[0],*joints,joints[-1]]
    for i in range(len(joints)-1):
        for j in range(9):
            u=j/9
            weights=(-u*(1-u)**2,2-5*u*u+3*u**3,u+4*u*u-3*u**3,-u*u*(1-u))
            points.append(tuple(round(sum(w*p[k] for w,p in zip(weights,knots[i:i+4]))/2) for k in (0,1)))
    layer.set_clip((0,0,401,205))
    from fire_art import fire
    for i in range(4,54,4):
        px,py=points[i]
        length=43-i*.44
        fire(layer,'flame',px,py-6,length,length,t+i*.018,28*sin(i*.36-t*8))
    fire(layer,'vortex',x,y,70,59,-t)
    for color,delta,offset in [((83,23,22),2,0),((195,77,8),0,0),((252,155,25),-2,-1),((255,223,105),-5,-2)]:
        for i,(px,py) in enumerate(points):
            radius=round(9-7*(i/54)**2)+delta
            if radius>0:pg.draw.circle(layer,color,(px+offset,py-abs(offset)),radius)
    for i in range(10,48,3):
        px,py=points[i]
        pg.draw.lines(layer,(203,95,12),False,[(px-4,py),(px,py+2),(px+3,py)])
        pg.draw.line(layer,(255,245,157),(px-3,py-2),(px,py))
    for name,center,rotation in [('plume',points[-1],-85*dive),('claws',points[10],angle*.8),('crown',points[0],angle)]:
        sprite=pose(name,round(rotation/4)*4)
        layer.blit(sprite,sprite.get_rect(center=center))
    layer.set_clip(None)
