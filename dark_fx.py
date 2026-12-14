"""Ink, marionettes and living shadows. No random state or combat updates."""
from math import cos, sin, pi, tau
import pygame as pg
from fx_brush import polar, sweep
from room_book import SPELLS

SCHOOL = 'DARK'
EXTRAS = 'R GRAVITY CHAINS ECLIPSE SHADOWRIFT UMBRAL_GRASP ECLIPSE_DIVE VOID_TORRENT'.split()
COLOR = (209, 87, 253)
BLOOD = (244, 53, 121)
INK = (11, 6, 24)
SHADE = (61, 18, 91)
BONE = (255, 189, 232)
VEIL = (COLOR, SHADE, INK, BLOOD)


def eye(s,x,y,r,opening):
    if r<2:
        return
    h=r*(.13+.32*opening)
    pts=[(x+r*cos(a*pi/12),y+h*sin(a*pi/12)**3) for a in range(24)]
    pg.draw.polygon(s,INK,pts)
    pg.draw.lines(s,COLOR,True,pts,2)
    pg.draw.circle(s,BLOOD,(x,y),round(h*.91))
    pg.draw.ellipse(s,INK,(x-h*.25,y-h*.88,h*.5,h*1.76))
    pg.draw.circle(s,BONE,(x+h*.33,y-h*.33),max(1,round(h*.16)))


def bat(s,x,y,r,a):
    for z in (-1,1):
        pts=[(x+z*r*b,y+r*c) for b,c in ((0,.3),(.21,-.16),(.56,-.39),
             (1,-.66*sin(a)),(.84,.15),(.57,.41),(.5,.22),(.34,.25),(.23,.49),(0,.61))]
        pg.draw.polygon(s,INK,pts)
        pg.draw.lines(s,COLOR,False,pts[:5])
    pg.draw.circle(s,BLOOD,(x,y),2)


def brush(s,pts,w):
    sweep(s,VEIL,pts,w)


def charge(s,x,y,d,u,n):
    for j in range(3):
        a=j*tau/3+d*u*3
        brush(s,[polar(x,y,a+d*i*.19,(26-11*u)*(1-i/12)) for i in range(13)],4)
    eye(s,x,y,4+12*u,u)


def travel(s,origin,x,d,u,n,i,w):
    v=1-u
    a=origin+(x-origin)*u
    arc=sin(u*pi)
    if n==37:
        gear(s,a,185-32*arc,13,d*u*6,7)
    elif n in (1,6,18,36):
        pts=[]
        for j in range(17):
            q=j/16
            if n==1:
                b,h=a-52*d*q,184+9*sin(q*8-u*12)
            elif n==6:
                b,h=x+37*d*sin(q*4+u*5),197-66*arc*q
            elif n==18:
                b,h=x+d*(i-1)*51*v+13*sin(q*5+u*3),187-108*v-76*q*u
            else:
                b,h=x+76*d*q*cos(q*6+u*5),186-q*54
            pts.append((b,h))
        brush(s,pts,8)
    elif n in (5,8,12,15,24):
        for j in range({5:3,8:4,12:8,15:2,24:1}[n]):
            if n==5:
                b,h=a+d*(j-1)*38*arc,188-(23+j*15)*arc
            elif n==8:
                b,h=x+d*77*v*cos(j*1.57+u*5),188-(83+j*12)*v
            elif n==12:
                b,h=a-d*9*j,181-46*abs(sin(j*1.27+u*6))
            elif n==15:
                b,h=x+(-1)**j*94*v,186-52*v
            else:
                b,h=x-d*71*v,185-116*v**.6
            bat(s,b,h,9+5*w,u*13+j)
    elif n in (3,10,13,16,22,23):
        if n==3:
            b,h=x+31*d*v,187-55*v
        elif n==10:
            b,h=x+67*d*v*sin(4*u),185-62*v
        elif n==13:
            b,h=x+(i-1)*42*d*v,185-112*v**.6
        elif n==16:
            b,h=x,187-91*v*v
        elif n==22:
            b,h=x+sin(i*3+u*7)*49*v,187-71*v
        else:
            b,h=x-39*d*arc,188-89*arc
        eye(s,b,h,8+9*arc,v)
    elif n in (4,7,9,21,30,32,35):
        if n==4:
            b,h=x,188-106*v**.44
        elif n==7:
            b,h=a,194
        elif n==9:
            b,h=x+(-1)**i*57*d*v,189-67*arc
        elif n==21:
            b,h=x+d*(i-2)*16*v,187-107*v
        elif n==30:
            b,h=x+57*v*cos(u*13),149+37*v*sin(u*13)
        elif n==32:
            b,h=x,152+37*u
        else:
            b,h=x-d*108*v,186-93*arc
        size=4+round((6+5*w)*arc)
        pg.draw.ellipse(s,BLOOD,(b-size-2,h-size-1,2*size+3,size*2+1))
        pg.draw.circle(s,INK,(b,h),size)
    elif n in (11,17,19,20,25,27,31):
        for side in (-1,1):
            if n==11:
                pts=[(x+side*53*v+sin(j*.35+u*3)*13,194-j*5*arc) for j in range(18)]
            elif n==17:
                pts=[(x+(j-6)*7,165+side*v*(29-j%2*13)) for j in range(13)]
            elif n==19:
                pts=[polar(x,149,j*.14+u*5,52+side*5) for j in range(16)]
            elif n==20:
                pts=[(x+side*(71*v+j*3),190-57*arc-j*2) for j in range(13)]
            elif n==25:
                pts=[(x+side*73*v*sin(j*pi/18),195-j*5) for j in range(19)]
            elif n==27:
                pts=[(x+side*cos(j*.4+u*7)*29*arc,188-j*4) for j in range(21)]
            else:
                pts=[(x+side*j*7*v,191-j*4+5*sin(u*8+j)) for j in range(12)]
            brush(s,pts,5+w)
    elif n==28:
        pg.draw.ellipse(s,INK,(x-24*u,190,48*u,7))
    else:
        for j in range(5):
            b=x+d*(j-2)*({2:13,14:9,26:17,33:22,34:24}.get(n,11))*v
            h=190-arc*(23+12*((j+n)%5))
            brush(s,[(b,199),(b-5*d,h+16),(b+4*d,h),(b+d*(2-j)*5,h+9)],5)


def theatre(s,x,t,k,p):
    """Two pulls of the strings. The second cuts the marionette loose."""
    top=190-129*k
    cut=min(1,max(0,(t-.63)/.21))
    for side in (-1,1):
        # Pleated velvet wings, cinched at the waist.
        for j in range(6):
            a=side*(16-j*1.3)*k
            b=x+side*(78-4*j)*k
            pts=[(b,top),(b-a*3,top),(b-a*1.2,top+47*k),
                 (b,top+74*k),(b-a,193-j%2*8),(b+a,193-j%2*8)]
            pg.draw.polygon(s,((102,12,72),(51,8,54))[j%2],pts)
            pg.draw.lines(s,BLOOD if j%2 else COLOR,False,pts[1:5])
        pg.draw.line(s,BONE,(b,top+74*k),(b+side*23*k,top+69*k),3)
    for j in range(5):
        a=x+(j-2)*31*k
        pg.draw.ellipse(s,BLOOD,(a-18*k,top-7*k,36*k,22*k))
        pg.draw.ellipse(s,SHADE,(a-18*k,top-12*k,36*k,25*k))
    h=189-(71-17*p)*k*(1-cut)
    a=x+10*k*sin(t*17)*(1-p)
    for side in (-1,1):
        b=a+side*32*k
        hand=h+(5+11*side*cos(t*19)-24*p)*k
        pg.draw.line(s,BONE,(x+side*38*k,top+12*k),(b,hand-cut*54*k))
        arm=[(a,h+9*k),(a+side*16*k,h+22*k),(b,hand)]
        leg=[(a,h+25*k),(a+side*12*k,h+31*k),(a+side*8*k,min(197,h+45*k))]
        for pts in (arm,leg):
            pg.draw.lines(s,COLOR,False,pts,8)
            pg.draw.lines(s,INK,False,pts,6)
            pg.draw.circle(s,BLOOD,pts[1],3)
        if p>.09:
            brush(s,[(b,hand),(x-side*9,178),(x,192)],10*p)
    pg.draw.line(s,INK,(a,h),(a,h+25*k),15)
    pg.draw.circle(s,COLOR,(a,h),round(15*k))
    pg.draw.circle(s,INK,(a,h),round(13*k))
    eye(s,a,h,11*k,1-cut)
    if p>.09:
        pg.draw.circle(s,BLOOD,(x,192),round(7*p))


def gear(s,x,y,r,a,teeth):
    if r<3:
        return
    points=[polar(x,y,a+j*tau/(4*teeth),r*(1 if j%4 in (1,2) else .76))
            for j in range(4*teeth)]
    pg.draw.polygon(s,INK,points)
    pg.draw.lines(s,COLOR,True,points,2)
    pg.draw.circle(s,SHADE,(x,y),round(.68*r))
    for j in range(5):
        b=a+j*tau/5
        pts=[polar(x,y,b+i*.05,r*(.17+i*.055)) for i in range(10)]
        brush(s,pts,.16*r)
    pg.draw.circle(s,INK,(x,y),round(r*.31))
    eye(s,x,y,.32*r,.85)


def mill(s,x,t,k,p):
    if not 0<t<1.35:
        return
    # The upper gear winds faster and pulls the captive shadow through the gap.
    k*=min(1,(1.35-t)/.34)
    gap=(58-18*p)*k
    h=123+8*p
    gear(s,x-gap,h-9,51*k,t*5,12)
    gear(s,x+gap-7*k,h+6,41*k,-t*6.25,10)
    for j in range(5):
        b=x+(j-2)*24*k
        pts=[(b,198),(x+(b-x)*.73,185),(x+8*sin(t*9+j),165),(x,h)]
        brush(s,pts,9*k)
    if p>.15:
        pg.draw.circle(s,BLOOD,(x,192),round(10*p))


def serpent(s,x,t,k,p):
    # The neck rears back before the bite, then dives back into the floor.
    age = t - SPELLS['DARK_01'].beats[0]
    gape = .15 + .85*max(0, 1-abs(age+.044)/.19)
    lift = k*(1-max(0,age-.12)*1.7)
    hx = x-(20-20*p)*k
    hy = 197-(85+8*sin(16*t)-22*p)*lift
    pitch = .12+.64*p
    dx,dy = k*cos(pitch),k*sin(pitch)
    hinge_x,hinge_y = hx-15*dx,hy-15*dy
    neck = []
    for j in range(25):
        q = j/24
        sway = (18*sin(q*tau+.65)+6*sin(15*t+5*q))*sin(pi*q)
        neck.append((hinge_x+(sway-50*q**4)*k, hinge_y+(197-hinge_y)*q))
    brush(s,neck,14*k)
    for j in range(3,21,2):
        a,b = neck[j]
        r = 8*k*sin(pi*j/24)
        pg.draw.polygon(s,BONE if (j+int(t*27))%7<2 else COLOR,
                        [(a-r,b-3),(a,b),(a+r,b-3),(a,b+3)])

    def pt(a,b):
        return hx+a*dx-b*dy,hy+a*dy+b*dx

    def shape(ink,points,edge=None):
        rim = [pt(a,b) for a,b in points]
        pg.draw.polygon(s,ink,rim)
        if edge:
            pg.draw.lines(s,edge,True,rim,2)

    # Hinged jaw, hooked fangs, split tongue and a narrow slit pupil.
    jaw = 7+16*gape
    shape(INK,[(-18,-2),(4,5),(18,jaw-5),(21,jaw),(-4,jaw-4),(-19,8)],COLOR)
    shape(BLOOD,[(-11,1),(12,jaw-4),(-4,jaw-8)])
    if gape>.35:
        pg.draw.lines(s,BLOOD,False,[pt(5,9),pt(25,10),pt(31,8),pt(37,11)],2)
        pg.draw.line(s,BLOOD,pt(31,8),pt(37,5))
    shape(INK,[(-23,6),(-27,-13),(-15,-18),(3,-16),(12,-10),(24,-8),
               (26,0),(21,5),(5,3),(-7,1),(-15,8)],COLOR)
    shape(SHADE,[(-24,-12),(-15,-16),(4,-14),(12,-8),(22,-6),(23,-2),(-9,-6)])
    shape(BONE,[(-21,-13),(-12,-17),(2,-15),(-13,-13)])
    shape(BLOOD,[(-14,-11),(4,-7),(1,0),(-8,-2)])
    shape((255,243,161),[(-10,-9),(2,-6),(-1,-2),(-6,-3)])
    pg.draw.line(s,INK,pt(-3,-7),pt(-4,-2),2)
    pg.draw.line(s,BONE,pt(17,-4),pt(20,-5),2)
    for a in (10,21):
        shape((255,245,251),[(a-4,3),(a+2,3),(a,8+4*gape),(a-6,6+12*gape)])


def seal(s,x,y,n,t,k,p):
    if k<.01:
        return
    if n==37:
        mill(s,x,t,k,p)
    elif n==28:
        theatre(s,x,t,k,p)
    elif n==10:
        for j in range(13):
            a=t*2+j*tau/13
            pts=[(x+cos(a+q*.077)*(81-q*3)*k,114+sin(a+q*.077)*(57-q*2.5)*k) for q in range(15)]
            brush(s,pts,8*k)
        eye(s,x,114,67*k,.47+.53*p)
        if p>.05:
            brush(s,[(x,137),(x+12,167),(x,192)],16*p)
    elif n==14:
        # Palm rises from below. Thumb and four hooked fingers curl on contact.
        pg.draw.ellipse(s,INK,(x-63*k,183,126*k,20))
        for j in range(5):
            side=-1 if j<2 else 1
            a=x+(j-2)*24*k*(1-.42*p)
            h=199-(112-abs(j-2)*22)*k
            pts=[(x+(j-2)*7*k,188),(a,165-36*k),(a+side*9*k,h+11*k),
                 (a-side*4*k,h),(a-side*20*k,h+(13+26*p)*k)]
            pg.draw.lines(s,COLOR,False,pts,16)
            pg.draw.lines(s,INK,False,pts,12)
            pg.draw.circle(s,SHADE,pts[2],6)
            pg.draw.polygon(s,BONE,[pts[-1],(pts[-1][0]+6,pts[-1][1]-6),
                                   (pts[-1][0]-side*9,pts[-1][1]+13)])
        pg.draw.ellipse(s,INK,(x-34*k,190-57*k,68*k,63*k))
        eye(s,x,190-27*k,23*k,p)
    elif n==1:
        serpent(s,x,t,k,p)
    elif n==3:
        for j in range(3):
            a=x+(j-1)*37*k
            h=136+19*sin(t*6+j)
            brush(s,[(a-9,97),(a+8,h),(a-7,h+33),(a+16,192)],15*k)
            eye(s,a+4,h,13*k,p)
    elif n==6:
        for side in (-1,1):
            pts=[(x+side*(44-17*p)*sin(j*.23+t*4),196-j*4*k) for j in range(24)]
            brush(s,pts,10*k)
            for b,h in pts[3::4]:
                pg.draw.polygon(s,BLOOD,[(b,h),(b+side*16,h-9),(b+side*6,h+3)])
    elif n==20:
        pg.draw.circle(s,BLOOD,(x,102),round(28*k))
        pg.draw.circle(s,INK,(x-7*k,96),round(25*k))
        for j in range(3):
            brush(s,[(x-29+j*12,73),(x-6+j*12,104),(x+20+j*12,118)],4*k)
    elif n==27:
        for j in range(7):
            pts=[(x+(j-3)*17*k,46),(x+27*k*cos(t*10+j),111),(x+sin(t*7+j)*42*k,166),(x,188)]
            pg.draw.lines(s,BLOOD if j%2 else COLOR,False,pts,1)
        eye(s,x,131,27*k,p)


def impact(s,x,d,t,w,n,reduced):
    if n==37:
        for j in range(2 if reduced else 6):
            u=min(1,t/(.37+j*.04))
            gear(s,x+d*(-1)**j*(18+u*62),187-(22+9*j)*sin(pi*u),10*(1-u),t*9+j,5)
        return
    count=5+w if reduced else 11+4*w
    for j in range(count):
        u=t/(.31+.039*((j*19+n)%10))
        if u>=1:
            continue
        a=j*tau/count+t*5
        if n in (5,8,12,15,24):
            if j%3==0:
                bat(s,x+d*(j%2*2-1)*(17+64*u),177-u*(56+3*j),12*(1-u),u*11)
        elif n in (1,6,11,14,17,18,25,26,34):
            h=(10+j%4*8)*(1-u)
            b=x+(j-count/2)*8*(1-u)
            brush(s,[(b,198),(b+7*d,191-h*.5),(b-3*d,196-h)],6*(1-u))
        elif n==28:
            b=x+sin(a)*(28+u*35)
            h=186-(24+j%4*6)*sin(pi*u)
            pg.draw.line(s,BLOOD,(b,h),(b+13*cos(a)*(1-u),h+7*sin(a)*(1-u)),2)
        else:
            r=(21+(j*7+n*5)%39)*(1-u)**2
            b=x+cos(a)*r*d
            h=179-abs(sin(a)*r)
            pg.draw.circle(s,COLOR,(b,h),round(5*(1-u)))
            pg.draw.circle(s,INK,(b+1,h),round(4*(1-u)))
    if not reduced and t<.1:
        eye(s,x,186,(17+w*4)*(1-t/.1),.85)
