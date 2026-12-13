"""Eight hybrid spells. Coordinates are relative to the point of impact, +y up."""
from math import cos, pi, sin, tau
import river_dragon
from lab_elements import BEATS, PALE, diamond, ease, impact, line, oval, poly, sat

INK = (19, 20, 44)
GOLD = (255, 197, 84)
CYAN = (111, 248, 249)
PINK = (255, 90, 159)


def spark(s, c, x, y, r):
    poly(s, c, (x-r,y), (x-1,y+1), (x,y+r*1.6), (x+1,y+1),
         (x+r,y), (x+1,y-1), (x,y-r*1.6), (x-1,y-1))


def steam_dragon(s, t):
    beats = BEATS['STEAM_DRAGON']
    jade, frost = (43,164,180), (211,255,240)
    river_dragon.draw(s, 'STEAM', t, beats, scale=.97)
    for i,b in enumerate(beats):
        a = t-b
        impact(s,0,a,(frost,jade,GOLD),70+i*7)
        if 0<=a<.8:
            for j in range(12):
                p = sat(a/.8)
                x = (-1 if j%2 else 1)*(11+ease(p)*(j*6+23))
                y = 4+p*p*(32+12*(j%4))
                r = (6+j%5)*sin(pi*p)**.5
                oval(s,(*frost,round(200*(1-p))),x,y,r+2,r)
                oval(s,(*jade,round(100*(1-p))),x,y-3,r,r*.68)


SPECTRUM = (PINK, GOLD, (102,252,189), CYAN, (154,144,255), (238,112,246))


def prism_catastrophe(s,t):
    beats = BEATS['PRISM_CATASTROPHE']
    h = 105+6*sin(t*5)
    shatter = ease((t-beats[-1])/.62)
    r = 33*ease(t/.46)*(1-shatter)
    for i,c in enumerate(SPECTRUM):
        a = i*tau/6+t*.85
        x,y = cos(a)*(51+42*shatter),h+sin(a)*(39+19*shatter)-55*shatter
        diamond(s,INK,x,y,6,10)
        diamond(s,c,x,y,4,8)
        line(s,PALE,1,(x-2,y),(x,y+6))
    for i,c in enumerate(SPECTRUM):
        a = t*3+i*tau/6
        if sin(a+pi/6)>0:
            continue
        x1,x2 = r*cos(a),r*cos(a+pi/3)
        poly(s,c,(0,h+1.3*r),(x1,h),(x2,h))
        poly(s,tuple(v//2 for v in c),(0,h-1.2*r),(x1,h),(x2,h))
        line(s,PALE,1,(0,h+1.3*r),(x1,h),(0,h-1.2*r),(x2,h))
    for i,b in enumerate(beats):
        a = t-b
        if -.24<a<.18:
            q = sat(1-abs(a)/.24)
            x = (-68,53,-34,0)[i]
            for k,c in enumerate(SPECTRUM):
                offset = (k-2.5)*(1+4*q)
                line(s,c,1+5*q,(0,h),(x+offset,60),(offset*(1 if i<3 else 3),4))
            line(s,PALE,1+5*q,(0,h),(x,60),(0,4))
            spark(s,PALE,x,60,13*q)
        impact(s,0,a,(PALE,SPECTRUM[i],SPECTRUM[i+1]),70)
    if shatter:
        for i in range(22):
            d = i*2.4
            spark(s,SPECTRUM[i%6],81*shatter*cos(d),h+shatter*(46*sin(d)-49),2+i%4)


def plasma_rift(s,t):
    beats = BEATS['PLASMA_RIFT']
    purple = (117,49,198)
    r = ease(t/.48)*(1-.93*ease((t-beats[-1])/.58))
    for i,b in enumerate(beats):
        d = 1 if i else -1
        a = t-b
        if a<-.72:
            continue
        q = r*ease((a+.72)/.49)
        c = CYAN if i else PINK
        pts = [(d*(k-5)*18*q,45+(k-5)*9*q) for k in range(11)]
        for color,w in ((purple,23),(c,17),(INK,13)):
            poly(s,color,pts[0],(0,45+w*q),pts[-1],(0,45-w*q))
        for side in (-1,1):
            path = [(x,y+q*side*(8+4*sin(t*30+k*17))*sin(k*pi/10)) for k,(x,y) in enumerate(pts)]
            line(s,c,3,*path)
            line(s,PALE,1,*path)
            for j in range(5):
                u = (j/5+t*.91)%1
                x,y = path[2*j+1]
                reach = q*side*(13+20*u)
                line(s,(*c,round(230*(1-u))),1,(x,y),(x-reach*.52,y+reach*.77),
                     (x-reach*.32,y+reach*.66),(x-reach*.73,y+reach))
                diamond(s,c,x-reach*.73,y+reach,2*q,3*q)
        if -.19<a<.25:
            fork = [(sin(j*19+int(t*22))*j,45-5*j) for j in range(9)]+[(0,0)]
            line(s,c,9,*fork)
            line(s,PALE,3,*fork)
            spark(s,PALE,0,45,26*(1-sat(abs(a)/.24)))
        impact(s,0,a,(PALE,c,purple),81)


def glacier_break(s,t):
    beats = BEATS['GLACIER_BREAK']
    cold, deep = (79,161,228), (29,63,126)
    oval(s,deep,0,2,83*ease(t/.5),7,2)
    for i,b in enumerate(beats):
        a = t-b
        if a<-.6:
            continue
        for d in (-1,1):
            x = d*(79-55*sat((a+.28)/.28)**2+22*ease(a/.24))
            h = (76+17*i)*ease((a+.6)/.38)*(1-ease(a/.33))
            if h>1:
                for j in (1,-1,0):
                    u = x+17*j
                    v = h*(1-.4*abs(j))
                    tip = (u-d*.25*v,v)
                    poly(s,deep,(u-20,0),(u-18,v*.68),tip,(u+17,v*.52),(u+18,0))
                    poly(s,cold,(u-14,1),tip,(u+12,v*.48),(u+16,3))
                    poly(s,CYAN,(u-14,2),tip,(u+3,v*.45))
                    line(s,PALE,2,(u-15,4),tip,(u+12,v*.48))
            if 0<=a<.76:
                p = a/.76
                for j in range(9):
                    u,v = d*(12+j*12)*p, 5+(60+23*(j%4))*4*p*(1-p)
                    diamond(s,CYAN if j%2 else cold,u,v,3,5+j%5)
                    line(s,PALE,1,(u,v+4),(u+2,v))
        impact(s,0,a,(PALE,CYAN,cold),84)


def thunder_root(s,t):
    beats = BEATS['THUNDER_ROOT']
    green, moss = (149,248,102), (36,109,90)
    for i in range(7):
        x = (i-3)*18
        h = (120-abs(x))*ease((t-abs(x)*.004)/.36)*(1-.9*ease((t-1.66)/.53))
        branch = [(x*j/8+8*sin(j*1.5+i+t*3),j*h/8) for j in range(9)]
        for j in range(8):
            line(s,INK,12-j,branch[j],branch[j+1])
            line(s,moss,9-j,branch[j],branch[j+1])
            line(s,green,1,branch[j],branch[j+1])
            if j in (4,6,7):
                u,v = branch[j]
                d = 1 if (j+i)%2 else -1
                poly(s,green,(u,v),(u+d*4,v+9),(u+d*17,v+12),(u+d*10,v+2))
                line(s,moss,1,(u,v),(u+d*13,v+9))
        for k,b in enumerate(beats):
            a = t-b
            if -.15<a<.2 and (i+k)%2==0:
                line(s,GOLD,5,*branch)
                line(s,PALE,2,*branch)
                u,v = branch[-1]
                spark(s,GOLD,u,v,8)
                line(s,CYAN,2,(0,154),(u*.3,v+22),(u-8,v+21),(u,v))
    for b in beats:
        impact(s,0,t-b,(PALE,GOLD,green),75)


def eclipse_dive(s,t):
    a = t-BEATS['ECLIPSE_DIVE'][0]
    red = (212,49,84)
    p = sat((a+.36)/.36)**2
    x,y = -52*(1-p),24+97*(1-p)
    r = 28*ease(t/.31)*(1-.9*ease((a-.12)/.41))
    for d in (-1,1):
        for i in range(8):
            u,v = d*(108-i*8)*r/28,(40-i*10+(48-i*2)*p)*r/28
            root = x+d*r*.6,y+r*(.59-i*.16)
            tip = x+u,v+y
            elbow = x+u*.54,y+v*.48+r*.3
            edge = x+u*.67,y+v*.57-r*.42
            poly(s,red,root,elbow,tip,edge,(root[0],root[1]-r*.46))
            poly(s,INK,root,elbow,(x+u*.93,y+v-r*.02),edge)
            line(s,PINK,1,root,elbow,tip)
            line(s,GOLD,1,tip,(x+u*.83,y+v*.78-r*.14))
    for c,k in ((red,1.2),(GOLD,1.09),(INK,1)):
        oval(s,c,x,y,r*k,r*k)
    diamond(s,PINK,x,y,r*.88,r*.28)
    diamond(s,INK,x,y,r*.18,r*.36)
    impact(s,0,a,(GOLD,PINK,red),100)
    if a>=0:
        for i in range(27):
            f = i*2.4
            p = ease(a/.59)
            u = (76+25*sin(i))*p*cos(f)
            v = (55+42*abs(sin(f)))*p+14*sin(f+t*3)-28*a
            poly(s,red if i%3 else PINK,(u,v),(u+7*cos(f),v-11),(u-3,v-4))


def void_torrent(s,t):
    beats = BEATS['VOID_TORRENT']
    violet = (167,95,233)
    r = ease(t/.36)*(1-.94*ease((t-beats[-1])/.73))
    for i in range(5):
        pts = []
        for j in range(27):
            u = j/26
            a = t*8+i*tau/5-u*5
            w = 13+u*u*68
            pts.append((w*r*cos(a),4+r*(97*u+w*.26*sin(a))))
        line(s,INK,12,*pts)
        line(s,violet if i%2 else (50,110,184),6,*pts)
        line(s,CYAN if i%2 else (214,173,252),1,*pts)
    oval(s,violet,0,4+101*r,82*r,24*r)
    oval(s,INK,0,4+102*r,76*r,20*r)
    for i in range(18):
        a = t*6+i*2.4
        u = (i/18+t*.94)%1
        x,y = r*cos(a)*(105-u*84),r*(6+105*u+14*sin(a))
        diamond(s,CYAN if i%3 else violet,x,y,2,3)
    for b in beats:
        a = t-b
        if -.27<a<.13:
            u = sat(-a/.27)
            oval(s,CYAN,0,5+101*u,28+44*u,5+14*u,3)
        impact(s,0,a,(CYAN,violet,INK),75)


def astral_orbit(s,t):
    beats = BEATS['ASTRAL_ORBIT']
    h = 67
    r = ease(t/.38)*(1-.84*ease((t-beats[-1])/.72))
    for i,b in enumerate(beats):
        c = SPECTRUM[i]
        d = i*pi/5
        def orbit(a):
            x,y = cos(a)*92*r,sin(a)*29*r
            return x*cos(d)-y*sin(d),h+(x*sin(d)+y*cos(d))*.67
        line(s,(*c,155),1,*[orbit(tau*j/52) for j in range(53)])
        a = t-b
        if a<.18:
            path = []
            for j in range(14):
                lag = j*.014
                p = sat((a-lag+.21)/.21)**2
                x,y = orbit((t-lag)*4+i*1.3)
                path.append((x*(1-p),5*p+y*(1-p)))
            line(s,c,4,*path)
            line(s,PALE,1,*path)
            x,y = path[0]
            oval(s,INK,x,y,9,9)
            oval(s,c,x,y,7,7)
            spark(s,PALE,x-2,y+2,5)
        impact(s,0,a,(PALE,c,GOLD),71)
    oval(s,INK,0,h,21*r,21*r)
    oval(s,GOLD,0,h,19*r,19*r,2)
    for i in range(8):
        d = t*2+i*pi/4
        w = r*(34 if i%2 else 19)
        poly(s,GOLD,(w*cos(d),h+w*sin(d)),(6*cos(d-.79),h+6*sin(d-.79)),
             (6*cos(d+.79),h+6*sin(d+.79)))
    spark(s,PALE,0,h,r*12)


RENDERERS = {
    'STEAM_DRAGON': steam_dragon,
    'PRISM_CATASTROPHE': prism_catastrophe,
    'PLASMA_RIFT': plasma_rift,
    'GLACIER_BREAK': glacier_break,
    'THUNDER_ROOT': thunder_root,
    'ECLIPSE_DIVE': eclipse_dive,
    'VOID_TORRENT': void_torrent,
    'ASTRAL_ORBIT': astral_orbit,
}

