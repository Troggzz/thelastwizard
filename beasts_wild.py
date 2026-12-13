"""Original pixel animal apparitions. Positions use the active spell's local clock."""
from math import sin, cos, pi
import pygame


def _clamp(x):
    return max(0., min(1., x))


class _Pose:
    def __init__(self, screen, x, y, angle, scale):
        self.s = screen
        self.x, self.y = x, y
        self.scale = scale
        self.a, self.b = cos(angle)*scale, sin(angle)*scale

    def pt(self, x, y):
        return round(self.x+x*self.a-y*self.b), round(self.y+x*self.b+y*self.a)

    def fill(self, color, *pts):
        pygame.draw.polygon(self.s, color, [self.pt(*v) for v in pts])

    def stroke(self, color, width, *pts):
        pygame.draw.lines(self.s, color, False, [self.pt(*v) for v in pts], max(1,round(width*self.scale)))

    def dot(self, color, x, y, r=1):
        pygame.draw.circle(self.s, color, self.pt(x,y), max(1,round(r*self.scale)))

    def mirror(self, color, side, *pts):
        self.fill(color, *((x*side,y) for x,y in pts))


def _phoenix(p,t,m,k):
    ink,deep,red,orange,gold,white = '#48112e','#952032','#e33723','#ff7725','#ffd754','#fffad6'
    # Three long, independently waving trains behind the fan of primary feathers.
    for d in (-1,1,0):
        strand=[]
        for j in range(11):
            h=j/10
            strand.append((d*h*(27+6*sin(12*t+h*8))+6*h*sin(h*8+t*10),-37-67*h+abs(d)*12*h))
        p.stroke(deep,10,*strand[:-1])
        p.stroke(orange,6,*strand)
        p.stroke(white,2,*strand)
        x,y=strand[-1]
        p.fill(red,(x-6,y+5),(x-5,y-5),(x+3,y-14),(x+5,y),(x,y+8))
        p.fill(gold,(x-3,y+3),(x+2,y-8),(x+3,y+1),(x,y+5))
    flap=sin(12*t)*14+19*k+27*m.gather-23*m.land-19*m.spring
    fold=1-.35*m.gather-.46*m.extend-.2*m.spring
    for d in (-1,1):
        # Fold the primaries at the wrist for the dive, flare them at touchdown.
        def wing(color,*verts):
            p.mirror(color,d,*[(x-(1-fold)*max(0,x-12),y) for x,y in verts])
        for i in reversed(range(7)):
            x=26+(10+1.8*cos(t*13))*i
            y=-12-6*i-flap*i/6
            a=13+4*i
            b=-33-4*i
            wing(ink,(5,-27),(a,b-12),(x+5,y-23),(x+1,y-2),(x-7,y+6),(a-2,b+19))
            wing(red,(a-4,b),(x+2,y-18),(x-2,y-3),(x-9,y+2),(a-4,b+13))
            wing(orange,(a,b),(x,y-13),(x-10,y),(a,b+6))
            wing(gold,(a,b),(x-3,y-7),(a+5,b+5))
        wing(deep,(2,-33),(14,-56),(31,-63),(65,-81-flap),(52,-57),(24,-42),(12,-19))
        wing(orange,(4,-41),(19,-57),(37,-60),(61,-76-flap),(44,-56),(21,-46),(10,-27))
        wing(white,(10,-43),(26,-58),(34,-58),(51,-66-flap*.6),(29,-50))
        for j in range(4):
            x=14+j*9
            y=-42-j*5
            wing(gold,(x,y),(x+11,y-5),(x+7,y+5),(x+2,y+8))
        p.mirror(ink,d,(0,-23),(7,-49),(22,-65),(18,-38),(10,-21))
        p.mirror(gold,d,(0,-25),(8,-45),(19,-59),(15,-39))
    p.fill(ink,(-15,-36),(0,-53),(15,-36),(13,-19),(7,-14),(0,1),(-7,-14),(-13,-19))
    p.fill(orange,(-12,-32),(0,-48),(12,-32),(10,-19),(0,-10),(-10,-19))
    p.fill(white,(0,-43),(5,-31),(0,-21),(-5,-31))
    for d in (-1,1):
        p.mirror(ink,d,(2,-18),(12,-29),(10,-19),(4,-15))
        p.mirror(white,d,(4,-18),(10,-25),(8,-19))
        p.dot(ink,6*d,-19,2)
    p.fill(gold,(-5,-15),(0,-20),(5,-15),(0,0))
    p.stroke(white,1,(0,-18),(0,-3))


def _wolf(p,t,m,k):
    ink,deep,blue,sky,snow,cyan = '#102146','#224577','#4c81b3','#9eddf9','#ecffff','#39fff0'
    wave=sin(t*13)*9+17*m.gather-14*m.extend+10*m.spring
    p.fill(ink,(-91,-29),(-112,-25),(-133,-41+wave),(-151,-42+wave),(-141,-28+wave),
           (-150,-32+wave),(-128,-13+wave*.4),(-112,-10),(-91,-16))
    p.fill(sky,(-94,-24),(-115,-22),(-130,-36+wave),(-145,-39+wave),(-124,-17+wave*.4),(-109,-13))
    p.fill(snow,(-123,-28),(-146,-40+wave),(-137,-27+wave),(-142,-28+wave),(-126,-16+wave*.4))
    for d in (1,0):
        bend=d*9+(1-k)*8+8*sin(18*t+d*2)+15*m.gather-8*m.extend
        p.fill(ink,(-77,-26),(-90,-5),(-116,-4-bend),(-126,-9-bend),(-108,-15-bend),(-101,-32))
        p.fill(blue if d else sky,(-82,-24),(-92,-8),(-116,-6-bend),(-121,-9-bend),(-104,-12-bend),(-97,-28))
    p.fill(ink,(-111,-22),(-104,-39),(-85,-45),(-57,-46),(-29,-54),(-23,-23),(-48,-12),(-78,-19),(-91,-12))
    p.fill(blue,(-107,-23),(-101,-36),(-84,-42),(-58,-43),(-28,-51),(-29,-24),(-52,-16),(-81,-23),(-94,-15))
    p.fill(sky,(-103,-32),(-83,-40),(-56,-42),(-39,-48),(-65,-31),(-77,-34),(-94,-24))
    p.fill(snow,(-101,-35),(-83,-41),(-58,-43),(-80,-37),(-85,-38))
    for j in (1,0):
        x=-21*j+9*(1-k)*sin(t*15+j*2)-20*m.gather+11*m.extend-12*m.spring
        y=-8*j-10*(1-k)*abs(cos(t*12+j))-12*m.gather-11*m.spring
        p.fill(ink,(-55+x,-32),(-30+x,-27),(x-9,y-12),(x,y-7),(x,y),(x-14,y),(x-38,y-11),(-55+x,-13))
        p.fill(blue if j else sky,(-52+x,-28),(x-32,-24),(x-9,y-9),(x-3,y-6),(x-2,y-2),(x-13,y-2),(x-39,y-14))
        for n in range(3): p.stroke(snow,1,(x-8-n*3,y-6),(x-4-n*3,y-2))
    # Shoulder rolls across the foreleg as the jaw reaches past the planted paw.
    p.fill(blue,(-69,-33),(-54,-41),(-41,-30),(-47,-13),(-58,-18))
    p.fill(sky,(-65,-31),(-54,-37),(-46,-29),(-51,-20),(-55,-28))
    p=_Pose(p.s,*p.pt(-3*m.gather+3*m.extend,8*m.land-5*m.spring),
            -.09*m.gather+.09*m.extend+.1*m.land,p.scale)
    p.fill(ink,(-31,-54),(-57,-69),(-50,-54),(-74,-51),(-64,-43),(-75,-37),(-55,-36),(-68,-24),
           (-46,-27),(-51,-15),(-25,-26),(-12,-28),(1,-39),(0,-46),(-17,-49),(-22,-58),(-26,-71))
    p.fill(sky,(-33,-51),(-53,-64),(-46,-51),(-67,-49),(-53,-44),(-67,-39),(-47,-39),(-60,-29),(-39,-32),
           (-46,-20),(-18,-32),(-3,-41),(-4,-44),(-20,-46),(-24,-55),(-26,-64))
    p.fill(blue,(-50,-59),(-39,-52),(-44,-47))
    p.fill(snow,(-48,-45),(-36,-53),(-24,-54),(-14,-46),(-26,-46),(-41,-38),(-38,-41),(-58,-36))
    p.fill(snow,(-34,-37),(-14,-44),(-3,-41),(-19,-36),(-42,-26))
    p.fill(ink,(-35,-49),(-22,-45),(-27,-41))
    p.dot(ink,-27,-45,4)
    p.dot(cyan,-26,-45,2)
    p.dot(snow,-25,-46)
    p.fill(ink,(-9,-46),(1,-45),(0,-40),(-5,-39))
    jaw=-32+11*m.extend+6*m.land-2*m.spring
    p.fill(ink,(-25,-36),(-4,-40),(-9,jaw),(-22,jaw-2),(-29,-32))
    p.fill('#a13d67',(-21,-35),(-8,-37),(-12,jaw-3),(-21,jaw-5))
    p.stroke(sky,3,(-25,-32),(-18,jaw-2),(-9,jaw-1))
    p.fill(snow,(-13,-35),(-9,-36),(-12,-31))


def _tiger(p,t,m,k):
    # Lead claw is local (0,0). The far leg, shoulder and hips absorb the landing in sequence.
    ink,shade,steel,coat,lit='#131431','#414677','#889aca','#c7dcf7','#f5feff'
    u=m.approach
    after=(1-k) if u>=1 else 0
    push=sin(pi*u)**.7*(1-.78*m.gather)
    tuck=1-push
    hip=-111+13*tuck+11*after+11*m.gather-7*m.extend
    high=-49-11*k+5*sin(12*t)+7*after+12*m.gather+9*m.land-6*m.extend
    tail=[]
    for i in range(23):
        a=i/22
        tail.append((hip-7-54*sin(a*3.23)+7*a*sin(t*9+a*4),
                     high-57*a+6*sin(a*5+t*9)*a))
    p.stroke(ink,10,*tail)
    p.stroke(coat,5,*tail)
    for x,y in tail[3::3]: p.dot(ink,x,y,4)
    # Far hock stretches away from the leading haunch on push-off.
    x=hip-17-27*push
    y=-20-6*k+8*push
    p.fill(ink,(hip-16,high),(hip+15,high+3),(hip+19,high+21),(x+1,y-7),
           (x+9,y-6),(x+11,y+2),(x-16,y+2),(x-21,y-7),(hip-18,high+14))
    p.fill(steel,(hip-14,high),(hip+12,high+3),(hip+14,high+20),
           (x-6,y-6),(x+6,y-3),(x+6,y),(x-14,y),(x-17,y-6),(hip-14,high+12))
    p.fill(ink,(hip-21,high+6),(hip-15,high-14),(hip,high-22),(-76,-67),(-54,-76),
           (-26,-72),(-17,-40),(-44,-18),(-64,-17),(hip+18,high+17),(hip+1,high+30))
    p.fill(steel,(hip-18,high+6),(hip-12,high-11),(hip,high-19),(-75,-64),(-54,-73),
           (-30,-68),(-20,-41),(-47,-21),(-62,-20),(hip+18,high+13),(hip+2,high+26))
    p.fill(coat,(hip-15,high+3),(hip-9,high-12),(hip,high-18),(-74,-63),(-52,-72),
           (-34,-67),(-54,-25),(-83,-37),(hip+12,high+3),(hip+3,high+15))
    p.fill(lit,(hip-8,high-12),(hip,high-18),(-74,-63),(-56,-71),(-82,-55))
    p.fill(lit,(-90,-35),(-65,-30),(-40,-42),(-54,-20),(-65,-21))
    for j in range(7):
        a=j/7
        x=hip-12+(-53-hip)*a
        y=(high-14)*(1-a)-68*a
        p.fill(ink,(x,y),(x+6,y-1),(x+3,y+9),(x+9,y+19+j%3*5),(x,y+13))
    for i in range(3):
        a=hip-9+i*5
        p.fill(ink,(a-5,high+2+8*i),(a+11,high+4+6*i),(a,high+8+8*i))
    # Visible hind thigh curves into the shin, foot planted on impact.
    hock = hip-18-12*push
    foot = hip-4-21*push
    h = -5-15*push-9*m.gather-8*m.spring
    p.fill(ink,(hip-19,high+1),(hip+1,high-11),(hip+18,high+10),(hip+15,high+23),
           (hock+7,h-10),(foot+12,h-6),(foot+14,h+2),(hock,h+2),(hock-6,h-11),(hip-9,high+18))
    p.fill(coat,(hip-16,high),(hip,high-6),(hip+14,high+9),(hip+12,high+21),
           (hock+2,h-10),(foot+8,h-5),(foot+9,h-1),(hock+1,h),(hock-3,h-11),(hip-6,high+18))
    p.fill(lit,(hip-10,high),(hip,high-6),(hip+13,high+9),(hip+8,high+16))
    for i in range(3):
        p.fill(ink,(hip-14+3*i,high+7*i),(hip+5,high+6*i+7),(hip-10+3*i,high+7*i+6))
    p.stroke(steel,3,(hock+2,h-9),(hip+13,high+21))
    for q in range(2):
        a=hip+11+q*21
        z=sin(t*41+q)*7
        bolt=((a+5,high+5),(a-5,-66),(a+2+z,-63),(a-13,-83+z),(a-10,-77),(a-23,-88))
        p.stroke('#6541e5',4,*bolt)
        p.stroke('#c2efff',2,*bolt)
        p.stroke(lit,1,bolt[3],(a-3,-87),(a-7,-94+z))
    # The nearer forepaw trails the other one, with the toes and claws fanned out.
    for j in (1,0):
        wrist=-13-32*(1-_clamp(u*2.2))+8*push-14*after+j*(24-9*k)-22*m.gather+9*m.extend
        v=-9-17*push-j*(14-4*k)+6*after-12*m.gather+10*m.extend-12*m.spring
        elbow=-50+20*push-8*after+10*j-14*m.gather+8*m.land
        p.fill(ink,(-69,-55),(-43,-47),(elbow+6,v-18),(wrist+8,v-9),(wrist+9,v+5),
               (wrist-10,v+9),(elbow-7,v+2),(-68,-22))
        p.fill(steel if j else coat,(-66,-54),(-46,-44),(elbow+3,v-16),(wrist+5,v-6),
               (wrist+5,v+4),(wrist-10,v+6),(elbow-6,v-1),(-65,-24))
        p.fill(steel if j else lit,(-63,-35),(elbow-4,v-6),(wrist+3,v+2),(wrist-11,v+5),(elbow-5,v-1))
        p.fill(ink,(-66,-38),(-54,-29),(-65,-30))
        p.fill(ink,(elbow-4,v-19),(elbow+12,v-13),(elbow+3,v-9))
        p.fill(ink,(wrist-19,v-12),(wrist-12,v-9),(wrist-11,v+1))
        for i in range(3):
            a,b=wrist+7-i*6,v+i*2
            p.dot(ink,a,b,6 if j else 8)
            p.dot(steel if j else lit,a,b,4 if j else 6)
            p.fill(ink,(a-3,b),(a+4,b-2),(a+9,b+7),(a+6,b+10))
            p.fill(lit,(a,b),(a+3,b-1),(a+7,b+6),(a+6,b+8))
        arc=((wrist-16,v-9),(wrist-2,v-14),(wrist-7,v-8),(wrist+12,v-3),(wrist+15,v+5))
        p.stroke('#8469ff',3,*arc)
        p.stroke('#dcfaff',1,*arc)
    for i in range(4):
        a,b=-68+i*3,-69+8*i
        p.fill(ink,(a+11,b-5),(a-12,b-7),(a-4,b+4),(a-16,b+10),(a+16,b+13))
        p.fill(lit,(a+11,b-3),(a-7,b-4),(a+1,b+4),(a-9,b+8),(a+9,b+9))
    # Three-quarter profile. Lower jaw opens on the dive and closes on recovery.
    h=_Pose(p.s,*p.pt(-31-7*m.gather+5*m.extend,-53+7*k-6*after+6*m.land),
            .09+.11*k-.22*m.gather+.23*m.extend-.13*m.spring,1.04*p.scale)
    for x,y in ((-20,-16),(10,-19)):
        h.dot(ink,x,y,10)
        h.dot(coat,x,y,7)
        h.dot(shade,x,y,5)
    h.fill(ink,(-14,-22),(11,-21),(21,-14),(24,-4),(30,3),(29,10),
           (20,17),(2,22),(-18,24),(-14,17),(-32,21),(-26,8),(-35,9),(-26,-5),(-29,-12))
    h.fill(coat,(-13,-19),(10,-18),(18,-12),(23,1),(26,8),(7,14),
           (-15,20),(-9,12),(-27,17),(-20,5),(-31,6),(-19,-6),(-25,-12))
    h.fill(lit,(-23,-6),(-8,-15),(8,-12),(17,-9),(1,-3),(-17,1))
    h.fill(ink,(-16,-17),(-6,-15),(1,-8),(-10,-11))
    h.fill(ink,(-5,-20),(3,-19),(8,-11))
    h.fill(ink,(6,-20),(12,-18),(10,-13))
    h.fill(ink,(-26,-6),(-12,2),(-18,3),(-25,0))
    h.fill(ink,(-24,6),(-6,5),(-17,11))
    h.fill(ink,(-16,-10),(6,-5),(10,2),(0,3),(-7,-1))
    h.fill(ink,(13,-5),(20,-10),(22,-4),(15,1))
    h.fill('#ffaf20',(-8,-6),(5,-3),(4,1),(-2,0))
    h.fill('#ffaf20',(15,-3),(20,-7),(19,-2),(15,0))
    h.dot('#fffdb2',1,-2,2)
    h.dot(ink,2,-2)
    h.dot(lit,17,-3,1)
    jaw=17+9*k+11*m.extend-4*m.land-3*after
    h.fill(ink,(-4,7),(26,8),(21,jaw),(10,jaw+3),(-1,19))
    h.fill('#98264f',(2,12),(22,11),(17,jaw-1),(8,jaw-2))
    h.fill(lit,(-7,5),(4,2),(16,6),(23,0),(29,5),(26,10),(17,9),(9,13),(0,11))
    h.fill(ink,(11,3),(23,2),(18,9))
    h.fill(lit,(3,10),(10,11),(9,19+6*k))
    h.fill(lit,(20,8),(25,8),(21,17+4*k))
    h.stroke(coat,3,(6,jaw-2),(13,jaw),(20,jaw-2))
    for j in range(3): h.stroke(lit,1,(5,7+j*2),(-17,6+j*5))


def _whale(p,t,m,k):
    ink,navy,blue,teal,foam,white = '#09244c','#155284','#167fc1','#25d7ce','#9ef6eb','#effffc'
    w=sin(12*t)*11+18*m.gather-12*m.extend+14*m.land-10*m.spring
    # Profile turns with the crest. The flukes and near flipper lag behind it.
    p.fill(ink,(-102,-42),(-123,-51+w),(-133,-75+w),(-164,-86+w),(-152,-61+w),(-137,-51+w),
           (-157,-43+w),(-166,-24+w),(-138,-29+w),(-122,-42+w),(-101,-27))
    p.fill(blue,(-104,-40),(-126,-49+w),(-135,-72+w),(-159,-82+w),(-149,-63+w),(-131,-51+w),
           (-154,-40+w),(-161,-28+w),(-139,-33+w),(-123,-46+w),(-102,-30))
    p.stroke(teal,2,(-156,-79+w),(-138,-67+w),(-128,-46+w),(-145,-38+w))
    p.fill(ink,(-121,-50+w),(-91,-49),(-85,-64),(-74,-51),(-53,-55),(-25,-53),(-10,-47),(-2,-39),
           (2,-20),(0,0),(-29,-1),(-57,-6),(-87,-18),(-109,-32),(-122,-38+w))
    p.fill(navy,(-118,-47+w),(-89,-45),(-84,-58),(-77,-47),(-50,-52),(-24,-50),(-10,-44),(-5,-37),(-1,-18),(-4,-4),
           (-37,-6),(-75,-17),(-109,-34),(-118,-41+w))
    p.fill(blue,(-111,-44+w),(-82,-43),(-50,-50),(-25,-49),(-11,-42),(-6,-32),(-22,-35),(-52,-32),(-73,-27))
    p.fill(teal,(-103,-44),(-48,-50),(-23,-47),(-14,-42),(-53,-44),(-69,-37))
    p.fill(foam,(-91,-23),(-57,-14),(-25,-15),(-2,-20),(-3,-3),(-39,-4),(-63,-9))
    p.stroke(ink,2,(-58,-21),(-43,-16),(-21,-17),(-2,-23))
    for j in range(4):
        p.stroke(blue,1,(-39+j*8,-14),(-30+j*8,-6))
    p.stroke(white,2,(-32,-46),(-21,-43),(-16,-40))
    p.dot(ink,-49,-24,5)
    p.dot(white,-48,-25,2)
    w += 13*sin(15*t+1.6)-36*m.gather+25*m.extend-26*m.land
    p.fill(ink,(-69,-24),(-84,-12),(-104,-6+w*.45),(-91,-2+w*.45),(-71,-5),(-54,-17))
    p.fill(blue,(-69,-22),(-83,-11),(-98,-6+w*.45),(-89,-5+w*.45),(-71,-8),(-58,-17))
    p.stroke(teal,2,(-92,-6+w*.45),(-69,-10),(-59,-17))
    for j in range(8):
        p.dot(foam,-98+j*4,-36+4*sin(j*3),1+j%2)
    for d in (-1,1):
        for j in range(7):
            q=(j/7+2*t)%1
            p.dot(white,-46+d*q*22,-52-q*30+q*q*14,round(3-2*q))


_BEASTS={'FIRE':_phoenix,'ICE':_wolf,'STORM':_tiger,'WATER':_whale}


def draw(s,school,t,m,size):
    u,gather,extend,land,spring,recovery=m
    k=1-_clamp((1-u)*3+recovery*2.5)
    arc=sin(pi*u)
    lift=sin(pi*recovery*.86)
    travel={'FIRE':88,'STORM':78,'ICE':82,'WATER':54}[school]
    x=200-(1-u)*travel+recovery*74+13*spring
    y=192-61*arc-29*lift-20*spring+7*gather
    angle={'FIRE':-.41*arc+.28*lift-.25*gather+.34*extend+.10*land,
           'ICE':-.21*arc-.18*gather+.46*extend+.07*land-.19*spring,
           'STORM':-.15*arc-.2*gather+.43*extend+.06*land-.15*spring,
           'WATER':-.27*arc-.20*gather+.65*extend+.15*land-.24*spring}[school]
    scale=size*(.7+.3*_clamp(u*3))*(1-.34*recovery)
    if school=='STORM':
        scale=min((x-6)/(189+38*arc),scale)
    elif school=='WATER':
        y+=7*arc
    elif school=='FIRE':
        y+=10*arc
    _BEASTS[school](_Pose(s,x,y,angle,scale),t,m,k)
