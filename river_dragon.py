"""Wingless river dragons. Screen coordinates, with the mouth aimed at a ground mark."""
from math import cos, sin, pi, hypot
import pygame

# Shadow, scale, rim, antlers, eye and dorsal silhouette.
STYLES = {
    'FIRE': ((96,27,40),(213,58,36),(255,155,55),(255,219,115),(255,248,160),'flame'),
    'ICE': ((29,63,119),(70,163,216),(182,244,255),(229,254,255),(62,255,240),'shard'),
    'STORM': ((54,34,119),(99,89,225),(176,186,255),(255,207,83),(255,247,133),'fork'),
    'WATER': ((8,40,86),(16,112,160),(64,211,210),(182,247,223),(255,167,36),'fin'),
    'WIND': ((14,83,85),(29,168,133),(148,255,184),(205,255,206),(249,253,111),'feather'),
    'EARTH': ((81,43,37),(149,86,48),(226,155,84),(255,218,143),(255,152,54),'plate'),
    'LIGHT': ((140,73,40),(228,156,50),(255,233,143),(255,255,228),(68,242,236),'crown'),
    'DARK': ((48,15,77),(95,39,148),(183,84,235),(255,116,198),(255,59,86),'hook'),
    'STEAM': ((49,23,51),(138,45,45),(251,107,38),(255,197,83),(97,249,238),'cloud'),
}


def sat(v): return max(0., min(1.,v))


def draw(s, school, t, beats, target=200, direction=1, scale=1., delay=0.):
    deep,mid,rim,gold,eye,kind = STYLES[school]
    ink,white=(8,13,34),(248,255,229)
    start = (t-delay)/max(.15,beats[0]-delay)
    if start <= 0: return
    # A fixed-size animal breaks the surface snout first. The last bend only
    # clears the water once the neck has risen. The jaw leads the follow-through.
    def smooth(u):
        u = sat(u)
        return u*u*(3-2*u)

    rise = 1-(1-sat(start*1.37))**2
    dive = smooth((t-beats[-1]-.14)/.53)
    if dive >= 1: return
    def thrust(age):
        return smooth((age+.155)/.165)*(1-smooth((age-.01)/.185))
    strike = max(thrust(t-b) for b in beats)
    charge = max(smooth((t-b+.34)/.14)*(1-smooth((t-b+.20)/.15)) for b in beats)
    k,d = scale,direction
    river = kind in ('fin','cloud')
    if river:
        # The last breath compresses the neck further. Release the shoulders
        # a beat behind the jaw before recoiling into the next wind-up.
        strike = max(smooth((t-b+.135)/.135)*(1-smooth((t-b-.012)/.13))
                     for b in beats)
        recoil = max(smooth((t-b-.015)/.07)*(1-smooth((t-b-.085)/.11))
                     for b in beats)
        charge *= 1.25
    phase=t*(6 if kind in ('fin','cloud') else 9)+.8
    length = 1.10 if kind in ('fin','feather') else .85 if kind=='plate' else 1
    base = target-d*scale*79
    hx = base+d*k*(33-13*charge+16*strike-19*(1-rise)+29*dive)
    height = 111 if kind=='plate' else 122 if kind in ('crown','feather') else 118
    hy = 201+k*(74*(1-rise)-rise*(height+5*charge-15*strike+3*sin(phase))+191*dive)
    if river:
        hx += d*k*(5*strike-9*recoil)
        hy -= k*(5*charge+7*recoil)
    def poly(c,*pts): pygame.draw.polygon(s,c,pts)
    def line(c,w,*pts): pygame.draw.lines(s,c,False,pts,max(1,round(w*k)))
    # Arc the low coil toward the target and pull back through the shoulders.
    # The vertical offset keeps the body in contact with the floor on a dive.
    def spine(u):
        bend = length*(26*sin(2*pi*u)-17*sin(pi*u))
        bend += sin(pi*u)*(7*sin(phase+5*u)+11*strike*sin(4*u-2))
        return (base+(hx-base)*u+d*k*bend,
                hy+k*(1-u)*(height+11+5*charge-15*strike+3*sin(phase)))
    pts=[]
    for i in range(53):
        u=i/52
        x,y=spine(u)
        x1,y1=spine(u+.001)
        l=max(.001,hypot(y1-y,x1-x))
        nx,ny=d*(y-y1)/l,d*(x1-x)/l
        r=k*(2+13*u**.72+3*sin(pi*u))*(1.37 if kind=='plate' else .83 if kind=='feather' else 1)
        pts.append((x,y,nx,ny,r))
    def p(i,a):
        x,y,nx,ny,r=pts[max(0,min(52,i))]
        return x+nx*r*a,y+ny*r*a
    old=s.get_clip()
    s.set_clip(old.clip((0,0,s.get_width(),205)))
    def foreleg(near):
        # Two staggered shoulders bracket the S bend. The wrist reaches ahead
        # of the elbow and each curved claw opens as the breath releases.
        ax,ay=p(34 if near else 33,-.42 if near else .64)
        side = -1 if near else 1
        reach = strike*8 - charge*4 - recoil*5
        size = k*(1 if near else .84)
        def joint(x,y):
            return ax+d*side*size*x, ay+size*y
        def panel(c,*pairs):
            poly(c,*(joint(*xy) for xy in pairs))
        elbow = 24+reach*.46
        wx = (29 if near else 40)+reach
        wy = 24 + 9*strike - 7*charge + (3 if near else -1) + 2*sin(phase+side)
        panel(ink,(-6,-8),(8,-8),(elbow+8,4),(wx+5,wy+1),(wx-6,wy+6),
              (elbow-7,15),(7,12),(-5,6))
        panel(deep,(-4,-6),(8,-6),(elbow+6,5),(wx+3,wy),(wx-5,wy+3),
              (elbow-5,13),(7,10),(-3,5))
        panel(mid,(0,-5),(9,-5),(elbow+4,6),(wx+2,wy-4),(wx-3,wy-2),
              (elbow-3,9),(4,4))
        panel(rim if near else mid,(3,-5),(10,-5),(elbow+4,6),(elbow,6),(8,-2))
        panel(ink,(elbow-4,7),(elbow+3,12),(elbow+11,2),(elbow+5,15))
        panel(rim,(elbow-1,10),(elbow+4,13),(elbow+8,7),(elbow+5,14))
        for j in (-1,0,1):
            x=wx+j*(6+2*strike)
            y=wy+(4 if j==0 else 0)
            panel(ink,(wx-6,wy-4),(x-4,y+3),(x-2,y+10),(x-8,y+15),
                  (x+2,y+12),(x+4,y+4),(wx+5,wy-4))
            panel(mid,(wx-4,wy-3),(x-2,y+5),(x+3,y+6),(wx+3,wy-3))
            panel(gold,(x-2,y+6),(x+2,y+6),(x+1,y+11),(x-6,y+14),(x,y+10))
    if river:
        foreleg(False)
    for i in range(4,51,3):
        x,y=p(i,-.82)
        h=(11+5*sin(i*3+phase))*k*(.35+i/64)
        if kind=='plate':
            poly(deep,p(i-3,-.65),p(i-2,-1.65),p(i,-1.7),p(i+2,-.74))
            line(gold,2,p(i-2,-1.65),p(i,-1.7))
        elif kind in ('fin','feather','cloud'):
            tip=x-d*(h+9*k),y+h*.8
            poly(deep,p(i-4,-.73),tip,(x-d*h,y+2),p(i+2,-.55))
            line(rim,1.5,tip,(x-d*h,y+2),p(i+2,-.55))
        else:
            tip=x-d*h,y-h*(1.5 if kind in ('shard','flame') else .85)
            poly(ink,p(i-3,-.6),tip,p(i+2,-.6))
            poly(gold if kind in ('flame','crown','fork') else rim,p(i-2,-.7),tip,p(i+1,-.7))
    # A broken ridge, staggered scales and belly plates. Only the dorsal edges
    # catch the light. Flat unlit gaps keep the side readable at native size.
    for a,b,c in [(-1.13,1.13,ink),(-.99,.99,deep),(-.88,.19,mid),(.51,.9,rim)]:
        poly(c,*[p(i,a) for i in range(53)],*[p(i,b) for i in range(52,-1,-1)])
    for i in range(3,52,3):
        line(deep,1,p(i,.35),p(i-1,.68),p(i,.98))
        if i%2:
            line(gold,1,p(i-1,.58),p(i-1,.74),p(i,.84))
        for j in range(2):
            a = -.9+.52*j
            z = i-j
            poly(deep,p(z+1,a),p(z-1,a+.28),p(z,a+.57),p(z-2,a+.29))
            if j==0 or i%2:
                poly(rim if j==0 else mid,p(z+2,a),p(z-1,a+.19),p(z,a+.37),p(z,a+.22))
        if kind=='cloud' and i%2:
            line(gold,1,p(i-2,-.93),p(i,-1.02))
    if river:
        foreleg(True)
    # The head pitches into each breath. Antlers and whiskers trail the motion.
    angle=.08+.42*strike-.19*charge-.38*(1-rise)+.36*dive
    ca,sa=cos(angle),sin(angle)
    muzzle = {'plate':.79, 'fin':1.20, 'feather':1.14, 'hook':.92}.get(kind,1.)
    brow = {'plate':1.26, 'flame':1.12, 'feather':.82}.get(kind,1.)
    def pt(x,y):
        x = x*muzzle if x>0 else x
        y = y*brow if y>-25 else y-25*(brow-1)
        return hx+d*k*(x*ca-y*sa),hy+k*(y*ca+x*sa)
    def shape(c,*a): poly(c,*(pt(*v) for v in a))
    def stroke(c,w,*a): line(c,w,*(pt(*v) for v in a))
    # Locks share a root but break in different directions along the neck.
    # A swept sail and one long crest distinguish the sea serpent from the
    # forked antlers and fire-tipped beard of the steam spirit.
    for j,(root,reach,tip) in enumerate(((-14,49,-35),(-9,63,-26),(-5,53,-13),
                                       (0,69,-4),(4,56,8),(8,52,19),(11,39,32))):
        flutter = 5*sin(phase+j*.9) + 6*strike
        x,y = -reach-3*sin(phase*.72+j),tip+flutter
        if kind=='fin':
            x -= 7
            y -= 6
        elif kind=='cloud':
            x += (11,2,9,7,13,11,10)[j]
            y += (-8,-3,-4,-6,0,5,4)[j]
        shape(ink,(-5,root-8),(-30,root-7),(x*.71,y-3),(x,y),
              (x*.75,y+7),(-31,root+9),(-8,root+6))
        shape(deep,(-9,root-6),(-27,root-6),(x*.73,y-1),(x+3,y),
              (x*.68,y+6),(-23,root+6))
        shape(mid,(-12,root-4),(-33,root-4),(x+3,y),(x*.66,y+5),(-32,root+1))
        shape(gold if kind=='cloud' and j in (0,3,6) else rim,
              (-17,root-3),(-32,root-5),(x+4,y),(-34,root-1))
    if kind in ('fin','cloud'):
        for j in (1,0):
            offset = 16*j
            def crest(c,*v):
                shape(c,*[(x+offset,y-j*5) for x,y in v])
            shade = (158,69,33) if kind=='cloud' else mid
            if kind=='cloud':
                crest(ink,(-4,-11),(-27,-24),(-37,-37),(-52,-45),(-60,-56),
                      (-38,-44),(-36,-57),(-29,-40),(-20,-33),(-21,-48),(-13,-30),(5,-16))
                crest(shade,(-5,-12),(-26,-25),(-36,-38),(-51,-46),(-57,-53),
                      (-36,-42),(-35,-51),(-30,-39),(-18,-30),(-20,-42),(-14,-29),(3,-16))
                crest(gold,(-6,-17),(-23,-28),(-33,-39),(-50,-47),(-55,-52),
                      (-35,-41),(-35,-50),(-31,-39),(-17,-30),(-19,-41),(-15,-29),(1,-17))
                crest(white,(-14,-25),(-33,-40),(-19,-31))
            else:
                crest(ink,(1,-10),(-17,-14),(-48,-34),(-65,-53),(-36,-39),(-32,-52),
                      (-22,-35),(-12,-28),(-12,-40),(2,-18))
                crest(deep,(0,-12),(-15,-15),(-47,-35),(-60,-49),(-35,-37),
                      (-32,-48),(-23,-34),(-10,-25),(-11,-35),(0,-18))
                crest(rim,(-4,-17),(-28,-29),(-44,-35),(-57,-47),(-33,-36),
                      (-31,-44),(-24,-33),(-12,-24))
                crest(gold,(-12,-24),(-33,-35),(-55,-46),(-32,-37),(-24,-34))
    else:
        for j in (1,0):
            ox=15*j
            horn={
                'fork':[(0,-9),(-13,-30),(0,-28),(-16,-51),(-9,-47),(-26,-70)],
                'hook':[(0,-9),(-16,-25),(-31,-47),(-19,-58),(-8,-56)],
                'plate':[(0,-9),(-26,-21),(-47,-22),(-55,-35)],
                'shard':[(0,-9),(-12,-36),(-17,-66)],
                'crown':[(0,-9),(-3,-33),(6,-57)],
                'flame':[(0,-9),(-21,-29),(-17,-41),(-33,-59)],
                'feather':[(0,-9),(-25,-19),(-57,-30)]}[kind]
            horn=[(a+ox,b-j*5) for a,b in horn]
            for i,(a,b) in enumerate(zip(horn,horn[1:])):
                w=(12 if kind=='plate' else 8)*(1-i/len(horn))
                stroke(ink,w+3,a,b)
                stroke(gold,w,a,b)
                stroke(white,1,(a[0]+1,a[1]),b)
            if kind in ('fork','crown'):
                stroke(gold,3,horn[1],(ox-5,-44),(ox-10,-54))
                stroke(gold,2,horn[-2],(ox-42,-40),(ox-53,-47))
    jaw=5+12*strike+5*charge
    # Broad skull, recessed eye, hooked nose and a hinged, tusked lower jaw.
    shape(ink,(-27,-12),(-12,-23),(4,-25),(15,-18),(23,-8),(32,-8),(39,-14),
          (48,-11),(51,-3),(47,6),(29,6),(39,8+jaw),(46,4+jaw),(43,15+jaw),
          (33,19+jaw),(20,20+jaw),(-13,17),(-27,6))
    shape(deep,(-23,-11),(-12,-20),(4,-22),(20,-6),(35,-6),(43,-10),(48,-5),
          (44,3),(23,4),(-2,11),(-18,7))
    shape(mid,(-20,-11),(-9,-18),(5,-19),(19,-5),(34,-5),(22,1),(10,1),(-11,9))
    shape(rim,(-9,-17),(6,-21),(22,-6),(35,-7),(21,-3),(11,-9))
    shape(ink,(-15,-15),(9,-10),(17,-6),(3,0),(-8,-3))
    shape(eye,(-9,-11),(10,-7),(4,-4),(-3,-5))
    stroke(white,1.5,(-4,-9),(2,-7))
    stroke(ink,1,(3,-9),(4,-4))
    shape(ink,(-29,-25),(-5,-20),(15,-11),(18,-6),(3,-10),(-15,-13))
    shape(gold,(-26,-23),(-5,-18),(14,-10),(1,-12),(-14,-15))
    shape(rim,(22,-6),(33,-8),(39,-13),(46,-10),(49,-4),(42,0),(35,-4))
    shape(ink,(35,-7),(40,-10),(46,-8),(40,-6))
    shape((104,24,51),(3,5),(27,6),(35,10+jaw),(15,10+jaw))
    shape((207,61,57),(9,8),(25,10+jaw),(35,11+jaw),(22,14+jaw))
    shape(mid,(-11,9),(8,10),(25,14+jaw),(44,8+jaw),(40,15+jaw),(20,17+jaw))
    stroke(rim,2,(4,11),(22,16+jaw),(39,13+jaw))
    for x,h in ((12,5),(19,8),(25,5),(31,4),(39,12)):
        shape(white,(x-2,4),(x+3,4),(x+2,6+h//2),(x-1,5+h))
    for x,h in ((16,5),(24,6),(30,4),(37,9)):
        shape(white,(x-2,12+jaw),(x+3,12+jaw),(x+2,12+jaw-h))
    for i in range(3):
        dx=-40+i*7+3*sin(phase+.8*i)
        shape(ink,(-6,1+i*3),(dx,9+i*8),(-16,14+i*5),(5,6+i*3))
        shape(mid,(-6,2+i*3),(dx+4,9+i*8),(-16,12+i*5),(1,6+i*3))
        stroke(rim,1.5,(dx+5,9+i*8),(-16,6+i*4),(-6,3+i*3))
    # Leading feeler clears the muzzle. The second trails the jaw, with a
    # delayed ripple travelling down the length of each whisker.
    for j in (0,1):
        nodes=[]
        for i in range(31):
            u=i/30
            x=42+15*sin(2*pi*u)*(1-u)-(88+17*j)*u**1.8
            y=-2+(27+j*11+jaw)*(1-(1-u)**5)+u*10*sin(phase-8*u+2*j)
            nodes.append((x,y))
        stroke(ink,3,*nodes[:-5])
        stroke(gold,1.5,*nodes[:18])
        stroke(gold,1,*nodes[17:])
    mouth=pt(37,8+jaw*.44)
    for b in beats:
        age=t-b
        if -.19<age<.21:
            q=sat(1+age/.19)**1.8
            x,y=mouth
            ex,ey=x+(target-x)*q,y+(192-y)*q
            w=scale*(19+5*sin(phase*3))*(1-sat(age/.21))
            def jet(u,side=0):
                return x+(ex-x)*u+side, y+(ey-y)*u
            if kind=='fork':
                # The central conductor always terminates exactly on the hit mark.
                bolt=[jet(j/8, .65*w*sin(j*16+t*53)*sin(pi*j/8)) for j in range(9)]
                for c,width in ((deep,14),(rim,8),(white,4)):
                    line(c,width,*bolt)
                for side in (-1,1):
                    line(gold,2,bolt[3],jet(.62,side*w),jet(.65,side*w*.65),jet(1,side*w*1.5))
            elif kind in ('fin','cloud'):
                # The nozzle seals just after the hit. Draw only the airborne
                # portion during recovery so the stream can detach from the jaw.
                if q < .01:
                    continue
                tail = smooth((age-.045)/.165)
                heat = kind == 'cloud'
                flow = (141,63,48) if heat else mid
                foam = (247,151,68) if heat else rim
                def bank(u,side):
                    wave = sin(11*u-age*34)
                    bend = (5+4*wave)*sin(u*pi)*sin(5*u+age*31)
                    width = (3+(17 if heat else 14)*(u*q)**1.4)*(1+.22*wave)
                    width *= 1-.84*(1-q)*u**7
                    return jet(u,(bend*q+side*width)*k*(1-tail)**.5)
                stations = [tail+(1-tail)*j/16 for j in range(17)]
                for c,f in ((deep,1.1),(flow,.94),(foam,.62),(gold,.34),(white,.13)):
                    poly(c,*[bank(u,-f) for u in stations],
                         *[bank(u,f) for u in reversed(stations)])
                for side in (-1,1):
                    for j in range(5):
                        u = (j*.2+age*4+.065*side)%1
                        if u < tail:
                            continue
                        if heat:
                            # Billowing steam with an ember nested at each fold.
                            tx,ty=bank(u,side*(.97+u*.34))
                            size=k*(3+7*u)*(1-tail)**.5*q
                            def puff(dx,dy): return tx+dx*side*size,ty+dy*size
                            poly((47,98,121),puff(-.9,-1),puff(.33,-.84),puff(1.12,.11),
                                 puff(.9,.72),puff(-.2,1),puff(-1.25,.35))
                            poly((121,210,200),puff(-.94,-.75),puff(.15,-.69),puff(.86,.04),
                                 puff(.3,.7),puff(-.62,.35),puff(.12,.14),puff(-.54,-.1))
                            poly((199,241,217),puff(-.94,-.75),puff(.15,-.69),puff(.86,.04),
                                 puff(.04,-.29),puff(-.63,-.34))
                            poly(gold,puff(.42,-1.62),puff(1.4,-.22),puff(.89,.01))
                        else:
                            poly(gold,bank(u,side*1.06),bank(u,side*1.48),
                                 bank(max(tail,u-.24),side*1.9))
                            line(rim,1,bank(u,side*2.1),bank(max(tail,u-.09),side*2.9))
                    if not heat and age >= 0:
                        # The breaker curls back against the outgoing stream.
                        u = smooth(age/.21)
                        reach = k*(9+47*u)*(1-u**6)
                        lift = k*(18+90*u)*(1-u)
                        def curl(a,h): return target+side*reach*a,192-h*lift
                        poly(deep,curl(0,0),curl(.58,.48),curl(.88,1.1),curl(1.4,1.25),
                             curl(1.18,.98),curl(1,.42),curl(.98,.1),curl(.65,0))
                        poly(rim,curl(.27,.1),curl(.65,.48),curl(.9,1.08),curl(1.36,1.23),
                             curl(1.05,.87),curl(.92,.36))
                        line(gold,1,curl(.58,.48),curl(.88,1.1),curl(1.4,1.25),curl(1.58,1))
            elif kind=='feather':
                for c,width in ((deep,16),(mid,12),(white,4)):
                    line(c,width,mouth,(ex,ey))
                for sign in (-1,1):
                    path=[jet(u,sign*(3+w*u)*sin(u*9+t*29)) for u in (i/19 for i in range(20))]
                    line(rim,5,*path)
                    line(white,1,*path)
            elif kind in ('plate','shard'):
                line(gold,6,mouth,(ex,ey))
                for j in range(11):
                    u=(j/11+4*t)%1
                    v=w*u*sin(11*j+t*9)
                    r=(4+6*u)*k
                    tip=jet(min(1,u+.23),v)
                    left,right=jet(u,v-r),jet(u,v+r)
                    cap=jet(max(0,u-(.28 if kind=='shard' else .1)),v)
                    poly(deep,cap,left,tip,right)
                    poly(rim,cap,left,tip)
                    line(white,1.5,left,tip)
            elif kind=='crown':
                for j in (-1,0,1):
                    line(gold,8,mouth,jet(1,j*w))
                    line(white,4,mouth,jet(1,j*w))
                for j in range(3):
                    u=(3*t+j/3)%1
                    tx,ty=jet(u)
                    r=max(2,round(w*u+5))
                    pygame.draw.ellipse(s,gold,(tx-r,ty-3,2*r,6),2)
            else:
                for c,a in ((deep,1.2),(mid,1),(rim,.7),(ink if kind=='hook' else white,.33)):
                    poly(c,(x-4*a,y),(ex-w*a,ey),(ex+w*a,ey),(x+4*a,y))
                for j in (-1,1):
                    for i in range(5):
                        u=(i/5+t*3)%1
                        v=j*(w*u+3)
                        poly(gold if kind=='hook' else rim,jet(u,v),jet(max(0,u-.2),v*1.66),jet(u,v*.6))
    s.set_clip(old)
    for j in range(3):
        w=max(1,round(k*(22+9*j+4*sin(phase+j))*rise*(1-dive)))
        pygame.draw.ellipse(s,(*rim,160-j*26),(round(base)-w,198-j,2*w,7+j*2),1)
