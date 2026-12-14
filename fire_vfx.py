"""Fire choreography. All positions here are visual, in world pixels."""
from math import sin, cos, pi, tau, atan2, degrees
from presentation import FireNumber
import pygame as pg
import room_book
import fire_art
import spell_fx


def active(key):
    return key in PROFILES or key in spell_fx.BY_KEY


# Path, number of filaments, crest height, relative weight.
PROFILES = {
 'FIRE_01':('dart',1,22,0), 'FIRE_02':('hook',2,44,0), 'FIRE_03':('talon',3,55,0),
 'FIRE_04':('vent',1,68,0), 'FIRE_05':('shell',3,50,0), 'FIRE_06':('rift',2,33,0),
 'FIRE_07':('skip',1,28,0), 'FIRE_08':('wing',2,70,2), 'FIRE_09':('coil',1,74,1),
 'FIRE_10':('coil',2,94,1), 'FIRE_11':('cage',4,68,1), 'FIRE_12':('skip',2,47,1),
 'FIRE_13':('shell',1,110,1), 'FIRE_14':('coil',3,36,1), 'FIRE_15':('vent',2,62,1),
 'FIRE_16':('sun',6,64,1), 'FIRE_17':('talon',4,78,1), 'FIRE_18':('wing',3,52,1),
 'FIRE_19':('hammer',3,108,2), 'FIRE_20':('wing',4,96,2), 'FIRE_21':('rain',3,105,2),
 'FIRE_22':('root',3,88,2), 'FIRE_23':('sun',9,92,2), 'FIRE_24':('rain',1,132,2),
 'FIRE_25':('cage',6,108,2), 'FIRE_26':('lantern',3,90,2), 'FIRE_27':('orbit',3,116,2),
 'METEOR':('rain',2,127,2), 'PHOENIX':('wing',2,94,1), 'FIREWAVE':('hook',3,54,1),
 'MAGMA_CORE':('rift',4,59,2), 'PLASMA_RIFT':('rift',2,96,2), 'STEAM_DRAGON':('coil',2,77,2),
 'E':('dart',1,8,0)}
RED=(204,49,26); ORANGE=(255,116,27); GOLD=(255,210,79); WHITE=(255,251,200)
INK=(59,22,25); COAL=(101,31,25); DARK_RED=(143,25,28)
CAMPAIGN_DESIGNS = {
    'FIRE_01': 'ash_crow',
    'FIRE_05': 'cinder_bomb',
    'FIRE_07': 'red_core',
    'FIRE_08': 'phoenix_fan',
    'FIRE_09': 'dragon_wake',
    'FIRE_13': 'slag_rain',
    'FIRE_14': 'ember_chains',
    'FIRE_16': 'young_sun',
}


def path(kind,u,j,n,h,beat):
    # Local coordinates relative to the next authored contact, mirrored at draw time.
    v=1-u; side=1 if j%2 else -1; a=tau*j/n; k=j-(n-1)/2
    if kind=='dart':return -104*v,-h*sin(pi*u)
    if kind=='hook':return -h*sin(pi*v)*(-1)**beat,-(h+9*k)*v*v
    if kind=='talon':return (-52+13*k)*v+6*k,-h*v+10*k
    if kind=='vent':return k*26*v+5*sin(u*9)*v,9-h*sin(pi*u)
    if kind=='shell':return (-70+23*k)*v,-h*4*u*v+7*k*v
    if kind=='rift':return side*(70+8*j)*v,7-h*.35*abs(sin(u*11+j))*v
    if kind=='skip':return -58*v,-h*abs(sin(pi*u))+k*8
    if kind=='wing':return side*(h-6*j)*v,-h*(v**.6)+sin(pi*u*2)*9-j*3
    if kind=='coil':return cos(a+u*8)*v*42,-h*v+sin(a+u*8)*7
    if kind=='cage':return 12*k*(1-u**4),-h*v**.72
    if kind=='sun':return cos(a+v*2)*48*v,(-h+sin(a+v*2)*32)*v
    if kind=='hammer':return k*10-32*v*v,-h*v**.5
    if kind=='rain':return -v*(46+beat*6)+k*13,-v*h+6*k
    if kind=='root':return k*36*v+6*sin(u*14+j)*v,-h*sin(pi*u*.96)
    if kind=='lantern':return k*38*v+7*v*sin(7*u+j),-(h-18*abs(k))*v
    return cos(a+u*6)*65*v,(-h*.72+sin(a+u*6)*35)*v


def ribbon(s,x,y,d,profile,u,beat):
    kind,n,h,w=profile
    for j in range(n):
        points=[]
        for i in range(8):
            dx,dy=path(kind,max(0,u-(7-i)*.047),j,n,h,beat)
            points.append((round(x+dx*d),round(y+dy)))
        tx,ty=points[-1]; px,py=points[-3]
        dx,dy=tx-px,ty-py
        # Burn through the arc with tapering, independently animated flame tips.
        size=18+w*4
        for z in (1,3,5):
            px,py=points[z]
            fire_art.fire(s,'nova',px,py,size*z/6,size*z/6,u+j*.17+z*.04)
        fire_art.fire(s,'comet',tx-dx*.5,ty-dy*.5,size*1.8,size,u+j*.12,degrees(atan2(-dy,dx)))


def charge(s,x,y,t,d,w):
    r=(1-t)*(22+4*w)+3
    for j in range(6+w):
        a=j*tau/(6+w)+d*t*2.5
        pg.draw.line(s,ORANGE,(x+cos(a)*r,y+sin(a)*r),(x+cos(a-.24*d)*(r+4),y+sin(a-.24*d)*(r+4)),2)
    pg.draw.circle(s,RED,(x,y),round(2+6*t))
    pg.draw.circle(s,GOLD,(x,y),round(1+4*t))
    pg.draw.circle(s,WHITE,(x,y),round(2*t))


def _xy(x,y,d,dx,dy):
    return round(x+d*dx),round(y+dy)


def _poly(s,color,x,y,d,points,width=0):
    pg.draw.polygon(s,color,[_xy(x,y,d,px,py) for px,py in points],width)


def _line(s,color,x,y,d,points,width=1):
    pts=[_xy(x,y,d,px,py) for px,py in points]
    if len(pts)>1:pg.draw.lines(s,color,False,pts,max(1,width))


def _dot(s,color,x,y,d,dx,dy,r):
    pg.draw.circle(s,color,_xy(x,y,d,dx,dy),max(1,round(r)))


def _campaign_charge(s,key,x,y,d,t):
    """Give the selected spells separate anticipation marks."""
    p=max(0.,min(1.,t));pulse=sin(p*pi)
    if key=='FIRE_01':
        _poly(s,DARK_RED,x,y,d,[(-7,0),(-22,-8),(-12,-2),(-29,0),(-13,3),(-22,8)])
        for side in (-1,1):
            _poly(s,ORANGE,x,y,d,[(-4,0),(-13,side*(8+5*pulse)),(-18,side*(12+7*pulse)),(-10,side*4)])
    elif key=='FIRE_05':
        for j in range(3):
            a=p*tau+j*tau/3;dx=cos(a)*9;dy=sin(a)*6
            _dot(s,INK,x,y,d,dx,dy,4);_dot(s,GOLD,x,y,d,dx+1,dy-1,1.5)
    elif key=='FIRE_07':
        r=10+5*pulse
        pg.draw.ellipse(s,RED,(round(x-r*1.5),round(y-r*.42),round(r*3),round(r*.84)),2)
        _dot(s,DARK_RED,x,y,d,0,0,3+3*pulse);_dot(s,GOLD,x,y,d,0,0,1.5+1.5*pulse)
    elif key=='FIRE_08':
        lift=round(10*p)
        _poly(s,DARK_RED,x,y,d,[(0,-lift-11),(-7,-lift),(-3,-lift+6),(0,-lift+2),(4,-lift+7),(7,-lift)])
        for side in (-1,1):
            _poly(s,ORANGE,x,y,d,[(0,-lift),(-5,side*9-lift),(-12,side*(14+8*pulse)-lift),(-4,side*6-lift)])
    elif key=='FIRE_09':
        for j in range(5):
            dx=-18+j*8;dy=round(sin(j*.8+p*2)*5)
            _dot(s,DARK_RED,x,y,d,dx,dy,3.5);_dot(s,GOLD,x,y,d,dx+2,dy-2,1.2)
    elif key=='FIRE_13':
        for j in range(3):
            dx=(j-1)*12;dy=-13-round(4*pulse)
            _poly(s,COAL,x,y,d,[(dx,dy-5),(dx+5,dy),(dx+2,dy+5),(dx-4,dy+3),(dx-6,dy-1)])
            _line(s,GOLD,x,y,d,[(dx-2,dy+1),(dx,dy-2),(dx+2,dy)],1)
    elif key=='FIRE_14':
        for side in (-1,1):
            for j in range(3):
                dx=side*(18-j*5);dy=-13+j*7
                _dot(s,INK,x,y,d,dx,dy,3);_line(s,GOLD,x,y,d,[(dx-2,dy),(dx+2,dy)],1)
    elif key=='FIRE_16':
        r=4+4*p
        for j in range(8):
            a=j*tau/8
            _line(s,ORANGE,x,y,d,[(cos(a)*r,sin(a)*r),(cos(a)*(r+4),sin(a)*(r+4))],2)
        _dot(s,RED,x,y,d,0,0,r);_dot(s,GOLD,x,y,d,0,-1,r*.52)


def campaign_attack(s,key,x,y,d,u,beat=0):
    """Draw one of the eight selected fire spells at normalized travel phase u."""
    if key not in CAMPAIGN_DESIGNS:return
    u=max(0.,min(1.,u));v=1-u;flutter=sin(tau*u*2)
    if key=='FIRE_01':  # Quạ Tàn Tro, a bird-shaped dart with a beak and beating feathers.
        cx=x-d*(86*v);cy=y-20*sin(pi*u)-5*flutter
        for side in (-1,1):
            flap=side*(22+10*flutter)
            _poly(s,INK,cx,cy,d,[(-3,-1),(-9,flap*.45),(-29,flap),(-20,flap*.35),(-39,flap*.55),(-26,flap*.12),(-43,flap*.16),(-17,2)])
            _poly(s,RED,cx,cy,d,[(-3,-1),(-10,flap*.4),(-27,flap*.77),(-18,flap*.3),(-33,flap*.45),(-17,0)])
            _line(s,GOLD,cx,cy,d,[(-10,flap*.3),(-24,flap*.6),(-35,flap*.38)],2)
        _poly(s,DARK_RED,cx,cy,d,[(-18,0),(-30,-7),(-48,-10),(-34,-2),(-49,0),(-31,4),(-42,11),(-21,6)])
        _poly(s,ORANGE,cx,cy,d,[(-17,0),(-31,-4),(-42,-8),(-31,-1),(-44,1),(-27,3),(-35,7),(-20,4)])
        _poly(s,COAL,cx,cy,d,[(-13,-5),(4,-8),(14,-5),(8,0),(12,4),(-3,7),(-17,3)])
        _poly(s,GOLD,cx,cy,d,[(7,-5),(13,-8),(24,-5),(14,-3)])
        _poly(s,RED,cx,cy,d,[(6,2),(15,3),(20,7),(9,5)])
        _dot(s,WHITE,cx,cy,d,7,-4,1.7);_dot(s,INK,cx,cy,d,8,-4,1)
    elif key=='FIRE_05':  # Pháo Hạt Than, a rolling bomb built from cracked angular coal.
        cx=x-d*(67*v);cy=y-7-18*abs(sin(2*pi*u))*(.25+.75*v)
        r=14+3*sin(pi*u);a=tau*u*1.7
        pts=[]
        for j in range(9):
            q=a+j*tau/9;rr=r*(.78+.2*sin(j*11+1));pts.append((cos(q)*rr,sin(q)*rr))
        _poly(s,INK,cx,cy,d,pts);_poly(s,RED,cx,cy,d,pts,2)
        for j in range(3):
            q=a+j*tau/3
            _line(s,GOLD,cx,cy,d,[(cos(q)*2,sin(q)*2),(cos(q+.35)*r*.55,sin(q+.35)*r*.55),(cos(q+.9)*r*.88,sin(q+.9)*r*.88)],2)
        _dot(s,WHITE,cx,cy,d,0,0,2)
        for side in (-1,1):
            q=a+side*1.9;dx=cos(q)*(r+9);dy=sin(q)*(r*.7+4)
            _dot(s,COAL,cx,cy,d,dx,dy,5.5);_dot(s,ORANGE,cx,cy,d,dx+1,dy-1,2.2)
        for j in range(3):
            q=u*5+j*2.1;_dot(s,(106,61,45),cx,cy,d,-27-j*8,-9+sin(q)*5,2+j%2)
    elif key=='FIRE_07':  # Tâm Nổ Đỏ, a compressed core that opens into a flat shock bloom.
        cx=x-d*(42*v);cy=y-8;r=5+12*u;spread=1+2*max(0.,u-.58)
        _dot(s,INK,cx,cy,d,0,0,r+3);_dot(s,DARK_RED,cx,cy,d,0,0,r+1)
        _dot(s,RED,cx,cy,d,0,0,r*.73);_dot(s,GOLD,cx,cy,d,0,0,max(2,r*.28))
        _dot(s,WHITE,cx,cy,d,0,0,max(1,r*.12))
        for j in range(8):
            a=j*tau/8+u*.5;inner=r+2;outer=r+(6+10*max(0.,u-.58))*spread
            if u<.58:outer=r+5;inner=r+9
            p1=(cos(a)*inner,sin(a)*inner*.68);p2=(cos(a+.15)*outer,sin(a+.15)*outer*.68);p3=(cos(a-.15)*outer,sin(a-.15)*outer*.68)
            _poly(s,ORANGE if j%2 else RED,cx,cy,d,[p1,p2,p3])
        if u>.68:pg.draw.ellipse(s,GOLD,(round(cx-r*2),round(cy-r*.54),round(r*4),round(r*1.08)),2)
    elif key=='FIRE_08':  # Niết Bàn Vũ, a rising phoenix that opens broad, swept wings.
        cx=x-d*(15*v);cy=y-57*u;spread=25+37*u+5*flutter
        _poly(s,INK,cx,cy,d,[(-2,-24),(-10,-14),(-8,2),(-3,17),(0,23),(5,9),(9,-10),(5,-20)])
        for side in (-1,1):
            _poly(s,DARK_RED,cx,cy,d,[(0,-13),(side*12,-24),(side*spread,-35),(side*spread*.82,-18),(side*spread,0),(side*spread*.57,9),(side*5,2)])
            _poly(s,RED,cx,cy,d,[(side*3,-12),(side*15,-23),(side*spread*.84,-29),(side*spread*.76,-16),(side*spread*.52,-4),(side*5,1)])
            for j in range(5):
                base=side*(7+j*2);tip=side*(spread+10-j*6);tip_y=-34+j*6
                _poly(s,ORANGE,cx,cy,d,[(base,-13+j*2),(tip-side*6,tip_y-5),(tip,tip_y+2),(base+side*4,-5+j*3)])
                _line(s,GOLD,cx,cy,d,[(base,-10+j*2),(tip-side*2,tip_y)],2)
        _poly(s,ORANGE,cx,cy,d,[(-2,-27),(-8,-18),(-5,-7),(0,2),(6,-11),(8,-21)])
        _poly(s,GOLD,cx,cy,d,[(5,-20),(9,-28),(13,-20),(8,-13)])
        _dot(s,WHITE,cx,cy,d,2,-16,2)
        for j in range(3):
            _poly(s,ORANGE,cx,cy,d,[(-5,-1),(-15-j*3,8+j*4),(-25-j*4,20+j*4),(-11-j*3,14+j*3)])
    elif key=='FIRE_09':  # Long Du Xích Diệm, armored spine and jaws complement the main dragon pose.
        headx=x-d*(20*v)
        heady=y-68*u if beat==0 else y-63*(1-u*u)
        for j in range(13):
            q=j/12;back=-64*q;dy=18*sin(q*pi+u*2.2) if beat==0 else -24*sin(q*pi)
            rr=8-3*q
            _dot(s,INK,headx,heady,d,back,dy,rr+2);_dot(s,DARK_RED,headx,heady,d,back,dy,rr)
            _dot(s,ORANGE,headx,heady,d,back,dy-1,max(2,rr*.45))
            if j<11 and j%2==0:
                _poly(s,GOLD,headx,heady,d,[(back-3,dy+2),(back,dy-5),(back+4,dy+3)])
        _poly(s,INK,headx,heady,d,[(-7,-8),(3,-8),(12,-4),(22,-2),(13,1),(21,5),(8,3),(0,7),(-8,3)])
        _poly(s,RED,headx,heady,d,[(-5,-6),(4,-6),(15,-3),(9,0),(16,3),(6,2),(-2,5),(-6,1)])
        _poly(s,GOLD,headx,heady,d,[(14,-3),(23,-2),(16,0)])
        _poly(s,ORANGE,headx,heady,d,[(-4,-7),(-9,-15),(-1,-12),(4,-8)])
        _poly(s,ORANGE,headx,heady,d,[(0,5),(6,12),(9,4)])
        _dot(s,WHITE,headx,heady,d,7,-4,1.7)
    elif key=='FIRE_13':  # Trận Mưa Xỉ, a fractured star falling with a long vertical tail.
        cx=x-d*(12*v);cy=89+86*u;size=9+2*sin(pi*u)
        _poly(s,INK,cx,cy,d,[(-size*.8,-size*.35),(-size*.35,-size),(size*.3,-size*.83),(size,-size*.12),(size*.56,size*.75),(-size*.15,size),(-size,size*.4)])
        _poly(s,DARK_RED,cx,cy,d,[(-size*.55,-size*.24),(-size*.25,-size*.72),(size*.22,-size*.57),(size*.69,-size*.08),(size*.34,size*.53),(-size*.12,size*.71),(-size*.7,size*.28)])
        _line(s,GOLD,cx,cy,d,[(-1,size*.35),(size*.1,-size*.1),(-size*.18,-size*.45),(size*.25,-size*.63)],2)
        _dot(s,WHITE,cx,cy,d,0,0,2)
        for side in (-1,1):_poly(s,ORANGE,cx,cy,d,[(0,size*.7),(side*5,size+13+5*u),(side*2,size+5+5*u)])
        _poly(s,DARK_RED,cx,cy,d,[(-11,-size-4),(-8,-size-15-10*u),(-3,-size-33-16*u),(1,-size-17-10*u),(8,-size-5),(4,-size-25-10*u),(12,-size-5)])
        _poly(s,ORANGE,cx,cy,d,[(-5,-size-7),(-2,-size-20-12*u),(1,-size-31-14*u),(5,-size-15-8*u),(7,-size-6)])
        if u>.72:
            for j in range(5):
                side=(-1)**j;dx=(j-2)*6
                _poly(s,COAL,cx,y,d,[(dx-2,0),(dx,-8-(j%2)*5),(dx+3,0)])
                _line(s,GOLD,cx,y,d,[(dx,-4),(dx+side*2,-7)],1)
    elif key=='FIRE_14':  # Dây Than Sống, two heavy chains cross and cinch around the target.
        tight=1-.62*u
        for strand,side in enumerate((-1,1)):
            points=[]
            for j in range(17):
                q=j/16;start=side*76*tight;end=-side*18*tight
                points.append((start+(end-start)*q,-42+84*q+(1 if strand else -1)*17*sin(pi*q)))
            _line(s,INK,x,y,d,points,11);_line(s,DARK_RED,x,y,d,points,6)
            for j in range(13):
                q=(j+.5)/13;idx=round(q*16);dx,dy=points[idx]
                before=points[max(0,idx-1)];after=points[min(16,idx+1)]
                vx=after[0]-before[0];vy=after[1]-before[1];a=atan2(vy,vx)
                corners=[]
                for ox,oy in ((-6,-3.4),(6,-3.4),(6,3.4),(-6,3.4)):
                    corners.append((dx+ox*cos(a)-oy*sin(a),dy+ox*sin(a)+oy*cos(a)))
                pg.draw.polygon(s,COAL,[_xy(x,y,d,px,py) for px,py in corners])
                pg.draw.polygon(s,ORANGE,[_xy(x,y,d,px,py) for px,py in corners],1)
                _dot(s,GOLD,x,y,d,dx,dy,1.25)
        if u>.45:
            rr=12+20*u
            pg.draw.ellipse(s,GOLD,(round(x-rr),round(y-rr*.63),round(rr*2),round(rr*1.26)),2)
    elif key=='FIRE_16':  # Mặt Trời Non, a spiked solar disc vents flame columns downward.
        cx=x-d*(30*v);cy=y-23-13*u;r=8+18*u
        for j in range(12):
            a=j*tau/12+u*.18;inner=r*.82;outer=r+(8 if j%2==0 else 3)
            _poly(s,DARK_RED,cx,cy,d,[(cos(a)*inner,sin(a)*inner),(cos(a+.11)*outer,sin(a+.11)*outer),(cos(a-.11)*outer,sin(a-.11)*outer)])
            _line(s,GOLD,cx,cy,d,[(cos(a)*r*.94,sin(a)*r*.94),(cos(a)*outer*.91,sin(a)*outer*.91)],2)
        _dot(s,RED,cx,cy,d,0,0,r);_dot(s,ORANGE,cx,cy,d,0,-1,r*.78)
        _dot(s,GOLD,cx,cy,d,0,-2,r*.49);_dot(s,WHITE,cx,cy,d,1,-3,max(2,r*.2))
        for j in range(3):
            dx=(j-1)*8;length=18+24*u+7*sin(u*4+j)
            _poly(s,RED,cx,cy,d,[(dx-4,r*.65),(dx-5,r*.65+length*.52),(dx,r*.65+length),(dx+5,r*.65+length*.55),(dx+3,r*.65)])
            _line(s,GOLD,cx,cy,d,[(dx,r*.75),(dx+1,r*.65+length*.78)],2)


def campaign_impact(s,key,x,y,d,u,weight=0,reduced=False):
    """Add a short, key-specific contact stamp without changing hit timing."""
    if key not in CAMPAIGN_DESIGNS or u>=.43:return
    p=max(0.,u/.43);fade=1-p;power=(1+.08*weight)*(.72 if reduced else 1)
    if key=='FIRE_01':
        for j in range(4):
            dy=(j-1.5)*5;reach=(16+12*fade)*power
            _poly(s,RED,x,y,d,[(-3,dy-2),(reach,dy-5),(reach-5,dy),(reach,dy+5),(-3,dy+2)])
            if not reduced:_line(s,GOLD,x,y,d,[(0,dy),(reach-5,dy)],2)
    elif key=='FIRE_05':
        for j in range(7):
            a=j*tau/7+p*.3;r=(12+25*fade)*power
            dx=cos(a)*r;dy=sin(a)*r*.72
            _poly(s,INK,x,y,d,[(dx-4,dy-3),(dx+4,dy-2),(dx+5,dy+3),(dx-2,dy+4)])
            _line(s,ORANGE,x,y,d,[(dx-1,dy),(dx+2,dy-2)],1)
    elif key=='FIRE_07':
        rw=(18+40*fade)*power;rh=(5+9*fade)*power
        pg.draw.ellipse(s,RED,(round(x-rw),round(y-rh*.52),round(rw*2),round(rh*1.04)),max(1,round(4*fade)))
        if not reduced:pg.draw.ellipse(s,GOLD,(round(x-rw*.72),round(y-rh*.24),round(rw*1.44),round(rh*.48)),1)
        for side in (-1,1):
            _poly(s,ORANGE,x,y,d,[(side*rw*.7,-3),(side*rw,-rh*.5),(side*rw*.86,0),(side*rw,rh*.45)])
    elif key=='FIRE_08':
        spread=(22+35*fade)*power;lift=(12+20*fade)*power
        for side in (-1,1):
            _poly(s,DARK_RED,x,y,d,[(-2,-4),(side*9,-lift*.3),(side*spread,-lift),(side*spread*.78,-lift*.25),(side*spread,0),(side*spread*.5,lift*.36),(0,5)])
            if not reduced:
                for j in range(3):
                    xx=side*(spread*(.36+j*.18));yy=-lift*(.75-j*.16)
                    _line(s,GOLD,x,y,d,[(0,0),(xx,yy)],2)
    elif key=='FIRE_09':
        span=(16+27*fade)*power
        _poly(s,INK,x,y,d,[(-span*.24,-span),(span*.15,-span*.64),(span*.48,-span*.2),(span*.2,0),(span*.46,span*.3),(-span*.05,span),(-span*.33,span*.25)])
        _line(s,ORANGE,x,y,d,[(-span*.1,-span*.72),(span*.22,-span*.23),(-span*.18,span*.1),(span*.19,span*.64)],3)
        if not reduced:_dot(s,WHITE,x,y,d,0,0,3+3*fade)
    elif key=='FIRE_13':
        h=(18+31*fade)*power
        for j in range(7):
            dx=(j-3)*7*power;tip=-h*(.6+.4*(j%2))
            _poly(s,DARK_RED,x,y,d,[(dx-3,0),(dx-2,tip+7),(dx,tip),(dx+3,tip+8),(dx+5,0)])
            if not reduced:_line(s,GOLD,x,y,d,[(dx,0),(dx,tip+5)],1)
        pg.draw.ellipse(s,RED,(round(x-22*fade),196,round(44*fade),max(2,round(4*fade))),1)
    elif key=='FIRE_14':
        radius=(17+24*fade)*power
        pg.draw.ellipse(s,INK,(round(x-radius),round(y-radius*.55),round(radius*2),round(radius*1.1)),max(2,round(7*fade)))
        pg.draw.ellipse(s,ORANGE,(round(x-radius),round(y-radius*.55),round(radius*2),round(radius*1.1)),max(1,round(2*fade)))
        for side in (-1,1):
            _poly(s,GOLD,x,y,d,[(side*radius*.4,-3),(side*radius*.93,-radius*.5),(side*radius*.72,1),(side*radius*.96,radius*.48)])
    elif key=='FIRE_16':
        radius=(17+28*fade)*power
        pg.draw.ellipse(s,RED,(round(x-radius),round(y-radius*.74),round(radius*2),round(radius*1.48)),max(2,round(5*fade)))
        for j in range(12):
            a=j*tau/12;inner=radius*.8;outer=radius*(1.35 if j%2==0 else 1.1)
            _line(s,GOLD,x,y,d,[(cos(a)*inner,sin(a)*inner*.74),(cos(a)*outer,sin(a)*outer*.74)],2)
        if not reduced:
            for j in range(3):
                dx=(j-1)*9;length=(16+18*fade)*power
                _poly(s,ORANGE,x,y,d,[(dx-3,5),(dx-4,length),(dx,length+9),(dx+4,length*.45),(dx+3,4)])


def launch(g,s):
    for seq in g.spell_sequences:
        key=seq['key']
        if key in spell_fx.BY_KEY and 'fire_beats' in seq:
            spell_fx.launch(g,s,seq)
        if key not in PROFILES:continue
        profile=PROFILES[key];w=profile[-1];d=seq['facing'];t=seq['age'];i=seq['next_hit']
        if 'fire_beats' not in seq:continue
        beats=seq['fire_beats']
        if i>=len(beats):continue
        prev=beats[i-1] if i else 0
        u=(t-prev)/(beats[i]-prev)
        if not i and t<.16:
            sx=round(seq['fire_source']-g.camera_x)+d*11
            if key in CAMPAIGN_DESIGNS:_campaign_charge(s,key,sx,181,d,t/.16)
            else:charge(s,sx,181,t/.16,d,w)
        spec=room_book.SPELLS.get(key)
        x=seq['x']-g.camera_x+(d*spec.offsets[i] if spec else 0)
        u=max(0,(u-.19)/.81) if not i else u
        if u>0:
            if key in CAMPAIGN_DESIGNS:campaign_attack(s,key,x,185,d,u**1.35,i)
            elif not (spec and 8<=spec.variant<=17):ribbon(s,x,185,d,profile,u**1.55,i)
    for p in g.projectiles:
        if p.owner=='player' and p.effect=='fire':
            age=2.5-p.life;d=1 if p.vx>0 else -1
            x,y=round(p.x-g.camera_x),round(p.y)
            if age<.1:charge(s,round(p.origin_x-g.camera_x),y,age*10,d,0)
            fire_art.fire(s,'comet',x-d*13,y,59,33,age,0,d<0)


class FireFX:
    """Fixed ring of impacts. No game RNG, no damage or simulation time changes."""
    def __init__(self):
        self.pool=[{} for _ in range(24)]
        self.cursor=0
        self.reduced=False
        self.frame=None
        self.hold=0.

    def clear(self):
        for event in self.pool:event.clear()
        self.frame=None
        self.hold=0.

    def hit(self,g,key,x,d,first,final=True):
        if not active(key):return
        profile = PROFILES.get(key)
        tint = ORANGE if profile else spell_fx.BY_KEY[key][0].COLOR
        w = (profile[-1] if profile else spell_fx.weight(key)) if final else 0
        event=self.pool[self.cursor];self.cursor=(self.cursor+1)%len(self.pool)
        self.frame=None
        self.hold=(.045,.060,.083)[w]
        event.update(key=key,kind=profile[0] if profile else None,x=x,d=d,w=w,age=0.,stop=self.hold)
        p=g.presentation
        p.beast_kick=(p.elapsed,d*(2+2*w))
        for i in range(first,len(p.numbers)):
            number=p.numbers[i]=FireNumber(p.numbers[i])
            number[1]=max(128,min(number[1]-9,145))
            for other in reversed(p.numbers[:i]):
                if abs(other[0]-number[0])<18 and abs(other[1]-number[1])<14:
                    number[1]=other[1]-15
            for e in g.enemies:
                if not e.dead and min(abs(e.x+6-number[0]),abs(e.x+e.w/2-number[0]))<.01 and not p.recoiling(e):
                    e.recoil=(p.elapsed,d*(5+3*w),6+4*w,.18+.055*w,tint)
                    e.summon_contact=None

    def tick(self,dt):
        self.hold=max(0,self.hold-dt)
        for e in self.pool:
            if e:
                e['age']+=dt
                if e['age']>.78:e.clear()

    def draw(self,s,camera):
        for e in self.pool:
            if not e:continue
            x=round(e['x']-camera);d=e['d'];w=e['w'];t=e['age']
            if not -110<x<590:continue
            if e['key'] in spell_fx.BY_KEY:
                spell_fx.impact(s,e,x,self.reduced)
                if not e['kind']:continue
            fade=(1-t/.78)**.7
            width=round((26+w*12)*fade)
            if width:
                pg.draw.ellipse(s,(54,27,38),(x-width,199,width*2,4))
                for j in range(7):
                    a=x+round((j-3)*width/4)
                    pg.draw.line(s,(round(230*fade+22),round(95*fade+16),23),(a,201),(a+width//6,199+j%3))
            if t<e['stop'] and not self.reduced:
                for j in range(6+w*2):
                    a=j*tau/(6+w*2)+.25
                    r=(26+10*w)*(1 if j%2 else .65)
                    pg.draw.polygon(s,WHITE if j%2 else GOLD,[(x-4,185),(x+cos(a)*r,185+sin(a)*r*.72),(x+4,189)])
            u=max(0,t-e['stop']*.68)
            fire_art.burst(s,x,d,w,u,e['kind'],self.reduced)
            campaign_impact(s,e['key'],x,185,d,u,w,self.reduced)
            for j in range(11+w*6):
                life=.24+.045*(j*7%11)
                if u>=life:continue
                vx=d*(34+(j*79)%171)*(-.48 if j%4==0 else 1)
                vy=-46-(j*59)%159
                px=x+vx*u;py=186+vy*u+230*u*u
                if py>202:continue
                color=(WHITE,GOLD,ORANGE,RED)[int(4*u/life)]
                pg.draw.line(s,color,(px,py),(px-vx*.029,py-(vy+460*u)*.029),2 if j%3==0 else 1)
