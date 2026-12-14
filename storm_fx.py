"""Stepped leaders, branching corona and short-lived residual arcs."""
from math import sin,cos,pi,tau
import pygame as pg
import fx_brush as fx

SCHOOL = 'STORM'
EXTRAS = 'Q DRAGON THUNDERCLAP STORM_CAGE THUNDER_ROOT PLASMA_RIFT'.split()
COLOR = (173,126,255)
GOLD = (255,220,63)
WHITE = (255,255,230)


def bolt(s,a,b,phase,w=1):
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    pts=[a]
    for i in range(1,14):
        u=i/14
        j=sin(i*11+phase)*.087+sin(i*23+phase*4)*.042
        h=u+.043*cos(i*5+phase)
        pts.append((x+dx*h-dy*j,y+dy*h+dx*j))
    pts.append(b)
    for i in (4,8,11):
        a,c=pts[i]
        k=(-1)**i*.22
        pg.draw.lines(s,COLOR,False,[(a,c),(a+k*dy,c-k*dx),(a+k*dy-4,c-k*dx+6),(a+dy*k*1.6+dx*.2,c-dx*k*1.6+dy*.2)],1)
    for col,thick in [((86,37,187),w*3+2),(COLOR,2*w+1),(GOLD,w+1),(WHITE,w)]:
        pg.draw.lines(s,col,False,pts,thick)


def charge(s,x,y,d,u,n):
    for j in range(3):bolt(s,fx.polar(x,y,j*tau/3+u*d,24-16*u),(x,y),int(u*6)+j)


def travel(s,origin,x,d,u,n,i,w):
    phase=int(u*8)+n+i
    if n in (2,4,10,13,16,19,21,22,24,28,30):
        a=x+sin(n+i)*37
        bolt(s,(a,56),(x+24*(1-u)*cos(phase),62+124*u**1.6),phase,2+w)
    elif n in (5,6,11,14,15,17,23,25,26,31):
        for sign in (-1,1):
            a=x+sign*(58+10*sin(n))*(1-u)
            bolt(s,(x+sign*64,110+24*sin(n+u*7)),(a,183),phase+sign,2)
    else:
        h=abs(sin(pi*u*(1+n%4)))*(18+n%6*7)
        a=origin+(x-origin)*u
        bolt(s,(origin,183),(a,184-h),phase,2+w)


def seal(s,x,y,n,t,k,p):
    phase=int(t*19)
    if n==10:
        for i in range(11):
            a,b=x+(i-5)*14*k,76+sin(i*41+t*9)*8
            r=int((23-abs(i-5)*2)*k)
            for j,c in enumerate(((71,38,135),(145,88,227),(58,33,123))):
                pg.draw.circle(s,c,(a,b-3*j),r)
        for i in (-1,0,1):
            bolt(s,(x+i*51*k,78),(x+i*(40-32*p),191),phase+i,4 if not i else 1)
    elif n==14:
        for sign in (-1,1):
            pts=[(x+sign*(56-24*p+31*cos(j*.2))*k,114+41*k*sin(j*.2)) for j in range(-9,20)]
            fx.sweep(s,[(59,29,115),COLOR,GOLD,WHITE],pts,11*k)
            bolt(s,pts[-1],(x,188),phase+sign,2)
            bolt(s,pts[0],(x,99),phase-sign,1)
    elif n in (1,3,6):
        m={1:4,3:3,6:7}[n]
        pts=[(x+(27+4*m)*cos(t*5+j*tau/m)*k,153+34*sin(t*5+j*tau/m)*k) for j in range(m)]
        for j,b in enumerate(pts):
            bolt(s,b,pts[j-1] if n==3 else (x,y),phase+j,1)
            pg.draw.circle(s,WHITE,b,3)
    elif n==20:
        for i in (-1,1): bolt(s,(x-i*89,151+i*17),(x,188),phase+i,2)
    elif n==27:
        for i in range(4):
            a=i*1.57+t*8
            bolt(s,fx.polar(x,132,a,71*k),(x,162),phase+i,2)


def impact(s,x,d,t,w,n,reduced):
    phase=int(t*27)+n
    k=max(0,1-t/.56)
    for sign in (-1,1):
        if k>0:bolt(s,(x,196),(x+sign*(56+w*14)*k,198),phase,1)
        if t<.20 and not reduced:
            bolt(s,(x+sign*(20+17*w)*k,134+15*sin(n+sign)),(x,187),phase+sign,2+w)
    for a,b,j,f in fx.flecks(x,d,t,w,n,reduced):
        pg.draw.lines(s,GOLD if j%2 else WHITE,False,[(a-5*d*f,b-4*f),(a,b),(a-2*d*f,b+f),(a+5*d*f,b+3*f)],1)
