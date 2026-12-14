"""Tàu Ma Mắc Cạn. A spectral ship strikes a shoal and breaks at the keel."""
from math import cos, sin, pi
import pygame as pg
from water_fx import DEEP, COLOR, WHITE, FOAM
from fx_brush import flecks, sweep

HULL=(9,29,69)
SHADE=(11,106,146)
GHOST=(83,243,193)


def charge(s,x,y,d,u,n):
    for j in range(6):
        a=(j+u)*pi/3
        pg.draw.circle(s,FOAM,(x+cos(a)*14,y+sin(a)*9-15*u),2+j%3,1)


def travel(s,origin,x,d,u,n,i,w):
    for j in range(9):
        v=(u*2+j*.37)%1
        px=origin+(x-origin)*u-j*6*d
        py=195-24*v*(1-v)-7*sin(j+u*9)
        pg.draw.circle(s,FOAM,(px,py),round(2+3*v))


def _wreck(s,x,y,a,k,t,side):
    def pt(dx,dy):
        return x+k*(dx*cos(a)-dy*sin(a)),y+k*(dy*cos(a)+dx*sin(a))
    def poly(c,*pts):
        pg.draw.polygon(s,c,[pt(*p) for p in pts])
    def line(c,w,*pts):
        pg.draw.lines(s,c,False,[pt(*p) for p in pts],w)
    mast=side*29
    top=-125 if side<0 else -103
    line(HULL,5,(mast,-18),(mast,top))
    line(FOAM,1,(mast-2,-18),(mast-2,top))
    line(GHOST,1,(side*77,-42),(mast,top+13),(side*2,-29))
    poly(GHOST,(mast,top),(mast-25,top+sin(21*t)*7),(mast-18,top+6),(mast-28,top+12),(mast,top+9))
    # The canvas bellies in the wind, leaving torn strips along the lower edge.
    for j in range(2):
        h=top+17+j*34
        dx=mast+6+4*sin(13*t+side+j)
        line(HULL,5,(mast-23,h),(mast+21,h))
        line(FOAM,2,(mast-23,h),(mast+21,h))
        cloth=[(mast-19,h),(mast+17,h),(dx+20,h+16),(dx+15,h+31),
               (dx+9,h+27),(dx+5,h+34),(dx+4,h+21),(dx,h+28),(dx-21,h+32),(dx-16,h+16)]
        poly(SHADE,*cloth)
        poly(GHOST,*cloth[:3],(dx+15,h+22),(dx-15,h+25),(dx-12,h+15))
        line(WHITE,2,*cloth[:4])
        if j==0:
            pg.draw.circle(s,HULL,pt(dx,h+13),round(9*k))
            for b in (-3,3):
                pg.draw.circle(s,WHITE,pt(dx+b,h+11),round(2*k))
                line(HULL,2,(dx+b,h+18),(dx+b,h+24))
    rail=[(0,-32),(side*47,-36),(side*56,-46),(side*84,-51),
          (side*66,-18),(side*40,-3),(0,0),(side*9,-11),(0,-17),(side*6,-24)]
    poly(HULL,*rail)
    line(GHOST,3,*rail[:7])
    line(COLOR,3,(side*6,-11),(side*39,-15),(side*64,-24))
    for j in range(4):
        pg.draw.circle(s,FOAM,pt(side*(14+j*13),-24-j),round(3*k))
    if side>0:
        line(WHITE,3,(59,-37),(96,-60))


def seal(s,x,y,n,t,k,p):
    if k<.03:
        return
    # The stern grounds first. The bow pitches down onto the second mark.
    roll=min(1,max(0,(t-.62)/.25))
    split=max(0,t-.87)
    drift=123*max(0,1-t/.62)**2
    bottom=197-44*sin(min(1,t/.62)*pi)+split*134
    for j in range(2):
        for side in (-1,1):
            if j:
                a=-.21+.43*roll+side*split*2.2
                _wreck(s,x-drift+side*split*93,bottom,a,k,t,side)
            pts=[]
            for i in range(21):
                u=i/20
                a=(u-.38)*4.9
                r=(1-.76*u)*(41+31*p)*(1-j*.56)*k
                cx=x-drift+side*(80+split*120-j*19)
                pts.append((cx+side*r*cos(a),188-r*(1+sin(a))+j*6))
            sweep(s,(DEEP,COLOR,FOAM,WHITE),pts,(16-j*7)*k)
    for side in (-1,1):
        for i in range(31):
            a=x-drift+side*(i*k*4+split*102)
            b=194+4*sin(i*.52+t*18)
            pg.draw.circle(s,DEEP,(a,b),8)
            pg.draw.circle(s,COLOR,(a,b-2),6)
            pg.draw.circle(s,WHITE,(a,b-6),2+i%3)


def impact(s,x,d,t,w,n,reduced):
    for px,py,j,f in flecks(x,d,t,w,n,reduced):
        if j%4:
            pg.draw.circle(s,FOAM if j%2 else WHITE,(px,py),round((4+j%4)*f),1 if j%3 else 0)
        else:
            a=t*d*14+j
            pg.draw.line(s,HULL,(px,py),(px+cos(a)*17*f,py+sin(a)*17*f),4)
            pg.draw.line(s,GHOST,(px,py),(px+cos(a)*16*f,py+sin(a)*16*f),2)
