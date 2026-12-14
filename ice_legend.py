"""Ngự Giá Băng Hà. A crowned ice effigy races past, then shatters."""
from math import sin, pi
import pygame as pg
from ice_fx import crystal, frost, BLUE, WHITE, COLOR
from fx_brush import flecks

INK = (22, 29, 88)
GLASS = (150, 250, 255)
INDIGO = (78, 77, 185)


def charge(s,x,y,d,u,n):
    for i in range(3):
        crystal(s,x+d*(i-1)*10,y-9*u*(2-i%2),5+11*u,-pi/2+d*(i-1)*.4)


def travel(s,origin,x,d,u,n,i,w):
    for j in range(7):
        v=(u+j*.14)%1
        a=x-d*(54*(1-u)+v*49)
        crystal(s,a,194-24*sin(v*pi),6-4*v,d*(v*6+j))


def seal(s,x,y,n,t,k,p):
    age=t-.83
    if age>0:
        for j in range(29):
            a=j*2.4+age*7
            cx=x+22+(j%7-3)*(10+49*age)+82*age
            cy=182-15*(j%6)-(83+j*7%114)*age+492*age**2
            if cy<204:
                crystal(s,cx,cy,(8+j%11)*max(0,1-age*2),a)
    if age>=.15 or k<.02:
        return
    # The skate passes the three strike markers at 225 px/s.
    tip=x+225*(min(.83,t)-.59)
    size=k*min(1,1-age/.15)
    floor=195+3*p-9*abs(sin((t-.35)*pi/.24))
    def pt(a,b):
        return tip+(a-44)*size,floor-b*size
    def facet(col,*points):
        pg.draw.polygon(s,col,[pt(*v) for v in points])
    def rim(col,width,*points):
        pg.draw.lines(s,col,False,[pt(*v) for v in points],width)
    # Windswept mantle and angular throne back.
    for j in range(5):
        h=42+j*9
        facet((INDIGO,BLUE,COLOR,GLASS,WHITE)[j],(-6,56),(-83+4*j,h+10*sin(t*21+j)),(-22,h-22))
    for i in range(4):
        crystal(s,*pt(-32+6*i,42+i*7),size*(22+i*2),-1.99)
    facet(INK,(-34,27),(-17,67),(4,67),(26,22))
    facet(BLUE,(-33,27),(-18,63),(-9,60),(-4,24))
    facet(COLOR,(-9,60),(3,66),(24,24),(9,37))
    facet(WHITE,(-17,67),(-4,56),(11,69),(-5,64))
    facet(GLASS,(-8,61),(-14,75),(-12,86),(4,87),(9,75),(5,67))
    facet(WHITE,(-4,66),(-1,81),(5,82),(10,74),(6,73),(4,67))
    rim(INK,2,(1,76),(5,77))
    facet(BLUE,(-14,76),(-27,100),(-11,90),(-5,112),(2,90),(14,100),(7,81))
    rim(GLASS,2,(-14,76),(-27,100),(-11,90),(-5,112),(2,90),(14,100),(7,81))
    crystal(s,*pt(-5,88),10*size,pi/2)
    rim(WHITE,3,(-3,56),(13,46),(24,52))
    rim(BLUE,4,(21,24),(30,69))
    frost(s,*pt(30,70),size*13,t*4)
    # Upturned blades, cut-glass carriage and jewelled hub.
    facet(INK,(-57,52),(-13,28),(26,36),(51,53),(33,9),(-32,9))
    facet(BLUE,(-53,48),(-10,25),(46,46),(30,12),(-28,12))
    facet(COLOR,(-45,34),(3,23),(42,38),(27,16),(-12,12))
    rim(WHITE,3,(-57,52),(-13,28),(26,36),(51,53))
    for j in range(-1,2):
        crystal(s,*pt(j*22,23),size*(11-abs(j)*4),pi/2)
    rim(INK,7,(-52,6),(-36,1),(35,1),(51,11),(55,21),(48,24))
    rim(WHITE,3,(-52,6),(-36,1),(35,1),(51,11),(55,21),(48,24))


def impact(s,x,d,t,w,n,reduced):
    for px,py,j,f in flecks(x,d,t,w,n,reduced):
        crystal(s,px,py,(4+j%7)*f,j+t*d*8)
    if t<.26:
        frost(s,x,190,(14+17*w)*(1-t/.26),t*d*4)
