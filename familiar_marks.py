"""Elemental silhouettes behind the summons. Local floor 200, positive X forward."""
from math import cos, sin, pi
import pygame


def _sat(x):
    return min(1., max(0., x))


def _claw(s, dt, p, alpha):
    # Three staggered cuts rush down the diagonal and leave a scorched furrow.
    for j in (-1,0,1):
        end = _sat((dt+.107-.012*j)/.094)
        if not end:
            continue
        tail = _sat((dt-.035)/.26)**.76
        x0 = 105+j*26
        def point(u):
            return x0 + 108*u - 20*sin(pi*u), 74+abs(j)*13+(125-abs(j)*13)*u
        edge = [point(tail+(end-tail)*i/10) for i in range(11)]
        if tail < end:
            for width, c in ((7,(53,22,41)),(4,(198,67,12)),(2,(255,159,31)),(.8,(255,227,125))):
                side = [width*(1-p)**.6*(.14+sin(pi*i/10)**.63) for i in range(11)]
                pygame.draw.polygon(s,(*c,alpha),[(x+r,y-.48*r) for (x,y),r in zip(edge,side)]+
                                    [(x-r,y+.48*r) for (x,y),r in reversed(list(zip(edge,side)))])
        if dt < 0:
            continue
        x = x0+108
        tip = x + 46*(1-(1-p)**5)
        pygame.draw.polygon(s,(56,24,35,alpha),[(x-18,186),(x+5,196),(tip,202),(x,205)])
        pygame.draw.lines(s,(255,196,39,alpha),False,[(x-16,183),(x,201),(tip,202)],2)
        if p < .46 and j != 0:
            flicker = 5*sin(j*8+int(dt*27))
            bolt=[(x,199),(x+15,174),(x+9,173),(x+33+flicker,138),(x+29,152),(x+50,122+flicker)]
            for width,c in ((4,(105,47,28)),(2,(226,128,20)),(1,(255,217,111))):
                pygame.draw.lines(s,(*c,alpha),False,bolt,width)


def _ice(s, dt, p, alpha):
    # Frost teeth lean in from opposing banks. The near face splits in two.
    rise = _sat((dt+.21)/.21)**2
    for sign in (-1,1):
        for j,(height,base) in enumerate(((56,48),(82,69),(38,82))):
            x=200+sign*(base+18*(1-rise))
            h=height*(.77*rise+.23*min(1,p*9))*(1-_sat((p-.52)*2.08)**2)
            skew=sign*(20-51*rise-(j==1)*9)
            tip=(x+skew,201-h)
            left=(x-13,201);right=(x+13,201)
            shoulder=(x+skew*.69+sign*9,201-h*.68)
            back=(x+skew*.45-sign*12,201-h*.47)
            joint=(x+skew*.45,201-h*.34)
            pygame.draw.polygon(s,(24,64,154,alpha),[left,back,tip,shoulder,right] if sign>0 else [right,back,tip,shoulder,left])
            pygame.draw.polygon(s,(64,163,243,alpha),[(x+sign*12,201),shoulder,tip,joint])
            pygame.draw.polygon(s,(151,233,255,alpha),[joint,tip,back])
            pygame.draw.lines(s,(148,223,255,alpha),False,[back,tip,shoulder],1)
            pygame.draw.line(s,(110,226,255,alpha),joint,(x+sign*4,200),2)
            if dt>=0:
                u=200+sign*(base+32*p)
                v=167-45*j/2-195*p*(1-p)
                pygame.draw.polygon(s,(132,234,255,alpha),[(u-4,v),(u+sign*6,v-12),(u+4,v+2),(u,v+6)])


def _fire(s, dt, p, alpha):
    # Flight feathers open in a fan. Each separates into a rising ember.
    spread = .65*_sat((dt+.18)/.18)**2+.35*(1-(1-p)**6)
    for sign in (-1,1):
        for j in range(6):
            base = 200+sign*(12+j*4)
            y = 190-j*4
            x = 200+sign*(27+spread*(54+7*j))
            v = 193-(13+13*j)*spread-30*p-6*sin(j*2.4+p*9)
            for width,c in ((10,(87,16,36)),(7,(192,37,18)),(4,(254,91,22)),(1,(255,181,53))):
                r=width*spread*(1-p**2)
                mid=base+(x-base)*.66
                yy=y+(v-y)*.54+8
                pygame.draw.polygon(s,(*c,alpha),[(base,y),(mid-sign*r*.54,yy-r),
                    (x-sign*14,v+19-r*.5),(x,v),(x-sign*6,v+23),(mid+sign*r,yy+r)])
            if dt>=0:
                u=x-sign*(16+j*4)+sign*22*sin(6*p+j)
                h=v-14-43*p
                pygame.draw.polygon(s,(255,93,16,alpha),[(u,h),(u+sign*3,h+9),(u-sign*7,h+22),(u-4*sign,h+7)])
                pygame.draw.line(s,(255,218,64,alpha),(u,h+5),(u-sign*6,h+19),2)


def _wave(s, dt, p, alpha):
    # A single overturning breaker. The water climbs, curls and falls forward.
    rise=_sat((dt+.22)/.22)
    close=_sat((p-.14)/.76)
    x=124+125*rise+68*p
    top=201-(31+82*rise)*(1-close**2)
    depth=201-top
    rim=[]
    for i in range(29):
        a=pi+i*.154
        r=depth*(.51-.009*i)
        rim.append((x+r*cos(a)+19*close,top+depth*.44+r*sin(a)))
    crest=[(x-126,202),(x-89,191),(x-66,183),*rim,
           (x+17,top+depth*.29),(x-3,top+depth*.32),
           (x-16,top+depth*.53),(x-12,top+depth*.76),(x+14,197),(x+47,202)]
    pygame.draw.polygon(s,(14,63,137,alpha),crest)
    pygame.draw.lines(s,(32,152,214,alpha),False,crest[:23],12)
    pygame.draw.lines(s,(67,214,246,alpha),False,crest[:27],7)
    pygame.draw.lines(s,(137,229,246,alpha),False,crest[:32],1)
    for i,(u,v) in enumerate(rim[3:27]):
        if i%3==0:
            pygame.draw.circle(s,(206,255,255,alpha),(round(u),round(v)),3+i%4)
        if i%2==0:
            q=(p*(1.2+.06*i)+i*.07)%1
            pygame.draw.circle(s,(145,244,255,alpha),
                               (round(u+34*q),round(v-(14+i%7)*4*q*(1-q))),1+i%3)
    for i in range(3):
        line=[(x-106+25*i,199),(x-59+14*i,185),(x-41+8*i,top+depth*.65),
              (x-28+7*i,top+depth*.32),(x-13+6*i,top+depth*.23)]
        pygame.draw.lines(s,(84,213,249,alpha),False,line,2)


_MARKS = {'STORM':_claw, 'ICE':_ice, 'FIRE':_fire, 'WATER':_wave}


def draw(s,school,t,beat,hit):
    mark = _MARKS.get(school)
    dt = t-beat
    if not mark or dt < -.22 or dt >= .46 or (not hit and dt >= 0):
        return
    p = _sat(dt/.46)
    alpha = round(224*_sat((dt+.22)/.22)**1.35*(1-_sat((p-.26)/.74)))
    if alpha:
        mark(s,dt,p,alpha)

