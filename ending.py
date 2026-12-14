"""Aetheria epilogue, drawn in the 480 x 270 story canvas."""
from functools import lru_cache
from math import cos, sin, pi, tau
from pathlib import Path

import pygame
from campaign import ENDING

SCENE = 2.5
DURATION = SCENE*len(ENDING)
KNOCKS = (2.45,3.18,3.91)  # Five-second art clock, scaled to SCENE in draw().
NIGHT = (10,12,30)
GOLD = (252,207,122)
CREAM = (255,245,211)


def _ease(x):
    x = max(0,min(1,x))
    return x*x*(3-2*x)


def _mix(a,b,k):
    return tuple(round(x+(y-x)*k) for x,y in zip(a,b))


@lru_cache(maxsize=6)
def _mage(frame):
    from actor_art import mage
    src = Path(__file__).with_name('assets')/'reference'/f'mage-idle-{frame}.png'
    return mage(pygame.image.load(str(src)),78)


def _glow(s,x,y,r,c):
    glow=pygame.Surface((2*r,2*r))
    for j in range(r,0,-2):
        pygame.draw.circle(glow, _mix((0,0,0),c,(1-j/r)**2),(r,r),j)
    s.blit(glow,(x-r,y-r),special_flags=pygame.BLEND_RGB_ADD)


def _spark(s,x,y,r,c):
    pygame.draw.polygon(s,c,((x-r,y),(x-1,y-1),(x,y-r*1.5),(x+1,y-1),
                             (x+r,y),(x+1,y+1),(x,y+r*1.5),(x-1,y+1)))


def _valley(s,scene,t):
    sunrise = _ease((t-1.6)/2) if scene==0 else float(scene==2)
    sky = _mix((15,20,53),(60,84,139),sunrise)
    horizon = _mix((101,89,155),(255,176,120),sunrise)
    for y in range(0,194,2):
        s.fill(_mix(sky,horizon,min(1,y/159)),(0,y,480,2))
    for i in range(71):
        x,y = i*71%480, (i*i*31+7*i)%127
        if i%7==0:
            _spark(s,x,y,2+sin(i+t*3),CREAM)
        else:
            s.set_at((x,y),CREAM)
    for i in range(12):
        x = (67*i+t*(3+i%3))%650-100
        y = 32+i*39%89
        tint = _mix(horizon,CREAM,.22)
        pygame.draw.line(s,tint,(x,y),(x+38,y))
        pygame.draw.line(s,horizon,(x+13,y+2),(x+87,y+2),2)
    for j,c in enumerate(((73,67,120),(49,51,94),(28,33,66))):
        pts = [(x,round(128+16*j+16*sin(x*.045+j*7)+10*cos(.023*x+8*j)+3*sin(x*31)))
               for x in range(0,486,5)]
        pygame.draw.polygon(s,c,[(0,194),*pts,(480,194)])
        pygame.draw.lines(s,_mix(c,horizon,.39),False,pts,2)
    for i in range(46):
        x,y = i*11,148+int(12*sin(i*.6))+i*17%19
        color = (36,34,70)
        s.fill(color,(x,y,12,194-y))
        pygame.draw.polygon(s,color,((x-3,y),(x+6,y-8-i%4*4),(x+15,y)))
        for h in range(y+3,187,7):
            if scene or i*7%17/17<sunrise:
                s.fill(GOLD,(x+4,h,2,3))
    for d in (-1,1):
        for j in range(15):
            x=240+d*(96+j*11)
            h=29+j*6+(17*j)%26
            for a in range(4):
                y=187-h+(h//6)*a
                w=6+j+a*2
                pygame.draw.polygon(s,NIGHT,((x,y),(x-w,y+h*.55),(x+w,y+h*.55)))
    s.fill((17,17,38),(0,184,480,10))


def _heart(s,t):
    join=_ease((t-.6)/2.35)
    y=88+4*sin(t*2)
    _glow(s,240,round(y),99,(117,74,54))
    for k in range(2):
        r=56+k*9
        pygame.draw.circle(s,(178,132,126),(240,round(y)),r,1)
        for i in range(12):
            a=i*tau/12+t*.15*(1-2*k)
            _spark(s,240+r*cos(a),y+r*sin(a),3 if i%3 else 5,GOLD)
    for i,c in enumerate(((108,250,172),(198,140,255),(112,224,255),(255,119,72))):
        a=i*pi*.5+t*.64
        for j in range(15,-1,-1):
            u=a-j*.038
            x=240+(133-116*join)*cos(u)
            v=y+(66-49*join)*sin(u)
            pygame.draw.circle(s,_mix(c,NIGHT,j/20),(round(x),round(v)),max(1,4-j//4))
        _glow(s,round(x),round(v),24,tuple(v//2 for v in c))
        pygame.draw.polygon(s,c,((x,v-12),(x+8,v),(x,v+12),(x-8,v)))
        _spark(s,x,v,5,CREAM)
    # The quatrefoil reliquary opens to reveal a faceted, beating heart.
    p= .47+join*.53+.04*sin(t*9)
    for d in (-1,1):
        def facet(c,*pts):
            pygame.draw.polygon(s,c,[(240+d*x*p,y+v*p) for x,v in pts])
        facet(NIGHT,(0,-22),(15,-32),(33,-25),(39,-8),(30,11),(0,42))
        facet(GOLD,(0,-18),(16,-29),(31,-22),(36,-8),(27,10),(0,38))
        facet((188,57,79),(0,-13),(14,-23),(29,-17),(31,-3),(0,31))
        facet((249,113,89),(0,-13),(14,-23),(29,-17),(17,-2),(0,0))
        facet((255,185,118),(0,0),(17,-2),(0,31))
        facet(CREAM,(14,-23),(28,-17),(18,-14))
    _spark(s,240,y,11+3*sin(t*7),CREAM)


def _pupil(s,t,*,escaping=False):
    # The red scarf identifies the same child fleeing the guild in the prologue.
    walk = 1. if escaping else 1-_ease((t-1.7)/.5)
    wave = 0. if escaping else _ease((t-2.15)/.75)
    x = round(324+82*t if escaping else 125+83*_ease(t/2.2))
    y = 184-round(2*abs(sin(t*8))*walk)
    skin,shade = (255,206,145),(202,115,89)
    coat,fold,edge = (40,142,147),(29,73,101),(125,230,202)
    def rect(c,u,v,w,h):
        s.fill(c,(x+u,y+v,w,h))
    def poly(c,*points):
        pygame.draw.polygon(s,c,[(x+u,y+v) for u,v in points])

    pygame.draw.ellipse(s,(6,8,22),(x-15,181,33,5))
    for d in (-1,1):
        step = round(d*5*sin(t*8)*walk)
        u = d*4+step
        lift = round(max(0,d*cos(t*8))*3*walk)
        pygame.draw.line(s,NIGHT,(x+d*4,y-13),(x+u,181-lift),7)
        rect((104,59,62),u-2,-8-lift,5,7)
        rect(NIGHT,u-3,-4-lift,9,5)
        rect((155,86,61),u-2,-4-lift,6,3)
        rect(GOLD,u+1,-4-lift,3,1)
    # A split travelling coat with a brass clasp and a book satchel.
    poly(NIGHT,(-9,-30),(8,-32),(14,-10),(3,-8),(-1,-12),(-4,-8),(-15,-10))
    poly(fold,(-8,-28),(6,-29),(11,-12),(-12,-12))
    poly(coat,(-4,-29),(6,-29),(10,-13),(4,-12),(0,-17),(-7,-13))
    poly(edge,(4,-27),(6,-28),(11,-12),(5,-13),(9,-14))
    rect((82,44,55),-8,-20,16,3)
    rect(GOLD,2,-20,4,3)
    rect(NIGHT,-13,-21,12,10)
    rect((139,68,51),-12,-20,10,8)
    rect((225,136,80),-12,-20,10,3)
    rect(GOLD,-8,-18,2,3)
    # Copper hair, with the lantern catching the forward curls.
    poly(NIGHT,(-13,-45),(-7,-51),(-8,-55),(1,-53),(8,-55),(7,-52),
         (15,-47),(14,-42),(12,-41),(13,-36),(9,-31),(-7,-30),(-15,-33),(-12,-36),(-16,-39))
    poly((107,49,57),(-12,-44),(-5,-49),(-6,-53),(2,-51),(6,-53),(5,-50),
         (13,-46),(11,-39),(0,-32),(-12,-34),(-10,-37),(-14,-39))
    poly(shade,(-5,-42),(10,-46),(11,-36),(7,-32),(-2,-32),(-7,-37))
    poly(skin,(-2,-42),(10,-45),(11,-36),(8,-33),(2,-33),(-2,-36))
    rect(skin,-7,-39,4,4)
    rect(shade,-6,-38,2,2)
    poly((185,79,49),(-12,-43),(-6,-49),(1,-50),(7,-49),(13,-46),
         (9,-44),(6,-46),(0,-40),(0,-44),(-5,-39),(-6,-43),(-11,-39))
    poly((244,143,65),(-10,-45),(-4,-49),(4,-49),(12,-46),(9,-46),(4,-47),(-3,-47))
    rect(GOLD,6,-48,3,1)
    rect((238,134,103),-1,-37,4,2)
    for u in (3,9):
        rect(NIGHT,u,-43,3,1)
        rect(NIGHT,u,-41,2,1 if 2.33<t<2.45 else 4)
        if not 2.33<t<2.45:
            rect(CREAM,u,-41,1,1)
    rect((119,46,52),6,-35,3,1)
    rect((119,46,52),9,-36,1,1)
    tail = round(2*sin(t*5))
    poly((150,42,47),(-7,-32),(-21,-30+tail),(-18,-28+tail),(-22,-24+tail),(-6,-28))
    rect((139,36,55),-9,-32,18,6)
    rect((235,77,43),-9,-32,18,3)
    rect(GOLD,1,-32,8,1)
    rect(GOLD,5,-29,3,3)
    # The hand opens just before the first spark lifts from the palm.
    u,v=round(12+7*wave),round(-16-15*wave+wave*sin(t*7))
    for c,w in ((NIGHT,9),(fold,7),(coat,5)):
        pygame.draw.lines(s,c,False,[(x+6,y-24),(x+12,y-21),(x+u-2,y+v+2)],w)
    rect(edge,u-5,v+1,6,2)
    rect(shade,u-2,v-2,6,4)
    rect(skin,u-2,v-2,6,3)
    rect(skin,u-3,v-4,2,3)
    rect(CREAM,u+3,v-3,2,2)
    if not escaping and t>2.9:
        k=_ease((t-2.9)/.65)
        sx,sy=x+u+1,y+v-5-round(k*(9+sin(t*5)))
        _glow(s,sx,sy,21,_mix((0,0,0),(152,78,13),k))
        _spark(s,sx,sy,(5+sin(t*9))*k,GOLD)
        _spark(s,sx,sy,3*k,CREAM)


def _school(s,scene,t):
    # Entrance framed by stone and oak. The light pools outward from the lamp.
    wall=(51,44,72)
    trim=(118,83,84)
    s.fill(wall,(250,0,230,185))
    for i in range(12):
        for j in range(6):
            x,y=252+j*47-(i%2)*21,16*i
            s.fill((64+(i+j)%3*4,53,76),(max(252,x),y,max(1,min(45,x+45-252)),14))
    s.fill(NIGHT,(287,50,96,136))
    pygame.draw.circle(s,NIGHT,(335,52),48)
    for r,c in ((47,trim),(42,NIGHT),(38,(92,60,65))):
        pygame.draw.circle(s,c,(335,52),r)
        s.fill(c,(335-r,52,2*r,132))
    for i in range(9):
        s.fill((61,41,59),(298+9*i,53,2,131))
    for y in (57,143):
        s.fill((43,38,55),(296,y,77,6))
        for x in range(301,374,15): s.fill(GOLD,(x,y+2,2,2))
    if scene==1:
        # Three knocks after the lamp lights, before we reveal the visitor.
        for beat in KNOCKS:
            phase = (t-beat)/.63
            if 0 <= phase < 1:
                radius=round(4+phase*18)
                color=_mix(GOLD,(92,60,65),phase)
                for direction in (-1,1):
                    pygame.draw.lines(s,color,False,[(334+direction*radius,105-radius//2),
                        (334+direction*(radius+3),105),(334+direction*radius,105+radius//2)],2)
    opening=_ease((t-1.3)/1.7) if scene==2 else 0
    if opening:
        s.fill((255,194,115),(296,53,round(76*opening),131))
        _glow(s,329,135,87,(101,63,24))
    s.fill(NIGHT,(244,0,11,185))
    s.fill(trim,(246,0,3,185))
    for i in range(3):
        s.fill((78-i*12,63-i*9,77),(262-i*9,178+i*5,144+18*i,5))
    s.fill(NIGHT,(250,49,27,5))
    s.fill(GOLD,(268,54,1,20))
    s.fill(NIGHT,(258,70,21,29))
    s.fill(trim,(260,72,17,25))
    lit=1 if scene==2 else _ease((t-.88)/1.28)
    flame=_mix((51,34,58),GOLD,lit)
    s.fill(flame,(262,74,13,21))
    if lit:
        _glow(s,268,84,82,tuple(round(v*lit) for v in (163,86,42)))
        _spark(s,268,84,5+sin(8*t),CREAM)
        for i in range(13):
            x=268+sin(1.5*t+i*4)*29
            y=110-(i*17+17*t)%100
            _spark(s,x,y,1.3+sin(i+3*t),flame)
    mage=_mage(int(t*5)%6)
    if scene==1: mage=pygame.transform.flip(mage,True,False)
    x=round(136+83*_ease(t/1.6)) if scene==1 else round(220+67*opening)
    s.blit(mage,(x-mage.get_width()//2,184-mage.get_height()))
    if scene==2:
        _pupil(s,t)


def draw(surface, elapsed, draw_text, font, small, pages=None):
    scene=min(len(ENDING)-1, max(0,int(elapsed/SCENE)))
    t=max(0,elapsed-scene*SCENE)
    # Match the original five-second art timeline to each short story beat.
    art_time = 5. * t / SCENE
    surface.fill(NIGHT)
    _valley(surface,scene,art_time)
    if scene==0:
        _heart(surface,art_time)
    else:
        _school(surface,scene,art_time)
    surface.fill(NIGHT,(0,194,480,76))
    surface.fill((105,77,72),(0,194,480,1))
    fade=_ease(t/.14)*(1-_ease((t-SCENE+.14)/.14))
    if fade<1:
        v=round(255*fade)
        surface.fill((v,v,v),special_flags=pygame.BLEND_RGB_MULT)
    title,line1,line2=ENDING[scene]
    draw_text(surface,title,240,201,_mix(NIGHT,GOLD,fade),font,True)
    if scene==1:
        # Reveal the onomatopoeia with the corresponding motion on the door.
        knocks=sum(art_time>=beat for beat in KNOCKS)
        line2=' '.join(line2.split()[:knocks])
    for i,line in enumerate((line1,line2)):
        if not line:
            continue
        draw_text(surface,line,240,217+13*i,_mix(NIGHT,CREAM,fade),small,True)
    for i in range(len(ENDING)):
        surface.fill(GOLD if i==scene else (68,65,90),(20+31*i,251,27,2))
    from story_pages import hint
    hint(surface, draw_text, small, pages)
