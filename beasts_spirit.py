"""Four summoned animals. Coordinates use the point of contact as the origin."""
from math import cos, sin, pi
import pygame


def _sat(t):
    return min(1.,max(0.,t))


def draw(s,school,t,m,size):
    p,gather,extend,land,spring,recoil=m
    tail = 1-recoil**2
    launch = .22+.78*(1-(1-_sat(p/.56))**2)
    scale = size*launch*(.18+.82*tail)
    arc = sin(pi*p)
    x = 72+128*p+83*(1-tail**2)+16*spring
    y = 186+6*p-50*arc-46*sin(recoil*pi*.76)-17*spring+8*gather
    angle = -.2*arc+.11*p-.38*recoil
    dark = (18,14,34)
    gold = (255,195,68)
    ivory = (255,247,205)
    if school in ('WIND','DARK'):
        y -= (25 if school == 'WIND' else 13)*arc+24*recoil
        angle = -.72+1.79*(p*p*(3-2*p))-1.81*recoil+.48*extend-.32*spring+.11*land
    elif school == 'LIGHT':
        angle = -.18*arc-.27*recoil-.15*gather+.26*extend+.05*land-.12*spring
        y += 16*arc+7*gather
        scale = min(scale, (x-7)/146, (y-6)/157)
    elif school == 'EARTH':
        scale = min(scale, (x-5)/176)
        y += 32*arc+11*spring
        angle += .06*sin(t*20)*arc+.14*gather+.12*extend-.10*land-.16*spring
    dx,dy = scale*cos(angle),scale*sin(angle)
    pivot = None

    def point(a,b):
        if pivot:
            u,v,c,h = pivot
            a,b = u+(a-u)*c-(b-v)*h,v+(a-u)*h+(b-v)*c
        return round(x+a*dx-b*dy),round(y+a*dy+b*dx)

    def shape(c,*vertices):
        pygame.draw.polygon(s,c,[point(*v) for v in vertices])

    def stroke(c,w,*vertices):
        pygame.draw.lines(s,c,False,[point(*v) for v in vertices],max(1,round(w*scale)))

    def dot(c,u,v,r):
        pygame.draw.circle(s,c,point(u,v),max(1,round(r*scale)))

    if school == 'WIND':
        ink,color,light,shade = (14,80,93),(73,245,187),(222,255,245),(22,163,154)
        # Three tail streamers follow the flight line behind the actual feathers.
        for j in (-1,0,1):
            stroke(color,2,*[(-62-i*6,j*(7+i)+4*sin(15*t-i*.5)) for i in range(12)])
            shape(dark,(-38,0),(-84,16*j-6),(-81,16*j+5),(-43,9))
            shape(color,(-45,2),(-82,16*j-3),(-75,16*j+3))
        # Layer separated flight feathers beneath the shorter shoulder coverts.
        for side in (-1,1):
            spread = side*(.78+.12*sin(12*p+12*recoil)+.17*gather-.38*extend+.22*land+.1*spring)
            sweep = 19*_sat((p-.72)/.28)*(1-recoil)+21*extend-10*spring
            def wing(c,*vertices):
                shape(c,*[(a-sweep*v/80,v*spread) for a,v in vertices])
            wing(dark,(-24,3),(-15,24),(-31,54),(-70,83),(-60,39),(-51,8))
            for i in range(6):
                a,v = -28-4*i,52-7*i
                end = -66-i*5+max(0,i-3)*8
                height = 87-i*12
                wing(dark,(a+7,v-7),(a,v+5),(end,height),(end+10,height-16),(a-9,v-10))
                wing(color,(a+4,v-5),(a,v+3),(end+3,height-3),(end+15,height-16),(a-7,v-8))
                wing(light,(a,v+1),(end+7,height-6),(a-9,v+2))
            wing(ink,(-22,0),(-16,24),(-29,52),(-48,50),(-42,38),(-60,35),(-50,25),(-63,17),(-41,4))
            wing(color,(-25,0),(-18,23),(-30,49),(-39,46),(-33,34),(-49,31),(-39,22),(-54,17))
            wing(light,(-25,2),(-18,24),(-29,49),(-24,24))
            wing(ink,(-26,22),(-35,29),(-28,38),(-29,29))
        shape(dark,(-76,2),(-45,-18),(-19,-16),(-11,7),(-32,19),(-55,13))
        shape(shade,(-70,1),(-44,-15),(-23,-13),(-14,6),(-36,15),(-52,10))
        shape(light,(-54,4),(-27,-2),(-16,5),(-32,14),(-44,10),(-40,8))
        for i in range(3):
            a = -48+i*7
            shape(ink,(a,3),(a+8,2),(a+4,7))
        # Toes extend past the chest as the hawk stoops.
        for j in (0,1):
            a = -27+j*12+10*p*p+11*extend-9*gather-10*spring
            v = 24-j*5-9*gather-7*spring-5*land
            for c,w in ((dark,6),(gold,3)):
                stroke(c,w,(-47+j*9,10),(a-10,v-2),(a,v))
            for k in range(3):
                f,h = a+7-3*k,v-4+5*k
                stroke(dark,4,(a-3,v),(f,h),(f+1,h+4))
                stroke(gold,2,(a-3,v),(f,h))
        # Light hood, dark cheek stripe and a high contrast hooked bill.
        shape(dark,(-46,-14),(-33,-16),(-41,-25),(-18,-22),(-9,-18),(-6,-7),(-17,6),(-36,5),(-32,0),(-46,2),(-39,-7))
        shape(light,(-39,-13),(-28,-15),(-34,-21),(-18,-19),(-12,-16),(-9,-7),(-18,3),(-32,3),(-27,-3),(-40,0),(-33,-8))
        shape(ink,(-37,-16),(-20,-16),(-10,-12),(-13,-8),(-19,-8),(-24,2),(-26,-8))
        shape(dark,(-30,-14),(-13,-11),(-17,-6),(-23,-7))
        pygame.draw.circle(s,gold,point(-19,-10),max(1,round(3*scale)))
        pygame.draw.circle(s,dark,point(-18,-10),max(1,round(1.5*scale)))
        stroke(light,2,(-30,-16),(-14,-12))
        shape(dark,(-11,-13),(-2,-10),(2,-4),(0,2),(-5,-3),(-14,-3))
        shape(gold,(-10,-12),(-3,-9),(0,-4),(0,0),(-4,-5),(-13,-5))
        shape(light,(-10,-12),(-4,-9),(-2,-7),(-11,-10))

    elif school == 'EARTH':
        # Short, paired legs gallop independently under overlapping basalt plates.
        coal, rust, stone, rim = (61,42,54), (150,75,51), (193,133,81), (255,214,143)
        for i,u in enumerate((-127,-69,-116,-57)):
            front = 1 if i%2 else -1
            stride = sin(t*21+i*2.4)*(1-p+.55*arc+recoil)*19 + front*(16*extend-12*gather+9*land)
            v = -4-abs(stride)*.4-7*gather+4*land-7*spring
            shape(dark,(u-13,-36),(u+16,-38),(u+13,-19),(u+stride+15,v),
                  (u+stride-7,v),(u+stride-11,v-6),(u-17,-19))
            shape(rust if i>1 else coal,(u-10,-35),(u+11,-29),(u+stride+9,v-7),
                  (u+stride-6,v-7),(u-11,-19))
            stroke(stone,3,(u+stride-5,v-6),(u+stride+11,v-6))
        stroke(dark,5,(-128,-56),(-153,-42),(-165,-42+9*sin(t*17)))
        shape(dark,(-146,-26),(-149,-51),(-132,-70),(-104,-71),(-75,-83),(-53,-75),
              (-29,-50),(-33,-25),(-70,-13),(-103,-19),(-122,-13))
        for u,v,w in ((-126,-49,21),(-98,-46,25),(-72,-51,30)):
            shape(coal,(u-w,v-7),(u-6,v-w),(u+w,v-12),(u+w-2,v+19),(u+1,v+29),(u-w+4,v+12))
            shape(stone,(u-w+2,v-6),(u-5,v-w+3),(u+w-4,v-11),(u+2,v+23),(u-6,v+4))
            shape(rust,(u+1,v-7),(u+w-4,v-11),(u+w-6,v+11),(u+2,v+23))
            stroke(rim,2,(u-w+4,v-6),(u-5,v-w+3),(u+w-4,v-11))
            stroke(gold,2,(u-10,v-3),(u+1,v+7),(u+11,v-5))
        # Pivot around the planted muzzle so the horn hooks up on the rebound.
        tilt = .34*gather+.12*extend-.18*land-.38*spring
        pivot = (0,0,cos(tilt),sin(tilt))
        shape(dark,(-57,-42),(-67,-72),(-49,-65),(-43,-53),(-23,-46),(-8,-35),
              (2,-18),(0,0),(-24,0),(-47,-13),(-57,-30))
        shape(rust,(-53,-45),(-61,-66),(-51,-61),(-43,-48),(-23,-42),(-8,-26),
              (-2,-9),(-7,-4),(-21,-3),(-42,-15),(-53,-32))
        shape(stone,(-52,-44),(-39,-47),(-16,-37),(-3,-22),(-16,-17),(-40,-24))
        shape(rim,(-30,-43),(-22,-64),(-20,-37))
        shape(dark,(-23,-31),(-6,-49),(0,-67),(3,-39),(-4,-24))
        shape(ivory,(-20,-31),(-5,-47),(-1,-58),(0,-40),(-6,-27))
        shape(gold,(-20,-31),(-5,-47),(-9,-32))
        shape(dark,(-46,-40),(-26,-34),(-32,-27),(-40,-28))
        shape(coal,(-59,-45),(-44,-36),(-40,-21),(-48,-13),(-58,-27))
        stroke(rim,2,(-57,-41),(-50,-32),(-46,-24))
        stroke(coal,3,(-46,-37),(-35,-31),(-26,-32))
        dot(gold,-35,-32,3)
        dot(dark,-34,-32,1)
        dot(dark,-10,-15,4)
        stroke(coal,2,(-32,-12),(-16,-6),(-3,-8))

    elif school == 'LIGHT':
        amber, honey, sun = (162,83,46), (231,150,57), (255,226,121)
        # Forelegs extend for landing; hind legs fold back into the leap.
        for i,(hip,knee,hoof) in enumerate(((-95,-113,-102),(-43,-29,-37),(-81,-100,-87),(-35,-13,0))):
            stride = sin(t*15+i)*12*(arc+.72*sin(pi*recoil))
            stride += (1 if i%2 else -1)*(13*extend-10*gather-7*spring)
            knee += stride
            knee -= (7 if i%2 else -7)*land
            hoof += stride*1.5
            v = -abs(stride)*.6-5*(i!=3)
            pts = ((hip,-54),(knee,-24),(hoof,v-5))
            stroke(dark,10,*pts)
            stroke(amber if i<2 else sun,6,*pts)
            shape(dark,(hoof-5,v-7),(hoof+2,v-8),(hoof+7,v),(hoof-5,v))
            stroke(ivory,2,(hoof-4,v-9),(hoof+1,v-9))
            shape(sun if i>=2 else amber,(hip-8,-52),(hip+8,-53),(knee+2,-24),(knee-3,-24))
        shape(ivory,(-97,-60),(-127,-83),(-119,-60),(-102,-51))
        shape(dark,(-109,-53),(-104,-67),(-90,-74),(-51,-66),(-28,-98),(-5,-92),
              (-21,-62),(-17,-50),(-25,-52),(-29,-36),(-56,-38),(-80,-43),(-96,-33))
        shape(honey,(-105,-53),(-103,-64),(-89,-71),(-48,-63),(-28,-94),(-9,-92),
              (-24,-61),(-22,-55),(-28,-57),(-34,-40),(-60,-40),(-85,-47),(-96,-38))
        shape(ivory,(-100,-66),(-89,-71),(-48,-63),(-27,-96),(-35,-64),(-44,-48),(-55,-58),(-88,-64))
        shape(amber,(-99,-39),(-90,-56),(-76,-61),(-86,-47))
        for j in range(7):
            dot(ivory,-91+6*j,-59+4*(j%2),2)
        # The crown tips into the charge independently of the galloping legs.
        tilt = -.18*gather+.44*extend+.29*land-.2*spring
        pivot = (-24,-87,cos(tilt),sin(tilt))
        for j in (1,0):
            def tine(*pts):
                for c,w in ((amber,6),(sun if j else ivory,3)):
                    stroke(c,w,*[(-20+(u+20)*(1 if not j else -.63),v+6*j) for u,v in pts])
            tine((-20,-93),(-33,-110),(-59,-115),(-80,-136),(-81,-148))
            tine((-35,-110),(-41,-123),(-37,-139))
            tine((-59,-115),(-64,-127),(-59,-148))
            tine((-76,-132),(-95,-139),(-101,-150))
        shape(dark,(-19,-85),(-48,-97),(-51,-107),(-25,-100),(-14,-104),(12,-83),(8,-74),(-14,-77))
        shape(sun,(-20,-87),(-45,-99),(-46,-104),(-25,-97),(-14,-101),(9,-82),(5,-77),(-13,-81))
        shape(ivory,(-22,-96),(-14,-101),(5,-86),(-11,-90))
        shape(amber,(-30,-66),(-14,-85),(-25,-58),(-35,-43))
        shape(ivory,(-29,-72),(-14,-81),(-19,-69),(-14,-70),(-24,-51),(-29,-58))
        stroke(sun,2,(-30,-62),(-34,-50),(-42,-42))
        dot(dark,-13,-91,4)
        dot(ivory,-12,-92,1)
        dot(dark,8,-81,4)
    elif school == 'DARK':
        ink, plum, violet, rose = (27,14,54), (67,36,114), (158,91,221), (255,90,161)
        for i in range(5):
            v = (i-2)*7+4*sin(14*t+i*.62)
            shape(ink,(-47,4),(-100-6*(2-abs(i-2)),v),(-99,v+6),(-45,12))
            stroke(violet,2,(-59,4),(-99,v+3))
        # Primary feathers flare on recovery, swept back during the stoop.
        for d in (-1,1):
            spread = .74+.15*sin(17*t)+.10*arc-.42*extend+.16*gather+.12*land+.14*spring
            def wing(c,*pts):
                shape(c,*[(u-(13*p+22*extend-12*spring)*v/88,d*v*spread) for u,v in pts])
            wing(ink,(-30,0),(-20,41),(-65,97),(-91,42),(-71,10))
            for i in range(7):
                u,v = -45-i*7,106-i*12
                wing(dark,(-25,16),(u,v),(u-11,v-17),(-65,9))
                wing(plum,(-31,24),(u-1,v-7),(u-8,v-17),(-63,10))
                wing(violet,(-34,27),(u,v),(u-3,v-21))
            wing(ink,(-25,3),(-17,37),(-42,71),(-40,53),(-59,61),(-53,41),(-77,43),(-59,19),(-76,13))
            wing(violet,(-23,8),(-17,37),(-42,71),(-25,37))
            wing(rose,(-28,23),(-27,35),(-44,49),(-36,33))
            wing(plum,(-31,16),(-47,39),(-46,30),(-65,37),(-49,15))
        shape(dark,(-90,4),(-59,-17),(-33,-20),(-13,-14),(-5,-1),(-32,21),(-57,15))
        shape(plum,(-83,5),(-59,-14),(-35,-17),(-18,-8),(-34,18),(-54,12))
        shape(ink,(-73,4),(-38,-14),(-15,-10),(-30,18),(-39,13),(-55,17),(-51,8))
        shape(violet,(-65,-16),(-46,-24),(-23,-21),(-15,-13),(-31,-13),(-43,-19))
        shape(ink,(-66,-17),(-39,-21),(-25,-19),(-14,-10),(-27,8),(-52,6),(-44,0),(-58,-1),(-48,-8))
        shape(violet,(-26,-11),(-9,-10),(2,0),(-9,3),(-28,1))
        shape(ink,(-23,-5),(-7,-4),(0,0),(-23,-1))
        stroke(rose,2,(-22,1),(-11,3),(0,0))
        shape(rose,(-52,-15),(-28,-12),(-34,-5),(-42,-8))
        dot(ivory,-35,-10,3)
        dot(ink,-34,-10,1)
        for j in range(4):
            shape(violet,(-52+5*j,5),(-56+5*j,13),(-47+5*j,7))
        for j in range(2):
            u = -39+j*11+10*p*p+12*extend-5*gather-6*spring
            v = 14+j*4+7*p*p-7*recoil-8*gather+6*extend
            stroke(dark,5,(u-13,8),(u-6,v),(u+5,v))
            stroke(violet,2,(u-13,8),(u-6,v),(u+5,v))
            for i in range(3):
                stroke(rose,1,(u,v),(u+i*4,v+1),(u+i*4+1,v+5))
