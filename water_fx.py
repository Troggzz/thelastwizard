"""Curling tidal crests, hollow foam and scattered brine droplets."""
from math import sin,cos,pi,tau
import pygame as pg
import fx_brush as fx

SCHOOL = 'WATER'
EXTRAS = 'TIDAL KRAKEN LEVIATHAN VOID_TORRENT STEAM_DRAGON'.split()
COLOR = (42,204,250)
WHITE = (225,255,247)
DEEP = (9,74,148)
FOAM = (153,255,237)


def charge(s,x,y,d,u,n):
    r=8+14*u
    for j in range(3):
        a=j*tau/3-u*4*d
        pg.draw.ellipse(s,(8,77,146),(*fx.polar(x,y,a,r*.77),r*1.5,7))
        pg.draw.arc(s,COLOR,(x-r,y-r*.6,2*r,1.2*r),a,a+1.8,2)
    pg.draw.circle(s,WHITE,(x,y),2+round(u*4))


def travel(s,origin,x,d,u,n,i,w):
    v=max(0.,min(1.,u)); tail=max(0,1-v)
    def ribbon(points,wide=8):
        pg.draw.lines(s,DEEP,False,points,wide+6)
        pg.draw.lines(s,COLOR,False,points,wide+2)
        pg.draw.lines(s,WHITE,False,points,max(1,wide//3))
    if n==1:
        px=origin+(x-origin)*v
        pts=[(px-d*j*8,186+sin(j*.42-v*5)*6) for j in range(12)]
        ribbon(pts,5)
        pg.draw.polygon(s,FOAM,[(px+12*d,185),(px-7*d,176),(px-4*d,195)])
    elif n==2:
        a=v*pi*1.4
        pts=[(x+d*(30*cos(a+j*.27)-25),183+33*sin(a+j*.27)) for j in range(16)]
        ribbon(pts,8)
    elif n==3:
        for side in (-1,0,1):
            px=origin+(x-origin)*max(0,v+side*.12)
            pts=[(px-d*j*4,186+sin(j*.64+side)*8) for j in range(10)]
            ribbon(pts,4)
    elif n==4:
        h=135*(1-v)
        for j in range(3):
            xx=x+d*(j-1)*17
            pg.draw.polygon(s,DEEP,[(xx-11,56),(xx+9,56),(xx+12,190-h),(xx+5,197-h),(xx-6,185-h),(xx-9,166-h*.6)])
            ribbon([(xx-2,57),(xx-2,181-h),(xx+4,190-h)],4)
    elif n in (5,11):
        radius=(23 if n==5 else 55)*v
        count=9 if n==5 else 7
        for j in range(count):
            a=tau*j/count-v*2
            px,py=fx.polar(x,164,a,radius)
            r=5+(j%3)*2
            pg.draw.circle(s,DEEP,(round(px),round(py)),r+2)
            pg.draw.circle(s,COLOR,(round(px),round(py)),r)
            pg.draw.arc(s,WHITE,(px-r,py-r,2*r,2*r),pi,pi*1.8,2)
    elif n==6:
        for side in (-1,1):
            h=90*v
            pts=[(x+side*j*7,193-j*h/11) for j in range(12)]
            ribbon(pts,4)
    elif n==7:
        px=origin+(x-origin)*v
        for j in range(3):
            pts=[(px-d*j*9-d*q*7,195-14*(1-v)*sin(q*pi)) for q in [k/12 for k in range(13)]]
            ribbon(pts,max(2,7-j*2))
    elif n==9:
        h=89*sin(pi*v)
        pts=[(origin+(x-origin)*v+d*j*5,193-h*sin(j*pi/20)) for j in range(21)]
        ribbon(pts,9)
        for j in range(5):pg.draw.circle(s,FOAM,(round(x-d*16+j*7*d),round(192-h+j*3)),2)
    elif n==10:
        for j in range(3):
            pts=[(x+d*(j*9+v*65)*cos(v*8+q*.35),154+(j*9+v*65)*.55*sin(v*8+q*.35)) for q in range(18)]
            ribbon(pts,5)
    elif n==12:
        front=origin+(x-origin)*v
        for side in (-1,1):
            pts=[(front+d*side*3*j,194-41*v*sin(j*pi/24)) for j in range(25)]
            ribbon(pts,7)
    elif n==13:
        for j in range(3):
            a=v*4+j*tau/3
            px,py=fx.polar(x,151,a,20+47*v)
            pg.draw.circle(s,DEEP,(round(px),round(py)),9)
            pg.draw.circle(s,COLOR,(round(px),round(py-2)),6)
            pg.draw.circle(s,WHITE,(round(px-2),round(py-4)),2)
    elif n==14:
        for side in (-1,1):
            pts=[(x+d*side*(15+58*q)*sin(v*4+q*3),183-34*q) for q in [j/22 for j in range(23)]]
            ribbon(pts,6)
    elif n==15 or n==17:
        for side in (-1,1):
            front=origin+(x-origin)*v+side*(1-v)*61
            pts=[(front+d*j*7,190-27*sin(j*pi/18)*v) for j in range(19)]
            ribbon(pts,8 if n==15 else 5)
    elif n==16:
        for j in range(4):
            r=(12+j*15)*v
            pg.draw.arc(s,DEEP,(x-r,177-r*.4,2*r,.8*r),0,tau*.82,5)
            pg.draw.arc(s,FOAM,(x-r,174-r*.4,2*r,.8*r),.1,tau*.78,2)
    elif n==18:
        for side in (-1,1):
            pts=[(origin+(x-origin)*v-d*j*5,161+side*23*sin(v*5+j*.34)) for j in range(22)]
            ribbon(pts,6)
    elif n==19:
        for j in range(3):
            r=22+25*j+16*v
            pg.draw.arc(s,DEEP,(x-r,151-r*.5,2*r,r),pi*.1,pi*1.9,8)
            pg.draw.arc(s,FOAM,(x-r,148-r*.5,2*r,r),pi*.1,pi*1.8,2)
    elif n==20:
        for side in (-1,1):
            px=origin+(x-origin)*v
            a=v*5+side*pi
            bx=px+side*24*cos(a)
            by=163+16*sin(a)
            pg.draw.ellipse(s,DEEP,(bx-17,by-7,34,15))
            pg.draw.polygon(s,COLOR,[(bx+17*side,by),(bx+27*side,by-8),(bx+26*side,by+8)])
            pg.draw.circle(s,WHITE,(round(bx+7*side),round(by-3)),2)
    elif n==21 or n==24:
        for j in range(11):
            f=(j/11+v)%1
            xx=origin+(x-origin)*f+d*(j%3-1)*16
            yy=48+133*f
            pg.draw.line(s,DEEP,(xx,yy),(xx-d*4,yy-13),5)
            pg.draw.line(s,COLOR,(xx,yy),(xx-d*4,yy-13),2)
            pg.draw.circle(s,WHITE,(round(xx),round(yy)),2)
    elif n==22:
        for j in range(5):
            a=pi*(.22+j*.14)
            bx=x+d*(j-2)*8
            end=(bx+d*(35+18*sin(v*pi))*cos(a),186-(44+20*j)*sin(a)*v)
            ribbon([(bx,197),end],3+j%2)
            for f in (.55,.78):
                px=bx+(end[0]-bx)*f;py=197+(end[1]-197)*f
                pg.draw.ellipse(s,FOAM,(px-6,py-2,12,4))
    elif n==23:
        for j in range(4):
            r=(17+j*17)*v
            pg.draw.arc(s,DEEP,(x-r,165-r*.27,2*r,.54*r),0,pi,5)
            pg.draw.arc(s,FOAM,(x-r,162-r*.27,2*r,.54*r),.2,pi-.1,2)
    elif n==25:
        for side in (-1,1):
            pts=[(x+side*57*cos(q*pi/2)*v,192-66*sin(q*pi/2)*v) for q in [j/16 for j in range(17)]]
            ribbon(pts,9)
            for j in range(1,8):
                q=j/8
                px=x+side*57*cos(q*pi/2)*v;py=192-66*sin(q*pi/2)*v
                pg.draw.polygon(s,FOAM,[(px,py),(px+side*5,py-7*v),(px+side*2,py+2)])
    elif n==26:
        for j in range(3):
            front=origin+(x-origin)*max(0,v-j*.10)
            wid=18+j*10
            pts=[(front-d*q*wid,193-wid*sin(q*pi)**.8) for q in [r/16 for r in range(17)]]
            ribbon(pts,8-j)
    else:
        # Each remaining slot gets its own offset and phase from the signature,
        # while the supplied keyframe keeps the exact spell silhouette in front.
        front=origin+(x-origin)*v
        pts=[(front-d*j*4,190+9*sin(j*.39+v*tau+n*.31)) for j in range(17)]
        ribbon(pts,5)


def seal(s,x,y,n,t,k,p):
    if n==10:
        for j in range(4):
            r=17+j*16*k
            pg.draw.ellipse(s,(7,44+8*j,103+13*j), (x-r,y-r*.53,2*r,1.06*r),2+j%2)
            pg.draw.arc(s,FOAM,(x-r,y-r*.53-2,2*r,1.06*r),pi*.05+t*3,pi*.88+t*3,2)
        pg.draw.ellipse(s,WHITE,(x-8,y-7,16,13))
        for i in range(12):
            a=t*5+i*tau/12;r=(25+32*(i%3))*k
            px,py=fx.polar(x,y,a,r)
            pg.draw.circle(s,COLOR,(round(px),round(py)),2+i%2)
    elif n==14:
        for d in (-1,1):
            pts=[]
            for j in range(24):
                u=j/23
                r=(17+70*sin(u*pi*.67))*k
                a=pi*.12+u*pi*1.55+t*2
                pts.append((x+d*r*cos(a),187-40*k*sin(a)))
            fx.sweep(s,[(6,64,127),DEEP,COLOR,FOAM],pts,10*k)
        pg.draw.circle(s,WHITE,(round(x),185),round(5*k))
    elif n==6:
        for j in range(7):
            a=pi*(1+j/6)
            b=x+cos(a)*49*k
            h=189+sin(a)*(29+(j%2)*18)*k
            pg.draw.circle(s,FOAM,(b,h),round(4*k))
            fx.sweep(s,(DEEP,COLOR,FOAM),[(b, h),(x+cos(a)*39, h+13*k),(x,196)],5*k)
    elif n==3:
        for j in range(3):
            pts=[(x-34+j*22+sin(i*.25+t*9)*17,195-i*3) for i in range(26)]
            fx.sweep(s,(DEEP,COLOR,FOAM),pts,6*k)
            for q in (4,8,12,16):pg.draw.circle(s,WHITE,pts[q],2)
    elif n==27:
        for j in range(3):
            pts=[(x-i*2+sin(i*.39+t*9+j*2)*i*.96,190-i*3) for i in range(38)]
            fx.sweep(s,(DEEP,COLOR,FOAM,WHITE),pts,8*k)
    else:
        for i in range(8):
            a=t*5+i*2.4
            pg.draw.circle(s,FOAM,fx.polar(x,157,a,k*(28+i*4)),2+i%3,1)


def impact(s,x,d,t,w,n,reduced):
    # Small fans jet forward, then fall. Keep the main silhouette open.
    k=max(0,1-t/.42)
    for j in range(5+w):
        a=(j*37+n*13)%61
        r=(9+a)*k
        sign=d if j%3 else -d
        if r>2:
            pts=[(x+sign*r*q/10,198-(8+a*.32)*k*sin(q*.24)) for q in range(11)]
            fx.sweep(s,(DEEP,COLOR,FOAM,WHITE),pts,4*k)
            pg.draw.circle(s,FOAM,pts[-1],round(2*k))
    for a,b,j,f in fx.flecks(x,d,t,w,n,reduced):
        size=max(1,round((2+j%4)*f))
        pg.draw.ellipse(s,COLOR,(a-size,b-size,size*2,size*2))
        pg.draw.circle(s,WHITE,(a,b-1),max(1,size//2))
