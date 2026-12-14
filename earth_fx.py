"""Earth. Directional soil and debris in world space, large forms in room space."""
from math import cos, sin, pi, tau
import pygame as pg
from fx_brush import flecks
from room_book import SPELLS

SCHOOL = 'EARTH'
EXTRAS = 'QUAKE GROUNDBREAK STONE_TITAN GLACIER_BREAK'.split()
COLOR = (255, 175, 72)
INK = (43, 23, 38)
SHALE = (85, 42, 43)
CLAY = (156, 77, 44)
OCHRE = (216, 129, 64)
GLINT = (255, 230, 145)
CAMPAIGN_IDS = {1, 2, 3, 4, 8, 14, 16, 19}
CAMPAIGN_DESIGNS = {
    1: 'slope_rockfall', 2: 'red_earth_fist', 3: 'mountain_teeth',
    4: 'mountain_crush', 8: 'siege_rhino', 14: 'closing_canyon',
    16: 'groundquake', 19: 'giant_footstep',
}


def stone(s, x, y, r, h, a=0):
    if min(r, h) < .8:
        return
    dx, dy = cos(a), sin(a)

    def pt(u, v):
        return x + u*r*dx - v*h*dy, y + u*r*dy + v*h*dx

    rim = [pt(u, v) for u, v in ((-1,-.2),(-.56,-.85),(.25,-1),(.87,-.54),
                                  (1,.16),(.41,.84),(-.21,1),(-.85,.57))]
    pg.draw.polygon(s, SHALE, rim)
    pg.draw.polygon(s, CLAY, rim[:4]+[pt(.58,.12),pt(-.22,.71),rim[7]])
    pg.draw.polygon(s, OCHRE, rim[:4]+[pt(.3,-.2),pt(-.31,.09)])
    pg.draw.lines(s, INK, True, rim, 2 if r > 12 else 1)
    pg.draw.lines(s, GLINT, False, rim[:3], max(1,round(r*.075)))
    if r > 10:
        pg.draw.lines(s, SHALE, False, [rim[2],pt(-.2,-.47),pt(.1,-.36),pt(-.36,.21)],2)
        pg.draw.lines(s, COLOR, False, [rim[7],pt(-.34,.37),pt(-.18,.44),pt(.26,.12)])
        pg.draw.polygon(s, OCHRE, [pt(.61,.49),pt(.88,.03),pt(.78,-.28)])


def soil(s, x, y, r):
    if r < 1:
        return
    for dx,dy,f in ((-.69,.12,.45),(.5,.04,.6),(-.16,-.26,.82)):
        b = (x+r*dx,y+r*dy)
        pg.draw.circle(s,CLAY,b,round(r*f))
        pg.draw.circle(s,OCHRE,(b[0]-.13*r,b[1]-.15*r),round(r*f*.77))


def _local(x, y, dx, dy, facing=1, scale=1):
    return x+facing*dx*scale, y+dy*scale


def _boulder(s, x, y, size, angle=0):
    stone(s, x, y, size, size*.78, angle)
    if size > 8:
        pg.draw.lines(s, INK, False,
                      [(x-size*.48,y-size*.13),(x-size*.12,y-size*.48),
                       (x+size*.08,y-size*.16),(x+size*.37,y-size*.30)],
                      max(1,round(size*.075)))
        pg.draw.line(s, GLINT, (x-size*.12,y-size*.48),
                     (x+size*.08,y-size*.16), max(1,round(size*.06)))


def _fist(s, x, y, scale, facing=1, turn=0):
    """A clenched, faceted earth fist with a rising forearm and knuckles."""
    if scale <= .02:
        return
    p=lambda dx,dy:_local(x,y,dx,dy,facing,scale)
    arm=[p(-37,3),p(-28,-13),p(-12,-15),p(-8,-7),p(-14,9),p(-22,18),p(-38,16)]
    pg.draw.polygon(s,INK,arm)
    pg.draw.polygon(s,SHALE,[arm[0],arm[1],arm[2],arm[4],arm[5],arm[6]])
    pg.draw.lines(s,OCHRE,False,[p(-33,3),p(-26,-9),p(-15,-11)],max(1,round(2*scale)))
    fist=[p(-17,-12),p(-8,-22),p(4,-23),p(9,-17),p(17,-22),p(25,-17),
          p(27,-8),p(34,-3),p(29,9),p(19,16),p(-2,15),p(-17,7)]
    pg.draw.polygon(s,INK,fist)
    pg.draw.polygon(s,CLAY,[fist[0],fist[1],fist[2],fist[3],fist[4],fist[6],fist[7],fist[8],fist[10]])
    pg.draw.polygon(s,OCHRE,[fist[1],fist[2],fist[3],fist[5],fist[6],fist[4]])
    for j in range(4):
        cx,cy=p(-7+j*8,-18-(j%2)*2)
        pg.draw.circle(s,GLINT,(round(cx),round(cy)),max(1,round(2*scale)))
        pg.draw.line(s,INK,p(-8+j*8,-15),p(-7+j*8,-6),max(1,round(2*scale)))
    pg.draw.lines(s,GLINT,False,[p(-14,-7),p(-6,-12),p(1,-10),p(7,-13)],
                  max(1,round(2*scale)))
    if turn:
        pg.draw.line(s,INK,p(19,2),p(26,6+turn*3),max(1,round(2*scale)))


def _mountain(s, x, base, scale, facing=1, tilt=0):
    """A heavy multi-peak massif with an exposed, fractured front face."""
    if scale <= .02:
        return
    p=lambda dx,dy:_local(x,base,dx+tilt*dy,dy,facing,scale)
    rim=[p(-62,0),p(-51,-24),p(-35,-29),p(-27,-48),p(-11,-37),
         p(1,-88),p(17,-65),p(32,-78),p(42,-43),p(57,-35),p(67,0)]
    pg.draw.polygon(s,INK,rim)
    pg.draw.polygon(s,SHALE,[rim[0],rim[1],rim[2],rim[3],rim[5],rim[6],rim[10]])
    pg.draw.polygon(s,CLAY,[rim[3],rim[4],rim[5],rim[6],rim[8],rim[10],rim[7]])
    pg.draw.polygon(s,OCHRE,[rim[3],rim[4],rim[5],p(6,-54),p(-8,-44)])
    pg.draw.lines(s,GLINT,False,[rim[2],rim[3],rim[5]],max(1,round(2*scale)))
    pg.draw.lines(s,GLINT,False,[rim[7],rim[8],rim[9]],max(1,round(2*scale)))
    pg.draw.lines(s,INK,False,[rim[5],p(-7,-59),p(5,-50),p(-4,-31),rim[0]],
                  max(1,round(3*scale)))
    pg.draw.polygon(s,(105,47,42),[rim[5],rim[6],rim[10],p(24,-12)])
    for j in range(3):
        pg.draw.lines(s,OCHRE,False,[p(-49+j*6,-16-j*3),p(-33+j*5,-20-j*4),
                                      p(-16+j*4,-14-j*3)],max(1,round(scale)))


def _rhino(s, x, y, scale, facing=1, run=0):
    """Armored charging rhino with a long horn, hump and four pounding legs."""
    if scale <= .02:
        return
    p=lambda dx,dy:_local(x,y,dx,dy,facing,scale)
    body=[p(-37,-4),p(-29,-17),p(-10,-22),p(11,-20),p(23,-12),
          p(34,-10),p(43,-3),p(35,6),p(20,12),p(-20,11),p(-35,6)]
    pg.draw.polygon(s,INK,body)
    pg.draw.polygon(s,SHALE,[body[0],body[1],body[2],body[3],body[4],body[7],body[9],body[10]])
    pg.draw.polygon(s,CLAY,[body[2],body[3],body[4],body[5],body[6],body[8],body[9]])
    pg.draw.polygon(s,OCHRE,[p(-26,-15),p(-10,-21),p(9,-18),p(2,-7),p(-17,-7)])
    # Horn and brow project beyond the blunt muzzle.
    pg.draw.polygon(s,INK,[p(29,-12),p(43,-17),p(56,-31),p(51,-12),p(42,-3)])
    pg.draw.polygon(s,GLINT,[p(43,-17),p(56,-31),p(51,-12)])
    pg.draw.polygon(s,OCHRE,[p(35,-9),p(44,-10),p(50,-16),p(47,-4),p(37,0)])
    pg.draw.circle(s,GLINT,(round(p(30,-9)[0]),round(p(30,-9)[1])),max(1,round(2*scale)))
    for j in range(4):
        side=-1 if j<2 else 1
        dx=-23+(j%2)*37
        leg=[p(dx-5,6),p(dx+4,7),p(dx+7,18+run*side),p(dx-6,18-run*side),p(dx-9,10)]
        pg.draw.polygon(s,INK,leg)
        pg.draw.polygon(s,CLAY,[leg[0],leg[1],leg[2],leg[3]])
        pg.draw.line(s,GLINT,leg[2],leg[3],max(1,round(scale)))
    pg.draw.polygon(s,INK,[p(-31,-10),p(-45,-18),p(-42,-4),p(-34,1)])
    pg.draw.line(s,GLINT,p(-34,-11),p(-43,-16),max(1,round(scale)))


def _foot(s, x, base, scale, facing=1, crush=0):
    """A giant stone boot sole with separated toes and a weight-bearing heel."""
    if scale <= .02:
        return
    p=lambda dx,dy:_local(x,base,dx,dy,facing,scale)
    toe_spread=1+crush*.22
    outline=[p(-39,-10),p(-30,-28),p(-12,-34),p(7,-30),p(22,-22),
             p(33,-17),p(41,-9),p(40,0),p(32,3),p(29,-4),p(23,4),
             p(17,-2),p(11,5),p(5,-1),p(-3,5),p(-10,-1),p(-19,6),p(-28,2),p(-40,0)]
    pg.draw.polygon(s,INK,outline)
    pg.draw.polygon(s,SHALE,[outline[0],outline[1],outline[2],outline[3],outline[4],outline[5],outline[6],outline[7],outline[8]])
    pg.draw.polygon(s,CLAY,[outline[1],outline[2],outline[3],outline[4],outline[5],outline[6],outline[7],outline[8],outline[10],outline[12],outline[14],outline[16],outline[18]])
    pg.draw.lines(s,GLINT,False,[outline[1],outline[2],outline[3],outline[4]],max(1,round(2*scale)))
    for j in range(4):
        pg.draw.line(s,INK,p(13+j*5,-3),p(12+j*5,-13),max(1,round(2*scale*toe_spread)))
    pg.draw.polygon(s,OCHRE,[p(-29,-24),p(-12,-30),p(4,-25),p(-4,-14),p(-23,-14)])


def _canyon(s, x, base, gap, height, phase=0, reduced=False):
    """Two fractured cliff walls leaning inward over a narrowing ravine."""
    for side in (-1,1):
        center=x+side*gap
        lean=-side*(8+10*sin(phase+side))
        pts=[(center+side*4,base),(center+side*1,base-height*.26),
             (center+side*13,base-height*.46),(center+side*8,base-height*.67),
             (center+side*25,base-height),(center-side*18,base-height*.82),
             (center-side*7,base-height*.52),(center-side*22,base-height*.33),
             (center-side*32,base-height*.12)]
        pg.draw.polygon(s,INK,pts)
        pg.draw.polygon(s,SHALE,[pts[0],pts[1],pts[2],pts[3],pts[4],pts[5],pts[7],pts[8]])
        pg.draw.polygon(s,CLAY,[pts[2],pts[3],pts[4],pts[5],pts[6]])
        pg.draw.lines(s,GLINT,False,[pts[1],pts[2],pts[3],pts[4]],2)
        pg.draw.lines(s,INK,False,[pts[5],pts[6],pts[7]],2)
        if not reduced:
            pg.draw.lines(s,OCHRE,False,[pts[0],(center+lean,base-height*.23),pts[6]],2)
    if not reduced:
        pg.draw.lines(s,INK,False,[(x-gap*.35,base-2),(x-5,base-13),
                                   (x+4,base-7),(x+gap*.35,base-3)],3)


def _quake(s, x, y, scale, phase, facing=1, reduced=False):
    """Layered ground-pressure rings split by branching tectonic cracks."""
    if scale <= .02:
        return
    for j in range(2 if reduced else 4):
        radius=scale*(16+19*j+8*sin(phase+j))
        rect=(round(x-radius),round(y-4-j),round(radius*2),round(8+2*j))
        pg.draw.arc(s,INK,rect,.08*pi,.92*pi,max(1,round(3*scale)))
        if not reduced:
            pg.draw.arc(s,GLINT if j==0 else OCHRE,rect,.12*pi,.86*pi,1)
    for side in (-1,1):
        end=x+facing*side*scale*(30+10*sin(phase+side))
        path=[(x,y),(x+facing*side*scale*11,y-9*scale),
              (x+facing*side*scale*18,y-3*scale),(end,y-12*scale)]
        pg.draw.lines(s,INK,False,path,max(1,round(4*scale)))
        if not reduced:
            pg.draw.lines(s,GLINT,False,path,1)


def charge(s,x,y,d,u,n):
    if n in CAMPAIGN_IDS:
        u=max(0.0,min(1.0,u))
        if n==1:
            _boulder(s,x-d*(13-11*u),y+8*(1-u),10+11*u,-d*(.4+u))
            for j in range(4):
                _boulder(s,x-d*(24+12*j)*(1-u),y+12+j*2,3+2*u,.4*j)
        elif n==2:
            _fist(s,x-d*12*(1-u),y+18*(1-u),.38+.42*u,d,turn=sin(u*pi))
            pg.draw.arc(s,GLINT,(x-27,y-21,54,35),pi, tau, 2)
        elif n==3:
            for j,scale in enumerate((.28,.36,.31)):
                _mountain(s,x+d*(j-1)*21,199,scale*(.7+.3*u),d,tilt=(j-1)*.12)
        elif n==4:
            _mountain(s,x,104+11*u,.62+.15*u,d,tilt=.04*sin(u*pi))
            if u>.3:
                pg.draw.arc(s,INK,(x-60,168,120,34),.12*pi,.88*pi,3)
        elif n==8:
            _rhino(s,x-d*16*(1-u),190,.48+.22*u,d,run=sin(u*8))
        elif n==14:
            _canyon(s,x,197,62-18*u,38+48*u,tau*u)
        elif n==16:
            _quake(s,x,193,.42+.48*u,tau*u,d)
            for j in range(4):
                _boulder(s,x+d*(j-1.5)*18,167-8*sin(tau*u+j),3+u*2,j+u)
        else:  # EARTH_19, the giant stone foot rises before its crushing step.
            _foot(s,x-d*11*(1-u),138+15*u,.74+.12*u,d,crush=.05)
        return
    # Pull gravel up out of the floor into a compact, wobbling mass.
    for j in range(5):
        v=max(0,u-.09*j)
        stone(s,x+d*(j-2)*(10-9*v),198-20*v*v,3+v,3,j+v*3)
    stone(s,x,y+3*sin(u*9),8*u,7*u,d*u)


def travel(s,origin,x,d,u,n,i,w):
    v=1-u
    lead=origin+(x-origin)*u
    if n in CAMPAIGN_IDS:
        if n==1:
            _boulder(s,lead,184-7*sin(pi*u),14+5*u,d*(u*1.7))
            for j in range(5):
                _boulder(s,lead-d*(18+11*j)*(1-u),193-j%2*7,5+j%2,d*(u*2+j*.4))
        elif n==2:
            _fist(s,lead,179-5*sin(pi*u),.76+.10*u,d,turn=sin(u*tau))
        elif n==3:
            for j,scale in enumerate((.38,.52,.43)):
                _mountain(s,lead+d*(j-1)*25,198,scale*(.55+.45*u),d,tilt=(j-1)*.17)
        elif n==4:
            _mountain(s,lead,104+87*u,.83,d,tilt=.08*sin(u*pi))
            if not (u<.08 or u>.96):
                pg.draw.arc(s,INK,(lead-65,155,130,37),.1*pi,.9*pi,3)
        elif n==8:
            _rhino(s,lead,188,.84+.08*u,d,run=sin(u*tau*1.4))
            for j in range(3):
                _boulder(s,lead-d*(40+16*j)*(1-u),198-j*5,5-j*.7,d*(u+j))
        elif n==14:
            _canyon(s,lead,198,78-54*u,72+39*u,u*tau)
        elif n==16:
            _quake(s,lead,191,.56+.55*u,u*tau*1.4,d)
        else:  # EARTH_19, one enormous advancing stone sole.
            _foot(s,lead,145+42*u,.87,d,crush=.1+.75*u)
        return
    if n==1:
        for j in range(4):
            soil(s,lead-d*(12+j*6),195-j,7-j)
        stone(s,lead,184-12*abs(sin(pi*2*u)),14,13,u*d*tau)
    elif n in (2,17):
        for side in ((d,) if n==2 else (-1,1)):
            for j in range(4):
                stone(s,x+side*(36*v*v+j*8-13),197-u*u*(25+j*6),6,8,side*.35)
    elif n in (3,6,12):
        # Outward, inward and travelling ridges have different pivot points.
        for j in range(5):
            z=j-2
            if n==3:
                a=x+d*z*8
                rise=max(0,1-abs(z-4*u+2)*.65)*u
            elif n==6:
                a=x+z*(9+u*13)
                rise=max(0,1-abs(z)*.24)*u
            else:
                a=lead-12*d*j
                rise=max(0,u-j*.13)
            stone(s,a,198-12*rise,7,19*rise,d*z*.17)
    elif n in (4,13,19,24,31):
        r=(13+7*w)*(.7+.3*u)
        pg.draw.ellipse(s,INK,(x-r,196,2*r,5))
        for j in range(4):
            off=(j-1.5)*(9+5*v)
            if n==4:
                a,h=x+off*1.8,118-abs(off)*1.8
            elif n==13:
                a,h=x+off+d*(i-1)*38*v,91+13*j
            elif n==19:
                a,h=x+off,41+9*sin(j)
            elif n==24:
                a,h=x+off*.55,137-13*j
            else:
                a,h=x+off*2.4,64+39*(j%2)
            stone(s,a,191-h*(1-u**3),5,5+j,off+u)
    elif n==5:
        for j in range(6):
            q=max(0,u-j*.037)
            soil(s,origin+(x-origin)*q,190-212*q*(1-q),12-j*2)
    elif n == 33:
        for j in range(8):
            soil(s,lead-d*j*6,196-j%3*3,7-j*.8)
    elif n in (7,8,28,29,30,32):
        for j in range(7):
            if n==7:
                a=lead-d*j*12
            elif n==8:
                a=lead-d*j*5
            elif n==28:
                a=origin+(x-origin)*min(1,1.6*u)-d*j*4
            elif n==29:
                a=x+(-1)**j*j*11*v
            elif n==30:
                a=x+(-1)**j*j*12*u
            else:
                a=x+d*(j-3)*14
            b=197-abs(sin(j+u*8))*((8-j)*1.6)
            if n==8 or (n==28 and j%2):
                soil(s,a,b,9-j)
            else:
                stone(s,a,b,7,4,j*.82+u)
    elif n==9:
        for j in range(8):
            a=u*8-j*.43
            stone(s,lead-d*j*7,174+14*sin(a),9-j*.6,7-j*.4,a)
    elif n in (10,11,14,16):
        for j in range(6):
            sign=(-1)**j
            r=(14+9*j)*v
            if n==10:
                a,b=x+sign*(28+3*j),181-52*sin(u*pi+j*.13)
            elif n==11:
                a,b=x+sign*(29+r),196-13*j
            elif n==14:
                a,b=x+sign*(24+r),186-8*abs(sin(u*10+j))
            else:
                a,b=x+sign*12*j,195-28*abs(sin(j+u*pi))
            stone(s,a,b,6,4,j+u*4)
    elif n==15:
        a=x+(-1)**i*85*v
        stone(s,a,191-88*sin(pi*u),13,11,u*tau)
    elif n==18:
        for j in range(5):
            stone(s,x+(j-2)*9,197-u*(36-9*abs(j-2)),6,8,j)
    elif n==20:
        for side in (-1,1):
            for j in range(4):
                soil(s,x+side*(76*v+6*j),193-8*sin(j+u*6),7-j)
    elif n==21:
        for j in range(7):
            q=(u+.17*j)%1
            stone(s,x+d*(j-3)*13,62+130*q*q,5+j%4,6,q*5+j)
    elif n==22:
        for side in (-1,1):
            for j in range(6):
                a=x+side*(4+11*j)*u
                stone(s,a,195-38*u*abs(sin(j*.64)),8,6,side*j)
    elif n==23:
        for j in range(10):
            a=j*tau/10+u*6
            stone(s,x+cos(a)*(19+46*v),157+19*sin(a),9,5,a)
    elif n==25:
        for side in (-1,1):
            for j in range(4):
                stone(s,x+side*(66*v+11),179-14*j,9,7,side*u)
    elif n==26:
        for j in range(3):
            stone(s,x+(j-1)*23,190-54*u*(1-abs(j-1)*.45),11,9)
    elif n==27:
        a=-pi*.8*v
        for j in range(5):
            stone(s,x+d*j*14*sin(a),114+j*14*cos(a),7,6,j+u)


def scarab(s,x,t,k,p):
    # Anticipation under a capstone, six legs bracing, horn thrust and rockfall.
    rise=min(1,max(0,(t-.18)/.38))**2
    push=rise*k
    b=196-44*push
    flight=min(1,max(0,(t-.56)/.52))
    for side in (-1,1):
        for j in (-1,0,1):
            reach=(38+7*sin(j+t*16))*push
            leg=[(x+side*12*push,b+j*13*push),
                 (x+side*reach,b+(j*23-12)*push),
                 (x+side*(reach+9)*1.22,b+(j*22+6)*push),
                 (x+side*(reach+21),b+(j*23+7)*push)]
            for color,width in ((INK,8),(OCHRE,4),(GLINT,1)):
                pg.draw.lines(s,color,False,leg,max(1,round(width*push)))
    if push>.02:
        def oval(a,h,w,l,col):
            pg.draw.ellipse(s,col,(x+(a-w)*push,b+(h-l)*push,w*2*push,l*2*push))
        oval(0,7,27,32,INK)
        for side in (-1,1):
            oval(side*12,10,11,24,(22,110,104))
            oval(side*10,7,7,21,(44,177,142))
            oval(side*10,2,3,13,(255,219,96))
            for j in range(3):
                oval(side*15,1+7*j,3,2,INK)
        oval(0,-12,25,16,INK)
        oval(0,-15,22,11,OCHRE)
        oval(0,-18,16,7,GLINT)
        oval(0,-26,16,12,INK)
        for side in (-1,1):
            oval(10*side,-26,4,3,(255,251,164))
            tooth=[(x+side*u*push,b+h*push) for u,h in ((4,-30),(16,-45),(17,-55),(24,-47),(20,-36),(10,-30))]
            pg.draw.polygon(s,GLINT,tooth)
            pg.draw.lines(s,INK,True,tooth,2)
    h=b-76*push-155*flight*(1-flight)
    if flight<.12:
        stone(s,x,min(h,198-30*k),(14+25*k)*k,31*k,.15*sin(20*t))
    else:
        for j in range(7):
            side=(-1)**j
            u=(flight-.12)/.88
            stone(s,x+side*(j+1)*(4+u*14),min(198,h+u*u*112+j*2),
                  (9+j)*k,12*k,t*9*side+j)
    for j in range(-5,6):
        stone(s,x+j*(10+6*p),197-6*abs(sin(j+3*t)),9*k,7*k,j+t)


def plate(s,x,bottom,side,phase,burst=0.0,fade=1.0):
    """One fractured, tilted crust shelf. Local x is measured away from the cleft."""
    def pt(u,v):
        return (round(x+side*u),round(bottom+v))

    high=phase
    outline=[pt(2,-high),pt(24,-high*.96),pt(43,-high*.72),pt(59,-high*.67),
             pt(74,-high*.37),pt(97,-high*.22),pt(107,2),pt(83,9),
             pt(56,4),pt(37,11),pt(15,4),pt(3,2)]
    pg.draw.polygon(s,INK,outline)
    pg.draw.polygon(s,SHALE,outline[:7]+[outline[8],outline[10]])
    pg.draw.polygon(s,CLAY,[outline[0],outline[1],outline[2],outline[3],pt(47,-high*.29),pt(28,-high*.4)])
    pg.draw.polygon(s,OCHRE,[pt(28,-high*.4),pt(43,-high*.72),pt(59,-high*.67),pt(47,-high*.29)])
    pg.draw.polygon(s,(118,58,48),[pt(47,-high*.29),pt(59,-high*.67),pt(74,-high*.37),pt(66,1),pt(48,0)])
    pg.draw.polygon(s,(187,94,50),[pt(74,-high*.37),pt(97,-high*.22),pt(107,2),pt(83,9),pt(66,1)])
    pg.draw.lines(s,GLINT,False,[outline[0],outline[1],outline[2],outline[3]],2)
    # Irregular tilted strata follow each face instead of reading as flat bars.
    for j in range(3):
        v=j/4
        path=[pt(4+v*7, -high*(1-v)+5),pt(21+v*14,-high*.91*(1-v)+3),
              pt(40+v*9,-high*.68*(1-v)+5),pt(55+v*13,-high*.61*(1-v)+3)]
        pg.draw.lines(s,SHALE if j%2 else OCHRE,False,path,2)
    # Impact shards arc out of the split, then descend back to their source side.
    for j in range(4):
        u=(j+1)/5
        a=side*(11+u*(66+15*burst))
        h=bottom-high*(.44+.11*(j%2))-burst*(17+8*j)+fade*burst*burst*(22+12*j)
        r=5+3*(j%2)
        stone(s,x+a,h,r*fade,(r+2)*fade,side*(phase*.015+j*.73+burst))


def faultline(s,x,t,k,p):
    """Charge the cleft, heave apart two tectonic shelves, then settle debris."""
    charge=min(1.0,max(0.0,t/.40))
    ease=charge*charge*(3-2*charge)
    post=max(0.0,min(1.0,1.0-max(0.0,t-.62)/.78))
    force=max(0.0,min(1.0,k))*ease
    power=force*(17*post+78*max(0.0,min(1.0,p)))
    gap=3+force*(8+24*p)
    bottom=197+3*(1-ease)
    for side in (-1,1):
        plate(s,x+side*gap,bottom,side,power,force*p,post)
    # The exposed fault has a descending, stepped perspective rather than a beam.
    mouth=[(round(x-gap),round(bottom-2)),(round(x-5),round(bottom-7-power*.18)),
           (round(x-2),round(bottom+4)),(round(x+3),round(bottom+2-power*.44)),
           (round(x+gap),round(bottom-2)),(round(x+4),round(bottom+7)),
           (round(x-4),round(bottom+9))]
    pg.draw.polygon(s,INK,mouth)
    if p>.04:
        pg.draw.circle(s,GLINT,(x,192),round(6*p))
        seam=[(x+side*(gap-2),bottom-2) for side in (-1,1)]
        pg.draw.lines(s,GLINT,False,seam,2)
    # Branching cracks crawl through exposed soil and remain briefly after impact.
    fade=max(0.0,1-max(0.0,t-.62)/.86)
    for j in range(4):
        side=(-1)**j
        reach=(19+17*j)*ease*fade
        split=[(x+side*gap,bottom-1),(x+side*(gap+reach*.38),bottom-5-2*j),
               (x+side*(gap+reach*.58),bottom-2-j),(x+side*(gap+reach),bottom-8+2*j)]
        pg.draw.lines(s,INK,False,split,3)
        if p>.42 and not (j%2):
            pg.draw.lines(s,GLINT,False,split,1)
    if t<.95:
        for j in range(7):
            side=(-1)**j
            u=(j+1)/8
            px=x+side*(gap+u*(21+11*p))*ease
            py=bottom-8-ease*(25+25*p)*(1-u)+max(0.0,t-.62)**2*58
            stone(s,px,py,(4+j%3)*fade,(6+j%4)*fade,side*(u*3+t*5))


def mountain_teeth(s,x,t):
    # Keep each fault rooted at its own hit point while the next one rises.
    spell = SPELLS['EARTH_03']
    for i,(beat,offset) in enumerate(zip(spell.beats,spell.offsets)):
        age = t-beat
        if not -.23 < age < .52:
            continue
        b = x+offset
        height = (78,107,90)[i]
        lean = (-24,-6,27)[i]
        rise = min(1,1+age/.23)**2
        fall = max(0,(age-.18)/.34)**2
        h = height*(rise-fall)
        if h<2:
            continue

        def pt(u,v):
            return b+u+lean*v*(rise-fall),201-v*h

        # Broken ledges wrap around a darker side face. The three peaks
        # vary in height, slope and the positions of their fault seams.
        split = (.46,.58,.39)[i]
        rim = [pt(*uv) for uv in ((-25,0),(-20,.32),(-13,.39),(-17,split+.05),
               (-9,.76),(-7,.94),(2,1),(13,.71),(10,split),(18,split-.06),
               (15,.27),(26,.14),(24,0))]
        spine = [rim[6],pt(-1,.81),pt(5,split+.07),pt(1,split),pt(8,.36),pt(2,.22),pt(11,0)]
        pg.draw.polygon(s,SHALE,rim)
        pg.draw.polygon(s,CLAY,rim[:6]+spine)
        pg.draw.polygon(s,OCHRE,rim[3:6]+spine[:3])
        pg.draw.polygon(s,COLOR,[rim[4],rim[5],rim[6],spine[1]])
        pg.draw.lines(s,INK,True,rim,2)
        pg.draw.lines(s,GLINT,False,rim[3:7],2)
        pg.draw.lines(s,INK,False,spine,2)
        for path in ([rim[3],pt(-6,split-.06),spine[3],rim[9]],
                     [rim[1],pt(-8,.24),pt(-2,.28),spine[5],rim[10]]):
            pg.draw.lines(s,INK,False,path,4)
            pg.draw.lines(s,GLINT if abs(age)<.09 else COLOR,False,path,2)
        if age>-.06:
            for j in range(6):
                u = (age+.06)/(.31+.03*j)
                if u<1:
                    a = b+(-1)**j*(11+u*(41+5*j))
                    y = 196-4*u*(1-u)*(49+(j*29+i*7)%53)
                    stone(s,a,y,(5+j%3)*(1-u),6*(1-u),j+9*u)


def seal(s,x,y,n,t,k,p):
    if n==1:
        # A rough incline and staggered rolling boulders make this read as a slide.
        slope=[(x-91,198),(x-62,181),(x-30,187),(x+3,169),(x+45,177),(x+83,158),
               (x+97,198)]
        pg.draw.polygon(s,SHALE,slope)
        pg.draw.lines(s,INK,True,slope,3)
        for j in range(4):
            q=(t*72+j*31)%145
            _boulder(s,x-67+q,177-q*.16,10+(j%2)*4, t*3+j)
    elif n==2:
        # Alternating uppercut fists leave a pair of knuckle marks.
        pulse=.65+.28*(.5+.5*sin(t*15))
        _fist(s,x-22,186,pulse*.7,1,turn=sin(t*10))
        _fist(s,x+25,188,pulse*.58,-1,turn=-sin(t*10))
        for side in (-1,1):
            pg.draw.arc(s,GLINT,(x+side*13-13,156,28,26),.1*pi,.83*pi,2)
    elif n==3:
        mountain_teeth(s,x,t)
    elif n==4:
        fall=min(1.0,max(0.0,(t-.12)/.28))
        settle=max(.58,1.0-max(0.0,t-.52)*.42)
        _mountain(s,x,118+60*fall,1.0*settle,1,tilt=.07*sin(t*5))
        for side in (-1,1):
            pg.draw.lines(s,INK,False,[(x+side*63,198),(x+side*42,190),
                                       (x+side*24,194)],3)
    elif n==8:
        run=sin(t*13)
        _rhino(s,x+22*sin(t*3),189,.92,1,run=run)
        for j in range(4):
            _boulder(s,x-49-j*13,196-j%2*5,7-j*.7,t*2+j)
    elif n==14:
        gap=59-35*max(0,min(1,p))
        height=98+22*k
        _canyon(s,x,198,gap,height,t*2.3)
    elif n==16:
        _quake(s,x,193,.72+.38*max(0,min(1,p)),t*4,1)
        for j in range(5):
            stone(s,x+(-1)**j*(14+j*12),181-j%2*9,6+j%3,4,t*3+j)
    elif n==19:
        _foot(s,x+4*sin(t*4),197,1.06,1,crush=p)
        pg.draw.arc(s,INK,(x-68,181,136,30),.12*pi,.88*pi,3)
    elif n==6:
        for j in range(-3,4):
            r=(11+5*(j%2))*k
            stone(s,x+j*16,193-r*p,r,2*r,(j*.24))
    elif n==10:
        h=116+47*p
        for j in range(-3,4):
            length=(4-abs(j))*8*k
            stone(s,x+j*13*k,h+length*.52,13*k,length,.08*j)
        stone(s,x,h-10,61*k,20*k,.08*sin(t*8))
        for j in range(-3,4):
            stone(s,x+13*j*k,h-(27+6*sin(j))*k,9*k,7*k,j)
        for j in range(11):
            a=t*2+j*.31
            stone(s,x+sin(j*7)*46*k,h+19+(a%1)*max(0,176-h),4*k,6*k,a)
    elif n==20:
        for side in (-1,1):
            for j in range(5):
                stone(s,x+side*(23+9*j),193-21*sin(t*7+j)**2,6*k,5*k,j+t)
    elif n==27:
        for j in range(10):
            a=t*7+j*tau/10
            r=(59-20*p)*k
            stone(s,x+r*cos(a),138+r*sin(a),9*k,6*k,a)
    elif n==28:
        clip=s.get_clip()
        s.set_clip(clip.clip((0,0,s.get_width(),206)))
        scarab(s,x,t,k,p)
        s.set_clip(clip)
    elif n==33:
        faultline(s,x,t,k,p)


def impact(s,x,d,t,w,n,reduced):
    # Ground damage, then collapsing clods. Keep the creature or weapon legible.
    k=max(0,1-t/.63)
    if k<=0:
        return
    width=(26+11*w+n%7*3)*k
    if n in CAMPAIGN_IDS:
        if n==1:
            _boulder(s,x,181+10*(1-k),17*k,0.22+t*5)
            for j in range(1 if reduced else 4):
                _boulder(s,x-d*(21+17*j)*k,194-j%2*7,6*k, t*4+j)
            pg.draw.arc(s,INK,(x-51*k,184,102*k,29),.08*pi,.92*pi,3)
        elif n==2:
            _fist(s,x-d*7,190,.88*k,d,turn=1-k)
            for side in (-1,1):
                crack=[(x+side*8,196),(x+side*19,188),(x+side*27,192),
                       (x+side*40,180+3*(side<0))]
                pg.draw.lines(s,INK,False,crack,3)
                if not reduced:
                    pg.draw.lines(s,GLINT,False,crack,1)
        elif n==3:
            for j,scale in enumerate((.42,.57,.46)):
                _mountain(s,x+d*(j-1)*29,198,scale*k,d,tilt=(j-1)*.14)
            for side in (-1,1):
                pg.draw.lines(s,INK,False,[(x,195),(x+side*23,191),(x+side*44,197)],3)
        elif n==4:
            _mountain(s,x,197,1.03*k,d,tilt=.04*sin(t*8))
            for side in (-1,1):
                for j in range(2 if reduced else 5):
                    _boulder(s,x+side*(49+13*j)*k,190-j*8,7*k,t*7+j)
        elif n==8:
            _rhino(s,x,190,.9*k,d,run=sin(t*20))
            for j in range(1 if reduced else 4):
                _boulder(s,x-d*(38+14*j)*k,195-j%2*7,6*k,t*3+j)
        elif n==14:
            _canyon(s,x,198,26+20*k,116*k,t*6,reduced=reduced)
        elif n==16:
            _quake(s,x,193,.58+.52*k,t*9,d,reduced=reduced)
        else:  # EARTH_19, one enormous sole stamps a crater into the floor.
            _foot(s,x,198,1.12*k,d,crush=k)
            for side in (-1,1):
                pg.draw.lines(s,INK,False,[(x+side*30,195),(x+side*52*k,189),
                                           (x+side*70*k,195)],3)
        for a,b,j,f in flecks(x,d,t,w,n,reduced):
            r=(2+j%5)*f
            if j%4==0:
                soil(s,a,b,1.3*r)
            else:
                stone(s,a,b,r,.82*r,j+t*12)
        return
    if n in (5,8,9,15,20):
        for j in range(4):
            soil(s,x+d*j*width*.31,197-4*j,(9-j)*k)
    elif n in (3,7,12,14,19,28,29,30,33):
        for sign in (-1,1):
            path=[(x+width*sign*j*.23,198+sin(j*11+n)*3) for j in range(6)]
            pg.draw.lines(s,INK,False,path,4)
            if not reduced and t<.2:
                pg.draw.lines(s,GLINT,False,path,2)
    else:
        for j in range(-3,4):
            stone(s,x+j*width*.24,198-4*sin(j+n),9*k,5*k,n+j)
    for a,b,j,f in flecks(x,d,t,w,n,reduced):
        r=(2+j%5)*f
        if j%4==0:
            soil(s,a,b,1.3*r)
        else:
            stone(s,a,b,r,.82*r,j+t*12)
