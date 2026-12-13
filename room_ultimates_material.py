"""Directional material strokes used by the nine room finishers."""
from math import hypot, sin, cos, pi


def stream(a, source, target, width, seed=0):
    """Connect two points with a shaped stroke. Both ends remain on the spell path."""
    x, y = source
    dx, dy = target[0]-x, target[1]-y
    length = hypot(dx,dy)
    if length < 2 or width < .7:
        return
    w = min(width,length*.52)
    nx, ny = -dy*w/length, dx*w/length
    def p(u,v=0):
        return (x+dx*u+nx*v,y+dy*u+ny*v)
    t = a.t + seed*.371
    if a.school == 'STORM':
        phase = int(23*t)
        path = [p(j/10, (.3+sin(phase+j*17))*(-1)**j*sin(pi*j/10)) for j in range(11)]
        for j in (3,6):
            a.line(a.c,w*.19,path[j],p((j+2)/10,(-1)**j*1.6),
                   p((j+2)/10,(-1)**j*1.1),p((j+4)/10,(-1)**j*2.1))
        for color,size in ((a.dark,1.2),(a.c,.76),((255,225,86),.39),(a.white,.18)):
            a.line(color,w*size,*path)
    elif a.school == 'FIRE':
        for j in range(7):
            u=(j+1)/7
            side=(-1)**j*(.95+.5*sin(21*t+j*5))
            a.poly((170,39,32),p(u-.25),p(u-.36,side*1.45),p(u-.09,side),p(u))
            a.poly(a.c,p(u-.22),p(u-.24,side*1.2),p(u))
        a.poly(a.c,p(0,-.37),p(.69,-.94),p(1),p(.77,.89),p(0,.36))
        a.poly((255,199,50),p(0),p(.7,-.53),p(1),p(.64,.42))
        a.poly(a.white,p(.18),p(.73,-.2),p(1),p(.74,.16))
    elif a.school == 'ICE':
        for j in (-1,1,0):
            tip=p(1-.27*abs(j),1.3*j)
            left,right=p(.21,.48*j-.51),p(.21,.48*j+.51)
            a.poly((32,64,144),p(0),left,tip,right)
            a.poly(a.c,p(0),left,tip,p(.39,.44*j))
            a.poly(a.white,left,p(.29,.37*j),tip)
            a.line(a.light,1,right,tip)
    elif a.school == 'WATER':
        for side in (-1,1):
            def point(u):
                return p(u,side*1.25*sin(u*pi)*sin(u*6+6*t))
            path=[point(i/20) for i in range(21)]
            for color,size in ((a.dark,1.44),(a.c,1.17),(a.light,.4)):
                a.line(color,w*size,*path)
            for j in range(4):
                u=(j/4+t*1.35)%1
                a.disc(a.white,*p(u,side*(1.25+.38*sin(11*u))),w*.16,1)
    elif a.school == 'WIND':
        for j in (-1,0,1):
            bend=j*1.7+sin(8*t)*.95
            path=[p(i/16,bend*sin(pi*i/16)) for i in range(17)]
            edge=[p(i/16,(bend+.52)*sin(pi*i/16)) for i in range(16,-1,-1)]
            a.poly(a.c,*path,*edge)
            a.line(a.white,1,*path)
            u = (j/3+t*1.7)%1
            v = bend*sin(u*pi)
            a.poly(a.light,p(u,v),p(u-.12,v+.94),p(u-.05,v+.15))
    elif a.school == 'EARTH':
        for j in range(4):
            u = j*.25
            h = (1 if j%2 else .83)*(.9+.11*sin(j*7+t*3))
            a.poly(a.ink,p(u,-h),p(u+.17,-h*1.12),p(u+.24,-h*.62),
                   p(u+.24,h),p(u+.05,h),p(u,h*.74))
            a.poly((151,81,52),p(u+.02,-h*.9),p(u+.21,-h*.86),p(u+.22,h*.86),p(u+.03,h*.8))
            a.poly(a.c,p(u,-h),p(u+.17,-h*1.12),p(u+.24,-h*.62),p(u+.03,-h*.33))
            a.line(a.light,1,p(u+.03,-h*.33),p(u+.13,.05),p(u+.1,.35))
    elif a.school == 'LIGHT':
        a.poly(a.c,p(0),p(.22,-.79),p(1),p(.22,.79))
        a.poly(a.white,p(0),p(.22,-.42),p(1),p(.22,.42))
        for sign in (-1,1):
            a.line(a.light,1,p(.05,sign*.35),p(.22,sign*1.31),p(.94,sign*.11))
            a.line(a.c,2,p(.15,sign*1.55),p(.22,sign*1.8),p(.29,sign*1.55))
        a.line(a.white,2,p(.22,-1.9),p(.22,1.9))
    else:
        path=[p(i/20,1.27*sin(i*.34+t*8)*sin(i*pi/20)) for i in range(21)]
        for color,size in ((a.c,1.5),(a.dark,1.18),(a.ink,.76)):
            a.line(color,w*size,*path)
        for j in range(3,20,4):
            side=(-1)**(j//4)
            a.poly(a.dark,path[j-2],p((j-2)/20,side*1.83),path[j+1])
            a.line((255,95,174),1,p((j-2)/20,side*1.83),path[j+1])


def bend(school, u, side=1):
    """Lateral trajectory of the tip, in pixels. Always zero at contact."""
    if school == 'EARTH':
        return 0
    if school == 'STORM':
        return 16*sin(pi*u)*sin(5*pi*u)*side
    if school == 'WIND':
        return 48*sin(2*pi*u)*side
    if school == 'WATER':
        return -47*sin(pi*u)*side
    if school == 'FIRE':
        return 32*(1-u)*side
    if school == 'ICE':
        return 23*(1-u)*side
    if school == 'LIGHT':
        return 9*sin(pi*u)*side
    return 53*sin(pi*u)*cos(2*pi*u)*side
