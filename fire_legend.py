"""Kim Long Giáng Thế. Articulated spine, scales, crown, claws and mane."""
from math import sin, cos, pi, hypot
import pygame as pg
from fire_dragon_detail import phase, pose
from fire_art import fire
from fx_brush import flecks

COLOR = (255, 175, 45)
SUN = (255, 239, 142)
AMBER = (194, 90, 11)
BRONZE = (96, 37, 14)


def charge(s,x,y,d,u,n):
    for side in (-1,1):
        a=side*(1-u)*24
        fire(s,'flame',x+d*a,y-6,18,25,u,side*26)
    pg.draw.circle(s,SUN,(x,y),round(7*u))


def travel(s,origin,x,d,u,n,i,w):
    if not i:
        for j in range(4):
            v=max(0,u-j*.05)
            a=origin+(x-origin)*min(1,v*1.65)
            fire(s,'nova',a,190-19*sin(v*pi),21-j*4,18-j*4,v)


def _spine(x,t):
    rise=phase(t,.03,.42)
    turn=phase(t,.42,.71)
    dive=phase(t,.69,.94)
    leave=phase(t,1.,1.51)
    bones=[]
    # The head breathes from the right bank of the coil, then circles back.
    # Fold the neck sideways below the training HUD while preserving the two bends.
    for i,(a,b,c,h) in enumerate(((9,88,0,173),(-12,101,0,147),(-56,112,-29,100),
            (-37,135,-60,79),(42,123,-31,68),(63,145,43,71),
            (17,164,61,91),(-15,173,54,125),(12,190,27,150),(0,198,47,164))):
        v=phase(t,.68+i*.014,.94+i*.016)
        f=phase(t,.02+i*.011,.4+i*.012)
        osc=sin(i*1.94-t*10)*8*f
        dx=(a+osc)*f+(c-a-osc)*v
        dy=199+(b-199)*f+(h-b)*v
        if i<2:
            dx+=turn*(1-v)*(48 if i==0 else 16)
            dy+=turn*(1-v)*(8 if i==0 else -20)
        bones.append((x+dx+leave*38,dy+leave*(204-dy)))
    pts=[]
    knots=[bones[0],*bones,bones[-1]]
    for i in range(len(bones)-1):
        for j in range(8):
            u=j/8
            weights=(-u*(1-u)**2,2-5*u*u+3*u**3,u+4*u*u-3*u**3,-u*u*(1-u))
            pts.append(tuple(round(sum(w*p[k] for w,p in zip(weights,knots[i:i+4]))/2) for k in (0,1)))
    return pts,105*turn+75*dive,rise,leave


def seal(s,x,y,n,t,k,p):
    if t<.05 or t>=1.5:
        return
    pts,angle,rise,leave=_spine(x,t)
    if rise<.07:
        fire(s,'nova',x,187,46,34,t)
        return
    for j in range(5,70,7):
        px,py=pts[j]
        size=(50-j*.39)*(1-leave)
        fire(s,'flame',px,py-6,size,size,t+j*.014,25*sin(j*.29-t*8))
    # Flame breath tracks a descending spiral to the first impact point.
    for j in range(18):
        u=j/17
        f=1-abs(t-.47-u*.11)/.14
        if f>0:
            px,py=pts[0]
            a=px+(x-px)*u+42*sin(u*pi)
            b=py+(192-py)*u
            r=(39+u*42)*f
            fire(s,'flame',a,b,r,r*1.25,t+j*.02,180)
    if leave>.56:
        return
    for col,add,sh in ((BRONZE,2,0),(AMBER,0,0),(COLOR,-2,-1),(SUN,-6,-2)):
        for j,(a,b) in enumerate(pts):
            r=round((11-8*(j/71)**2+add)*(1-leave)*min(1,rise*4))
            if r>0:
                pg.draw.circle(s,col,(a+sh,b+sh),r)
    if rise>.4:
        for j in range(3,68,2):
            a,b=pts[j]
            dx=pts[j+1][0]-pts[j-1][0]
            dy=pts[j+1][1]-pts[j-1][1]
            h=max(1,hypot(dx,dy))
            dx,dy=dx/h,dy/h
            for i in (-1,0,1):
                off=(i*4+j%4-1)*(1-j/106)
                ax,by=a+off*dy,b-off*dx
                pg.draw.lines(s,AMBER,False,[(ax-2*dy,by+2*dx),(ax+2*dx,by+2*dy),(ax+2*dy,by-2*dx)])
                pg.draw.line(s,(255,248,159),(ax-2*dy,by+2*dx),(ax,by))
        for name,j,r in [('plume',71,-angle*.47),('claws',51,angle*.5+28),
                         ('claws',12,angle*.8),('crown',0,angle)]:
            img=pose(name,round(r/4)*4)
            if name=='crown':
                img=pg.transform.scale(img,(round(img.get_width()*1.27),round(img.get_height()*1.27)))
            s.blit(img,img.get_rect(center=pts[j]))
    if .91<t<1.37:
        size=max(0,1-(t-.94)/.43)
        for side in (-1,1):
            fire(s,'wave',x+side*(80-52*size),175,78*size,82*size,t,0,side<0)


def impact(s,x,d,t,w,n,reduced):
    for a,b,j,f in flecks(x,d,t,w,n,reduced):
        pg.draw.circle(s,SUN if j%2 else COLOR,(a,b),round((1+j%4)*f))
    if t<.42 and not reduced:
        r=(49+w*13)*(1-t/.42)
        fire(s,'nova',x,188,r,r,t)
