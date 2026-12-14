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

# These campaign keys share the material layer, but each has its own motion
# grammar and silhouette. The slot numbers match room_book.SPELLS.
CAMPAIGN_DESIGNS = {
    1: 'flying_koi_wake',
    2: 'rolling_waterwheel',
    5: 'bubble_prison',
    7: 'shorebreaker',
    8: 'whale_breach_wake',
    13: 'bouncing_pearl',
    16: 'deep_resonance_bell',
    18: 'three_leviathans',
}


def _xy(x,y,d,dx,dy):
    return round(x+d*dx),round(y+dy)


def _poly(s,c,x,y,d,points,width=0):
    pg.draw.polygon(s,c,[_xy(x,y,d,px,py) for px,py in points],width)


def _line(s,c,x,y,d,points,width=1):
    pts=[_xy(x,y,d,px,py) for px,py in points]
    if len(pts)>1:pg.draw.lines(s,c,False,pts,max(1,width))


def _dot(s,c,x,y,d,dx,dy,r):
    pg.draw.circle(s,c,_xy(x,y,d,dx,dy),max(1,round(r)))


def _fish_mark(s,x,y,d,scale,phase):
    """A compact koi glyph used as the readable head of the water spell."""
    sc=scale; flap=sin(phase*tau*2)*4*sc
    _poly(s,ABYSS,x,y,d,[(-14*sc,0),(-27*sc,-11*sc+flap),(-23*sc,0),(-28*sc,10*sc+flap),(-12*sc,5*sc),(-3*sc,7*sc),(10*sc,6*sc),(19*sc,1*sc),(22*sc,-2*sc),(12*sc,-8*sc),(-3*sc,-7*sc)])
    _poly(s,COLOR,x,y,d,[(-13*sc,0),(-24*sc,-8*sc+flap),(-20*sc,0),(-25*sc,8*sc+flap),(-10*sc,4*sc),(1*sc,5*sc),(13*sc,3*sc),(18*sc,0),(10*sc,-6*sc),(-2*sc,-5*sc)])
    _poly(s,WHITE,x,y,d,[(-4*sc,1*sc),(8*sc,0),(16*sc,1*sc),(11*sc,5*sc),(1*sc,5*sc)])
    _poly(s,FOAM,x,y,d,[(0,-6*sc),(-7*sc,-16*sc),(3*sc,-11*sc),(8*sc,-6*sc)])
    _poly(s,DEEP,x,y,d,[(1,4*sc),(-7*sc,15*sc),(3*sc,10*sc),(10*sc,5*sc)])
    _dot(s,WHITE,x,y,d,11*sc,-4*sc,max(1,2*sc));_dot(s,ABYSS,x,y,d,12*sc,-4*sc,max(1,sc))


def _resonance_bell(s,x,y,d,r):
    """A flared bell of compressed water with a visible clapper and rim."""
    outer=[(-.52*r,-.72*r),(0,-1.02*r),(.52*r,-.72*r),
           (.46*r,-.12*r),(.72*r,.39*r),(.94*r,.66*r),
           (.9*r,.82*r),(-.9*r,.82*r),(-.94*r,.66*r),
           (-.72*r,.39*r),(-.46*r,-.12*r)]
    inner=[(-.35*r,-.62*r),(0,-.83*r),(.35*r,-.62*r),
           (.31*r,-.12*r),(.54*r,.34*r),(.72*r,.57*r),
           (-.72*r,.57*r),(-.54*r,.34*r),(-.31*r,-.12*r)]
    _poly(s,ABYSS,x,y,d,outer)
    _poly(s,COLOR,x,y,d,inner)
    _line(s,FOAM,x,y,d,[(-.35*r,-.58*r),(0,-.77*r),(.28*r,-.58*r),(.25*r,-.22*r)],max(1,round(r*.08)))
    _line(s,FOAM,x,y,d,[(-.82*r,.72*r),(.82*r,.72*r)],max(2,round(r*.12)))
    _line(s,DEEP,x,y,d,[(0,.18*r),(0,.74*r)],max(1,round(r*.09)))
    _dot(s,GOLD,x,y,d,0,.74*r,max(1,r*.13))


def _campaign_charge(s,x,y,d,u,n):
    p=max(0.,min(1.,u));pulse=sin(pi*p);r=7+12*p
    if n==1:  # Fish rises through a small curl of water.
        for j in range(3):
            rr=(13+5*j)*p
            pg.draw.arc(s,(DEEP,COLOR,FOAM)[j],(x-rr,y-rr*.45,2*rr,rr*.9),pi*.08,pi*.92,2+j)
        _fish_mark(s,x,y-8*p,d,.34+.12*p,p)
    elif n==2:  # A rotating wheel builds from its hub.
        pg.draw.circle(s,DEEP,(x,y),round(r+3),3);pg.draw.circle(s,COLOR,(x,y),round(r),2)
        for j in range(6):
            a=tau*j/6-p*d
            _line(s,FOAM,x,y,d,[(cos(a)*3,sin(a)*3),(cos(a)*r,sin(a)*r)],2)
        pg.draw.circle(s,WHITE,(x,y),2+round(2*p))
    elif n==5:  # Three bubbles spiral into the prison.
        for j in range(3):
            a=tau*j/3+p*2*d;dx=cos(a)*r*.75;dy=sin(a)*r*.45
            pg.draw.circle(s,DEEP,(round(x+dx),round(y+dy)),max(2,round(4+2*p)))
            pg.draw.circle(s,FOAM,(round(x+dx-1),round(y+dy-1)),max(1,round(2*p)))
    elif n==7:  # Wave crest gathers into a breaking hook.
        _poly(s,DEEP,x,y,d,[(-r,8),( -r*.6,1),(-r*.2,-8),(r*.25,-15),(r,-11),(r*.62,-5),(r*.22,-7),(r*.05,-2),(r*.45,5),(r,10)])
        _line(s,WHITE,x,y,d,[(-r*.32,-4),(0,-11),(r*.39,-11)],max(1,round(2+2*p)))
    elif n==8:  # A broad whale-tail marker and submerged shoulder.
        _poly(s,DEEP,x,y,d,[(-r,5),(-r*.2,1),(0,-5),(r*.2,1),(r,5),(r*.33,4),(r*.08,-1),(0,0),(-r*.08,-1),(-r*.33,4)])
        pg.draw.ellipse(s,COLOR,(round(x-r*.75),round(y+2),round(1.5*r),max(2,round(r*.42))),2)
    elif n==13:  # Pearl hops above a rippling ring.
        pg.draw.ellipse(s,COLOR,(round(x-r),round(y+6),round(2*r),max(2,round(r*.38))),2)
        pg.draw.circle(s,DEEP,(x,y-round(8+7*p)),round(4+3*p))
        pg.draw.circle(s,WHITE,(x-round(1+p),y-round(9+7*p)),max(1,round(2*p)))
    elif n==16:  # A bell-shaped water body gathers a clapper and side echoes.
        bell=9+13*p
        _resonance_bell(s,x,y-4*p,d,bell)
        for side in (-1,1):
            _line(s,FOAM,x,y,d,[(side*bell*.95,-bell*.18),(side*bell*1.25,0),(side*bell*.95,bell*.18)],max(1,round(2+2*p)))
    elif n==18:  # Three heads emerge at staggered heights.
        for j in range(3):
            dx=(j-1)*r*.75;dy=-3-5*p+abs(j-1)*3
            _fish_mark(s,x+round(dx),y+round(dy),d,.27+.08*p,p+j*.19)


def _campaign_travel(s,origin,x,d,u,n,w):
    v=max(0.,min(1.,u));tail=1-v;weight=1+.06*min(2,w)
    front=origin+(x-origin)*v
    if n==1:  # Koi flight wake: tall arc, foam curls, and fish-shaped point.
        px=front;py=171-37*sin(pi*v)
        span=(25+24*sin(pi*v))*weight
        for j in range(3):
            pts=[]
            for k in range(18):
                q=k/17;a=pi*(.08+.84*q)
                pts.append((px-d*(span*(.2+q*.92)),py+10+span*.55*sin(a)+j*3))
            fx.sweep(s,(ABYSS,DEEP,COLOR,FOAM),pts,max(1,7-j*2))
        _fish_mark(s,px,py,d,.67+.16*sin(pi*v),v)
        for j in range(5):_dot(s,WHITE,px,py,d,-21-j*7,9+sin(v*8+j)*4,2+j%2)
    elif n==2:  # Rotating toothed waterwheel rolls from caster to target.
        px=front;py=171;r=(18+5*tail)*weight;angle=-d*v*tau*1.3
        pts=[]
        for j in range(20):
            a=angle+j*tau/20;rr=r*(1. if j%2==0 else .78)
            pts.append((cos(a)*rr,sin(a)*rr))
        _poly(s,ABYSS,px,py,d,pts);_poly(s,COLOR,px,py,d,pts,3)
        pg.draw.circle(s,DEEP,(round(px),round(py)),round(r*.56))
        pg.draw.circle(s,FOAM,(round(px),round(py)),round(r*.43),2)
        for j in range(8):
            a=angle+j*tau/8
            _line(s,WHITE,px,py,d,[(cos(a)*r*.12,sin(a)*r*.12),(cos(a)*r*.52,sin(a)*r*.52)],2)
        pg.draw.circle(s,GOLD,(round(px),round(py)),max(2,round(r*.13)))
        for side in (-1,1):
            pg.draw.arc(s,COLOR,(round(px-r*1.3),round(190-r*.28),round(r*2.6),round(r*.56)),pi if side<0 else 0,pi*2 if side<0 else pi,3)
    elif n==5:  # Bubble prison grows around the aim point, then locks shut.
        px=x;py=169;r=(8+32*v)*weight;settle=1-.2*v
        pg.draw.ellipse(s,ABYSS,(round(px-r),round(py-r*.76),round(2*r),round(1.52*r)))
        pg.draw.ellipse(s,DEEP,(round(px-r*.82),round(py-r*.66),round(1.64*r),round(1.31*r)))
        pg.draw.ellipse(s,COLOR,(round(px-r),round(py-r*.76),round(2*r),round(1.52*r)),max(2,round(4*tail+2)))
        pg.draw.arc(s,FOAM,(round(px-r*.73),round(py-r*.6),round(1.46*r),round(1.2*r)),pi*1.05,pi*1.88,3)
        for j in range(6):
            a=tau*j/6+v*tau*.35*d;bx=px+cos(a)*r*.83;by=py+sin(a)*r*.63
            pg.draw.circle(s,FOAM,(round(bx),round(by)),max(2,round(3+tail*3)))
            pg.draw.circle(s,WHITE,(round(bx-1),round(by-2)),max(1,round(1+tail)))
        for j in range(3):
            bx=px-d*(r*.45+j*7);by=py-r*(1.15+j*.16)
            pg.draw.circle(s,COLOR,(round(bx),round(by)),max(2,round(3-j*.5)))
    elif n==7:  # Shorebreaker is a thick curling wall, not a ribbon.
        px=front;reach=(49+14*tail)*weight;rise=(59+12*tail)*weight;curl=7*sin(v*tau)
        shape=[(-reach,18),(-reach*.87,-2),(-reach*.62,-rise*.52),(-reach*.29,-rise*.88),(reach*.02,-rise),(reach*.3,-rise*.88),(reach*.55,-rise*.64),(reach*.31,-rise*.62),(reach*.16,-rise*.75),(reach*.05,-rise*.52),(reach*.22,-rise*.34),(reach*.55,-rise*.2),(reach,10)]
        _poly(s,ABYSS,px,197,d,shape)
        inner=[(dx*.82,dy*.86+3) for dx,dy in shape]
        _poly(s,COLOR,px,196,d,inner)
        _poly(s,DEEP,px,197,d,[(-reach*.84,8),(-reach*.62,-rise*.48),(-reach*.28,-rise*.79),(reach*.02,-rise*.84),(reach*.24,-rise*.69),(reach*.08,-rise*.5),(-reach*.15,-rise*.43),(-reach*.38,-rise*.18)])
        _line(s,WHITE,px,197,d,[(-reach*.65,-rise*.55),(-reach*.28,-rise*.91),(0,-rise*.98),(reach*.24,-rise*.86),(reach*.42,-rise*.69)],max(3,round(6*tail)))
        for j in range(7):
            a=j/6;_dot(s,FOAM,px,197,d,-reach*.3+a*reach*.7,-rise*(.78-.22*a)+curl,2+j%3)
    elif n==8:  # Whale-breach wake spreads as two broad shoulders around the beast.
        px=front;span=(29+62*v)*weight;lift=(16+23*sin(pi*v))*weight
        _poly(s,ABYSS,px,190,d,[(-span,10),(-span*.86,-lift*.22),(-span*.56,-lift*.8),(-span*.2,-lift),(0,-lift*.43),(span*.2,-lift),(span*.56,-lift*.8),(span*.86,-lift*.22),(span,10),(span*.64,2),(span*.34,-lift*.31),(0,-lift*.12),(-span*.34,-lift*.31),(-span*.64,2)])
        _poly(s,COLOR,px,189,d,[(-span*.82,3),(-span*.55,-lift*.68),(-span*.2,-lift*.83),(0,-lift*.3),(span*.2,-lift*.83),(span*.55,-lift*.68),(span*.82,3),(span*.42,-lift*.12),(0,-lift*.03),(-span*.42,-lift*.12)])
        for side in (-1,1):
            _line(s,FOAM,px,189,d,[(0,-lift*.28),(side*span*.3,-lift*.76),(side*span*.62,-lift*.61),(side*span*.9,-lift*.08)],max(2,round(4*tail)))
        pg.draw.ellipse(s,DEEP,(round(px-span*.35),193,round(span*.7),9),2)
    elif n==13:  # Pearls bounce in staggered arcs above expanding pond rings.
        px=front;ground=193;ripple=(13+51*v)*weight
        pg.draw.ellipse(s,ABYSS,(round(px-ripple),round(ground-ripple*.18),round(2*ripple),round(ripple*.36)),max(2,round(5*tail)))
        pg.draw.arc(s,FOAM,(round(px-ripple*.78),round(ground-ripple*.14),round(1.56*ripple),round(ripple*.28)),pi,pi*2,2)
        for j in range(3):
            phase=(v*2.2+j*.34)%1
            bx=px+d*(j-1)*19;by=ground-10-42*abs(sin(pi*phase));rr=8-j
            pg.draw.circle(s,ABYSS,(round(bx),round(by)),rr+2)
            pg.draw.circle(s,COLOR,(round(bx),round(by)),rr)
            pg.draw.circle(s,FOAM,(round(bx-2),round(by-3)),max(1,rr//2))
            pg.draw.circle(s,WHITE,(round(bx-2),round(by-3)),max(1,rr//4))
        for j in range(5):
            bx=px-d*(j+1)*9;by=ground-24-7*sin(v*9+j)
            pg.draw.circle(s,FOAM,(round(bx),round(by)),2+j%2)
    elif n==16:  # A traveling resonant bell carries its clapper through the target lane.
        px=origin+(x-origin)*v;py=169;bell=(17+10*v)*weight
        _resonance_bell(s,px,py,d,bell)
        for side in (-1,1):
            _line(s,FOAM,px,py,d,[(side*bell*.96,-bell*.26),(side*bell*1.3,0),(side*bell*.96,bell*.26)],max(2,round(4*(1-v))))
        for j in range(4):
            _dot(s,WHITE,px,py,d,-bell*(.4+j*.22),-bell*(.72+.08*(j%2)),max(1,2-j//2))
    elif n==18:  # Three sea-serpents travel as braided, bobbing bodies with distinct heads.
        for head in range(3):
            phase=v*2.4+head*.32
            lane=(head-1)*20
            pts=[]
            for j in range(19):
                q=j/18;px=front-d*q*(37+10*head);py=169+lane+sin(q*tau*1.35-phase)*13
                pts.append((px,py))
            for j,(px,py) in enumerate(pts):
                radius=(7-3*j/18)*weight
                pg.draw.circle(s,ABYSS,(round(px),round(py)),round(radius+2))
                pg.draw.circle(s,(DEEP,COLOR,FOAM)[head],(round(px),round(py)),max(2,round(radius)))
                if j%3==0 and j>1:_dot(s,WHITE,px,py,1,-2,-radius*.5,1.5)
            hx,hy=pts[0]
            _poly(s,ABYSS,hx,hy,d,[(-5,-6),(5,-8),(15,-3),(21,0),(13,4),(3,6),(-4,3)])
            _poly(s,(DEEP,COLOR,FOAM)[head],hx,hy,d,[(-3,-4),(6,-6),(15,-2),(19,0),(12,3),(2,4)])
            _poly(s,WHITE,hx,hy,d,[(10,1),(18,1),(12,2)])
            _dot(s,GOLD,hx,hy,d,7,-4,1.7);_dot(s,ABYSS,hx,hy,d,8,-4,1)
            _poly(s,FOAM,hx,hy,d,[(-3,-5),(-9,-12),(0,-8),(3,-5)])
            _poly(s,DEEP,hx,hy,d,[(-3,4),(-9,10),(1,7),(5,4)])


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
    if n in CAMPAIGN_DESIGNS:
        _campaign_charge(s,x,y,d,u,n)
        return
    r=8+14*u
    for j in range(3):
        a=j*tau/3-u*4*d
        pg.draw.ellipse(s,(8,77,146),(*fx.polar(x,y,a,r*.77),r*1.5,7))
        pg.draw.arc(s,COLOR,(x-r,y-r*.6,2*r,1.2*r),a,a+1.8,2)
    pg.draw.circle(s,WHITE,(x,y),2+round(u*4))


def travel(s,origin,x,d,u,n,i,w):
    v=max(0.,min(1.,u)); tail=max(0,1-v)
    if n in CAMPAIGN_DESIGNS:
        _campaign_travel(s,origin,x,d,v,n,w)
        return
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


def _campaign_impact(s,x,d,t,w,n,k,reduced):
    """Material-specific contact shapes share the existing 0.42s visual clock."""
    fade=max(0.,k);power=1+.06*min(2,w);count=3 if reduced else 7
    if n==1:  # The koi's dive throws a broad forked burst of spray.
        spread=(24+38*fade)*power
        _poly(s,ABYSS,x,194,d,[(-8,3),(spread*.28,-9),(spread,-21),(spread*.78,-5),(spread*1.14,0),(spread*.62,7),(spread,18),(spread*.27,8),(-8,5)])
        _poly(s,COLOR,x,193,d,[(-5,2),(spread*.28,-8),(spread*.88,-17),(spread*.7,-3),(spread*.98,0),(spread*.53,6),(spread*.86,13),(spread*.22,6)])
        for j in range(count):
            dx=spread*(.22+j*.13);height=(13+((j*7)%19))*fade
            _poly(s,FOAM,x,194,d,[(dx-3,0),(dx,height*-1),(dx+4,0)])
    elif n==2:  # The waterwheel breaks into a rotating ring of heavy spokes.
        radius=(15+28*fade)*power
        pg.draw.ellipse(s,ABYSS,(round(x-radius),round(190-radius*.58),round(radius*2),round(radius*1.16)),max(3,round(7*fade)))
        pg.draw.ellipse(s,FOAM,(round(x-radius*.76),round(190-radius*.44),round(radius*1.52),round(radius*.88)),max(1,round(2*fade)))
        for j in range(count):
            a=t*9+j*tau/count;inner=radius*.2;outer=radius*(.9 if j%2 else 1.2)
            _line(s,COLOR,x,190,d,[(cos(a)*inner,sin(a)*inner*.55),(cos(a)*outer,sin(a)*outer*.55)],max(2,round(4*fade)))
            _dot(s,WHITE,x,190,d,cos(a)*outer,sin(a)*outer*.55,2+fade)
    elif n==5:  # The bubble prison implodes, releasing a ring of large bubbles.
        radius=(14+31*fade)*power
        pg.draw.ellipse(s,ABYSS,(round(x-radius),round(187-radius*.61),round(radius*2),round(radius*1.22)),max(3,round(8*fade)))
        pg.draw.ellipse(s,COLOR,(round(x-radius*.72),round(187-radius*.4),round(radius*1.44),round(radius*.8)),max(2,round(4*fade)))
        for j in range(count):
            a=tau*j/count-t*5;bx=x+cos(a)*radius*1.1;by=187+sin(a)*radius*.62
            r=3+2*fade
            pg.draw.circle(s,DEEP,(round(bx),round(by)),round(r+2))
            pg.draw.circle(s,FOAM,(round(bx),round(by)),round(r))
            pg.draw.circle(s,WHITE,(round(bx-1),round(by-2)),max(1,round(r*.32)))
    elif n==7:  # A flat breaker slams across the floor and fans outward.
        span=(24+54*fade)*power;height=(11+22*fade)*power
        _poly(s,ABYSS,x,198,d,[(-span,4),(-span*.78,-height*.25),(-span*.44,-height*.72),(0,-height),(span*.42,-height*.7),(span*.82,-height*.2),(span,4),(span*.55,1),(0,4),(-span*.52,2)])
        _line(s,FOAM,x,198,d,[(-span*.72,-height*.31),(-span*.36,-height*.79),(0,-height*.94),(span*.42,-height*.68),(span*.73,-height*.22)],max(3,round(6*fade)))
        for j in range(count):
            dx=(j-(count-1)/2)*span*.27;dy=-height*(.3+.5*((j*5)%count)/count)
            _poly(s,WHITE,x,198,d,[(dx-2,dy+5),(dx,dy-6),(dx+4,dy+3)])
    elif n==8:  # Whale impact raises a tail-shaped crown between twin sea pillars.
        span=(23+34*fade)*power;height=(20+26*fade)*power
        _poly(s,ABYSS,x,197,d,[(-span,4),(-span*.72,-height*.68),(-span*.5,-height*.24),(-span*.16,-height),(0,-height*.35),(span*.16,-height),(span*.5,-height*.24),(span*.72,-height*.68),(span,4),(span*.58,0),(span*.31,-height*.22),(0,-height*.07),(-span*.31,-height*.22),(-span*.58,0)])
        _poly(s,COLOR,x,196,d,[(-span*.8,3),(-span*.49,-height*.52),(-span*.14,-height*.79),(0,-height*.25),(span*.14,-height*.79),(span*.49,-height*.52),(span*.8,3),(span*.4,-height*.1),(0,0),(-span*.4,-height*.1)])
        for side in (-1,1):
            px=x+side*span*.7;_poly(s,FOAM,px,198,d,[(-4,0),(-7,-height*.8),(0,-height),(8,-height*.63),(5,0)])
    elif n==13:  # Pearls skip away while their pond rings widen underfoot.
        radius=(13+35*fade)*power
        for j in range(2 if reduced else 3):
            rr=radius*(1-j*.23)
            pg.draw.ellipse(s,ABYSS,(round(x-rr),round(194-rr*.2),round(rr*2),round(rr*.4)),max(2,round(5*fade)))
            pg.draw.arc(s,FOAM,(round(x-rr*.78),round(194-rr*.12),round(rr*1.56),round(rr*.24)),pi,pi*2,2)
        for j in range(count):
            side=-1 if j%2 else 1;px=x+side*(8+(j//2)*12)*power
            py=190-(11+(j*9)%24)*fade;rr=3+(j%3)
            pg.draw.circle(s,ABYSS,(round(px),round(py)),rr+2)
            pg.draw.circle(s,(COLOR,FOAM,WHITE)[j%3],(round(px),round(py)),rr)
            pg.draw.circle(s,WHITE,(round(px-1),round(py-1)),max(1,rr//3))
    elif n==16:  # The bell body rings outward; full effects add more scattered droplets.
        radius=(19+24*fade)*power;cy=180
        pg.draw.ellipse(s,ABYSS,(round(x-radius*1.55),round(cy-radius*1.25),round(radius*3.1),round(radius*2.5)),max(3,round(6*fade)))
        _resonance_bell(s,x,cy,d,radius)
        for j in range(count):
            a=tau*j/count-t*.6;px=x+cos(a)*radius*1.55;py=cy+sin(a)*radius*1.2
            _poly(s,FOAM,px,py,d,[(-2,-4),(0,-8),(3,-3),(1,4),(-1,3)])
    elif n==18:  # Three dragon heads snap forward from braided water coils.
        for head in range(3 if reduced else 5):
            side=(head-1) if count==3 else (head-2)
            cx=x+d*(8+head*5)*fade;cy=176+side*10*fade
            r=(9+15*fade)*power
            for j in range(8 if reduced else 13):
                q=j/(7 if reduced else 12);bx=cx-d*q*r*1.6;by=cy+sin(q*tau*1.4+t*8+head)*r*.55
                pg.draw.circle(s,ABYSS,(round(bx),round(by)),max(2,round((5-2*q)*fade+2)))
                pg.draw.circle(s,(DEEP,COLOR,FOAM)[head%3],(round(bx),round(by)),max(1,round((4-2*q)*fade+1)))
            _poly(s,ABYSS,cx,cy,d,[(-4,-5),(5,-7),(13,-3),(18,0),(10,4),(1,5),(-4,3)])
            _poly(s,(DEEP,COLOR,FOAM)[head%3],cx,cy,d,[(-2,-3),(6,-5),(13,-2),(16,0),(9,2),(1,3)])
            _dot(s,WHITE,cx,cy,d,7,-3,1.5)


def impact(s,x,d,t,w,n,reduced):
    # Small fans jet forward, then fall. Keep the main silhouette open.
    k=max(0,1-t/.42)
    if n in CAMPAIGN_DESIGNS:
        _campaign_impact(s,x,d,t,w,n,k,reduced)
        return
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
