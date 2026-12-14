"""Sunlight: glints, refracted colour, illuminated gold filigree and solar time."""
from math import cos, sin, pi, tau
import pygame as pg
from fx_brush import polar, sweep

SCHOOL = 'LIGHT'
EXTRAS = 'LOTUS HOLYSMITE SOLAR_FLARE ECLIPSE_DIVE PRISM_CATASTROPHE'.split()
COLOR = (255, 225, 99)
DAY = (255, 255, 236)
BRASS = (195, 102, 36)
NIGHT = (61, 37, 83)
SPECTRUM = ((255, 109, 127), (255, 157, 56), COLOR, (164, 255, 147),
            (125, 248, 255), (130, 164, 255), (241, 152, 255))
CAMPAIGN_SLOTS = {
    1: 'LIGHT_01', 2: 'LIGHT_02', 5: 'LIGHT_05', 7: 'LIGHT_07',
    8: 'LIGHT_08', 15: 'LIGHT_15', 18: 'LIGHT_18', 19: 'LIGHT_19',
}
CAMPAIGN_DESIGNS = {
    'LIGHT_01': 'sunrise_lance', 'LIGHT_02': 'dawn_wings',
    'LIGHT_05': 'sun_butterfly', 'LIGHT_07': 'golden_cross',
    'LIGHT_08': 'celestial_stag', 'LIGHT_15': 'soul_mirror',
    'LIGHT_18': 'descending_angel', 'LIGHT_19': 'justice_scales',
}


def glint(s, x, y, r, a=0, ink=COLOR):
    if r < 1:
        return
    for color, scale in ((ink, 1), (DAY, .62)):
        pg.draw.polygon(s, color, [polar(x, y, a+j*pi/4, r*scale*(.26 if j%2 else 1))
                                   for j in range(8)])


def quill(s, x, y, angle, size):
    """Layered sun feathers with a dark rachis."""
    pts = [polar(x, y, angle+.49*i/12, size*i/12) for i in range(13)]
    sweep(s, (BRASS, COLOR, DAY), pts, size*.155)
    pg.draw.lines(s, DAY, False, pts, 1)


def _xy(x, y, dx, dy, scale=1., angle=0., d=1):
    ca, sa = cos(angle), sin(angle)
    return round(x+d*(dx*ca-dy*sa)*scale), round(y+(dx*sa+dy*ca)*scale)


def _poly(s, ink, x, y, points, scale=1., angle=0., d=1, width=0):
    pg.draw.polygon(s, ink, [_xy(x,y,a,b,scale,angle,d) for a,b in points], width)


def _line(s, ink, x, y, points, scale=1., angle=0., d=1, width=1):
    pg.draw.lines(s, ink, False, [_xy(x,y,a,b,scale,angle,d) for a,b in points],
                  max(1, round(width*scale)))


def _ellipse(s, ink, x, y, dx, dy, rx, ry, scale=1., d=1, width=0):
    cx, cy = _xy(x,y,dx,dy,scale,0,d)
    rw, rh = max(1,round(rx*scale)), max(1,round(ry*scale))
    pg.draw.ellipse(s,ink,(cx-rw,cy-rh,rw*2,rh*2),max(0,round(width*scale)))


def _spear(s, x, y, size, phase=0., d=1, angle=0.):
    shape = [(-42,-2),(-30,-7),(5,-7),(17,-15),(22,-8),(44,0),
             (22,8),(17,15),(5,7),(-30,7)]
    _poly(s,BRASS,x,y,shape,size,angle,d)
    _poly(s,COLOR,x,y,[(-28,-4),(7,-4),(19,-10),(37,0),(19,5),(7,3),(-28,3)],size,angle,d)
    _poly(s,DAY,x,y,[(8,-3),(18,-11),(40,0),(17,4)],size,angle,d)
    _line(s,DAY,x,y,[(-34,0),(13,0),(36,0)],size,angle,d,1.6)
    for side in (-1,1):
        _line(s,BRASS,x,y,[(-16,side*7),(-8,side*14),(2,side*7)],size,angle,d,2)


def _wings(s, x, y, size, phase=0., d=1):
    flap = .78 + .22*sin(phase*tau)
    for side in (-1,1):
        edge = [(2,0),(-6,side*5),(-14,side*12*flap),(-39,side*29*flap),
                (-34,side*15),(-47,side*18*flap),(-31,side*7),
                (-39,side*3),(-19,side*1),(-7,-side*5)]
        _poly(s,BRASS,x,y,edge,size,0,d)
        _poly(s,COLOR,x,y,[(0,0),(-7,side*5),(-16,side*10),
                           (-35,side*23*flap),(-29,side*11),(-17,side*3)],size,0,d)
        _line(s,DAY,x,y,[(-4,side*3),(-15,side*10),(-35,side*24*flap)],size,0,d,1.5)
        for j in range(3):
            _line(s,BRASS,x,y,[(-8-j*2,side*(4+j*2)),
                                (-18-j*3,side*(10+j*3)),
                                (-30-j*3,side*(17+j*4)*flap)],size,0,d,1)
    _ellipse(s,DAY,x,y,0,0,5,11,size,d)


def _butterfly(s, x, y, size, phase=0., d=1):
    wing = .78 + .24*abs(sin(phase*tau))
    for side in (-1,1):
        upper = [(1,-3),(8,-10),(18,-24),(32,-29),(40,-23),(36,-11),
                 (27,-2),(12,5)]
        lower = [(5,1),(17,1),(30,8),(31,18),(23,28),(15,25),(8,12)]
        _poly(s,BRASS,x,y,upper+lower,size*wing,0,side*d)
        _poly(s,COLOR,x,y,[(4,-3),(11,-10),(20,-21),(31,-24),(35,-19),
                           (29,-8),(15,1)],size*wing,0,side*d)
        _poly(s,COLOR,x,y,[(7,4),(18,5),(26,10),(25,17),(21,23),
                           (16,20),(11,11)],size*wing,0,side*d)
        _line(s,DAY,x,y,[(7,-2),(20,-13),(32,-21)],size*wing,0,side*d,1)
        _ellipse(s,DAY,x,y,side*23*size*wing,-12*size,3*size,5*size,1,1)
    _ellipse(s,BRASS,x,y,0,0,3,18,size,d)
    _line(s,DAY,x,y,[(-1,-15),(-7,-24),(-11,-26)],size,0,d,1.5)
    _line(s,DAY,x,y,[(1,-15),(7,-24),(11,-26)],size,0,d,1.5)


def _cross(s, x, y, size, phase=0., d=1):
    shape = [(-7,-31),(-3,-22),(3,-22),(7,-31),(12,-27),(10,-15),
             (10,-6),(25,-6),(29,-12),(32,0),(28,11),(24,6),(10,6),
             (10,20),(16,26),(0,33),(-16,26),(-10,20),(-10,6),
             (-24,6),(-28,11),(-32,0),(-29,-12),(-25,-6),(-10,-6),
             (-10,-15),(-12,-27)]
    _poly(s,BRASS,x,y,shape,size,phase,d)
    _poly(s,COLOR,x,y,[(-5,-26),(0,-20),(5,-26),(6,-4),(23,-4),
                       (27,0),(23,4),(6,4),(6,20),(0,26),(-6,20),
                       (-6,4),(-23,4),(-27,0),(-23,-4),(-6,-4)],size,phase,d)
    _poly(s,DAY,x,y,[(0,-18),(3,-3),(18,0),(3,3),(0,19),(-3,3),(-18,0),(-3,-3)],size,phase,d)


def _stag(s, x, y, size, phase=0., d=1):
    bob = 2*sin(phase*tau)
    _ellipse(s,BRASS,x,y,-5,bob+5,25,10,size,d)
    _poly(s,COLOR,x,y,[(4,bob+5),(13,bob-11),(22,bob-23),(31,bob-22),
                       (34,bob-15),(27,bob-10),(18,bob-6),(12,bob+10)],size,0,d)
    _poly(s,BRASS,x,y,[(22,bob-23),(31,bob-27),(41,bob-24),(38,bob-18),
                       (29,bob-17)],size,0,d)
    _ellipse(s,DAY,x,y,34,bob-23,2,2,size,d)
    for leg, swing in ((-20,-3),(-9,3),(6,-2),(14,4)):
        _line(s,NIGHT,x,y,[(leg,bob+10),(leg+swing,bob+19),(leg+swing+2,bob+24)],size,0,d,3)
        _line(s,DAY,x,y,[(leg+swing-2,bob+24),(leg+swing+4,bob+24)],size,0,d,2)
    # Forked antlers are the identifying outline of this charging spirit.
    for dx, height in ((27,1),(33,-1)):
        _line(s,BRASS,x,y,[(dx,bob-22),(dx+2,bob-34*height),(dx+8,bob-43*height)],size,0,d,3)
        _line(s,COLOR,x,y,[(dx+2,bob-33*height),(dx-3,bob-39*height),
                           (dx-4,bob-45*height)],size,0,d,2)
        _line(s,COLOR,x,y,[(dx+5,bob-39*height),(dx+12,bob-43*height),
                           (dx+14,bob-48*height)],size,0,d,2)


def _mirror(s, x, y, size, phase=0., d=1):
    tilt = .08*sin(phase*tau)
    _line(s,BRASS,x,y,[(-9,27),(0,18),(9,27),(0,34),(-9,27)],size,tilt,d,3)
    _ellipse(s,NIGHT,x,y,0,-8,21,31,size,d)
    _ellipse(s,BRASS,x,y,0,-8,18,28,size,d,3)
    _ellipse(s,COLOR,x,y,0,-8,14,23,size,d,2)
    _ellipse(s,DAY,x,y,0,-8,10,18,size,d,1)
    _line(s,DAY,x,y,[(-8,2),(2,-17),(8,-22)],size,tilt,d,2)
    _line(s,BRASS,x,y,[(-11,-2),(-2,-21),(4,-26)],size,tilt,d,1)
    for side in (-1,1):
        _poly(s,COLOR,x,y,[(side*18,-25),(side*26,-34),(side*22,-21)],size,0,d)


def _angel(s, x, y, size, phase=0., d=1):
    flare = .9 + .1*sin(phase*tau)
    # A clear head, body and halo separate the descending seraph from a wing projectile.
    _ellipse(s,BRASS,x,y,0,-26,6,6,size,d)
    _ellipse(s,DAY,x,y,0,-26,3,3,size,d)
    _ellipse(s,BRASS,x,y,0,-40,11,4,size,d,2)
    _ellipse(s,DAY,x,y,0,-40,7,2,size,d,1)
    _poly(s,BRASS,x,y,[(-5,-19),(5,-19),(9,2),(0,12),(-9,2)],size,0,d)
    _poly(s,COLOR,x,y,[(-3,-17),(3,-17),(5,1),(0,7),(-5,1)],size,0,d)
    _line(s,DAY,x,y,[(-4,-11),(-17,-3),(-24,4)],size,0,d,3)
    _line(s,DAY,x,y,[(4,-11),(17,-3),(24,4)],size,0,d,3)
    for side in (-1,1):
        wing = [(side*5,-12),(side*17,-23),(side*39,-32*flare),
                (side*31,-20),(side*46,-20),(side*32,-8),(side*39,-1),
                (side*22,-3),(side*17,6),(side*8,1)]
        _poly(s,BRASS,x,y,wing,size,0,d)
        _poly(s,COLOR,x,y,[(side*7,-11),(side*17,-19),(side*33,-27*flare),
                           (side*27,-17),(side*19,-8),(side*9,-2)],size,0,d)
        _line(s,DAY,x,y,[(side*8,-10),(side*19,-17),(side*34,-27*flare)],size,0,d,1.5)
    _poly(s,DAY,x,y,[(-3,8),(0,50),(3,8)],size,0,d)


def _scales(s, x, y, size, phase=0., d=1):
    tilt = 3*sin(phase*tau)
    _ellipse(s,DAY,x,y,0,-32,5,5,size,d)
    _line(s,BRASS,x,y,[(0,-28),(0,24)],size,0,d,4)
    _line(s,DAY,x,y,[(-40,-18),(0,-24),(40,-18)],size,0,d,4)
    _line(s,DAY,x,y,[(0,-24),(-40,-18)],size,0,d,1)
    for side in (-1,1):
        pan_y = 8 + side*tilt
        _line(s,BRASS,x,y,[(side*35,-18),(side*32,pan_y),(side*23,pan_y+9)],size,0,d,2)
        _line(s,BRASS,x,y,[(side*35,-18),(side*38,pan_y),(side*47,pan_y+9)],size,0,d,2)
        _line(s,COLOR,x,y,[(side*23,pan_y+9),(side*31,pan_y+13),
                           (side*39,pan_y+9)],size,0,d,4)
    _poly(s,BRASS,x,y,[(-17,25),(17,25),(23,31),(-23,31)],size,0,d)
    _line(s,DAY,x,y,[(-20,31),(20,31)],size,0,d,2)


_CAMPAIGN_PAINTERS = {
    1: _spear, 2: _wings, 5: _butterfly, 7: _cross,
    8: _stag, 15: _mirror, 18: _angel, 19: _scales,
}


def _mirror_render(s, painter, x, y, d, *args):
    if d >= 0:
        return painter(s,x,y,*args,1)
    layer = pg.Surface(s.get_size(),pg.SRCALPHA)
    painter(layer,s.get_width()-1-x,y,*args,1)
    s.blit(pg.transform.flip(layer,True,False),(0,0))


def _campaign_charge(s,x,y,d,u,n):
    scale=.48+.34*u
    phase=u
    painter=_CAMPAIGN_PAINTERS[n]
    _mirror_render(s,painter,x,y,d,scale,phase)


def _campaign_travel(s,origin,x,d,u,n,i,w):
    def paint(layer, ox, tx, direction):
        cx=ox+(tx-ox)*u
        if n == 18:
            cy=74+103*u
        elif n == 8:
            cy=144+4*sin(pi*u)
        elif n == 19:
            cy=146+5*sin(pi*u*2)
        else:
            cy=157+3*sin(pi*u)
        size=(.85+.2*sin(pi*u))*(1+.035*w)
        if n == 2:
            size *= 1.28
        phase=u+i*.17
        _CAMPAIGN_PAINTERS[n](layer,cx,cy,size,phase,direction)
        if n in (1,2,5,18):
            for j in range(3):
                q=(j+1)*13
                pg.draw.line(layer,BRASS,(round(cx-direction*q),round(cy+20+j*4)),
                             (round(cx-direction*(q+11+6*u)),round(cy+20+j*4)),1)
    if d >= 0:
        paint(s,origin,x,1)
    else:
        layer=pg.Surface(s.get_size(),pg.SRCALPHA)
        paint(layer,s.get_width()-1-origin,s.get_width()-1-x,1)
        s.blit(pg.transform.flip(layer,True,False),(0,0))


def _campaign_seal(s,x,y,n,t,k,p):
    painter=_CAMPAIGN_PAINTERS[n]
    size=(.72+.12*sin(pi*min(1,t/.8)))*k
    cy=y-8
    if n == 1:
        painter(s,x,cy,size,-t*.08,1,-pi/2)
    elif n == 18:
        painter(s,x,cy-28*size,size,t*.7,1)
    else:
        painter(s,x,cy,size,t*.6,1)
    if p>.04:
        glint(s,x,y,11*p,t*pi)


def _campaign_impact_pose(s,x,d,t,w,n,reduced):
    fade=max(.08,1-t/.42)
    spread=1+min(.65,t*3.2)
    y=182
    if n == 1:
        _spear(s,x,y-19,spread*.72,0,d,-pi/2)
        for side in (-1,1):
            _line(s,DAY,x,y,[(side*8,-11),(side*22,-3),(side*37,0)],spread,0,d,2)
    elif n == 2:
        _wings(s,x,y-9,spread*.9,t*2,d)
        _line(s,DAY,x,y,[(-42,9),(0,1),(42,9)],spread,0,d,3)
    elif n == 5:
        _butterfly(s,x,y-19,spread*.84,t*2,d)
        for side in (-1,1):
            _poly(s,COLOR,x,y,[(side*4,4),(side*20,10),(side*34,20),
                               (side*19,19),(side*7,11)],spread,0,d)
    elif n == 7:
        _cross(s,x,y-13,spread*.86,t*.5,d)
        pg.draw.ellipse(s,BRASS,(round(x-38*spread),round(y-24*spread),
                                round(76*spread),round(28*spread)),2)
    elif n == 8:
        _stag(s,x,y-25,spread*.82,t,d)
        for side in (-1,1):
            _line(s,DAY,x,y,[(side*19,2),(side*37,12),(side*55,16)],spread,0,d,2)
    elif n == 15:
        _mirror(s,x,y-22,spread*.8,t,d)
        for side in (-1,1):
            _poly(s,DAY,x,y,[(side*14,-49),(side*26,-58),(side*20,-39)],spread,0,d)
            _poly(s,COLOR,x,y,[(side*19,-33),(side*31,-41),(side*25,-25)],spread,0,d)
    elif n == 18:
        _angel(s,x,y-43,spread*.8,t,d)
        _poly(s,DAY,x,y,[(-12,2),(0,34),(12,2)],spread,0,d)
    else:
        _scales(s,x,y-19,spread*.82,t,d)
        pg.draw.arc(s,COLOR,(round(x-52*spread),round(y-2),
                             round(104*spread),round(24*spread)),pi,tau,3)
    # The core emblem remains visible with reduced effects. Extra motes are optional.
    count=2 if reduced else 7+2*w
    for j in range(count):
        a=tau*j/count+t*4
        r=(17+((j*23)%29))*spread*fade
        glint(s,x+d*cos(a)*r,y-sin(a)*r*.72,
              max(1,(3+j%4)*fade),a,DAY if j%3==0 else COLOR)


def _campaign_impact(s,x,d,t,w,n,reduced):
    if d >= 0:
        _campaign_impact_pose(s,x,1,t,w,n,reduced)
    else:
        layer=pg.Surface(s.get_size(),pg.SRCALPHA)
        _campaign_impact_pose(layer,s.get_width()-1-x,1,t,w,n,reduced)
        s.blit(pg.transform.flip(layer,True,False),(0,0))


def charge(s, x, y, d, u, n):
    if n in CAMPAIGN_SLOTS:
        _campaign_charge(s,x,y,d,u,n)
        return
    glint(s, x, y, 4+13*u, u*pi/2*d)
    for j in range(4):
        a = d*(j*pi/2+u*1.7)
        glint(s, *polar(x,y,a,23-14*u), 4, a, SPECTRUM[j*2])


def travel(s, origin, x, d, u, n, i, w):
    if n in CAMPAIGN_SLOTS:
        _campaign_travel(s,origin,x,d,u,n,i,w)
        return
    v, arc = 1-u, sin(pi*u)
    h = 187
    if n == 34:
        for j in range(4):
            q=max(0.,u-j*.11)
            page(s,origin+(x-origin)*q,185-55*sin(pi*q),10-j,d*(u*4+j))
    elif n == 1:
        for j in range(3):
            r = 17*(1-abs(3*u-j-1))
            if r > 1:
                a = origin+(x-origin)*(j+1)/3
                pg.draw.ellipse(s, COLOR, (a-6,h-r,12,2*r), 2)
        glint(s, origin+(x-origin)*u, h, 9+arc*6)
    elif n in (2, 12, 18):
        for j in range(5):
            if n == 2:
                a,b = x+d*(j-2)*19*v, h-(34+8*j)*arc
            elif n == 12:
                a,b = origin+(x-origin)*u-d*9*j, h-10*j-16*arc
            else:
                a,b = x+d*34*v*sin(j*1.6), h-(118-12*j)*v**.58
            quill(s,a,b,-pi/2+d*(j-2)*.4,24*v+7)
    elif n in (3, 13, 17, 21, 24):
        if n == 3:
            dx,dy = (i-1)*68*v,-84*v**.5
        elif n == 13:
            dx,dy = (i-1)*21*v**2,-114*v
        elif n == 17:
            dx,dy = (-1)**i*89*v,-49*v**2
        elif n == 21:
            dx,dy = 74*cos(i*tau/5)*v, -(83+49*sin(i*tau/5))*v
        else:
            dx,dy = 32*arc*cos(u*7),-107*v**.65
        for j in range(4):
            glint(s,x+d*dx*(1+j*.14),h+dy*(1+j*.13),15-j*4,u*pi+j*.15)
    elif n in (4, 11, 16, 25):
        # Collapsing judgement rings, arch voussoirs, bell waves and an inverted cup.
        for j in range(9):
            a = j*pi/8
            if n == 4:
                b,c = 33*v*cos(j*tau/9), -104*v+v*14*sin(j*tau/9)
            elif n == 11:
                b,c = 64*cos(a), -111*sin(a)*u
            elif n == 16:
                b,c = (19+66*u)*cos(a), -72*v-12*sin(a)
            else:
                b,c = 55*cos(a)*v, -74*v-38*sin(a)
            glint(s,x+d*b,h+c,4+2*(j%2))
    elif n == 5:
        a,b = origin+(x-origin)*u, h-38*arc+11*arc*sin(u*13)
        for side in (-1,1):
            for tilt in (-.7,.15):
                quill(s,a,b,tilt+(0 if side>0 else pi),16+9*cos(17*u))
    elif n in (6, 7, 27):
        count = {6:6,7:4,27:8}[n]
        for j in range(count):
            a = j*tau/count + (2*u if n==6 else 0 if n==7 else u*5)
            r = (49+3*j)*v
            glint(s,x+cos(a)*r, h+sin(a)*r*.31-arc*(24 if n==27 else 6),8,a)
    elif n == 8:
        for side in (-1,1):
            for j in range(4):
                glint(s,x+side*(27+11*j)*v,h-(52+j*18)*arc,4+j)
    elif n == 9:
        for j,color in enumerate(SPECTRUM):
            glint(s,origin+(x-origin)*u,h-(43+4*j)*arc,4,u, color)
    elif n in (10, 14, 28):
        glint(s,x,h,4+9*u**4,pi*u)
    elif n == 15:
        for side in (-1,1):
            glint(s,x+side*89*v,h-58*v,13,side*pi*u)
    elif n == 19:
        for side in (-1,1):
            a = x+side*55*v
            b = h-64*v+side*22*sin(u*7)*v
            pg.draw.arc(s,COLOR,(a-15,b-9,30,18),pi,tau,3)
            glint(s,a,b,9)
    elif n == 20:
        for j in range(3):
            a = x+d*(-1)**i*76*v
            r = 8+j*9
            pg.draw.arc(s, COLOR, (a-r,h-r-21,r*2,r*2),-.8+i*pi,.8+i*pi,2)
    elif n == 22:
        for j in range(8):
            glint(s,x+d*sin(j*2)*44*v,h-(19+15*j)*v,4+6*sin(u*pi+j)**2)
    elif n == 23:
        for j in range(11):
            glint(s,x+d*(j-5)*15*v,h-(109-2*(j-5)**2)*v,5)
    elif n == 26:
        for side in (-1,1):
            glint(s,x+side*27*v,h-102*arc,13)
    else:
        for j in range(7):
            a = j*tau/7
            if n == 29:
                quill(s,x,h,-pi+j*pi/6,43*arc)
            elif n == 30:
                glint(s,x+d*(j-3)*9*v,h-118*v,9)
            elif n == 31:
                glint(s,*polar(x,132,a+u,44*arc),11)
            elif n == 32:
                glint(s,x+d*51*v*cos(a),h-92*v+19*v*sin(a),7,pi*u)
            else:
                glint(s,x+d*sin(a)*93*v,h-57*arc,9,a,SPECTRUM[j])


def sundial(s,x,t,k,p):
    # Gnomon shadow sweeps the lower dial and ignites each hour it passes.
    r = 56*k
    y = 115
    center = x,y
    for radius, ink, width in ((r+5,BRASS,4),(r+4,COLOR,2),(r,NIGHT,0),(r-10,COLOR,1)):
        if radius>1:
            pg.draw.circle(s,ink,center,round(radius),width)
    for j in range(36):
        a = j*tau/36
        if j%3:
            pg.draw.line(s,COLOR,polar(x,y,a,r*.93),polar(x,y,a,r))
        else:
            glint(s,*polar(x,y,a,r*.9),7*k,a)
    a = pi*(1-min(1.,t/.96))
    shadow = polar(x,y,a,r*.8)
    sun = polar(x,y,a+pi,r*1.26)
    for j in range(8):
        glint(s,*polar(*sun,j*pi/4+t,14*k),5*k,t)
    pg.draw.circle(s,BRASS,sun,int(12*k))
    pg.draw.circle(s,COLOR,sun,int(10*k))
    pg.draw.circle(s,DAY,sun,int(7*k))
    pg.draw.polygon(s,(19,11,38),[polar(x,y,a+pi/2,7*k),shadow,polar(x,y,a-pi/2,7*k)])
    pg.draw.line(s,COLOR,center,shadow,2)
    pg.draw.polygon(s,BRASS,[(x-7*k,y),(x,y-32*k),(x+7*k,y)])
    pg.draw.line(s,DAY,(x-7*k,y),(x,y-32*k),2)
    glint(s,x,y,11*k)
    if p>.1:
        sweep(s,(BRASS,COLOR,DAY),[shadow,((x+shadow[0])/2,171),(x,192)],9*p)
        glint(s,x,192,16*p)


def page(s, x, y, r, a):
    if r < 1:
        return
    pts = [polar(x, y, a+angle, r) for angle in (.93, pi-.93, pi+.93, tau-.93)]
    pg.draw.polygon(s, DAY, pts)
    pg.draw.lines(s, BRASS, True, pts, 1)
    pg.draw.line(s, BRASS, polar(x,y,a,.33*r), polar(x,y,a,-.33*r))


def codex(s,x,t,k,p):
    if not 0 < t < 1.06:
        return
    # A stack of pages unfolds from the spine. Loose leaves lift after the strike.
    k *= min(1,(1.06-t)/.27)
    opening = min(1,t/.42)**2
    h = 132-19*sin(pi*opening)-15*p
    for side in (-1,1):
        for j in range(4):
            w = side*(20+40*opening-3*j)*k
            rise = (41-30*opening+3*j)*k
            edge = [(x+w*q/12, h-rise*q/12-k*10*sin(pi*q/12)) for q in range(13)]
            bottom = [(a,b+49*k) for a,b in edge]
            pg.draw.polygon(s, (NIGHT,COLOR,BRASS,DAY)[j], edge+bottom[::-1])
            pg.draw.lines(s, COLOR if j==0 else BRASS, False, edge+bottom[::-1], 2)
        for row in range(6):
            a,b = edge[2]
            c,e = edge[9-row%3]
            pg.draw.line(s,BRASS,(a,b+(9+6*row)*k),(c,e+(11+6*row)*k),2)
    pg.draw.line(s, COLOR, (x,h),(x,h+49*k),4)
    glint(s,x,h+25*k,14*k,t*pi)
    if t>.32:
        for j in range(13):
            u=min(1.,(t-.32)/(.36+.09*(j%4)))
            page(s,x+(-1)**j*(21+j*8)*u,h-66*sin(u*pi)+39*u,12*(1-u)*k,j+u*4)
    if p>.05:
        glint(s,x,192,22*p,t*pi)


def seal(s,x,y,n,t,k,p):
    if k < .01:
        return
    if n in CAMPAIGN_SLOTS:
        _campaign_seal(s,x,y,n,t,k,p)
    elif n == 34:
        codex(s,x,t,k,p)
    elif n == 28:
        sundial(s,x,t,k,p)
    elif n == 1:
        for j in range(3):
            a=x-18*j
            pg.draw.ellipse(s,COLOR,(a-5,176-17*k,10,34*k),2)
            glint(s,a,176-17*k,6*k)
    elif n == 3:
        for j in range(3):
            a=(j-1)*.59
            tip=polar(x,192,-pi/2+a,68*k)
            glint(s,*tip,12*k,a)
            sweep(s,(BRASS,COLOR,DAY),[tip,polar(x,192,-pi/2+a,47*k),(x,192)],5*k)
    elif n == 6:
        for j in range(8):
            a=t+j*tau/8
            b,h=x+57*k*cos(a),185+12*k*sin(a)
            glint(s,b,h-20*k,9*k,a)
            pg.draw.line(s,COLOR,(b,h-20*k),(b,h),2)
    elif n == 10:
        stars = [(-85,-18),(-53,-33),(-21,-22),(3,7),(10,44),(56,41),(70,-2)]
        pts = [(x+a*k, 96+b*k+6*sin(4*t)) for a,b in stars]
        pg.draw.lines(s,BRASS,False,pts+[pts[3]],4)
        pg.draw.lines(s,DAY,False,pts+[pts[3]],1)
        for j,b in enumerate(pts):
            glint(s,*b,k*(14+5*sin(11*t-j)),t*.5)
        if p>.04:
            a=pts[int(t*3)%7]
            sweep(s,(BRASS,COLOR,DAY),[a,((a[0]+x)/2,159),(x,192)],9*p)
    elif n == 14:
        for j,c in enumerate(SPECTRUM):
            tip=(x+(j-3)*(28-15*p)*k,189-3*(j-3)**2)
            sweep(s,(c,c,DAY),[(x,99),((x+tip[0])/2,148),tip],6*k)
            glint(s,*tip,8*k,t,c)
        top=(x,55)
        for side in (-1,1):
            pg.draw.polygon(s,BRASS if side<0 else COLOR,[top,(x+side*32*k,103),(x,124)])
            pg.draw.lines(s,DAY,False,[top,(x+side*32*k,103),(x,124)],2)
        glint(s,x,101,19*k,t)
    elif n == 20:
        for j in range(9):
            a=pi+j*pi/8
            b=polar(x,177,a,43*k)
            quill(s,*b,a-.47,31*k)
    elif n == 27:
        for j in range(8):
            a=j*pi/4+t*3
            b=polar(x,130,a,49*k)
            c=polar(x,130,a+.58,68*k)
            e=polar(x,130,a+pi/4,49*k)
            sweep(s,(BRASS,COLOR,DAY),[b,c,e],8*k)
            glint(s,*b,9*k,a)


def impact(s,x,d,t,w,n,reduced):
    if n in CAMPAIGN_SLOTS:
        _campaign_impact(s,x,d,t,w,n,reduced)
        return
    if n == 34:
        for j in range(4 if reduced else 11):
            u=min(1,t/(.31+.076*(j%4)))
            page(s,x+d*(-1)**j*(11+71*u),188-(26+5*j)*sin(pi*u),8*(1-u),t*5+j)
        return
    # Light floats upward or splits through a lens. Stars wink out independently.
    count=(4 if reduced else 8)+2*w
    for j in range(count):
        v=t/(.27+.051*((j*5+n)%8))
        if v>=1:
            continue
        h=1-(1-v)**3
        if n in (3,4,10,13,17,21,24,28,30):
            dx=(j-count/2)*7*(.34+h)
            dy=(j%3+1)*17*h+10
        elif n in (5,9,14,15,23,33):
            a=pi*(.03+.94*j/(count-1))
            dx,dy=cos(a)*(19+56*h),sin(a)*(8+56*h)
        elif n in (1,7,12,20,26,27):
            dx,dy=(11+68*h)*(1-j%3*.23),6+j*3+sin(j*2)*h*14
        else:
            dx,dy=cos(n+j*2+v*3)*(17+40*h),8+((j*19)%65)*h
        ink=SPECTRUM[j%7] if n in (9,14,33) else COLOR
        glint(s,x+d*dx,192-dy,(5+j%6+w)*(1-v),j+t*3,ink)
    if not reduced and t<.1:
        glint(s,x,185,(15+5*w)*(1-t/.1),n*.4)
