"""Material silhouettes for the elemental rooms. All geometry is in local radii."""
from math import cos, sin, tau

import pygame


class _Brush:
    __slots__ = ('surface', 'x', 'y', 'r', 'dx', 'dy')

    def __init__(self, surface, x, y, r, angle):
        self.surface, self.x, self.y, self.r = surface, x, y, r
        self.dx, self.dy = cos(angle)*r, sin(angle)*r

    def point(self, a, b):
        return round(self.x + a*self.dx - b*self.dy), round(self.y + a*self.dy + b*self.dx)

    def fill(self, color, *vertices):
        pygame.draw.polygon(self.surface, color, [self.point(*v) for v in vertices])

    def path(self, color, width, *vertices):
        pygame.draw.lines(self.surface, color, False, [self.point(*v) for v in vertices],
                          max(1, round(self.r*width)))

    def dot(self, color, x, y, size):
        pygame.draw.circle(self.surface, color, self.point(x,y), max(1,round(size*self.r)))


def _polar(a, d):
    return cos(a)*d, sin(a)*d


def _fire(p, t, mode):
    coal, red, orange, gold, white = '#661637','#d03729','#ff7123','#ffcb43','#fff6bc'
    pulse = sin(18*t)
    if mode == 0:  # Comet with reversing tongues of flame
        for side in (-1, 1):
            p.fill(red, (.52,0), (.18,.72*side), (-.52,.58*side),
                   (-1.2+.22*pulse,.89*side), (-.76,.36*side), (-1.68,.2*side), (-.48,0))
        p.dot(orange,.14,0,.63)
        p.fill(orange,(.5,.37),(-1.62+.27*pulse,.22*pulse),(.37,-.56))
        p.dot(gold,.26,0,.42)
        p.fill(gold,(.35,.23),(-.82,.11*pulse),(.18,-.36))
        p.dot(white,.4,-.07,.24)
    elif mode == 1:  # Rotating obsidian plates with luminous seams
        p.dot(red,0,0,.88)
        p.dot(orange,0,0,.75)
        p.dot(gold,0,0,.5+.09*pulse)
        for i in range(5):
            a = i*tau/5+t*2
            tip = _polar(a, .39+.14*sin(i+6*t))
            p.fill(coal,tip,_polar(a-.52,.76),_polar(a-.3,.98),_polar(a+.46,.9))
            p.path(red,.1,_polar(a-.46,.77),tip,_polar(a+.4,.86))
        p.dot(white,0,0,.18)
    elif mode == 2:  # Ember pinwheel
        for i in range(4):
            a = i*tau/4+4*t
            p.fill(red,(0,0),_polar(a-.7,.71),_polar(a-.17,1.15),
                   _polar(a+.55,1.04),_polar(a,.71),_polar(a+.5,.45))
            p.fill(orange,(0,0),_polar(a-.51,.67),_polar(a,1.04),_polar(a-.13,.66))
            p.path(gold,.09,(0,0),_polar(a-.35,.6),_polar(a-.13,.82))
        p.dot(white,0,0,.31+.05*pulse)
    else:  # Winged flare
        for d in (-1,1):
            v = d*(1.02+.17*pulse)
            p.fill(red,(.6,0),(-.37,v),(-1,.84*v),(-.4,.66*v),(-1.18,.47*v),
                   (-.52,.34*v),(-.96,.12*v),(-.24,0))
            p.fill(orange,(.46,0),(-.36,.86*v),(-.19,.48*v),(-.83,.45*v),(-.16,0))
            p.path(gold,.12,(-.45,.72*v),(.34,0),(-.55,.28*v))
        p.fill(white,(.94,0),(.11,-.22),(-.42,0),(.11,.22))
    for i in range(3):
        v = (t*2.5+i/3)%1
        p.dot(gold if v<.45 else orange,-.48-v,.8*sin(i*4+t*4),.1*(1-v))


def _ice(p, t, mode):
    blue, shade, sky, snow = '#294b9b','#528edb','#85e6ff','#f1fffe'
    pulse = .07*sin(7*t)
    if mode == 0:  # A fluted lance
        p.fill(blue,(-1.25,0),(-.5,-.53),(1.35,0),(-.5,.53))
        p.fill(sky,(-.8,0),(-.46,-.45),(1.29,0),(-.51,.37))
        p.fill(shade,(-.5,.4),(-.19,0),(1.25,0))
        p.fill(snow,(-.48,-.4),(-.23,0),(1.31,0))
        p.path(snow,.08,(-1.02,0),(-.47,-.41),(-.2,0),(-.47,.4))
    elif mode == 1:  # Branched stellar crystal
        for i in range(6):
            a = i*tau/6+t*1.7
            tip = _polar(a,1+pulse)
            p.path(blue,.23,(0,0),tip)
            p.path(snow,.095,(0,0),tip)
            p.path(sky,.11,_polar(a-.31,.82),_polar(a,.49),_polar(a+.31,.82))
        p.dot(snow,0,0,.28)
    elif mode == 2:  # Three shard fan
        for d in (-1,1,0):
            u = d*(.88+pulse)
            tip = (1.25-.74*abs(d),u)
            root = (-.89,.11*d)
            p.fill(blue,root,(-.47,.52*u-.36),tip,(-.47,.52*u+.36))
            p.fill(sky,root,(-.48,.5*u-.27),tip,(-.43,.52*u+.21))
            p.fill(snow,(-.5,.52*u-.23),(-.17,.45*u),tip)
    else:  # A bevelled hexagonal hailstone
        a = .6*t
        points = [_polar(a+i*tau/6,.93) for i in range(6)]
        for i,v in enumerate(points):
            p.fill((sky,shade,blue,shade,sky,snow)[i],v,points[i-1],(-.17,.03))
        p.path(snow,.07,*points,points[0])
        p.path(snow,.095,points[0],(-.17,.03),points[4])
        p.dot(snow,-.17,.03,.17+pulse)
    glint = (t*1.8)%1
    p.dot(snow,.8-1.6*glint,-.37+.16*sin(8*t),.14*sin(tau*.5*glint))


def _storm(p, t, mode):
    ink, arc, core, white = '#452384','#9854fc','#ffe35e','#fffddd'
    snap = int(t*16)
    wobble = sin(snap*7.8)*.19
    if mode == 0:  # Forked bolt
        pts = [(-1.21,-.44+wobble),(-.54,-.27),(-.77,.12),(.13,-.19),(-.14,.32),(1.21,0)]
        p.path(ink,.44,*pts)
        p.path(arc,.31,*pts)
        p.path(core,.17,*pts)
        p.path(white,.068,*pts)
        p.path(core,.1,pts[3],(.31,-.66),(.55,-.57),(.86,-.95+wobble))
        p.path(arc,.13,pts[4],(-.72,.73),(-.84,.69),(-1.32,.91-wobble))
    elif mode == 1:  # Split thunder wheel
        for j in range(3):
            a = t*3.7+j*tau/3
            pts = [_polar(a,.36),_polar(a+.83,.91+wobble),_polar(a+.68,.58),
                   _polar(a+1.77,1.11),_polar(a+1.54,.64)]
            p.path(ink,.34,*pts)
            p.path(arc,.23,*pts)
            p.path(core,.1,*pts)
        p.dot(white,0,0,.24)
    elif mode == 2:  # Plasma eye
        p.dot(ink,0,0,.73)
        for j in range(7):
            a = j*tau/7+t*1.4
            end = _polar(a,1.02+.16*cos(snap+j))
            pts = [(0,0),_polar(a-.26,.47),_polar(a+.12,.61),end]
            p.path(arc,.19,*pts)
            p.path(white,.068,*pts)
        p.dot(core,0,0,.4)
        p.dot(white,0,0,.24+wobble*.4)
    else:  # Charged pincer
        for d in (-1,1):
            points = [(-.8,d*.24),(-.22,d*(.97+wobble)),(-.23,d*.59),(.61,d*.75),(.26,d*.35),(1,0)]
            p.path(ink,.31,*points)
            p.path(arc,.23,*points)
            p.path(white,.08,*points)
        p.fill(core,(-1.2,0),(-.31,-.22),(.66,0),(-.31,.22))


def _water(p, t, mode):
    dark, blue, teal, foam = '#094479','#087bb5','#1cd4c5','#cdfff3'
    wave = sin(7*t)*.12
    if mode == 0:  # Breaking wave
        p.fill(dark,(-1.34,.61),(-.54,.14),(-.13,-.78),(.55,-.9),(1.06,-.42),
               (.68,-.44),(.29,-.06),(.6,.37),(1.05,.55),(.46,.81),(-.48,.72))
        p.fill(blue,(-1.27,.57),(-.4,.15),(-.05,-.72),(.6,-.8),(.94,-.45),
               (.42,-.46),(.1,.07),(.54,.53),(-.28,.65))
        p.path(teal,.2,(-1.1,.5),(-.48,.23),(-.1,-.48),(.47,-.76),(.84,-.61))
        for j in range(5):
            u = j*.31
            p.dot(foam,u-.28,-.51-.38*sin(u*2.6)+wave,.115+.08*sin(u*9))
    elif mode == 1:  # Coiling whirlpool
        p.dot(dark,0,0,.85)
        for j in range(2):
            pts = [_polar(t*4+j*tau/2+k*.34,.13+.074*k) for k in range(14)]
            p.path(blue,.43,*pts[:-2])
            p.path(teal,.23,*pts[:-1])
            p.path(foam,.075,*pts[5:])
        p.dot(dark,0,0,.17)
    elif mode == 2:  # Water pearl
        p.dot(dark,0,0,.87)
        p.dot(blue,0,0,.8)
        p.dot(teal,.08,wave,.61)
        p.dot(blue,-.03,-.12,.45)
        p.dot(foam,.32,-.36,.21)
        p.path(foam,.085,*[_polar(t*2+k*.19,.88+wave) for k in range(8)])
    else:  # Twin liquid ribbons
        for d in (-1,1):
            pts = [(k*.18-1.19,d*.5*sin(t*7+k*.37)) for k in range(12)]
            p.path(dark,.43,*pts)
            p.path(teal,.29,*pts[2:])
            p.path(foam,.08,*pts[5:])
            p.dot(blue,*pts[-1],.29)
            p.dot(foam,*pts[-1],.16)
    for i in range(3):
        u = (t*1.9+i/3)%1
        p.dot(foam,-u*1.35,.94*sin(5*i+t*3),.115*(1-u))


_PAINTERS = {'FIRE': _fire, 'ICE': _ice, 'STORM': _storm, 'WATER': _water}


def paint(s, school, x, y, r, t, variant, angle):
    """Draw one rotating motif; angle is clockwise in screen coordinates."""
    if r <= 0:
        return
    _PAINTERS[school](_Brush(s,x,y,r,angle), t, variant % 4)
