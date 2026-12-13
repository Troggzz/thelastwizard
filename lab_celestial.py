"""Native-resolution trial spell art. Coordinates are relative to the target's feet."""
from functools import lru_cache
from math import cos, sin, pi, tau

import pygame as pg


def _sat(x):
    return max(0., min(1., x))


def _ease(x):
    return 1 - (1 - _sat(x))**3


def _star(s, x, y, r, color):
    pg.draw.polygon(s, color, [(x, y-r*1.5), (x+1,y-1), (x+r,y), (x+1,y+1),
                               (x,y+r*1.5), (x-1,y+1), (x-r,y), (x-1,y-1)])


@lru_cache(maxsize=32)
def _halo(color, radius):
    light = pg.Surface((radius*2, radius*2), pg.SRCALPHA)
    for i in range(radius, 0, -2):
        pg.draw.circle(light, (*color, int(180*(1-i/radius)**2)), (radius, radius), i)
    return light


def _light(s, x, y, color, r):
    s.blit(_halo(color, r), (x-r, y-r))


def _ribbon(s, points, width, color):
    # Taper both ends to a point for blade arcs and the phoenix's trailing plumes.
    left, right = [], []
    for i, (x, y) in enumerate(points):
        a, b = points[max(0,i-1)], points[min(i+1, len(points)-1)]
        dx, dy = b[0]-a[0], b[1]-a[1]
        w = width*sin(pi*i/(len(points)-1))/max(1, (dx*dx+dy*dy)**.5)
        left.append((x-w*dy, y+w*dx))
        right.append((x+w*dy, y-w*dx))
    pg.draw.polygon(s, color, left+right[::-1])


def _phoenix(s, x, ground, t):
    rise = _sat((t-.56)/.63)
    dive = _sat(t/.55)**2.5
    x += round(-53*(1-dive)+82*rise**2)
    y = ground-99+round(72*dive-131*rise**2)
    fire, amber, sun = (250,53,27), (255,150,17), (255,248,143)
    _light(s, x, y, (255,65,5), 84)
    # Streamers turn over the shoulders during the dive, then trail below the bird.
    for k in (-1, 0, 1):
        trail = [(x + k*22*u + 11*u*sin(u*7-t*10) - 24*rise*u,
                  y + (144*rise-75)*u + 6*k*u) for u in [i/16 for i in range(17)]]
        _ribbon(s, trail, 6, (188,17,51))
        _ribbon(s, trail, 3, amber)
        _ribbon(s, trail, 1, sun)
    spread = .25+.75*_ease(t/.32)
    for d in (-1,1):
        def wing(u, v):
            return x + d*u*spread, y + v + (.19*sin(t*11)-.08)*u
        # Three rows of primary and secondary feathers overlap along the elbow.
        for layer in range(3):
            for i in range(7):
                u = 93 - i*6 - layer*15
                v = -65 + i*13 - 6*layer + 5*sin(i*1.7+t*13)
                root = wing(8+i, -3+i*2)
                tip = wing(u, v)
                shaft = [root, wing(u*.42,v*.29-8), wing(u*.8, v*.65+3), tip]
                _ribbon(s, shaft, 9-layer*2, ((161,14,47), fire, amber)[layer])
                _ribbon(s, shaft, 5-layer, (fire, amber, sun)[layer])
                pg.draw.lines(s, (255,231,78), False, shaft[1:])
        pg.draw.polygon(s, amber, [wing(2,14), wing(22,3), wing(39,-25),
                                   wing(28,-17), wing(42,-39), wing(19,-28), wing(5,-12)])
        pg.draw.polygon(s, sun, [wing(0,11),wing(23,-5),wing(29,-22),wing(17,-11),wing(24,-26),wing(0,-5)])
    # Hooked gold beak, flame crest and a dark mask under the brow.
    def p(color, pts):
        pg.draw.polygon(s, color, [(x+u,y+v) for u,v in pts])
    p((163,17,41), [(-12,-22),(0,-12),(-6,-34),(6,-20),(12,-27),(9,-12),(15,4),(8,26),(-10,5)])
    p(amber, [(-9,-16),(2,-7),(0,-26),(9,-9),(13,4),(6,14),(-4,6)])
    p((255,255,197), [(-5,-11),(5,-4),(8,-14),(11,6),(4,12),(-3,2)])
    p((103,17,41), [(1,-2),(11,2),(7,6)])
    p(sun, [(5,9),(14,5),(8,22)])
    _star(s,x+7,y+2,2,(251,255,253))


def _eclipse(s, x, ground, t):
    y = ground-119
    r = round(31*_ease(t/.49)*(1-.9*_ease((t-.99)/.35)))
    if r < 2:
        return
    _light(s,x,y,(237,23,53),85)
    # Sharp coronal rays behind a dark disc, with an inclined orbital ring.
    for i in range(43):
        a = i*tau/43+t*.42
        size = (1.12+.42*sin(i*76+t*7)**6)*r
        pg.draw.polygon(s,(203,22,61),[(x+r*.86*cos(a-.14), y+r*.86*sin(a-.14)),
            (x+size*cos(a),y+size*sin(a)),(x+r*cos(a+.2),y+r*sin(a+.2))])
    for i,c in [(4,(245,30,59)), (2,(255,96,52)), (1,(255,230,157)), (0,(13,4,26))]:
        pg.draw.circle(s,c,(x,y),r+i)
    for i in range(3):
        a = t*2+i*tau/3
        points = [(x+1.8*r*cos(b), y+r*(.29*sin(b)-.44*cos(b)))
                  for b in [a+j*.095 for j in range(21)] if sin(b)>0 or abs(cos(b))>.55]
        if len(points)>2:
            _ribbon(s,points,1.6,(255,72,82))
            _star(s,*points[-1],3,(255,235,206))
    _star(s,x,y+r,round(13*_ease(t/.5)),(255,146,94))
    if .47<t<1.04:
        w = max(1, round(20*_sat((t-.47)/.08)*_sat((1.04-t)/.39)))
        end = y+r+(ground-y-r)*_sat((t-.47)/.08)
        for scale,color in [(1.5,(176,8,53)),(1,(253,25,48)),(.61,(255,144,98)),(.32,(255,252,213))]:
            d = w*scale
            pg.draw.polygon(s,color,[(x,y+r-8),(x-d*.5,y+r+16),(x-d,end),(x+d,end),(x+d*.5,y+r+16)])
        for side in (-1,1):
            path = [(x+side*(1.35*w+7*sin(i*49+int(t*22))), y+r+(end-y-r)*i/12) for i in range(13)]
            pg.draw.lines(s,(255,80,124),False,path)


def _tempest(s, x, ground, t):
    height = 134*_ease(t/.56)
    spread = _ease(t/.56)
    _light(s,x,ground-height*.5,(42,186,174),70)
    # A translucent funnel with cross-currents behind the bright cutting wind.
    for side in (-1, 1):
        for strand in range(8):
            path = []
            for j in range(22):
                z = j/21
                radius = spread*(8+50*z**1.8)
                a = strand*.47+z*6-t*8
                path.append((x+side*radius*cos(a)+11*z*sin(6*t+z*5),
                             ground-z*height-radius*.18*sin(a)))
            _ribbon(s, path, spread*(5+strand%3), (62,190,175,96))
            if strand%2:
                _ribbon(s, path, spread*1.6, (130,248,227,165))
    for i in range(34):
        h = (t*.91+i*.273)%1
        angle = i*1.33-t*10
        r = (26+64*h*h+7*sin(i*37))*spread
        u,v = x+r*cos(angle),ground-h*height+.14*r*sin(angle)
        pg.draw.polygon(s,(44,83,100),[(u-3,v),(u,v-3),(u+3,v-1),(u+1,v+2)])
        pg.draw.line(s,(140,217,187),(u-3,v),(u,v-3))
    # Disjoint helical ribbons expose the target between moving bands of wind.
    for i in range(13):
        h = ((i/13+t*.61)%1)
        points = []
        for j in range(28):
            u = j/27
            a = t*10+i*2.14 + 3.92*u
            z = h+.19*(u-.5)
            r = (10+60*z**2+6*sin(i*38+t*4))*spread
            points.append((x+r*cos(a)+11*z*sin(6*t+z*5), ground-z*height+r*.14*sin(a)))
        _ribbon(s,points,7*spread,(20,118,144,160))
        _ribbon(s,points,3.8*spread,(84,225,202))
        _ribbon(s,points,1*spread,(219,255,229))
    for i in range(4):
        age = (t-.55-i*.17)/.21
        if 0<=age<1:
            pts=[]
            for j in range(34):
                a = j*.115-1.1+age*3.3
                dx = cos(a)*81
                pts.append((x+dx,ground-23-age*39+16*sin(a)+(-1)**i*dx*.29))
            _ribbon(s,pts,6*(1-age),(35,203,196))
            _ribbon(s,pts,3*(1-age),(236,255,239))


def _lotus(s, x, ground, t):
    bloom = _ease((t-.22)/.4)
    lift = _ease((t-.79)/.76)
    _light(s,x,ground-41,(225,57,176),88)
    for row,count in enumerate((9,7,5)):
        for j in range(count):
            k = 2*j/(count-1)-1
            a = k*(1.42+.29*row)*(.12+.88*bloom) + .04*sin(t*7+j)
            length = (109-25*row-21*abs(k))*_ease(t/.5)*(1-.5*lift)
            y = ground-17-row*5-48*lift*(1+.41*cos(j*77))
            dx = (29*bloom+31*lift)*k
            def pt(u,v):
                return (x+dx+length*(u*sin(a)+v*cos(a)),y+length*(-u*cos(a)+v*sin(a)))
            shade = ((114,28,119),(181,34,137),(241,84,148))[row]
            pink = ((212,57,164),(252,99,176),(255,155,188))[row]
            edge = [(0,0),(.28,-.13),(.53,-.17),(.78,-.11),(1,0),(.73,.14),(.46,.16),(.21,.1)]
            pg.draw.polygon(s,shade,[pt(u,v) for u,v in edge])
            pg.draw.polygon(s,pink,[pt(u,v) for u,v in edge[:5]] + [pt(.68,.02),pt(.4,-.035)])
            pg.draw.lines(s,(255,194,219),False,[pt(u,v) for u,v in edge[2:6]])
            pg.draw.lines(s,(255,222,183),False,[pt(.24,0),pt(.56,.04),pt(.92,0)])
            if j%2==0:
                _star(s,*pt(1,0),3,(255,252,212))
    if .48<t<1.0:
        _light(s,x,ground-21,(255,203,124),42)
        _star(s,x,ground-26,int(20*(1-_sat((t-.56)/.42))),(255,246,192))


_SPELLS = {'PHOENIX': (_phoenix, (255,130,27)), 'ECLIPSE': (_eclipse, (255,35,74)),
           'TEMPEST': (_tempest, (94,255,229)), 'LOTUS': (_lotus, (255,145,189))}


def draw(surface, key, x, y, age, facing):
    if not 0 < age < 1.4 or key not in _SPELLS:
        return
    paint, color = _SPELLS[key]
    s = pg.Surface((321, 228),pg.SRCALPHA)
    cx, ground = 160, 204
    paint(s, cx, ground, age)
    age_impact = age-.55
    if age_impact>=0:
        if age_impact < .29:
            size = 18+62*_ease(age_impact/.24)
            pg.draw.ellipse(s,color,(cx-size,ground-10,size*2,18),max(1,round(5-age_impact*17)))
            if age_impact<.10:
                _star(s,cx,ground-8,round(25-196*age_impact),(255,255,221))
        for i in range(44):
            u = age_impact/(.47+.34*cos(i*53)**2)
            if u>=1:
                continue
            dx = sin(i*34)*(28+54*_ease(u))
            dy = 4*u*(1-u)*(22+65*sin(i*49)**4)
            pos = cx+dx, ground-dy-5
            if i%5==0:
                _star(s,*pos,round(4*(1-u)),(255,244,205))
            else:
                pg.draw.line(s,color,pos,(pos[0]-dx*.05,pos[1]+6-12*u),2 if i%3 else 1)
    s.set_alpha(round(255*min(_sat(age/.14),_sat((1.4-age)/.37))))
    if facing<0:
        s = pg.transform.flip(s,True,False)
    surface.blit(s,(round(x)-cx,round(y)-ground))
