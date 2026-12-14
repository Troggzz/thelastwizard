"""Curling tidal crests, hollow foam and scattered brine droplets."""
from math import sin,cos,pi,tau
import pygame as pg
import fx_brush as fx
import room_book

SCHOOL = 'WATER'
EXTRAS = 'TIDAL KRAKEN LEVIATHAN VOID_TORRENT STEAM_DRAGON'.split()
COLOR = (42,204,250)
WHITE = (225,255,247)
DEEP = (9,74,148)
FOAM = (153,255,237)
ABYSS = (6,29,76)
GOLD = (255,202,87)


def _splash(s,x,u,width,height):
    """A breaking fan with separate lips of foam and free-falling pearls."""
    if not 0 <= u < 1:
        return
    spread = 1-(1-u)**3
    for side in (-1,1):
        for j in range(3):
            r = width*(.48+.26*j)*(.34+spread*.66)
            h = height*(1-.2*j)*max(0,1-u*1.55)*(.57+.55*sin(pi*spread))
            if h<2:
                continue
            lip=[]
            for step in range(15):
                f=step/14
                lip.append((x+side*r*(.12+.88*f),198-h*(1-(1-f)**2)*(.85+.15*sin(9*f+j))))
            fx.sweep(s,(DEEP,COLOR,FOAM,WHITE),lip,8*(1-u))
            pg.draw.circle(s,WHITE,lip[-1],max(1,round(3*(1-u))))
        for j in range(13):
            a=(j*7+side*3)%13/13
            f=min(1,u+.13*(j%4))
            px=x+side*width*(.08+f*(.32+a))
            py=197-height*(.36+.82*((j*3)%13)/13)*4*f*(1-f)
            r=round((2+j%4)*(1-f))
            if r:
                pg.draw.circle(s,COLOR,(px,py),r+1)
                pg.draw.circle(s,WHITE,(px-1,py-1),r)


def _flying_fish(s,x,t):
    hit,=room_book.SPELLS['WATER_01'].beats
    u=min(1,t/hit)
    age=t-hit
    # A single wake curls forward over the diving fish.
    if 0 <= age < .43:
        wave=age/.43
        for j in range(3):
            radius=(19+44*wave)*(1-.23*j)
            pts=[]
            for step in range(23):
                f=step/22
                a=f*(pi*1.04+wave)
                pts.append((x-17+wave*55+radius*sin(a),197-radius*(1-cos(a))*(1-wave)))
            fx.sweep(s,(DEEP,COLOR,FOAM,WHITE),pts,(7-j)*(1-wave))
            for px,py in pts[12::3]:
                pg.draw.circle(s,FOAM,(px+wave*19,py-6*j),max(1,round((4-j)*(1-wave))))
    if age>.15:
        return
    # Rise out of the water, bank, then turn the nose into the contact point.
    angle=-.86*cos(pi*u)+max(0,age)*2
    k=(.42+.58*min(1,t/.14))*max(0,1-max(0,age)/.15)
    y=179-49*sin(pi*u)+min(17,max(0,age)*170)
    x-=14*u-100*max(0,age)
    ca,sa=k*cos(angle),k*sin(angle)
    def pt(dx,dy):
        return x+dx*ca-dy*sa,y+dx*sa+dy*ca
    def shape(c,*points):
        pg.draw.polygon(s,c,[pt(*p) for p in points])
    flap=5*sin(t*48)
    for j in range(13):
        px,py=pt(-25-j*3,flap+sin(j*2+t*25)*8)
        pg.draw.circle(s,WHITE if j%2 else COLOR,(px,py+j*.65),1+j%3,1)
    # Forked caudal fin, sail, countershaded belly and large paired flying fins.
    shape(ABYSS,(-13,0),(-43,-18+flap),(-37,flap),(-45,17+flap))
    shape(COLOR,(-17,0),(-40,-14+flap),(-34,flap),(-41,13+flap))
    shape(FOAM,(-21,0),(-38,-11+flap),(-32,flap),(-39,9+flap))
    shape(DEEP,(9,-7),(-13,-21),(-8,-14),(-24,-15),(-13,-4))
    shape(COLOR,(6,-8),(-10,-18),(-6,-12),(-20,-14),(-13,-6))
    shape(ABYSS,(-28,0),(-13,-10),(6,-14),(18,-11),(29,-3),(27,5),(14,12),(-4,11),(-15,7))
    shape(COLOR,(-25,0),(-12,-8),(6,-12),(17,-9),(27,-2),(25,4),(12,10),(-3,9))
    shape(DEEP,(-24,0),(-9,-8),(8,-10),(17,-8),(8,-6),(-10,-2))
    shape(WHITE,(-20,1),(2,2),(20,0),(26,2),(13,9),(-2,8))
    shape(GOLD,(8,0),(-12,2),(-23,0),(-10,-2))
    shape(DEEP,(7,0),(-8,12),(-26,18+flap),(-15,5))
    shape(FOAM,(5,1),(-11,12),(-23,15+flap),(-13,5))
    for c,r in ((WHITE,6),(ABYSS,4),(GOLD,2)):
        pg.draw.circle(s,c,pt(16,-4),round(r*k))
    pg.draw.circle(s,WHITE,pt(17,-6),round(k))
    pg.draw.line(s,DEEP,pt(22,3),pt(27,1),1)


def _crown(s,x,t):
    first,last=room_book.SPELLS['WATER_06'].beats
    final=t>=last
    age=t-(last if final else first)
    _splash(s,x,age/.46,92 if final else 71,103 if final else 70)
    burst=min(1,age/.21) if final else 0
    if burst>=1:
        return
    lift=sin(pi*min(1,t/first)) if t<first else sin(pi*min(1,(t-first)/(last-first)))
    k=min(1,t/.24)*(1+.12*lift-.65*burst)
    base=186-26*lift+11*burst
    # A scalloped band joins the five curling peaks. The pearls separate at impact.
    def pt(dx,h):
        return x+k*dx,base-k*h
    def poly(c,*pts):
        pg.draw.polygon(s,c,[pt(*p) for p in pts])
    peaks=((-49,52),(-24,59),(0,74),(24,59),(49,52))
    rim=[(-36,6),peaks[0],(-34,30),peaks[1],(-13,34),peaks[2],(13,34),peaks[3],(34,30),peaks[4],(36,6),(0,0)]
    poly(DEEP,*rim)
    pg.draw.lines(s,ABYSS,True,[pt(*p) for p in rim],5)
    pg.draw.lines(s,FOAM,False,[pt(*p) for p in rim[:-1]],3)
    for dx,h in peaks:
        foot=dx*.64
        poly(COLOR,(dx,h-4),(foot-9,10),(foot,16),(foot+10,11))
        poly(WHITE,(dx,h-4),(foot-5,22),(foot,27))
        center=pt(dx*(1+burst*3),h+burst*87)
        for c,r in ((ABYSS,6),(GOLD,5),(WHITE,3)):
            pg.draw.circle(s,c,center,max(1,round(r*k)))
    for offset in (2,15):
        band=[pt(q,offset+6*(q/36)**2) for q in range(-36,37,4)]
        pg.draw.lines(s,ABYSS,False,band,6)
        pg.draw.lines(s,GOLD,False,band,3)
    for dx in (-26,-16,16,26):
        pg.draw.circle(s,WHITE,pt(dx,9+6*(dx/36)**2),max(1,round(2*k)))
    for c,w,h in ((ABYSS,13,19),(GOLD,11,17),((187,35,89),8,13)):
        poly(c,(-w,15),(0,15+h),(w,15),(0,15-h))
    poly((255,93,106),(-7,15),(0,27),(6,16),(0,10))
    poly(WHITE,(-5,17),(0,24),(-1,17))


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
    if n in (1,6):
        # The foreground pass handles flight and the breaking crest.
        return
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
        _crown(s,x,t)
    elif n==1:
        _flying_fish(s,x,t)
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
