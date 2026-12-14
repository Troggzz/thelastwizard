"""Four original slot-28 silhouettes in local, right-facing room coordinates."""
from math import cos, sin, pi, tau
import pygame as pg
import ice_fx
import storm_fx
from fire_art import fire
from fx_brush import sweep


WHITE = (255, 252, 224)
GOLD = (255, 193, 55)
GLOW = (255, 85, 27)
RED = (138, 26, 43)
OCEAN = ((11, 53, 128), (14, 129, 217), (38, 229, 246), WHITE)
VIOLET = ((74, 36, 139), (161, 78, 242), (250, 149, 255), WHITE)


def _lantern(s,x,t,k,p):
    b=113+7*sin(12*t)+10*p
    r=(38+8*p)*k
    for j in range(22):
        u=(j/22-t*1.8)%1
        a=t*6+j*2.4+u
        px=x+(30+79*u)*cos(a)*k
        py=b+(16+51*u)*sin(a)*k
        pg.draw.line(s,GOLD if j%2 else GLOW,(px,py),(px+6*sin(a),py-3*cos(a)),2)
    for side in (-1,1):
        for j,beat in enumerate((.42,.74)):
            u=(t-beat+.13)/.48
            if not 0<u<1:
                continue
            pts=[]
            for q in range(25):
                f=q/24
                a=f*(2.4+u*2.5)
                dx=(75+27*j)*sin(a)*min(1,4*u)+9*sin(19*f+side*3*u)*f
                h=(75+7*j)*f**.75
                pts.append((x+side*dx,b+6+(h+12*sin(7*f+u*tau))*k))
            sweep(s,(RED,GLOW,GOLD,WHITE),pts,15*k*(1-u*u))
            for q in (6,12,18,23):
                fire(s,'flame',*pts[q],29*k*(1-u),46*k*(1-u),t+q*.01,side*(q-17)*3)
    def oval(w,h,dy,col,line=0):
        pg.draw.ellipse(s,col,(x-r*w,b+r*(dy-h),2*r*w,2*r*h),line)
    oval(.23,.32,-1.07,GOLD,3)
    for w,col in ((1.12,RED),(1,GLOW),(.76,GOLD),(.48,WHITE)):
        oval(w,.97,0,col)
    for j in range(-3,4):
        pts=[(x+j*.29*r*cos(a),b+r*sin(a)) for a in (i*.1 for i in range(-12,13))]
        pg.draw.lines(s,RED,False,pts,2)
    for sign in (-1,1):
        oval(.71,.16,sign*.92,RED)
        oval(.61,.07,sign*.95,GOLD)
    for j in range(-2,3):
        a=x+j*r*.13
        pg.draw.line(s,RED if j%2 else GOLD,(a,b+r),(a+6*sin(18*t),b+1.44*r),3)
    fire(s,'flame',x,b,49*k,63*k,t)


def _harp(s,x,t,k,p):
    def pos(a,b):
        return x+a*k,183+b*k
    # The neck forms an S curve with a crowned scroll and a tapered soundboard.
    neck=[pos(j*5-51,-106-12*cos(.27*j)+11*sin(j*.13)) for j in range(22)]
    active=min(3,max(0,round((t-.26)/.14)))
    for j in range(9):
        a,b=neck[j*2+2]
        base=pos(j*10-41,-10-6*j)
        amp=sin(80*t+j)*p*(5 if abs(j-2*active)<2 else 1.7)
        pts=[(a+amp*sin(i*pi/6),b+(base[1]-b)*i/12) for i in range(13)]
        pg.draw.lines(s,WHITE if j%2 else ice_fx.COLOR,False,pts,2)
    frame=[pos(-46,-7),pos(-55,-54),pos(-51,-118)]+neck+[pos(49,-71),pos(-23,-7),pos(-46,-7)]
    for color,width in [((24,42,110),16),(ice_fx.BLUE,12),(ice_fx.COLOR,7),(WHITE,2)]:
        pg.draw.lines(s,color,False,frame,max(1,round(k*width)))
    for j in range(4):
        a,b=neck[j*6]
        ice_fx.crystal(s,a,b,14*k,1.31+j*.17)
        age=t-(.26+.14*j)
        if -.12<age<.25:
            u=(age+.12)/.12
            if u<=1:
                ice_fx.crystal(s,x+(a-x)*(1-u),b+(192-b)*u**2,18*k,pi/2)
            else:
                for sign in (-1,1):
                    ice_fx.crystal(s,x+sign*44*age/.25,191-48*sin(age*pi/.25),10*k,sign*age*18)
    ice_fx.frost(s,*pos(-49,-112),23*k,t*2)
    ice_fx.crystal(s,*pos(-37,-3),29*k,0)


def _jelly(s,x,t,k,p):
    b=105+11*sin(15*t)+7*p
    r=(48+11*p)*k
    for j in range(-4,5):
        pts=[]
        for q in range(23):
            f=q/22
            spread=j*r*.2*(1+f*(.55-p))
            sway=(10+f*7)*k*sin(7*f+j*.8-t*16)
            pts.append((x+spread+sway,b+k*f*(69+14*cos(j*3+t*7))))
        sweep(s,VIOLET,pts,(4 if j%2 else 8)*k)
        pg.draw.circle(s,GOLD,pts[-1],max(1,round(3*k)))
        if p>.27 and j in (-3,0,3):
            storm_fx.bolt(s,pts[7],(x+j*4,192),j+int(31*t),2)
    for scale,col in ((1,VIOLET[0]),(.91,VIOLET[1]),(.76,VIOLET[2])):
        dome=[(x+r*scale*cos(j*pi/32),b-r*scale*sin(j*pi/32)*(.89-.18*p)) for j in range(33)]
        pg.draw.polygon(s,col,dome)
        pg.draw.lines(s,WHITE,False,dome,2)
    for j in range(-4,5):
        px=x+j*.21*r
        pg.draw.circle(s,VIOLET[0],(px,b),round(.14*r))
        pg.draw.circle(s,VIOLET[2],(px,b),round(.10*r))
    for j in range(-2,3):
        a=x+j*r*.26
        pg.draw.circle(s,WHITE,(a,b-r*(.58-.07*j*j)),round(3*k))
    pg.draw.ellipse(s,VIOLET[0],(x-.53*r,b-.32*r,1.06*r,.37*r))
    for side in (-1,1):
        pg.draw.circle(s,GOLD,(x+side*.25*r,b-.14*r),round(5*k))


def _fish(s,x,y,side,a,r):
    def pt(u,v):
        return x+side*r*(u*cos(a)-v*sin(a)),y+r*(u*sin(a)+v*cos(a))
    for c,coords in ((GLOW,[(-.6,0),(-1.5,-.53),(-1.3,.08),(-1.5,.55)]),
                     (GOLD,[(-1,0),(-.36,-.49),(.31,-.44),(1,0),(.21,.5),(-.42,.35)]),
                     (WHITE,[(-.3,-.42),(.23,-.41),(-.01,.4),(-.4,.32)]),
                     (GLOW,[(-.36,-.37),(-.5,-.79),(.42,-.36)])):
        pg.draw.polygon(s,c,[pt(*v) for v in coords])
    pg.draw.circle(s,OCEAN[0],pt(.57,-.06),max(1,round(r*.11)))


def _bottle(s,x,t,k,p):
    a=t-.48
    if a<.07:
        y=141-34*sin(min(1,t/.48)*pi)
        tilt=.27*sin(14*t)
        def pt(u,v):
            return x+k*(u*cos(tilt)-v*sin(tilt)),y+k*(u*sin(tilt)+v*cos(tilt))
        shape=[(-14,-68),(14,-68),(14,-37),(36,-23),(43,4),(33,37),(17,46),
               (-17,46),(-33,37),(-43,4),(-36,-23),(-14,-37)]
        shell=[pt(*v) for v in shape]
        pg.draw.polygon(s,OCEAN[0],shell)
        pg.draw.polygon(s,OCEAN[1],[pt(-41,2),pt(-18,-11),pt(17,3),pt(39,-6)]+shell[4:10])
        for i in range(3):
            pts=[pt(j,19-i*11+6*sin(j*.11+t*17+i)) for j in range(-33,34,3)]
            sweep(s,OCEAN,pts,5*k)
        pg.draw.lines(s,OCEAN[2],True,shell,5)
        pg.draw.lines(s,WHITE,False,shell[7:],2)
        pg.draw.polygon(s,GOLD,[pt(-11,-81),pt(11,-81),pt(9,-69),pt(-9,-69)])
        pg.draw.line(s,WHITE,pt(-18,-63),pt(18,-63),5)
        _fish(s,*pt(14*sin(t*12),10),1,tilt,16*k)
    if a<-.08:
        return
    u=min(1,(a+.08)/.53)
    wave=k*min(1,5*u)*(1-.67*u*u)
    for side in (-1,1):
        for j in range(3):
            pts=[]
            for q in range(33):
                f=q/32
                angle=f*4.63
                px=side*wave*((44+21*j)*f+26*sin(angle))
                py=193-wave*(106-25*j)*(.5-.5*cos(angle))
                pts.append((x+px,py))
            sweep(s,OCEAN,pts,19*wave)
            for q in range(18,30,2):
                pg.draw.circle(s,WHITE,pts[q],round(4*wave))
        _fish(s,x+side*(16+104*u),166-(78+side*18)*sin(pi*u),side,2*u-1,18*k)
        for i in range(12):
            f=(i*.39)%1
            px=x+side*(14+u*(36+91*f))
            py=187-(63+55*abs(cos(i*3.7)))*sin(pi*u*(.74+i*.044))
            pg.draw.circle(s,OCEAN[2],(px,py),round((2+i%4)*k))
            pg.draw.circle(s,WHITE,(px,py-1),round(k))
        if .0<a<.32:
            for j in range(4):
                px=x+side*(22+(133+j*72)*a)
                py=132+48*sin(j*4)-136*a+952*a*a
                r=11*(1-a/.32)
                a0=a*12+j
                shard=[(px+r*cos(a0+f),py+r*sin(a0+f)) for f in (0,2.42,3.51)]
                pg.draw.polygon(s,OCEAN[2],shard)
                pg.draw.lines(s,WHITE,False,shard)


_ART={'FIRE':_lantern,'ICE':_harp,'STORM':_jelly,'WATER':_bottle}


def draw(surface,school,x,y,t,k,p):
    if k>.02:
        _ART[school](surface,x,t,k,p)
