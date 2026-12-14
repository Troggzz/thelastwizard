"""Máy Phát Sấm. Counterwound Tesla coils discharge on a cardiac rhythm."""
from math import sin, cos, tau
import pygame as pg
from storm_fx import bolt, COLOR, WHITE, GOLD
from fx_brush import polar

INK=(27,13,64)
VIOLET=(92,43,181)
COPPER=(209,87,47)


def charge(s,x,y,d,u,n):
    for side in (-1,1):
        a=side*12*(1-u)
        pg.draw.circle(s,GOLD,(x+a,y),round(4+u*4))
        bolt(s,(x+a,y),(x-a,y-16*u),u*9)


def travel(s,origin,x,d,u,n,i,w):
    if i==0:
        a=origin+(x-origin)*u
        bolt(s,(a,175),(a-d*17,183),u*21)
    if u>.67:
        bolt(s,(x,107),(x,107+81*(u-.67)/.33),int(24*u),2)


def _coil(s,x,h,t,side,p):
    def oval(col,cy,rx,ry):
        pg.draw.ellipse(s,col,(x-rx,cy-ry,rx*2,ry*2))
    for j in range(4):
        oval((INK,VIOLET,COLOR,INK)[j],196-j*3,27-j*2,7)
    top=188-h
    pg.draw.rect(s,INK,(x-11,top,22,h))
    for j in range(9):
        v=(j+t*side*10)%9
        y=188-h*(v/9)
        r=14+3*sin(v*.7+t*13)
        oval(INK,y,r+2,6)
        oval(COPPER,y,r,4)
        pg.draw.arc(s,GOLD,(x-r,y-4,2*r,8),3.2,5.9,2)
        a=side*(t*21+v*.5)
        if sin(a)>0:
            pg.draw.circle(s,WHITE,(x+cos(a)*r,y+sin(a)*4),3)
    for j,col in enumerate((INK,VIOLET,COLOR,WHITE)):
        oval(col,top-3*j,27-3*j,15-3*j)
    oval(INK,top-8,9,3)
    for j in range(3):
        a=t*11*side+j*tau/3
        bolt(s,(x,top-8),polar(x,top-8,a,18+p*19),j+int(t*29))
    return x,top-8


def seal(s,x,y,n,t,k,p):
    if k<.05:
        return
    tips=[]
    for side in (-1,1):
        a=x+side*(69+9*p+15*(1-k))
        h=k*(76-12*p+sin(9*t)*side*14)
        tips.append(_coil(s,a,h,t,side,p))
    # A moving spike races along a waveform between the two terminals.
    shift=18*sin(14*t)*(1-p)
    nodes=[tips[0]]+[(x+shift+dx,108+dy*k*(1+.35*p)) for dx,dy in
                     ((-39,0),(-29,-9),(-20,1),(-9,13),(0,-42),(10,26),(17,0),(26,-7),(37,0))]+[tips[1]]
    for col,width in ((INK,11),(VIOLET,8),(COLOR,6),(GOLD,4),(WHITE,2)):
        pg.draw.lines(s,col,False,nodes,width)
    if p>.23:
        for j,tip in enumerate(tips):
            bolt(s,tip,(x,192),int(34*t)+j*6,2 if p>.65 else 1)
    if t>.93:
        r=round(100*(t-.93))
        for j in range(6):
            a=t*6+j*tau/6
            bolt(s,polar(x,156,a,r),polar(x,156,a+.31,1.6*r),j)


def impact(s,x,d,t,w,n,reduced):
    if t>.36:
        return
    for j in range(3 if reduced else 6+w):
        a=(j+.4)*3.14/(3 if reduced else 6+w)
        r=(31+14*w)*(1+t)
        start=polar(x,190,-a,r*t/.36)
        end=polar(x,190,-a,r)
        bolt(s,start,end,int(t*33)+j,1)
