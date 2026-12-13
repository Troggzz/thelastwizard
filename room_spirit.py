"""Local animated marks for the wind, earth, light and shadow training rooms."""
from math import cos, sin, tau

import pygame


class _Brush:
    """Paint in radius units, with +x pointing along the attack's trajectory."""
    __slots__ = ('s', 'x', 'y', 'r', 'a', 'b')

    def __init__(self, surface, x, y, radius, angle):
        self.s, self.x, self.y, self.r = surface, x, y, radius
        self.a, self.b = radius*cos(angle), radius*sin(angle)

    def point(self, u, v):
        return round(self.x+u*self.a-v*self.b), round(self.y+v*self.a+u*self.b)

    def fill(self, color, *pts):
        pygame.draw.polygon(self.s, color, [self.point(*p) for p in pts])

    def stroke(self, color, *pts, w=.07):
        pygame.draw.lines(self.s, color, False, [self.point(*p) for p in pts],
                          max(1, round(w*self.r)))

    def disc(self, color, radius, u=0, v=0, w=0):
        pygame.draw.circle(self.s, color, self.point(u,v), max(1,round(radius*self.r)),
                           max(1,round(w*self.r)) if w else 0)


def _polar(a, r):
    return cos(a)*r, sin(a)*r


def _wind(p, t, shape):
    deep, jade, mint, pale = (12,72,89), (23,157,161), (81,245,194), (221,255,237)
    if shape == 0:  # Two swept pinions
        for d in (-1,1):
            lift = d*(.77+.16*sin(t*11))
            for i in range(3):
                y = lift*(1-i*.3)
                p.fill(deep, (.87,0), (.08,y*.78), (-.83-i*.12,y), (-.41,y*.49), (-.15,0))
                p.fill(mint if i%2==0 else jade, (.78,0), (.1,y*.65), (-.68-i*.12,y*.91), (-.25,y*.48))
                p.stroke(pale, (.62,0), (.1,y*.55), (-.69-i*.12,y*.91))
        p.fill(pale, (1,0), (-.23,-.14), (-.69,0), (-.23,.14))
    elif shape == 1:  # Three spinning sickles
        for i in range(3):
            a = i*tau/3+t*6
            arc = [_polar(a+k*.35, .32+k*.115) for k in range(7)]
            p.fill(deep, *arc, _polar(a+1.13,.86), _polar(a+.2,.68), (0,0))
            p.fill(jade, *arc, _polar(a+1.15,.81), _polar(a+.2,.55), (0,0))
            p.stroke(mint, *arc, w=.14)
            p.stroke(pale, *arc[3:])
        p.disc(pale,.19)
    elif shape == 2:  # Wind funnel
        for i in range(5):
            u = .76-i*.37
            v = (.27+i*.15)*(.96+.08*cos(t*19+i))
            x = .14*sin(t*10+i)
            pts = ((u-.17,x-v),(u+.2,x-v*.31),(u+.19,x+v*.48),(u-.12,x+v))
            p.stroke(deep,*pts,w=.32)
            p.stroke(jade,*pts,w=.21)
            p.stroke(pale if i%2 else mint,*pts,w=.09)
    else:  # Curved crescent
        for i in range(2):
            u = .58-.67*i
            v = 1.04-i*.25+.08*sin(t*14)
            arc = ((u-.84,-v),(u-.12,-v*.63),(u+.15,0),(u-.12,v*.63),(u-.84,v))
            p.fill(deep,*arc,(u-.42,.33),(u-.36,0),(u-.42,-.33))
            p.stroke(jade,*arc,w=.25)
            p.stroke(pale if i==0 else mint,*arc,w=.11)


def _earth(p, t, shape):
    ink, rock, sand, ore = (59,33,42), (158,82,54), (230,160,92), (255,229,130)
    if shape == 0:  # Rolling fractured boulder
        rim = [_polar(i*tau/8+t*2, .91+.09*sin(9*i)) for i in range(8)]
        p.fill(ink,*rim)
        for i in range(8):
            a,b = rim[i-1],rim[i]
            p.fill((rock,sand,rock,ink)[i%4], (0,0), a,b)
        p.stroke(ink,*rim,rim[0],w=.12)
        p.stroke(ore,rim[1],(-.19,.12),(.19,-.17),rim[5])
        p.disc(ore,.16+.06*sin(t*13))
    elif shape == 1:  # Splintered amber geode
        for i in (-1,1,0):
            u = 1.03-.54*abs(i)+.08*sin(t*9+i)
            tip = (u,i*.9)
            a,b = (-.14,i*.49-.39),(-.22,i*.49+.39)
            p.fill(ink,tip,a,(-.85,i*.26),b)
            p.fill(sand,tip,a,(-.7,i*.33))
            p.fill(rock,tip,b,(-.62,i*.34))
            p.stroke(ore,(-.48,i*.32),tip)
    elif shape == 2:  # Stacked runestones
        for i in (-1,1,0):
            v = i*(.59+.08*sin(t*8))
            u = .85-.38*abs(i)
            p.fill(ink,(u,v-.29),(u+.1,v+.12),(u-.11,v+.29),(-u,v+.29),(-u-.18,v-.25))
            p.fill(rock,(u-.04,v-.23),(u,v+.11),(u-.17,v+.2),(-u+.04,v+.2),(-u-.07,v-.21))
            p.stroke(sand,(-u,v-.21),(u-.04,v-.21),(u,v+.12),w=.13)
            p.stroke(ore,(-.23,v),(.09,v-.14),(.25,v),(.09,v+.14),(-.23,v))
    else:  # Floating stone hammer
        p.stroke(ink,(-1,0),(.61,0),w=.46)
        p.stroke(sand,(-1,0),(.61,0),w=.2)
        for i in (-1,1):
            d = i*(.9+.07*sin(t*10))
            p.fill(ink,(-.33,0),(-.57,d*.68),(-.38,d),(.72,d),(.92,d*.57),(.78,0))
            p.fill(rock,(-.2,0),(-.42,d*.62),(-.36,d*.85),(.64,d*.85),(.78,d*.55),(.67,0))
            p.stroke(sand,(-.39,d*.63),(.65,d*.63),(.7,0),w=.15)
        p.fill(ore,(-.16,0),(.2,-.45),(.55,0),(.2,.45))
        p.disc(ink,.14,.2)


def _light(p,t,shape):
    amber, gold, white = (224,119,35), (255,216,88), (255,255,221)
    if shape == 0:  # Eight-point sun
        for i in range(8):
            a = i*tau/8+t*.98
            tip = _polar(a,1+.09*sin(t*15) if i%2 else .72)
            p.fill(amber,_polar(a-.55,.35),tip,_polar(a+.55,.35),(0,0))
            p.fill(gold,_polar(a-.25,.32),tip,_polar(a+.25,.32),(0,0))
        p.disc(white,.42)
        p.disc(amber,.31,w=.08)
    elif shape == 1:  # Winged lance
        for d in (-1,1):
            h = d*(.76+.14*sin(t*12))
            p.fill(amber,(-.32,0),(-.94,h),(-.22,h*.82),(.09,0))
            p.stroke(gold,(-.9,h),(-.25,h*.7),(.12,0),w=.17)
        p.fill(gold,(-.9,0),(-.12,-.34),(1.14,0),(-.12,.34))
        p.fill(white,(-.69,0),(-.12,-.19),(1.14,0),(-.12,.19))
        p.disc(amber,.14,-.18,0)
    elif shape == 2:  # Interlocking seals
        p.disc(amber,.8,w=.21)
        p.disc(gold,.74,w=.09)
        for d in (-1,1):
            pts = [_polar(i*tau/4+t*2*d,.94) for i in range(5)]
            p.stroke(gold if d==1 else white,*pts)
        p.fill(white,(-.5,0),(0,-.2),(.5,0),(0,.2))
        p.fill(white,(0,-.57),(.18,0),(0,.57),(-.18,0))
    else:  # Crown
        v = .78+.1*sin(t*8)
        p.fill(amber,(-.85,-.58),(.63,-v),(.16,-.31),(1,0),(.16,.31),(.63,v),(-.85,.58))
        p.fill(gold,(-.55,-.46),(.63,-v),(-.05,-.22),(1,0),(-.05,.22),(.63,v),(-.55,.46))
        p.stroke(white,(-.72,-.53),(-.72,.53),w=.18)
        p.fill(white,(-.39,0),(-.06,-.21),(.7,0),(-.06,.21))


def _dark(p,t,shape):
    ink, purple, pink, pale = (20,11,41), (139,57,202), (255,73,157), (255,205,242)
    if shape == 0:  # Cursed eye
        v = .61+.14*sin(t*9)
        p.fill(purple,(-1.06,0),(-.25,-v),(.34,-v),(1.06,0),(.26,v),(-.32,v))
        p.fill(ink,(-.93,0),(-.28,-v*.82),(.33,-v*.82),(.93,0),(.32,v*.82),(-.24,v*.82))
        p.fill(pink,(-.76,0),(0,-v*.59),(.76,0),(0,v*.59))
        p.fill(ink,(-.17,0),(0,-v*.63),(.17,0),(0,v*.63))
        p.disc(pale,.09,.14,-.16)
    elif shape == 1:  # Bat
        v = .73+.21*sin(t*16)
        for d in (-1,1):
            outline = ((.58,0),(.4,d*v),(-.63,d*1.06),(-.28,d*.59),(-.71,d*.41),(-.43,0))
            p.fill(ink,*outline)
            p.stroke(purple,*outline,w=.13)
            p.stroke(pink,(.24,0),(.4,d*v),(-.23,d*.94))
            p.disc(pale,.09,.26,d*.14)
    elif shape == 2:  # Chain of teeth
        for i in (-1,0,1):
            v = i*.52
            u = 1-.3*abs(i)+.1*sin(t*12+i)
            pts = ((-.84,v-.3),(.14,v-.32),(u,v+.17),(-.06,v+.05),(-.52,v+.23))
            p.fill(ink,*pts)
            p.stroke(purple,*pts[:3],w=.2)
            p.stroke(pink,*pts[1:4])
    else:  # Spiked dark sun
        for i in range(6):
            a = i*tau/6-t*3
            p.fill(purple,_polar(a-.5,.5),_polar(a-.4,1.05),_polar(a+.33,.53))
            p.stroke(pink,_polar(a-.4,1.05),_polar(a+.33,.53))
        p.disc(ink,.68)
        p.disc(pink,.51,w=.12)
        p.disc(ink,.45,.12,-.09)
        p.disc(pale,.11)


_SCHOOLS = {'WIND': _wind, 'EARTH': _earth, 'LIGHT': _light, 'DARK': _dark}
_RIMS = {'WIND': (167,255,232), 'EARTH': (255,203,116),
         'LIGHT': (255,246,186), 'DARK': (247,122,217)}


def _accent(p, color, group, t):
    # Keep the six-pixel projectiles legible by reserving ornament for larger marks.
    if group == 1:
        for d in (-1,1):
            v = d*(.71+.08*sin(t*9))
            p.stroke(color,(-1.19,v),(-.78,v*.72),(-.58,v*.71))
    elif group == 2:
        for i in range(3):
            u,v = _polar(i*tau/3+3*t,1.1)
            p.disc(color,.1,u,v)
    elif group == 3:
        for i in range(2):
            a = i*tau/2+4*t
            p.stroke(color,*[_polar(a+k*.24,1.11-.012*k) for k in range(8)])
    elif group == 4:
        for d in (-1,1):
            p.stroke(color,(-.38,d*.96),(.15,d*1.17),(.42,d*.93))
    elif group == 5:
        for i in range(4):
            a = i*tau/4+.27*sin(t*6)
            p.fill(color,_polar(a-.13,.94),_polar(a,1.22),_polar(a+.13,.94))
    elif group == 6:
        for d in (-1,1):
            p.stroke(color,(-1.16,d*.42),(-1.16,d*.87),(-.72,d*.87))
            p.stroke(color,(.54,d*.87),(.98,d*.87),(.98,d*.42))


def paint(s, school, x, y, r, t, variant, angle):
    """Draw a mark in screen space. No allocations of temporary surfaces."""
    if r <= 0:
        return
    brush = _Brush(s, x, y, r, angle)
    group, shape = divmod(variant,4)
    _SCHOOLS[school](brush, t + group*.11, shape)
    if group and r >= 10:
        _accent(brush, _RIMS[school], group, t)

