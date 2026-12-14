"""Hoarfrost dendrites and splintering crystals."""
from math import sin, cos, pi, tau
import pygame as pg
import fx_brush as fx

SCHOOL = 'ICE'
EXTRAS = 'FROST FROSTLANCE PERMAFROST GLACIER_BREAK'.split()
COLOR = (76,214,255)
WHITE = (238,255,255)
BLUE = (38,105,218)


def crystal(s,x,y,r,a):
    if r < 1: return
    def pt(f,g):
        return x+r*(f*cos(a)-g*sin(a)),y+r*(f*sin(a)+g*cos(a))
    p,q,b,c,e,h = (pt(f,g) for f,g in ((1,0),(.26,-.46),(-.8,-.25),(-1,0),(-.4,.46),(.38,.32)))
    pg.draw.polygon(s,(29,62,143),[p,q,b,c,e,h])
    pg.draw.polygon(s,BLUE,[p,q,b,pt(0,0)])
    pg.draw.polygon(s,COLOR,[p,h,e,pt(0,0)])
    pg.draw.polygon(s,WHITE,[p,q,pt(.04,-.13)])
    pg.draw.lines(s,(167,253,255),False,[b,q,p,h,pt(0,0),c])


def frost(s,x,y,r,a):
    if r < 2: return
    for i in range(6):
        angle = a+i*pi/3
        tip = fx.polar(x,y,angle,r)
        pg.draw.line(s,BLUE,(x,y),tip,4)
        pg.draw.line(s,WHITE,(x,y),tip,2)
        for sign in (-1,1):
            for f in (.38,.65):
                b = fx.polar(x,y,angle,r*f)
                pg.draw.line(s,COLOR,b,fx.polar(*b,angle+sign*.87,r*.3),2)
    crystal(s,x,y,r*.35,a)


def charge(s,x,y,d,u,n):
    frost(s,x,y,5+13*u,d*u)


def travel(s,origin,x,d,u,n,i,w):
    v = 1-u
    if n in (3,4,10,13,19,21,24,28):
        for j in range(3 if n!=19 else 1):
            y = 187-(95+18*j)*v**.54
            a = x+d*v*(33*sin(n+j*2+i)-27)
            crystal(s,a,y,11+4*w+j*2,1.4+.3*sin(n+j))
            frost(s,a,y-18,8*v,j+u)
    elif n in (6,7,9,12,14,20,22,26,30,31):
        for j in range(7):
            k = max(0,u-j*.066)
            a = origin+(x-origin)*k
            if abs(origin-x)<12: a=x+(-1)**j*64*(1-k)
            frost(s,a,189-(12+n%5*7)*sin(k*pi),max(0,18-j*2)*u,k*2)
    else:
        for j in range(5):
            k = max(0,u*u-j*.07)
            arc = sin(k*pi)
            a = origin+(x-origin)*k+d*arc*(n%4*11-16)
            crystal(s,a,184-arc*(22+n%7*10+j*4),15-j*2,pi*(1-d)/2+arc*n*.12)


def seal(s,x,y,n,t,k,p):
    if n==1:
        frost(s,x,y,24*k,t*6)
        for i in range(4): crystal(s,x-i*14,y+9*sin(t*18+i),15-i*2,-.18)
    elif n==3:
        for i in range(3):
            a=i*tau/3+t*3
            frost(s,*fx.polar(x,y-16,a,32*k),17*k,a)
    elif n==6:
        for j in range(9):
            a=pi+pi*j/8
            crystal(s,*fx.polar(x,194,a,32*k),k*(16+9*(j%2)),a)
    elif n==10:
        for j in range(12):
            u=(j/12+t*.86)%1
            frost(s,x+(81-60*u)*cos(11*u+j*pi),56+130*u,k*(9+14*u),j+t*4)
    elif n==14:
        for i in range(11):
            a=pi*i/10
            b=x+83*k*cos(a)
            h=193-91*k*sin(a)
            crystal(s,b,h,23*k,a+.9)
            if i%2: frost(s,b,h,19*k,t)
    elif n==20:
        for j in range(7):
            a = j*pi/7
            frost(s,x+80*cos(a),188-64*k*sin(a),k*(8+5*(j%3)),a+t)
    elif n==27:
        for j in range(9):
            a=j*tau/9+t*3
            crystal(s,*fx.polar(x,126,a,55*k),k*(14+p*9),a+.8)
        frost(s,x,126,k*33,-3*t)


def impact(s,x,d,t,w,n,reduced):
    k = max(0,1-t/.68)
    for sign in (-1,1):
        for j in range(5):
            r = (8+9*j+w*6)*k
            a = x+sign*r
            frost(s,a,198-(j%2)*5,(7+j)*k,sign*.2)
            if t<.33:
                size=(1-t/.33)**1.4*(11+5*w+9*sin(j*4+n))
                crystal(s,a,198-size*.64,size,-1.57+sign*(.2+j*.2))
    for a,b,j,f in fx.flecks(x,d,t,w,n,reduced):
        crystal(s,a,b,(3+j%6)*f,j+7*t)
    if not reduced and t<.125: frost(s,x,180,(24+w*8)*(1-t/.125),n*.19)
