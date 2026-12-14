"""Signature elemental tracks behind the four spirit summons, in local pixels."""
from math import cos, sin, pi, tau
import pygame


def _sat(value):
    return max(0., min(1., value))


def _wind_slam(s, age):
    # Two pressure fronts strike the floor, throwing fragments of the blue tiles.
    u = _sat(age/.20)
    fade = 1-u*u
    progress = 1-(1-u)**3
    mint = (123,255,208,round(254*fade))
    core = (227,255,180,round(252*fade))
    for d in (-1,1):
        reach = 66+72*progress
        h = 7+31*(1-u)**2
        foot = 200+d*progress*85
        tip = 200+d*reach
        edge = [(foot,202),(tip-d*32,193-h*.24),(tip,194-h),
                (tip-d*9,191-h*.46),(tip+d*14,189-h*.42),
                (tip-d*13,200),(foot,205)]
        pygame.draw.polygon(s,(15,145,138,round(244*fade)),edge)
        pygame.draw.lines(s,mint,False,edge[:3],4)
        pygame.draw.lines(s,core,False,edge[:3],1)
        pygame.draw.lines(s,mint,False,edge[3:6],2)
        for j in range(8):
            # Different launch angles and speeds keep the fan from reading as a ring.
            speed = 37+(33*j+7*d)%76
            v = min(1.,.14+u*(1.04+.06*(j%3)))
            x = 200+d*(10+4*j+speed*v)
            y = 201-(15+(j*23+6*d)%47)*4*v*(1-v)
            r = (2+j%4)*(1-v*v)
            if r < .5:
                continue
            chip = [(x-r*1.3,y),(x-r*.5,y-r),(x+r*1.6,y-r*.7),(x+r*.6,y+r)]
            pygame.draw.polygon(s,(40,45,83,round(255*fade)),chip)
            pygame.draw.polygon(s,(86,128,162,round(246*fade)),chip[:3])
            pygame.draw.line(s,mint,chip[1],chip[2],1)
    if age < .09:
        for j in (-2,-1,0,1,2):
            h = (69-abs(j)*13)*(1-age/.09)**2
            x = 200+17*j
            pygame.draw.polygon(s,mint,[(x-10,202),(x+j*h*.4,199-h),(x+8,202)])
            pygame.draw.line(s,core,(x,201),(x+j*h*.35,199-h*.8),2)


def _wind(s, age):
    # The dive leaves two tapered wakes. On contact they split along the floor.
    if age < 0:
        p = (1+age/.15)**1.55
        x,y = 110+90*p,64+124*p
        for d in (-1,1):
            tip = [(110,64),(110+(45+d*15)*p,64+(62-d*10)*p),
                   (x,y),(110+(45+d*7)*p,64+(62-d*4)*p)]
            pygame.draw.polygon(s,(16,133,129,round(210*p)),tip)
            pygame.draw.lines(s,(157,255,214,round(255*p)),False,tip[:3],2)
        return
    if age < .18:
        q = 1-(1-age/.18)**3
        for d in (-1,1):
            r = d*(69+45*q)
            h = 48*(1-q)
            wing = [(200,199),(200+r*.46,194-h*.3),(200+r,192-h),
                    (200+r*.73,193-h*.24),(200+r*1.08,183-h*.24),
                    (200+r*.71,200),(200,205)]
            pygame.draw.polygon(s,(23,173,148,round(240*(1-q))),wing)
            pygame.draw.lines(s,(207,255,184,round(255*(1-q))),False,wing[:3],3)
            pygame.draw.lines(s,(89,255,208,round(240*(1-q))),False,wing[3:6],2)
    if age >= .45:
        _wind_slam(s,age-.45)
        return
    lift = sin(.5*pi*_sat((age-.025)/.195))
    fall = _sat((age-.245)/.205)**2.6
    power = 1-.50*fall
    top = 19+102*lift*(1-fall)
    # The descending stream narrows around the victims and accelerates with them.
    if age > .32:
        q = (age-.32)/.13
        for j in range(-2,3):
            x = 200+j*21
            y = 205-top+21-abs(j)*6
            start = (x+j*11,59+abs(j)*10+q*q*26)
            end = (200+j*15,min(201,y))
            w = 5+7*q
            mid = (x,start[1]*.4+end[1]*.6)
            pygame.draw.polygon(s,(10,137,134,round(204*q)),[start,(mid[0]-w,mid[1]),end,(mid[0]+w,mid[1])])
            pygame.draw.line(s,(166,255,204,round(250*q)),start,end,2)
    # A continuous taper connects the small foot of the funnel to its crest.
    for level in range(3):
        outside, inside = [], []
        for j in range(38):
            q = j/37
            v = (level+q)/3
            radius = (17+57*v**1.45)*power
            angle = q*tau + age*25 + level*.52
            x = 200+cos(angle)*radius+v*9
            y = 201-v*top+sin(angle)*radius*.14
            width = (8+13*v)*sin(pi*q)**.64*power
            outside.append((x,y-width))
            inside.append((x,y+width*.62))
        pygame.draw.polygon(s,(16,102,105,round(218*power)),outside+inside[::-1])
        pygame.draw.lines(s,(94,249,203,round(246*power)),False,outside,3)
        pygame.draw.lines(s,(224,255,183,round(222*power)),False,outside[8:24],1)
    for j in range(10):
        v = (age*2.5+j*.31)%1
        angle = age*20+1.71*j
        x = 200+v*9+cos(angle)*(24+v*57)*power
        y = 199-top*v+sin(angle)*12
        dx,dy = 7*sin(angle),-4-3*cos(angle)
        pygame.draw.polygon(s,(172,235,91,round(255*power)),
            [(x-dx,y-dy),(x-3,y-2),(x+dx,y+dy),(x+3,y+2)])


def _earth(s, t, age, power, u):
    # Low horizontal compression wave, then a travelling fault with stone slabs.
    if age < 0:
        for j in range(4):
            x = 40+(74*t+j*35)%114
            y = 192-j*9
            pygame.draw.polygon(s,(226,154,88,round(192*power)),
                               [(x-32,y),(x+9,y-2),(x+34,y),(x+11,y+2)])
        return
    for i in range(6):
        q = _sat(u*1.4+.42-.06*i)
        if q <= 0:
            continue
        x = 165+i*22+17*q
        height = (22,39,56,82,60,32)[i]*(1-(1-min(1,q*2))**3)*power
        shift = height*.42
        a,b = x+shift,201-height
        pygame.draw.polygon(s,(47,26,35),[(x-16,204),(a-14,b+5),(a+3,b-5),
                                          (a+18,b+3),(x+12,204)])
        pygame.draw.polygon(s,(140,77,53),[(x-12,201),(a-11,b+7),(a+10,b+11),(x+2,201)])
        pygame.draw.polygon(s,(221,150,81),[(a-11,b+6),(a+3,b-2),(a+14,b+3),(a+8,b+10)])
        pygame.draw.lines(s,(255,211,119),False,[(x-12,199),(a-11,b+6),(a+3,b-2)],2)
        pygame.draw.lines(s,(67,39,41),False,[(a+6,b+10),(a-4,b+17),(a,b+22)],2)
    for i in range(14):
        q = min(1.,u+.12)
        x = 202+(25+i*29%140)*q+13*i%72
        y = 197-(18+i*47%87)*4*q*(1-q)
        r = (2+i%5)*power
        pygame.draw.polygon(s,(89,48,38),[(x-r,y),(x,y-r),(x+1.5*r,y),(x+r*.4,y+1.4*r)])
        pygame.draw.polygon(s,(244,179,95),[(x-r,y),(x,y-r),(x+1.5*r,y)])


def _light(s, t, age, power, u):
    # The reflected antler seal opens along a shaft of sunlight.
    if age >= 0:
        for width,ink in ((32,(255,154,25,27)),(14,(255,194,62,57)),(3,(255,222,132,149))):
            r = width*power
            pygame.draw.polygon(s,ink,[(200-r*.52,10),(200+r*.52,10),(200+r,199),(200-r,199)])
    rx = round(18+59*power)
    gold = (232,144,41,round(198*power))
    pale = (255,217,117,round(208*power))
    pygame.draw.ellipse(s,gold,(200-rx,185,2*rx,20),2)
    for j in range(12):
        a=t*2+j*tau/12
        x,y=200+rx*cos(a),195+10*sin(a)
        pygame.draw.line(s,pale,(x-2,y-2),(x+2,y+2),1)
    for d in (-1,1):
        branch = [(200+d*x*power,195-y*power*.78) for x,y in
                  [(32,0),(58,24),(79,70),(74,110),(90,146),(86,161)]]
        for b in range(1,5):
            x,y = branch[b]
            dx = d*(19 if b%2 else -14)*power
            stem = [(x,y),(x+dx,y-16*power),(x+dx*1.27,y-36*power)]
            pygame.draw.lines(s,gold,False,stem,3)
            pygame.draw.lines(s,pale,False,stem,1)
        pygame.draw.lines(s,(138,65,29,round(212*power)),False,branch,6)
        pygame.draw.lines(s,gold,False,branch,4)
        pygame.draw.lines(s,pale,False,branch[2:5],1)
        if age>=0:
            for j in range(5):
                x,y=200+d*(27+j*17),191-((u*166+j*49)%140)
                r=(3+2*sin(j+u*12))*power
                pygame.draw.polygon(s,pale,[(x-r,y),(x,y-r*2.5),(x+r,y),(x,y+r*2.5)])


def _dark(s, t, age, power, u):
    # Eclipse, spiral accretion and individual feathers falling inward.
    radius=(31 if age<0 else 57+13*sin(pi*u))*power
    y=147+20*u
    if radius>1:
        for extra,col in ((8,(92,28,167,109)),(3,(184,74,247,208)),(0,(16,5,33,255))):
            pygame.draw.circle(s,col,(200,round(y)),round(radius+extra*power))
        pygame.draw.arc(s,(255,160,255,round(235*power)),
                        (200-radius,y-radius,radius*2,radius*2),t*7,t*7+2.3,3)
    for j in range(3):
        outer,inner=[],[]
        for i in range(27):
            z=i/26
            a=t*10+j*tau/3+z*3.9
            r=radius*(.44+1.38*z)
            h=sin(pi*z)*9*power
            outer.append((200+(r+h)*cos(a),y+(r+h)*.62*sin(a)-z*19))
            inner.append((200+r*cos(a),y+r*.62*sin(a)-z*19))
        pygame.draw.polygon(s,(57,19,99,round(242*power)),outer+inner[::-1])
        pygame.draw.lines(s,(193,78,245,round(245*power)),False,outer[5:],2)
    for j in range(11):
        v=(j*.29+t*1.9)%1
        a=j*2.4+t*6
        r=(118-90*v)*power
        x,b=200+r*cos(a),y+.56*r*sin(a)-v*12
        dx,dy=sin(a)*10*power,-cos(a)*10*power
        pygame.draw.polygon(s,(20,7,39,round(252*power)),[(x-dx,b-dy),(x-dy*.5,b+dx*.5),
                            (x+dx,b+dy),(x+dy*.37,b-dx*.37)])
        pygame.draw.line(s,(223,111,254,round(242*power)),(x-dx,b-dy),(x+dx,b+dy))


_TRACKS = {'EARTH':_earth,'LIGHT':_light,'DARK':_dark}


def draw(s,school,t,beat,hit):
    track = _TRACKS.get(school)
    age = t-beat
    if school == 'WIND':
        if -.15 < age < .65 and (age < 0 or hit):
            _wind(s,age)
        return
    if not track or age <= -.31 or age >= .46 or (age>=0 and not hit):
        return
    u = _sat(age/.46)
    power = .60*((age+.31)/.31)**2 if age<0 else 1-_sat((u-.31)/.69)**1.4
    if power>.05:
        track(s,t,age,power,u)
