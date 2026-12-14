"""Hoarfrost dendrites and splintering crystals."""
from math import sin, cos, pi, tau
import pygame as pg
import fx_brush as fx

SCHOOL = 'ICE'
EXTRAS = 'FROST FROSTLANCE PERMAFROST GLACIER_BREAK'.split()
COLOR = (76,214,255)
WHITE = (238,255,255)
BLUE = (38,105,218)
INK = (17,43,106)
GLASS = (151,247,255)
ICE_IDS = {1, 6, 8, 10, 13, 16, 19, 23}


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


def _local(x,y,dx,dy,a,d=1):
    return x+d*(dx*cos(a)-dy*sin(a)), y+dx*sin(a)+dy*cos(a)


def _crystal(s,x,y,r,a,d=1):
    crystal(s,x,y,r,a if d>0 else pi-a)


def _ray(s,x,y,length,width,a,d=1):
    """A faceted shard with a broad shoulder, pointed tip and bright spine."""
    base = _local(x,y,0,-length*.10,a,d)
    left = _local(x,y,-width,-length*.22,a,d)
    shoulder = _local(x,y,-width*.55,length*.18,a,d)
    tip = _local(x,y,0,length*.72,a,d)
    other = _local(x,y,width*.55,length*.18,a,d)
    right = _local(x,y,width,-length*.22,a,d)
    points = [base,left,shoulder,tip,other,right]
    pg.draw.polygon(s,INK,points)
    pg.draw.polygon(s,BLUE,[base,left,shoulder,tip,(x,y)])
    pg.draw.polygon(s,COLOR,[(x,y),shoulder,tip,other])
    pg.draw.line(s,WHITE,(round(x),round(y)),tip,1)


def _petal(s,x,y,length,width,a,d=1):
    """Layered, pointed crystal petal used by the winter-lotus silhouette."""
    root = _local(x,y,0,0,a,d)
    low = _local(x,y,-width*.55,length*.28,a,d)
    left = _local(x,y,-width,length*.58,a,d)
    tip = _local(x,y,0,length,a,d)
    right = _local(x,y,width,length*.58,a,d)
    high = _local(x,y,width*.55,length*.28,a,d)
    pg.draw.polygon(s,INK,[root,low,left,tip,right,high])
    pg.draw.polygon(s,BLUE,[root,low,left,tip,(x,y)])
    pg.draw.polygon(s,COLOR,[(x,y),tip,right,high])
    pg.draw.line(s,WHITE,root,tip,1)


def _paw(s,x,y,size,d=1):
    """Chunky four-toe paw mark that reads under the summoned winter wolf."""
    pg.draw.polygon(s,INK,[_local(x,y,-8*size,-2*size,0,d),
                          _local(x,y,0,-8*size,0,d),
                          _local(x,y,8*size,-2*size,0,d),
                          _local(x,y,6*size,5*size,0,d),
                          _local(x,y,0,8*size,0,d),
                          _local(x,y,-6*size,5*size,0,d)])
    pg.draw.polygon(s,COLOR,[_local(x,y,-6*size,0,0,d),
                             _local(x,y,0,-5*size,0,d),
                             _local(x,y,6*size,0,0,d),
                             _local(x,y,4*size,4*size,0,d),
                             _local(x,y,0,6*size,0,d),
                             _local(x,y,-4*size,4*size,0,d)])
    for dx,dy in ((-7,-9),(-2,-12),(4,-12),(9,-8)):
        tip = _local(x,y,dx*size,dy*size,0,d)
        pg.draw.polygon(s,WHITE,[tip,_local(x,y,(dx-2)*size,(dy+3)*size,0,d),
                                 _local(x,y,(dx+2)*size,(dy+3)*size,0,d)])


def _axe(s,x,y,size,a,d=1):
    """A broad, readable ice axe with haft, crescent blade and inset facet."""
    def p(dx,dy):
        return _local(x,y,dx*size,dy*size,a,d)
    haft = [p(-3,-20),p(3,-19),p(7,19),p(0,22)]
    pg.draw.polygon(s,INK,haft)
    pg.draw.polygon(s,BLUE,[p(-1,-16),p(2,-15),p(4,15),p(1,17)])
    blade = [p(-2,-17),p(-13,-24),p(-25,-14),p(-24,-5),p(-15,1),p(-5,-3)]
    pg.draw.polygon(s,INK,blade)
    pg.draw.polygon(s,BLUE,[p(-3,-16),p(-13,-22),p(-22,-14),p(-20,-9),p(-13,-11)])
    pg.draw.polygon(s,COLOR,[p(-13,-11),p(-22,-8),p(-24,-5),p(-15,1),p(-5,-3)])
    pg.draw.lines(s,WHITE,False,[p(-23,-7),p(-15,-2),p(-5,-5)],1)


def _slab(s,x,y,size,a,d=1):
    pts = [_local(x,y,-size,-size*.26,a,d),_local(x,y,-size*.48,-size*.72,a,d),
           _local(x,y,size*.36,-size*.82,a,d),_local(x,y,size,-size*.18,a,d),
           _local(x,y,size*.62,size*.38,a,d),_local(x,y,-size*.58,size*.52,a,d)]
    pg.draw.polygon(s,INK,pts)
    pg.draw.polygon(s,BLUE,[pts[0],pts[1],pts[2],(x,y)])
    pg.draw.polygon(s,COLOR,[(x,y),pts[2],pts[3],pts[4]])
    pg.draw.line(s,WHITE,pts[1],pts[3],1)


def _snowflake(s,x,y,r,a=0,d=1,branches=True):
    """Six heavy crystal arms with forked tips, not a thin colored star."""
    for j in range(6):
        angle=a+j*pi/3
        _ray(s,x,y,r, max(3,r*.17),angle,d)
        if branches:
            for frac in (.48,.70):
                bx,by=_local(x,y,0,r*frac,angle,d)
                for side in (-1,1):
                    _ray(s,bx,by,r*.30,max(2,r*.07),angle+side*.76,d)
    _crystal(s,x,y,max(5,r*.25),a,d)


def _lake(s,x,y,rx,ry,phase=0,d=1):
    """Low, mirror-flat ice with a dark rim, reflected streaks and radial cracks."""
    rect=pg.Rect(round(x-rx),round(y-ry),max(1,round(rx*2)),max(1,round(ry*2)))
    pg.draw.ellipse(s,INK,rect)
    inner=rect.inflate(-max(2,round(rx*.16)),-max(2,round(ry*.34)))
    if inner.width>0 and inner.height>0:
        pg.draw.ellipse(s,BLUE,inner)
        # Keep the reflected highlight centered on the vertical axis.
        pg.draw.arc(s,GLASS,inner,pi*.06,pi*.94,max(1,round(ry*.18)))
    for side in (-1,1):
        sx=x+side*rx*.18*d
        pg.draw.lines(s,COLOR,False,[(sx,y),(sx+side*rx*.19*d,y-ry*.15),
                                    (sx+side*rx*.34*d,y-ry*.03)],1)
        pg.draw.line(s,WHITE,(sx,y),(sx+side*rx*.14*d,y-ry*.09),1)


def charge(s,x,y,d,u,n):
    u=max(0,min(1,u))
    if n==1:
        # A frozen heart gathers five orbiting shards into one faceted core.
        pulse=7+10*u
        for j in range(5):
            a=tau*j/5-u*1.5
            _crystal(s,x+d*cos(a)*pulse,y+sin(a)*pulse*.64,4+3*u,a+pi/2,d)
        pg.draw.polygon(s,INK,[(x,y-12*u),(x+8*u,y-4*u),(x+7*u,y+5*u),
                               (x,y+12*u),(x-7*u,y+5*u),(x-8*u,y-4*u)])
        pg.draw.polygon(s,COLOR,[(x,y-9*u),(x+5*u,y-3*u),(x+5*u,y+4*u),
                                 (x,y+9*u),(x-5*u,y+4*u),(x-5*u,y-3*u)])
        pg.draw.line(s,WHITE,(x,y-7*u),(x,y+7*u),1)
    elif n==6:
        # The lotus starts as a tight bud, then unfolds in stacked crystal petals.
        length=6+17*u
        for layer in (1,.72):
            for j in range(8):
                a=-pi/2+tau*j/8+u*.18
                _petal(s,x,y+3,length*layer,3+4*u*layer,a,d)
        crystal(s,x,y,4+5*u,pi/2)
    elif n==8:
        # The wolf's charge is a rising howl, punctuated by frost paw prints.
        _paw(s,x-d*5,y+5,0.72+.24*u,d)
        for j in range(3):
            r=9+10*u+j*7
            pg.draw.arc(s,COLOR if j else WHITE,
                        (round(x+d*10-r),round(y-20-r*.45),round(r*2),round(r*1.5)),
                        .25*pi,.75*pi,2)
    elif n==10:
        # An avalanche front builds from a steep, broken ridge.
        h=10+19*u
        pg.draw.polygon(s,INK,[(x-d*27,y+8),(x-d*18,y-h*.2),(x-d*7,y-h),
                               (x+d*3,y-h*.42),(x+d*14,y-h*.86),(x+d*27,y+8)])
        pg.draw.polygon(s,BLUE,[(x-d*23,y+4),(x-d*16,y-h*.18),(x-d*7,y-h*.82),
                                (x+d*3,y-h*.35),(x+d*14,y-h*.7),(x+d*23,y+4)])
        pg.draw.lines(s,WHITE,False,[(x-d*16,y-h*.18),(x-d*7,y-h*.82),
                                     (x+d*3,y-h*.35),(x+d*14,y-h*.7)],2)
    elif n==13:
        # Five downward-facing stakes lock onto the target before the volley.
        for j in range(5):
            dx=(j-2)*8
            _ray(s,x+d*dx,y-12-3*(j%2),12+13*u,3+u,pi/2+(j-2)*.035,d)
    elif n==16:
        _snowflake(s,x,y,5+17*u,u*.2,d,True)
    elif n==19:
        _axe(s,x,y,0.42+0.52*u,-.22+(.48-.45*u),d)
        pg.draw.line(s,GLASS,(x-d*19*u,y-13*u),(x+d*8*u,y-19*u),2)
    elif n==23:
        rx=10+35*u
        _lake(s,x,y+9,rx,3+4*u,u*.4,d)
        pg.draw.line(s,WHITE,(x-rx*.52,y+8),(x+rx*.12,y+5),1)
    else:
        frost(s,x,y,5+13*u,d*u)


def _travel_named(s,origin,x,d,u,n,w,i):
    u=max(0,min(1,u))
    if n==1:
        cx=origin+(x-origin)*u
        r=8+11*(1-u)
        for j in range(5):
            a=tau*j/5+u*2.8
            px,py=cx+d*cos(a)*r,184+sin(a)*r*.55
            _crystal(s,px,py,7+2*w,a+pi/2,d)
            pg.draw.line(s,GLASS,(px-d*7,py+5),(px-d*18,py+11),1)
        pg.draw.polygon(s,INK,[(cx,170),(cx+8,180),(cx+5,193),(cx,199),
                               (cx-5,193),(cx-8,180)])
        pg.draw.polygon(s,COLOR,[(cx,174),(cx+5,181),(cx+3,191),(cx,195),
                                 (cx-3,191),(cx-5,181)])
    elif n==6:
        # Individual petals spiral outward, leaving a blooming trail to the mark.
        cx=origin+(x-origin)*u
        for j in range(8):
            age=max(0,u-j*.075)
            a=-pi/2+tau*j/8+(u*2.5-j*.32)
            px=cx+d*cos(a)*(8+30*age)
            py=190+sin(a)*(4+12*age)
            _petal(s,px,py,7+9*age,3+2*age,a,d)
        crystal(s,cx,190,5+4*u,pi/2)
    elif n==8:
        # Frosted paw steps point toward the wolf's landing, with a forward howl.
        for j in range(4):
            step=max(0,u-j*.19)
            if step>0:
                px=origin+(x-origin)*step-d*j*12
                _paw(s,px,195-j%2*5,.62+.18*step,d)
        cx=origin+(x-origin)*u
        for j in range(3):
            r=18+14*j+18*u
            pg.draw.arc(s,GLASS if j==0 else COLOR,
                        (round(cx-r),round(158-j*3),round(r*2),round(48+j*5)),
                        .20*pi,.80*pi,2)
    elif n==10:
        # A broad avalanche shoulder advances in staggered slabs, not three falling bolts.
        for j in range(5):
            k=max(0,min(1,u-j*.105))
            if k<=0: continue
            cx=origin+(x-origin)*k+d*(j-2)*13*(1-k)
            cy=168+26*(1-k)+j%2*5
            _slab(s,cx,cy,9+4*w+4*k,-.42+(j-2)*.08,d)
            if j<3:
                pg.draw.line(s,GLASS,(cx-d*7,cy+8),(cx+d*12,cy+12),2)
    elif n==13:
        # Long, narrow stakes descend in a deliberate five-point formation.
        for j in range(5):
            k=max(0,min(1,u-j*.09))
            if k<=0: continue
            dx=(j-2)*17
            cx=origin+(x-origin)*k+d*dx
            cy=130+(1-k)*53
            _ray(s,cx,cy,27+8*w,4+2*(j%2),pi/2+(j-2)*.025,d)
    elif n==16:
        cx=origin+(x-origin)*u
        _snowflake(s,cx,181,11+16*sin(pi*u*.6),u*1.1,d,True)
        for j in range(3):
            k=max(0,u-j*.16)
            px=origin+(x-origin)*k-d*j*15
            _crystal(s,px,198,4+2*w,j*pi/3,d)
    elif n==19:
        cx=origin+(x-origin)*u
        angle=-1.2+u*2.4
        _axe(s,cx,181,0.72+0.15*w,angle,d)
        for j in range(3):
            end=_local(cx,181,-19-j*5,4+j*4,angle,d)
            start=_local(cx,181,-43-j*7,-3+j*2,angle,d)
            pg.draw.line(s,GLASS,start,end,2 if j==0 else 1)
    elif n==23:
        # A circular sheet of glass spreads low across the ground.
        cx=origin+(x-origin)*u
        rx=12+58*u
        _lake(s,cx,194,rx,5+3*u,u*.7,d)
        for j in range(3):
            px=cx+d*(j-1)*rx*.32
            pg.draw.line(s,WHITE,(px,191),(px+d*(8+4*j),196),1)
    return True
    frost(s,x,y,5+13*u,d*u)


def travel(s,origin,x,d,u,n,i,w):
    v = 1-u
    if n in ICE_IDS:
        _travel_named(s,origin,x,d,u,n,w,i)
        return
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
    if n in ICE_IDS:
        k=max(0,min(1,k))
        if n==1:
            # The snow-heart closes around a bright, faceted center.
            r=16+17*k
            for j in range(5):
                a=tau*j/5-t*1.4
                px=x+cos(a)*r;py=y+sin(a)*r*.56
                crystal(s,px,py,10*k,a+pi/2)
            pg.draw.polygon(s,INK,[(x,y-16*k),(x+12*k,y-5*k),(x+10*k,y+8*k),
                                   (x,y+17*k),(x-10*k,y+8*k),(x-12*k,y-5*k)])
            pg.draw.polygon(s,COLOR,[(x,y-11*k),(x+7*k,y-3*k),(x+6*k,y+6*k),
                                     (x,y+12*k),(x-6*k,y+6*k),(x-7*k,y-3*k)])
            pg.draw.line(s,WHITE,(x,y-9*k),(x,y+9*k),2)
        elif n==6:
            # A three-tier lotus opens outward, each petal visibly faceted.
            for tier,scale in enumerate((1,.76,.52)):
                for j in range(8):
                    a=-pi/2+tau*j/8+t*(.35+tier*.18)
                    _petal(s,x,y+7*tier*k,31*k*scale,8*k*scale,a,1)
            crystal(s,x,y,9*k,pi/2)
        elif n==8:
            _paw(s,x,y+12*k,1.35*k)
            for j in range(4):
                r=(24+j*11)*k
                pg.draw.arc(s,GLASS if j%2==0 else COLOR,
                            (round(x-r),round(y-r*.5),round(2*r),round(r*1.5)),
                            .15*pi,.85*pi,2)
        elif n==10:
            width=45*k
            ridge=[(x-width,y+18*k),(x-width*.72,y+3*k),(x-width*.47,y-24*k),
                   (x-width*.16,y-8*k),(x+width*.08,y-35*k),(x+width*.31,y-5*k),
                   (x+width*.58,y-19*k),(x+width,y+18*k)]
            pg.draw.polygon(s,INK,ridge)
            pg.draw.polygon(s,BLUE,[ridge[0],ridge[1],ridge[2],ridge[3],(x,y+8*k)])
            pg.draw.polygon(s,COLOR,[(x,y+8*k),ridge[3],ridge[4],ridge[5],ridge[6],ridge[7]])
            pg.draw.lines(s,WHITE,False,ridge[1:7],2)
        elif n==13:
            for j in range(7):
                dx=(j-3)*12*k
                _ray(s,x+dx,y+13*k,16*k+(j%3)*4*k,4*k,pi/2+(j-3)*.035)
        elif n==16:
            _snowflake(s,x,y,39*k,t*.14,1,True)
        elif n==19:
            _axe(s,x,y,1.05*k,-.42+t*.3,1)
            for j in range(3):
                pg.draw.line(s,GLASS,(x-30*k-j*8*k,y+25*k+j*4*k),
                             (x+13*k-j*6*k,y-31*k+j*3*k),2)
        elif n==23:
            _lake(s,x,y+12*k,49*k,12*k,t*.15)
            for j in range(5):
                side=-1 if j%2 else 1
                px=x+side*(7+j*6)*k
                pg.draw.lines(s,WHITE,False,[(x,y+2*k),(px,y-5*k),(px+side*12*k,y+4*k)],1)
        return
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
    if n in ICE_IDS:
        if n==1:
            # A compact snow-heart bursts into five heavy, asymmetrical splinters.
            for j in range(5):
                a=tau*j/5-pi/2
                px=x+cos(a)*(11+24*(1-k))
                py=190+sin(a)*(8+17*(1-k))
                _ray(s,px,py,13*k+3,4*k+2,a,d)
            pg.draw.polygon(s,INK,[(x,178),(x+10*k,188),(x+7*k,198),
                                   (x,204),(x-7*k,198),(x-10*k,188)])
            pg.draw.polygon(s,GLASS,[(x,182),(x+6*k,189),(x+4*k,197),
                                     (x,201),(x-4*k,197),(x-6*k,189)])
        elif n==6:
            # Lotus petals fan flat across the floor and shed a few glass seeds.
            for j in range(8):
                a=-pi/2+tau*j/8+d*t*.22
                _petal(s,x+cos(a)*(6+19*(1-k)),194+sin(a)*(3+7*(1-k)),
                       (12+16*k),5+4*k,a,d)
            pg.draw.ellipse(s,INK,(round(x-10*k),round(188-4*k),round(20*k),round(12*k)))
            pg.draw.ellipse(s,GLASS,(round(x-5*k),round(189-2*k),round(10*k),round(6*k)))
        elif n==8:
            # The wolf lands with a stamped paw and two readable howl crescents.
            _paw(s,x,194,1.1*k,d)
            for j in range(3):
                r=(24+14*j)*k
                pg.draw.arc(s,GLASS if j==0 else COLOR,
                            (round(x-d*r),round(168-j*2),round(2*r),round(48+j*6)),
                            .18*pi,.82*pi,2)
            if not reduced:
                for j in range(3):
                    _ray(s,x+d*(j-1)*18,194,14*k,3*k,-pi/2+(j-1)*.12,d)
        elif n==10:
            # Avalanche impact spreads a rolling ridge with angular boulders.
            width=(25+45*(1-k))* (1 if not reduced else .82)
            ridge=[(x-width,202),(x-width*.84,190),(x-width*.60,193),
                   (x-width*.38,177+12*k),(x-width*.17,187),
                   (x+width*.08,173+13*k),(x+width*.31,185),
                   (x+width*.55,179+10*k),(x+width*.8,191),(x+width,202)]
            pg.draw.polygon(s,INK,ridge)
            pg.draw.polygon(s,BLUE,[ridge[0],ridge[1],ridge[2],ridge[3],ridge[4],(x,199)])
            pg.draw.polygon(s,COLOR,[(x,199),ridge[4],ridge[5],ridge[6],ridge[7],ridge[8],ridge[9]])
            pg.draw.lines(s,WHITE,False,ridge[1:9],2)
            if not reduced:
                for j in range(5):
                    px=x+(j-2)*width*.28
                    _slab(s,px,188+(j%2)*5,4+4*k,.15*(j-2),d)
        elif n==13:
            # Five long stakes punch vertically through a split ground plate.
            for j in range(5):
                dx=(j-2)*13*k
                length=(20+12*(j%2))*k
                _ray(s,x+dx,198-length*.44,length,4+2*k,pi/2+(j-2)*.025,d)
            for side in (-1,1):
                points=[(x+side*4*k,199),(x+side*17*k,194),
                        (x+side*31*k,200),(x+side*45*k,196)]
                pg.draw.lines(s,INK,False,points,3)
                pg.draw.lines(s,GLASS,False,points,1)
        elif n==16:
            # A six-armed, forked snowflake expands from a dense bright center.
            _snowflake(s,x,190,11+24*k,d*t*1.2,d,not reduced)
            if not reduced:
                for j in range(6):
                    a=d*j*pi/3+t*2
                    px=x+cos(a)*34*k;py=190+sin(a)*24*k
                    crystal(s,px,py,5*k,a)
        elif n==19:
            # The axe leaves one diagonal gouge and throws apart two mountain chips.
            a=-.82*d
            start=_local(x,194,-37*k,-22*k,a,d)
            end=_local(x,194,31*k,22*k,a,d)
            pg.draw.line(s,INK,start,end,5)
            pg.draw.line(s,GLASS,start,end,2)
            if not reduced:
                _axe(s,x-d*10*k,185,0.72*k,a,d)
            for side in (-1,1):
                _slab(s,x+side*25*k,191,7*k,.4*side,d)
        elif n==23:
            # A mirror lake freezes over in a low oval before branching cracks race out.
            rx=(18+52*(1-k))*(1 if not reduced else .84)
            _lake(s,x,194,rx,8+5*k,t*.6,d)
            for j in range(6 if not reduced else 3):
                a=tau*j/(6 if not reduced else 3)+t*.18
                p1=(x+cos(a)*rx*.12,194+sin(a)*5)
                p2=(x+cos(a)*rx*.62,194+sin(a)*8)
                p3=(x+cos(a)*rx,194+sin(a)*11)
                pg.draw.lines(s,INK,False,[p1,p2,p3],2)
                pg.draw.lines(s,WHITE,False,[p1,p2,p3],1)
        if not reduced and n not in (8,10,13,16,19,23):
            # The snow-heart alone sheds a few bright peripheral splinters.
            for j in range(4):
                a=tau*j/4+t*d
                px=x+cos(a)*(30+11*k);py=190+sin(a)*(16+5*k)
                crystal(s,px,py,4+3*k,a)
        return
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
