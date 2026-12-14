"""Pixel fire animation. The game clock determines the phase, even during replay."""
from functools import lru_cache
from math import sin, cos, pi
from pathlib import Path
import pygame as pg

ART = Path(__file__).resolve().parent / 'assets/vfx/elemental'


@lru_cache(maxsize=6)
def sheet(kind):
    return pg.image.load(str(ART / f'pyre_{kind}.png'))


@lru_cache(maxsize=384)
def tile(kind, frame, w, h, angle, mirror):
    cell = sheet(kind).subsurface((frame%6*128, frame//6*128, 128, 128))
    image = pg.transform.scale(cell, (w,h))
    if mirror:
        image = pg.transform.flip(image, True, False)
    return pg.transform.rotate(image, angle) if angle else image


def fire(s, kind, x, y, w, h, t, angle=0, mirror=False):
    if min(w,h) < 3:
        return
    img = tile(kind, int(t*30)%24, round(w), round(h), round(angle/4)*4, mirror)
    s.blit(img, img.get_rect(center=(round(x),round(y))))


def flare(s, x, y, width, height, t, lean=0):
    fire(s,'flame',x+height*sin(lean*pi/180)*.43,y-height*.43,
         width,height,t,-lean,lean<0)


def burst(s,x,d,w,u,kind,reduced):
    # Compress at impact, billow out, then lift apart. Keep a dark gap in the middle.
    if u >= .43:
        return
    p=u/.43
    f=1-p
    push=1-f**4
    span=1.38 if kind in ('wing','rift','skip','hook','talon') else .72 if kind in ('coil','vent','hammer') else 1
    power=(.68 if reduced else 1)*(1+.21*w)
    r=(41+29*push)*power
    if p<.6:
        core=r*(1-(p/.6)**2)*(.78 if kind in ("dart","talon","rain") else 1)
        fire(s,'nova',x+d*push*10,180-16*push,core*1.75,core*1.6,u*1.9)
    for side in (-1,1):
        reach=side*r*span*(.22+.6*push)*(1 if side==d else .78)
        size=r*f**.8*(.68+.32*push)
        if kind in ('wing','rift','hook','skip'):
            fire(s,'wave',x+reach,181-push*14,size*1.3,size*1.36,u+.17*side,side*-14,side<0)
        elif kind in ('vent','coil','hammer','root'):
            flare(s,x+reach,199,size*.91,size*1.71,u+.14*side,side*21)
        elif kind in ('orbit','sun','shell','cage'):
            fire(s,'vortex',x+reach*.6,180-push*22,size*1.74,size*1.64,u+.14*side,side*34,side<0)
        elif side==d or kind=='talon':
            fire(s,'comet',x+reach,175-push*12,size*1.98,size*.82,u+.21*side,side*32,side<0)
        for i in range(3):
            a=push*(.36+.33*i)
            h=(.65+.31*sin(7*i+side))*r*4*p*f
            fire(s,'comet',x+reach*(.65+a),182-h-17*a,size*.52,size*.29,
                 u+i*.17,side*(60-20*i-40*p),side<0)


def control(c,v):
    s,x,t,k,p=c.s,c.x,c.t,c.k,c.p
    if v==9:
        for j in range(4):
            r=(114-15*j)*k
            fire(s,'vortex',x+13*sin(8*t-j),182-30*k*j,r,r*.66,t-.12*j,18*sin(t*6+j))
    elif v==10:
        for d in (-1,1):
            fire(s,'wave',x+d*(61-27*p),148,92*k,129*k,t+d*.13,0,d>0)
        fire(s,'sun',x,91-24*c.tail,56*k,56*k,t)
    elif v==11:
        fire(s,'wave',c.run-30,151,129*k,(98+33*p)*k,t)
        fire(s,'vortex',c.run-6,170,74*k,68*k,-t)
    elif v==12:
        for i,(age,a) in enumerate(c.hits):
            if age>.06:continue
            u=max(0,1+age/.38)**2
            b=x+(i-1)*66
            y=89+abs(i-1)*20
            fire(s,'sun',b+(a-b)*u+24*sin(u*pi)*(-1)**i,y+(186-y)*u,55*k,55*k,t+i*.2)
    elif v==13:
        for i,(age,a) in enumerate(c.hits):
            if age>.13:continue
            d=(-1)**i
            for j in range(12):
                u=min(1,max(0,1+age/.46))*j/11
                fire(s,'vortex',a+d*(1-u)*102,93+98*u-30*sin(u*pi),34*k,(14 if j%2 else 29)*k,t+.09*j,-d*49)
    elif v==14:
        for d in (-1,1):
            flare(s,200+91*d,198,91*k,141*k,t+d*.11,-11*d)
        for i,a,u in c.paths(.33):
            for d in ((-1,1) if i==2 else ((-1)**(i+1),)):
                fire(s,'comet',a*u+(200+91*d)*(1-u),128+58*u*u,70,36,t,32*d,d>0)
    elif v==15:
        r=(102+31*p)*k
        fire(s,'vortex',x,113,r*1.48,r*1.48,-t)
        fire(s,'sun',x,113,r,r,t)
        for _,a,u in c.paths(.25):fire(s,'comet',a,113+72*u*u,67,40,t,-90)
    elif v==16:
        for _,a,u in c.paths(.5):
            for d in (-1,1):
                for j in range(3):
                    fire(s,'comet',a+d*(63+12*j-55*u**3),124+j*16+54*u**3,83*u,23*u,t+j*.1,(-55+17*j)*-d,d>0)
    else:
        for i,(age,a) in enumerate(c.hits):
            if age>.12:continue
            u=min(1,max(0,1+age/.34))**2
            b=a+(i-1)*33*(1-u)
            y=100+abs(i-1)*18
            fire(s,'comet',b,y+(176-y)*u,98*k,59*k,t+i*.19,-90-17*(i-1))
            fire(s,'vortex',b,y+(176-y)*u+10,65*k,42*k,t+i*.19)
