"""Reusable, beat-synchronized elemental and fusion VFX for the training room."""
from math import cos, pi, sin, tau
import river_dragon
import pygame

DURATION = 2.45
BEATS = {
    'MAGMA_CORE': (.64, 1.02, 1.40), 'PERMAFROST': (.72,),
    'STORM_CAGE': (.56, .84, 1.12, 1.40), 'LEVIATHAN': (.68, 1.02, 1.36),
    'GALE_REAPERS': (.42, .67, .92, 1.17, 1.42), 'STONE_TITAN': (.62, 1.08, 1.54),
    'SOLAR_FLARE': (.88,), 'UMBRAL_GRASP': (.60, 1.05, 1.50),
    'STEAM_DRAGON': (.72, 1.13, 1.54), 'PRISM_CATASTROPHE': (.58, .82, 1.06, 1.30),
    'PLASMA_RIFT': (.70, 1.20), 'GLACIER_BREAK': (.62, 1.00, 1.38),
    'THUNDER_ROOT': (.55, 1.02, 1.49), 'ECLIPSE_DIVE': (.80,),
    'VOID_TORRENT': (.52, .86, 1.20, 1.54), 'ASTRAL_ORBIT': (.48, .72, .96, 1.20, 1.44),
}
PALE = (255, 250, 231)

def sat(v): return max(0., min(1., v))
def ease(v): return 1 - (1-sat(v))**3
def pt(x,y): return 200+round(x), 204-round(y)
def poly(s,c,*pts): pygame.draw.polygon(s,c,[pt(x,y) for x,y in pts])
def line(s,c,w,*pts):
    if len(pts)>1: pygame.draw.lines(s, c, False, [pt(x,y) for x,y in pts], max(1,round(w)))
def oval(s,c,x,y,rx,ry,w=0):
    px,py=pt(x,y); r=(px-round(rx),py-round(ry),max(1,round(rx*2)),max(1,round(ry*2)))
    pygame.draw.ellipse(s,c,r,max(0,round(w)))
def diamond(s,c,x,y,rx,ry=None):
    ry=rx if ry is None else ry
    poly(s,c,(x,y+ry),(x+rx,y),(x,y-ry),(x-rx,y))
def rune(s,c,x,y,r,n=8):
    oval(s,c,x,y,r,r*.37,1); oval(s,c,x,y,r*.72,r*.27,1)
    for i in range(n):
        a=tau*i/n; x1=x+cos(a)*r*.82; y1=y+sin(a)*r*.31
        x2=x+cos(a)*r; y2=y+sin(a)*r*.37
        line(s,c,1,(x1,y1),(x2,y2))
        if i%2==0: diamond(s,c,x2,y2,2,3)
def impact(s,x,age,cols,size=68):
    if not 0<=age<.34:return
    p=ease(age/.22); r=8+size*p
    oval(s,(*cols[1],155),x,2,r,7*(1-age/.4),max(1,4*(1-age/.34)))
    oval(s,(*cols[2],225),x,3,r*.62,3.5*(1-age/.4),1)
    for i in range(9):
        a=tau*i/9+.12; d=r*(1-age/.4)
        poly(s,cols[i%len(cols)],(x+3*cos(a),5+2*sin(a)),(x+d*cos(a),4+d*.35*sin(a)),
             (x+(d+12)*cos(a+.05),2+(d+12)*.35*sin(a+.05)))
    if age<.055: diamond(s,PALE,x,16,round(20*(1-age/.055)),7)

def magma(s,t):
    hot, lava, ember, crust = (255,232,133), (255,112,31), (185,43,23), (61,27,38)
    beats = BEATS['MAGMA_CORE']
    pulse = max(1-sat(abs(t-b)/.18) for b in beats)
    radius = 24+52*ease(t/beats[0])
    oval(s,crust,0,4,radius,11)
    oval(s,lava,0,5,radius*.93,8,2)
    for i in range(11):
        x = (i-5)*radius/6
        h = 5+(3+i%4)*abs(sin(t*7+i*4))*(1+pulse)
        poly(s,ember,(x-8,4),(x-5,h),(x+5,h+7),(x+10,4))
        line(s,hot,1,(x-6,4),(x,h-2),(x+6,4))
    for i,b in enumerate(beats):
        age = t-b
        if age < -.64 or age > .68: continue
        # Molten cores orbit the vent before dropping into it.
        if age < 0:
            phase = (age+.64)/.64
            a = phase*4.1+i*tau/3
            x,y = 72*cos(a)*(1-phase**5), 15+(74+19*sin(a))*(1-phase**5)
            oval(s,crust,x,y,15,15)
            oval(s,lava,x,y+1,12,12)
            oval(s,hot,x-2,y+3,7,7)
            for j in range(5):
                theta = a+j*tau/5
                diamond(s,crust,x+11*cos(theta),y+10*sin(theta),3,4)
            continue
        for j in range(9):
            p = sat(age/.56)
            x = (j-4)*(9+13*p)
            h = (1-p)**2*(99-12*abs(j-4)+17*sin(j*7+t*17))
            if h > 2:
                for k,col in enumerate((ember,lava,hot)):
                    w = (13-4*k)*(1-p)
                    tip = h*(1-.19*k)
                    poly(s,col,(x-w,3),(x-w*.6,tip*.38),(x+7*sin(t*8+j),tip),
                         (x+w*.4,tip*.66),(x+w,3))
            v = age/.68
            y = 4+4*v*(1-v)*(60+(j*31)%59)
            diamond(s,crust,x,y,4,6)
            diamond(s,lava,x-1,y+1,2,3)
        impact(s,0,age,(hot,lava,ember),74+8*i)

def permafrost(s,t):
    ice,edge,deep = (105,211,255),(231,253,255),(34,85,157)
    age = t-BEATS['PERMAFROST'][0]
    q = ease(t/.72)
    rune(s,(169,238,255,180),0,4,14+65*q,12)
    # A six-armed snowflake locks into place before the ice breaks through.
    r = 7+37*q-42*ease(max(age,0)/.26)
    if r>2:
        for i in range(6):
            a = tau*i/6+pi/2+1.7*(1-q)
            x,y = r*cos(a),r*sin(a)
            line(s,ice,3,(0,64),(x,64+y))
            for d in (-1,1):
                line(s,edge,2,(x*.55,64+y*.55),(x*.74+d*y*.22,64+y*.74-d*x*.22))
            diamond(s,edge,x,64+y,2,4)
    for i in (-3,3,-2,2,-1,1,0):
        x=18*i
        rise = ease((age+.085+.026*abs(i))/.105)*(1-ease((age-.5-.12*abs(i))/.85))
        h=4+rise*(120-abs(i)*24)
        tip=x+i*11
        w=5+rise*(14-abs(i)*2)
        poly(s,deep,(x-w,0),(x-w,h*.53),(tip,h),(x+w,h*.66),(x+w,0))
        poly(s,ice,(x-w+2,2),(x-w+2,h*.51),(tip,h-3),(x+3,h*.29),(x-2,1))
        poly(s,edge,(x-w+2,h*.5),(tip,h-3),(x+2,h*.43))
        line(s,ice,1,(tip,h-2),(x+w-1,h*.64),(x+4,h*.29))
    impact(s,0,age,(edge,ice,deep),89)
    if 0<=age<1.5:
        for i in range(19):
            p = sat(age/(.63+.045*i))
            if p>=1: continue
            x = (i-9)*(3+9*p)
            y = 5+4*p*(1-p)*(40+i*47%93)
            diamond(s,edge if i%3==0 else ice,x,y,2,4+i%5)

def storm_cage(s,t):
    blue,cyan,gold = (55,127,255),(153,236,255),(255,228,139)
    beats = BEATS['STORM_CAGE']
    charge = ease(t/.42)*(1-ease((t-beats[-1]-.14)/1.1))
    rune(s,(60,140,239,148),0,5,77*charge+3,8)
    if charge<.08:
        return
    for i in range(9):
        x = (i-4)*16*charge
        y = 108+15*cos(i*.77+3)+4*sin(i+t*5)
        r = (18+i%3*4)*charge
        oval(s,(26,37,82,220),x,y,r,r*.78)
        oval(s,(48,66,133,235),x,y+6,r*.96,r*.58)
        line(s,blue,2,(x-r*.5,y-r*.48),(x,y-r*.67),(x+r*.65,y-r*.56))
    for side in (-1,1):
        x=side*73
        h=93*charge
        poly(s,(23,47,99),(x-8,1),(x-4,h*.74),(x,h),(x+5,h*.73),(x+9,1))
        line(s,blue,3,(x,3),(x,h))
        diamond(s,cyan,x,h*.72,3,8)
    for i,b in enumerate(beats):
        age = t-b
        x = (-48,43,-18,0)[i]
        if -.26<age<.19:
            p = sat((age+.26)/.26)**3
            flicker = int(t*26)
            pts = [(x*.8,98)]
            for j in range(1,10):
                y = 98-95*p*j/9
                dx = 0 if j==9 else (10+4*j%5)*sin(3.9*j+i+flicker)
                pts.append((x+dx,y))
            power = (1-sat(age/.19))*(1 if age>=0 else .28)
            for j,d in ((2,1),(4,-1),(6,1)):
                u,v=pts[j]
                line(s,cyan,1,(u,v),(u+21*d,v-3),(u+17*d,v-11),(u+32*d,v-19))
            line(s,(22,58,156),15*power,*pts)
            line(s,blue,9*power,*pts)
            line(s,cyan,5*power,*pts)
            line(s,PALE,2*power,*pts)
            if age>=0:
                for side in (-1,1):
                    line(s,gold,2,(x,3),(x+side*15,18),(x+side*24,13),(side*73,29))
        impact(s,x,age,(cyan,blue,gold),55+6*i)

def leviathan(s,t):
    teal,foam,deep = (35,181,198),(207,255,246),(22,73,120)
    beats=BEATS['LEVIATHAN']
    emerge = ease(t/.46)*(1-ease((t-beats[-1]-.14)/.64))
    river_dragon.draw(s, 'WATER', t, beats, scale=.97)
    for b in beats:
        age=t-b
        impact(s,0,age,(foam,teal,deep),81)
        if 0<=age<.59:
            u=age/.59
            for j in range(14):
                x=(-1 if j%2 else 1)*u*(42+13*(j%7))
                y=5+4*u*(1-u)*(26+j*37%48)
                diamond(s,foam if j%3==0 else teal,x,y,2,5)
    oval(s,(119,229,235,180),0,2,48+42*emerge,5+4*emerge,2)

def gale_reapers(s,t):
    mint,pale,teal=(91,235,208),(230,255,240),(30,121,139)
    beats=BEATS['GALE_REAPERS']
    rune(s,(91,235,208,135),0,5,64,10)
    for i,b in enumerate(beats):
        age=t-b
        if not -.43<=age<.42: continue
        sign=(-1)**i
        p=sat((age+.43)/.43)
        x=sign*(95*(1-p**3)-85*ease(age/.42))
        y=29+52*(1-p)+42*ease(age/.42)
        radius=30+14*sin(pi*p)
        a0=pi*.8+1.35*p+ease(age/.42)
        outer=[]
        inner=[]
        for j in range(23):
            a=a0+j*.16
            w=(12+4*(i==4))*sin(pi*j/22)
            outer.append((x+sign*radius*cos(a),y+radius*sin(a)))
            inner.append((x+sign*(radius-w)*cos(a),y+(radius-w)*sin(a)))
        poly(s,teal,*outer,*reversed(inner))
        line(s,mint,4,*outer[3:-3])
        line(s,pale,1,*outer)
        for n in range(3):
            line(s,(*mint,150-38*n),1,*[(u+sign*n*7,v-4*n) for u,v in outer[6:18]])
        impact(s,0,age,(pale,mint,teal),53+4*i)

def stone_titan(s,t):
    rock,edge,magma,ink=(128,107,91),(225,186,141),(255,134,61),(44,33,42)
    beats=BEATS['STONE_TITAN']
    b=min(beats,key=lambda v:abs(t-v))
    age=t-b
    # The knuckles stay above the ground plane. Each strike recoils separately.
    lift = 1-sat(1+age/.21)**3 if age<0 else ease((age-.05)/.18)
    y=3+77*lift+88*ease((t-beats[-1]-.26)/.55)
    x=8*sin(t*7)*lift
    rune(s,(*magma,160),0,4,68,10)
    poly(s,ink,(x-38,y+18),(x-28,y+82),(x+24,y+88),(x+42,y+22),(x+19,y+5))
    for n in range(2):
        h=y+49+n*19
        poly(s,ink,(x-37,h),(x-33,h+18),(x+33,h+22),(x+36,h+3))
        poly(s,rock,(x-34,h+2),(x-30,h+16),(x+30,h+19),(x+33,h+5))
        line(s,edge,2,(x-30,h+16),(x+30,h+19))
        line(s,magma,2,(x-26,h+9),(x-7,h+10),(x,h+5),(x+6,h+10),(x+27,h+11))
    for j in range(4):
        u=x-30+19*j
        v=y+abs(j-1)*2
        poly(s,ink,(u-11,v+6),(u-9,v+39),(u-4,v+49),(u+8,v+45),(u+11,v+7),(u+5,v),(u-6,v))
        poly(s,rock,(u-8,v+8),(u-7,v+38),(u-3,v+46),(u+6,v+42),(u+8,v+8),(u+3,v+4),(u-5,v+4))
        poly(s,edge,(u-8,v+9),(u-6,v+34),(u+3,v+39),(u-3,v+12))
        line(s,magma,1,(u-8,v+18),(u-1,v+24),(u+5,v+20))
    poly(s,ink,(x+46,y+28),(x+33,y+56),(x+2,y+47),(x-3,y+33),(x+19,y+26),(x+26,y+13),(x+39,y+14))
    poly(s,rock,(x+42,y+28),(x+31,y+52),(x+4,y+44),(x+2,y+35),(x+21,y+29),(x+28,y+17),(x+36,y+18))
    line(s,edge,3,(x+4,y+40),(x+30,y+48),(x+39,y+31))
    for i,b in enumerate(beats):
        age=t-b
        impact(s,0,age,(edge,rock,magma),78+9*i)
        if not 0<=age<.61: continue
        p=age/.61
        for j in range(14):
            u=(-1 if j%2 else 1)*(17+p*(53+j*31%57))
            v=5+4*p*(1-p)*(15+j*19%47)
            poly(s,ink,(u-6,v),(u,v+10),(u+6,v+6),(u+4,v-2))
            poly(s,rock,(u-3,v),(u,v+8),(u+5,v+5),(u+3,v))
            line(s,edge,1,(u-3,v),(u,v+8),(u+5,v+5))

def solar_flare(s,t):
    gold,sun,white=(236,142,31),(255,211,78),(255,250,211)
    beat=BEATS['SOLAR_FLARE'][0]
    age=t-beat
    charge=ease(t/beat)*(1-ease((age-.22)/.95))
    r=5+26*charge
    y=105
    for i in range(16):
        a=tau*i/16+.5*t
        outer=r*(1.55+.5*(i%2)+.14*sin(12*t+i))
        poly(s,gold,(r*.87*cos(a-.14),y+r*.87*sin(a-.14)),
             (outer*cos(a),y+outer*sin(a)),(r*.91*cos(a+.14),y+r*.91*sin(a+.14)))
        line(s,sun,1,(r*cos(a),y+r*sin(a)),(outer*.94*cos(a),y+outer*.94*sin(a)))
    oval(s,gold,0,y,r,r)
    oval(s,sun,0,y,r*.89,r*.89)
    oval(s,white,0,y,r*.64,r*.64)
    oval(s,sun,0,y,r*1.23,r*1.23,1)
    if -.21<age<.53:
        tip=104*(1-sat((age+.21)/.21)**3)
        w=(4+49*(1-ease(age/.53))) if age>=0 else 5
        for col,k in ((gold,1),(sun,.74),(white,.37)):
            poly(s,col,(-w*k,tip),(-w*.34*k,y),(w*.34*k,y),(w*k,tip))
        if age>=0:
            for side in (-1,1):
                for d in range(3):
                    x=side*w*(1.1+d*.4)
                    line(s,white,2,(x,2),(x*.6,67+d*9))
    impact(s,0,age,(white,sun,gold),105)
    if age>=0:
        for i in range(18):
            q=sat(age/(.66+.05*i))
            if q>=1: continue
            x=(i-9)*(4+7*q)
            diamond(s,sun if i%3 else white,x,3+4*q*(1-q)*(46+i*41%76),2,5)

def umbral_grasp(s,t):
    violet,pink,black=(136,64,199),(242,85,156),(34,19,55)
    beats=BEATS['UMBRAL_GRASP']
    rise=ease(t/.44)*(1-ease((t-beats[-1]-.16)/.57))
    grip=max(1-sat(abs(t-b)/.24)**.68 for b in beats)
    oval(s,(18,12,34,200),0,5,35+54*rise,8+7*rise)
    oval(s,(*violet,180),0,5,36+56*rise,9+7*rise,2)
    if rise<.1:
        return
    for side in (-1,1):
        x=side*(81-46*grip)
        y=5+rise*(39-21*grip)
        for col,w in ((violet,32),(black,27)):
            line(s,col,w,(side*67,4),(x+side*8,y*.56),(x,y))
        for j in range(4):
            u=x+side*(j*9-14)
            v=y+(33+13*sin(j*.95))*rise
            tip=(u-side*(21+8*grip),v-(8+23*grip)*rise)
            joint=(u-side*5,v)
            for col,w in ((violet,10),(black,7)):
                line(s,col,w,(x+side*4,y-5),(u,y+9),joint,tip)
            poly(s,pink,(tip[0]+side*6,tip[1]+3),tip,(tip[0]-side*8,tip[1]-10))
        diamond(s,violet,x,y,10,15)
        diamond(s,pink,x,y,6,10)
        diamond(s,black,x,y,2,7)
    for b in beats:
        age=t-b
        impact(s,0,age,(pink,violet,black),77)
        if 0<=age<.32:
            for i in range(5):
                x=(i-2)*15
                h=(1-age/.32)*(46-abs(x)*.5)
                poly(s,pink,(x-3,4),(x+8,h),(x+2,4))


_BASE = {'MAGMA_CORE': magma, 'PERMAFROST': permafrost, 'STORM_CAGE': storm_cage,
         'LEVIATHAN': leviathan, 'GALE_REAPERS': gale_reapers, 'STONE_TITAN': stone_titan,
         'SOLAR_FLARE': solar_flare, 'UMBRAL_GRASP': umbral_grasp}


def draw(surface, key, x, y, age, facing=1):
    """Render one local effect, anchored to ground at (x, y), time in seconds."""
    if not 0 <= age < DURATION or x < -200 or x > surface.get_width()+200:
        return
    renderer = _BASE.get(key)
    if renderer is None:
        from lab_fusions import RENDERERS
        renderer = RENDERERS[key]
    layer = pygame.Surface((401, 244), pygame.SRCALPHA)
    renderer(layer, age)
    # Break into floating motes after the final contact, even for short strikes.
    tail = (age - BEATS[key][-1]) / (DURATION - BEATS[key][-1])
    if tail > 0:
        from elemental_book import BOOK
        color = BOOK[key][2]
        for i in range(18):
            dx = ((i * 37) % 131 - 65) * (.5 + tail) + 6*sin(9*tail+i)
            dy = 6 + (22+i*19%56)*tail + 7*sin(i+3*tail)
            diamond(layer, color if i%4 else PALE, dx, dy, 1, 1+i%3)
    if facing < 0:
        layer = pygame.transform.flip(layer, True, False)
    layer.set_alpha(round(255 * min(sat(age/.075), sat((1-tail)/.65))))
    surface.blit(layer, (round(x)-200, round(y)-204))

