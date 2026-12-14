"""Animated interludes. Local time is in seconds, the caption strip belongs to main."""
from functools import lru_cache
from math import cos, sin, pi
import pygame as pg
import ending
import gate_art
import prologue
import world_art
from ending import NIGHT, GOLD, CREAM, _ease, _glow, _mix, _spark

BARK = (71, 40, 48)
TIMBER = (141, 73, 51)
BRASS = (198, 125, 61)
FROST = (180, 228, 252)
BLUE = (64, 100, 157)
MINT = (120, 239, 172)
KNOCKS = (.48, 1.11, 1.74)
poly, line, circle = pg.draw.polygon, pg.draw.line, pg.draw.circle


def _hero(s,g,x,y,h,t,left=False):
    frames = g.skin_frames_left if left else g.skin_frames
    pg.draw.ellipse(s,NIGHT,(x-h//3,y-3,h*2//3,7))
    prologue._mage(s,frames[g.equipped_skin],round(x),y,h,t)


@lru_cache(maxsize=12)
def _child_pose(frame,left):
    # Reuse the epilogue's scarf, satchel, hair and raised hand, without its spell.
    layer = pg.Surface((260,190),pg.SRCALPHA)
    ending._pupil(layer,2.45 + frame*.039)
    crop = layer.subsurface((182,126,53,61))
    return pg.transform.flip(crop,left,False)


def _child(s,x,y,t,left=False,scale=1.):
    img = _child_pose(int(t*7)%6,left)
    img = pg.transform.scale(img,(round(53*scale),round(61*scale)))
    s.blit(img,(round(x)-img.get_width()//2,y-round(58*scale)))


def _lamp(s,x,y,t,size=1.,power=1.):
    img = pg.Surface((30,47),pg.SRCALPHA)
    circle(img,NIGHT,(15,8),6,3)
    circle(img,BRASS,(15,8),5,1)
    img.fill(NIGHT,(3,15,24,26))
    img.fill(BRASS,(5,16,20,23))
    img.fill((111,44,37),(7,17,16,20))
    for col,pts in ((NIGHT,((0,17),(9,8),(21,8),(29,17))),
                    (TIMBER,((3,15),(11,9),(19,9),(26,15)))):
        poly(img,col,pts)
    for h in (15,39):
        img.fill(NIGHT,(1,h,28,4))
        img.fill(GOLD,(3,h,24,1))
    img.fill(_mix((55,44,61),(255,148,33),power),(8,19,14,18))
    poly(img,_mix((73,65,76),CREAM,power),((11,35),(10,29),(16,21+2*sin(t*7)),(20,32),(17,35)))
    img.fill(TIMBER,(5,41,20,2))
    s.blit(pg.transform.scale(img,(round(30*size),round(47*size))),
           (x-round(15*size),y-round(26*size)))
    _glow(s,x,y,round(68*size),_mix((0,0,0),(224,103,19),power*(.86+.11*sin(7*t))))


def _motes(s,t,ink,amount=32):
    for i in range(amount):
        x = round((i*73+9*t+7*sin(t*1.5+i))%480)
        y = round(194-(i*79+t*(7+i%10))%194)
        if i%8:
            s.fill(ink,(x,y,1+i%2,1))
        else:
            _spark(s,x,y,2+sin(i+t*3),ink)


def _door(s,x,top,width,opening,t):
    # Arched limestone surround, dark hinges and a warm sliver at the latch.
    y = top+width//2
    for extra,col in ((14,NIGHT),(10,(79,73,85)),(6,(124,103,92)),(2,NIGHT),(0,(246,153,63))):
        r = width//2+extra
        circle(s,col,(x,y),r)
        s.fill(col,(x-r,y,2*r,187-y))
    for i in range(13):
        a = pi*i/12
        line(s,NIGHT,(x-(width//2+2)*cos(a),y-(width//2+2)*sin(a)),
             (x-(width//2+12)*cos(a),y-(width//2+12)*sin(a)),2)
    leaf = pg.Surface((width,187-top),pg.SRCALPHA)
    for i in range(width):
        h = round(width*.5-(width**2*.25-(i-width/2)**2)**.5)
        col = (BARK,TIMBER,(107,55,48),(120,59,44))[(i//13)%3+1]
        leaf.fill(BARK if i%13<2 else col,(i,h,1,190))
    for v in (width//2+5,157-top):
        leaf.fill(NIGHT,(0,v,width,10))
        leaf.fill((83,76,78),(0,v+2,width,5))
        for u in range(5,width,17):
            circle(leaf,BRASS,(u,v+4),2)
    for col,r in ((NIGHT,11),(BRASS,8),(GOLD,6)):
        circle(leaf,col,(19,119-top),r,3)
    w = max(2,round(width*(1-opening*.87)))
    panel = pg.transform.scale(leaf,(w,187-top))
    if opening:
        # Clip the receding leaf to the stone arch at the hinge.
        for i in range(w):
            h = round(width*.5-(width**2*.25-(width/2-w+i)**2)**.5)
            panel.fill((0,0,0,0),(i,0,1,h))
    s.blit(panel,(x+width//2-w,top))
    if opening:
        _glow(s,x-10,125,106,_mix((0,0,0),(208,108,29),opening))
    for i in range(3):
        s.fill((91-18*i,74-13*i,77-9*i),(x-width//2-22-6*i,182+4*i,width+44+12*i,4))


def _roots(s,t,reveal):
    for d in (-1,1):
        for j in range(4):
            path = []
            for k in range(27):
                u=k/26
                x = 240+d*(235-215*u+reveal*(80+22*j)*u)
                y = 48+j*22+u*(124-j*8)+10*sin(8*u+j+t*.8)
                path.append((x,y))
            for i in range(26):
                x,y = path[i]
                w = 1+int((26-i)*.8)
                for col,offset,width in ((NIGHT,0,w+4),((68,53,43),0,w),((112,79,44),-w*.18,w*.5),
                                         ((85,132,60),-w*.35,w*.18)):
                    pg.draw.line(s,col,(x,y+offset),(path[i+1][0],path[i+1][1]+offset),max(1,round(width)))
                if i%6 == 2:
                    poly(s,(95,170,74),[(x,y-4),(x-4*d,y-15),(x+6*d,y-11)])


def _vault(s,g,beat,t):
    world_art.draw_backdrop(s,0 if beat==0 else 1,60+10*t,t,75+t if beat==0 else 134+t)
    if beat==0:
        s.fill((28,42,39),(0,133,480,65))
        for i in range(83):
            x,y = (37*i)%480,134+59*i%61
            s.fill((62,92,51),(x,y,4+i%12,2))
        for k,c in ((8,NIGHT),(5,BRASS),(0,BARK)):
            poly(s,c,((145-k,187+k),(177-k,128-k),(302+k,128-k),(333+k,187+k)))
        for j in range(8):
            line(s,TIMBER,(184+16*j,130),(158+23*j,185),10)
        for y in (138,169):
            line(s,NIGHT,(178-(y-138)*.5,y),(306+(y-138)*.5,y),5)
        circle(s,GOLD,(240,159),11,3)
        _roots(s,t,_ease((t-.18)/1.6))
        _glow(s,240,152,69,(96,87,20))
        _motes(s,t,MINT,37)
    elif beat < 3:
        s.fill((139,153,166),special_flags=pg.BLEND_RGB_MULT)
        opening = _ease((t-.12)/1.22) if beat==2 else 0.
        _door(s,283,19,132,opening,t)
        hit = max(max(0,1-abs(t-k)/.125) for k in KNOCKS) if beat==1 else 0.
        _hero(s,g,166+int(hit*13),185,105,t)
        if beat==1:
            for k in KNOCKS:
                u = (t-k)/.53
                if 0<=u<1:
                    for n in range(2):
                        r=round(6+37*u+6*n)
                        circle(s,_mix(GOLD,BARK,u),(236,119),r,2)
                    _spark(s,236,119,12*(1-u),CREAM)
        elif opening>.26:
            _child(s,round(282-27*opening),184,t,True,.55+.74*opening)
        _motes(s,t,GOLD,22)
    else:
        for j in range(2):
            fog=pg.Surface((480,194),pg.SRCALPHA)
            for i in range(16):
                x = (i*83+t*(28+j*12))%680-180
                y = 76+j*43+17*sin(i*13+t*1.8)
                pg.draw.ellipse(fog,(117,202,63,44+7*j),(x,y,165,49))
            s.blit(fog,(0,0))
        _child(s,117,164,t,False,1.68)
        s.fill((39,28,45),(0,155,480,39))
        for y in range(155,194,11):
            s.fill((110,64,52),(0,y,480,3))
        for x in (216,263,313,372):
            last=x==372
            h=82 if last else 54
            y=154-h
            pts=[(x-8,y),(x+8,y),(x+8,y+18),(x+18,y+28),(x+18,154),(x-18,154),(x-18,y+28),(x-8,y+18)]
            poly(s,(22,43,58),pts)
            pg.draw.lines(s,FROST if last else BLUE,True,pts,2)
            s.fill(BRASS if last else BLUE,(x-10,y-2,20,8))
            s.fill((244,133,86) if last else (48,69,87),(x-15,140 if not last else 119,30,12 if not last else 33))
            s.fill(CREAM,(x-13,y+29,3,15))
        _glow(s,372,132,58,(169,76,9))
        _spark(s,378,117,4+sin(t*6)*2,CREAM)
        _motes(s,t,(166,218,78),23)



def _queen(s,t):
    # The shield bows under the avalanche, then springs back.
    shove = 23*_ease(t/.73)*(1-.73*_ease((t-.73)/1.15))
    x=round(226+shove)
    snow=(225,247,255)
    for i,c in enumerate(((98,148,206),FROST,snow,(157,198,236),FROST,snow)):
        front=[(u,round(-5+i*26+u*.49+sin(u*.07-7*t+i)*5+cos(u*.23-9*t)*2))
               for u in range(0,x-6,3)]
        poly(s,c,[(0,194),*front,(x-8,194)])
    for i in range(44):
        u=round((i*53+t*170)%(x-14))
        v=round(u*.49+i*71%131+3*sin(i+5*t))
        poly(s,(CREAM if i%5==0 else (122,172,215)),[(u-36,v-17),(u,v),(u-6,v+1)])
    # The wave breaks upward where it meets the ward.
    for i in range(50):
        u=(i*.257+t*(.83+.09*(i%3)))%1
        px=x-13-round((14+57*(i%7)/7)*u*u)
        py=round(188-u*(116+i%6*14))
        w=round((1-u)*16)+2
        poly(s,(snow,FROST,(137,190,227))[i%3],[(px-w,py+w),(px-4,py-2*w),(px+w,py),(px,py+w)])
    for k in range(3):
        points=[(x+u*u*.005-k*6,u+93) for u in range(-105,112,4)]
        pg.draw.lines(s,(CREAM,FROST,BLUE)[k],False,points,3-k)
    _glow(s,x,97,85,(70,177,211))
    for i in range(11):
        y=(i*19+t*53)%202-8
        _spark(s,x+(y-93)**2*.005,y,5 if i%3==0 else 2,CREAM)
    x+=71
    def cloth(c,*pts):
        poly(s,c,[(x+u,y) for u,y in pts])
    cloth(NIGHT,(-9,84),(17,81),(44,120),(104,170),(38,168),(70,184),(-31,183),(-11,129))
    cloth((53,61,128),(-5,86),(16,85),(40,122),(89,165),(29,161),(56,180),(-25,179),(-5,128))
    cloth((104,148,205),(-9,87),(8,90),(-1,127),(24,178),(-22,178),(-7,129))
    cloth(FROST,(-11,93),(9,103),(-7,136),(-22,177),(-15,139))
    cloth((201,231,246),(-17,77),(-17,55),(8,49),(23,71),(31,97),(56,111),(15,100),(19,115),(-2,85))
    cloth((244,175,143),(-17,66),(0,61),(-2,81),(-12,87),(-20,78))
    s.fill(NIGHT,(x-16,72,6,3))
    cloth(CREAM,(-22,69),(-16,52),(6,54),(19,70),(5,67),(11,88),(-3,74),(-4,64))
    cloth(GOLD,(-20,59),(-26,40),(-10,50),(-5,26),(2,49),(17,35),(10,57))
    cloth(BLUE,(-10,53),(-5,39),(0,53),(-5,58))
    for w,c in ((19,NIGHT),(15,BLUE),(6,FROST)):
        pg.draw.lines(s,c,False,[(x,97),(x-29,111),(x-56,93)],w)
    circle(s,GOLD,(x-57,92),8)
    _spark(s,x-62,91,9,CREAM)


def _pass(s,g,beat,t):
    world_art.draw_backdrop(s,2,180+12*t,t,126+t)
    s.fill((160,181,212),special_flags=pg.BLEND_RGB_MULT)
    if beat<2:
        poly(s,BLUE,((0,171),(116,150),(480,134),(480,194),(0,194)))
        poly(s,FROST,((0,184),(148,159),(480,142),(480,194),(0,194)))
        x=344 if beat==0 else 163
        s.fill(NIGHT,(x-9,23,19,151))
        s.fill(BARK,(x-6,23,10,149))
        line(s,NIGHT,(x,84),(x-45,34),10)
        s.fill(NIGHT,(x-79,27,108,13))
        s.fill(FROST,(x-81,24,112,6))
        s.fill(TIMBER,(x-75,31,100,3))
        if beat==0:
            line(s,BRASS,(x-63,35),(x-63,65),3)
            _lamp(s,x-63,93,t,1.8)
            _hero(s,g,94+int(56*_ease(t/2.4)),180,92,t)
        else:
            turn=_ease((t-.36)/1.26)
            u=round(306-77*turn)
            _child(s,u,188,t,t>.34,1.85)
            facing=_ease((t-.13)/.42)
            px=round(u+51-102*facing)
            py=round(153-45*turn+8*sin(pi*facing))
            line(s,BRASS,(x+23,38),(x+23,82),3)
            _lamp(s,px,py,t,1.15,.34+.66*turn)
    elif beat==2:
        s.fill((157,194,223),(0,115,480,79))
        for i in range(9):
            x,y=i*61,81-i*7%18
            s.fill((52,56,97),(x-26,y,52,121-y))
            poly(s,NIGHT,((x-32,y),(x,y-41),(x+32,y)))
            pg.draw.lines(s,FROST,False,[(x-32,y),(x,y-41),(x+32,y)],5)
            for u in (-19,9):
                s.fill(GOLD,(x+u,y+7,8,12))
                s.fill(TIMBER,(x+u,y+12,8,2))
            s.fill(NIGHT,(x-6,y+17,12,103-y))
        for i in range(21):
            u=i/20
            x=round(61+322*u+32*sin(u*5.4))
            y=round(187-67*u+(3 if i%2 else -3))
            w=round(14-9*u)
            if t>i*.099:
                pg.draw.ellipse(s,CREAM,(x,y+2,w,w//2))
                pg.draw.ellipse(s,BLUE,(x,y,w,w//2))
        _lamp(s,353,108,t,.51)
    else:
        _queen(s,t)
    for i in range(115):
        x,y=round((i*37-t*(21+i%21))%480),round((i*83+t*(30+i%19))%194)
        s.fill(FROST if i%3 else CREAM,(x,y,i%3+1,2))



def _key(s,x,y,t):
    _glow(s,x,y,63,(164,81,20))
    for c,w in ((NIGHT,11),(BRASS,7),(GOLD,4)):
        circle(s,c,(x+24,y),17,w)
        line(s,c,(x+10,y),(x-39,y),w)
        for offset in (-32,-20):
            line(s,c,(x+offset,y),(x+offset,y+12),w)
    _spark(s,x+28,y-15,4+2*sin(t*5),CREAM)


def _villain(s,g,x,y,h):
    src=g.boss_sprites_left['fire'][0]
    w=round(h*src.get_width()/src.get_height())
    s.blit(pg.transform.scale(src,(w,h)),(x-w//2,y-h))


def _fortress(s,g,beat,t):
    if beat==0:
        world_art.draw_backdrop(s,2,510,t,83+t)
        s.fill((186,146,151),special_flags=pg.BLEND_RGB_MULT)
        s.fill(NIGHT,(0,181,480,13))
        smith=pg.Surface((60,60),pg.SRCALPHA)
        gate_art.merchant(smith,2,30,55,t)
        s.blit(pg.transform.scale(smith,(180,180)),(263,19))
        _hero(s,g,119,185,144,t)
        _key(s,261-round(56*_ease(t/2)),119+round(4*sin(3*t)),t)
        _motes(s,t,GOLD)
    elif beat==1:
        prologue._sky(s,(24,23,43),(78,48,55))
        for i in range(15):
            for j in range(10):
                s.fill((56+(i+j)%4*4,44,59),(j*54-i%2*27,i*15,52,13))
        _door(s,86,25,118,_ease(t/1.2),t)
        _hero(s,g,72+round(_ease(t/1.5)*44),187,102,t)
        s.fill(NIGHT,(198,24,245,89))
        s.fill(TIMBER,(201,27,239,83))
        s.fill((27,54,57),(205,30,231,77))
        for i,c in enumerate(prologue.SEALS):
            x=248+i*48
            circle(s,(98,138,124),(x,65),18,1)
            pg.draw.lines(s,c,True,[(x,51),(x+9,65),(x,79),(x-9,65)],2)
        for x in (201,339):
            for u in (6,87):
                s.fill(NIGHT,(x+u,142,10,47))
                s.fill(TIMBER,(x+u+1,143,4,43))
            s.fill(NIGHT,(x,132,105,30))
            s.fill(BARK,(x+3,137,99,22))
            s.fill(TIMBER,(x,133,105,8))
            s.fill(BRASS,(x,132,105,2))
            s.fill((117,65,54),(x+10,144,85,11))
            s.fill(BRASS,(x+45,147,16,4))
        s.fill(GOLD,(361,129,54,3))
        s.fill(CREAM,(365,126,45,3))
        _glow(s,383,126,61,(96,48,12))
        _motes(s,t,GOLD,40)
    elif beat==2:
        s.fill((44,23,40))
        for y in range(0,194,25):
            s.fill(BARK,(0,y,480,22))
            s.fill(TIMBER,(0,y,480,2))
        for d in (-1,1):
            for off,c in ((8,NIGHT),(5,TIMBER),(3,BRASS),(0,(232,185,121))):
                poly(s,c,[(240,23-off),(240+40*d,13-off),(240+(174+off)*d,19-off),
                          (240+(190+off)*d,171+off),(240+45*d,164+off),(240,179+off)])
        line(s,BRASS,(240,24),(240,179),3)
        # The teacher's portrait is the same figure seen at the school gate.
        memory=pg.Surface((480,270))
        prologue._door(memory,.1,g.skin_frames[g.equipped_skin])
        photo=memory.subsurface((170,45,86,105)).copy()
        photo.fill((244,212,159),special_flags=pg.BLEND_RGB_MULT)
        s.fill(BARK,(97,31,94,113))
        s.blit(photo,(101,35))
        _villain(s,g,327,129,104)
        for i,c in enumerate(prologue.SEALS):
            x=276+i*35
            for r,ink in ((13,BARK),(10,c)):
                poly(s,ink,[(x,144-r),(x+r*.65,144),(x,144+r),(x-r*.65,144)])
            if t>.21+i*.38:
                _spark(s,x,144,4+2*sin(t*5),CREAM)
        for i in range(3):
            s.fill(TIMBER,(99,148+4*i,82-i*13,2))
        _motes(s,t,GOLD,14)
    else:
        world_art.draw_backdrop(s,3,300+t*17,t,85)
        _glow(s,340,90,118,(149,38,6))
        s.fill(NIGHT,(0,181,480,13))
        _hero(s,g,105,184,113,t)
        _villain(s,g,353,181+round(3*sin(t*4)),162)
        for i,c in enumerate(prologue.SEALS):
            a=i*pi/2+t*.94
            x=round(245+49*cos(a)-26*_ease(t/2))
            y=round(100+35*sin(a))
            _glow(s,x,y,27,tuple(n//2 for n in c))
            poly(s,c,[(x,y-12),(x+7,y),(x,y+12),(x-7,y)])
            _spark(s,x,y,4,CREAM)
        prologue._embers(s,t,59)


def draw(s,g,area,beat,t):
    """Illustrate arrival at areas 1..3. Leave the lower caption band untouched."""
    panel=s.subsurface((0,0,480,194))
    (_vault,_pass,_fortress)[area-1](panel,g,beat,t)
