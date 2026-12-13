"""Wingless river dragons. Screen coordinates, with the mouth aimed at a ground mark."""
from math import cos, sin, pi, hypot
import pygame

# Shadow, scale, rim, antlers, eye and dorsal silhouette.
STYLES = {
    'FIRE': ((96,27,40),(213,58,36),(255,155,55),(255,219,115),(255,248,160),'flame'),
    'ICE': ((29,63,119),(70,163,216),(182,244,255),(229,254,255),(62,255,240),'shard'),
    'STORM': ((54,34,119),(99,89,225),(176,186,255),(255,207,83),(255,247,133),'fork'),
    'WATER': ((9,57,100),(17,143,178),(91,231,230),(188,252,246),(255,196,71),'fin'),
    'WIND': ((14,83,85),(29,168,133),(148,255,184),(205,255,206),(249,253,111),'feather'),
    'EARTH': ((81,43,37),(149,86,48),(226,155,84),(255,218,143),(255,152,54),'plate'),
    'LIGHT': ((140,73,40),(228,156,50),(255,233,143),(255,255,228),(68,242,236),'crown'),
    'DARK': ((48,15,77),(95,39,148),(183,84,235),(255,116,198),(255,59,86),'hook'),
    'STEAM': ((13,51,84),(20,132,153),(115,231,219),(255,190,98),(255,119,45),'cloud'),
}


def sat(v): return max(0., min(1.,v))


def draw(s, school, t, beats, target=200, direction=1, scale=1., delay=0.):
    deep,mid,rim,gold,eye,kind = STYLES[school]
    ink,white=(8,13,34),(248,255,229)
    start = (t-delay)/max(.15,beats[0]-delay)
    if start <= 0: return
    rise = (1-(1-sat(start*1.46))**2)*(1-sat((t-beats[-1]-.17)/.56)**2)
    if rise <= 0: return
    strike = max(sat(1-abs(t-b+.025)/.22)**2 for b in beats)
    charge = max(sat(1-abs(t-b+.22)/.25) for b in beats)
    k,d = scale*rise**.7,direction
    phase=t*(6 if kind in ('fin','cloud') else 9)+d*.8
    length = 1.16 if kind in ('fin','feather') else .85 if kind=='plate' else 1
    base = target-d*scale*79
    hx = base+d*k*(28-8*charge+10*strike)
    height = 116 if kind=='plate' else 134 if kind in ('crown','feather') else 127
    hy = 201-k*(height+5*charge-11*strike+4*sin(phase))
    def poly(c,*pts): pygame.draw.polygon(s,c,pts)
    def line(c,w,*pts): pygame.draw.lines(s,c,False,pts,max(1,round(w*k)))
    # A tapering ribbon follows a travelling S. Use local normals so the
    # belly scales and fins turn smoothly through both bends.
    def spine(u):
        wave = length*(17*sin(2*pi*u)-34*sin(pi*u)) + 5*sin(pi*u)*sin(phase+5*u)
        return base+(hx-base)*u+d*k*wave, 201+(hy-201)*u - 8*k*sin(pi*u)**2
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
    for a,b,c in [(-1.14,1.14,ink),(-.99,.97,deep),(-.89,.38,mid),(-.84,-.62,rim),(.48,.89,rim)]:
        poly(c,*[p(i,a) for i in range(53)],*[p(i,b) for i in range(52,-1,-1)])
    for i in range(3,52,2):
        line(deep,1,p(i,.39),p(i-1,.69),p(i,.98))
        for j in (-.61,-.18):
            line(deep,1,p(i,j),p(i-1,j+.22),p(i,j+.43))
            if i%4==3: line(rim,1,p(i,j),p(i-1,j+.18))
    # The head pitches into each breath. Antlers and whiskers trail the motion.
    angle=.14+.34*strike-.18*charge
    ca,sa=cos(angle),sin(angle)
    muzzle = {'plate':.79, 'fin':1.20, 'feather':1.14, 'hook':.92}.get(kind,1.)
    brow = {'plate':1.26, 'flame':1.12, 'feather':.82}.get(kind,1.)
    def pt(x,y):
        x = x*muzzle if x>0 else x
        y = y*brow if y>-25 else y-25*(brow-1)
        return hx+d*k*(x*ca-y*sa),hy+k*(y*ca+x*sa)
    def shape(c,*a): poly(c,*(pt(*v) for v in a))
    def stroke(c,w,*a): line(c,w,*(pt(*v) for v in a))
    for j in range(9):
        y=-22+j*5
        dx=-53-9*sin(phase+j*3)-(10 if kind=='feather' else 0)
        tip=(dx,y*1.57+5*sin(phase+j))
        shape(ink,(1,y*.65-6),(-31,y-6),tip,(-32,y+6),(-7,y+9))
        shape(mid,(-7,y*.65-4),(-29,y-4),tip,(-28,y+2),(-5,y+7))
        stroke(gold if kind=='flame' else rim,1.6,tip,(-29,y-4),(-6,y*.65))
    for j in (1,0):
        ox=15*j
        horn={
            'fork':[(0,-9),(-13,-30),(0,-28),(-16,-51),(-9,-47),(-26,-70)],
            'hook':[(0,-9),(-16,-25),(-31,-47),(-19,-58),(-8,-56)],
            'plate':[(0,-9),(-26,-21),(-47,-22),(-55,-35)],
            'shard':[(0,-9),(-12,-36),(-17,-66)],
            'crown':[(0,-9),(-3,-33),(6,-57)],
            'flame':[(0,-9),(-21,-29),(-17,-41),(-33,-59)],
            'fin':[(0,-9),(-15,-27),(-38,-40),(-50,-59)],
            'feather':[(0,-9),(-25,-19),(-57,-30)],
            'cloud':[(0,-9),(-12,-29),(-29,-38),(-37,-59)]}[kind]
        horn=[(a+ox,b-j*5) for a,b in horn]
        for i,(a,b) in enumerate(zip(horn,horn[1:])):
            w=(12 if kind=='plate' else 8)*(1-i/len(horn))
            stroke(ink,w+3,a,b)
            stroke(gold,w,a,b)
            stroke(white,1,(a[0]+1,a[1]),b)
        if kind in ('cloud','fork','fin','crown'):
            stroke(gold,3,horn[1],(ox-5,-44),(ox-10,-54))
            stroke(gold,2,horn[-2],(ox-42,-40),(ox-53,-47))
    jaw=5+12*strike+5*charge
    shape(ink,(-23,-12),(-5,-24),(13,-19),(25,-5),(44,-7),(51,-1),(49,9),(24,8),
          (43,8+jaw),(47,5+jaw),(45,15+jaw),(21,20+jaw),(-12,15),(-24,7))
    shape(deep,(-16,-12),(1,-21),(15,-14),(25,-2),(47,-4),(47,5),(17,4),(-10,11))
    shape(mid,(-17,-11),(5,-18),(21,-4),(37,-3),(30,2),(10,0),(-11,9))
    shape(rim,(-9,-17),(6,-20),(23,-5),(35,-4),(20,-2),(10,-9))
    shape(ink,(-13,-13),(11,-9),(17,-5),(3,0),(-6,-4))
    shape(eye,(-6,-9),(12,-6),(4,-3),(0,-4))
    stroke(white,2,(-2,-8),(4,-6))
    stroke(ink,1,(4,-8),(5,-3))
    shape(white,(-24,-24),(-3,-16),(15,-10),(3,-10),(-15,-15))
    shape(rim,(26,-3),(36,-9),(46,-8),(49,-2),(43,1),(36,-3))
    stroke(ink,2,(39,-4),(45,-5))
    shape((117,32,57),(5,5),(28,8),(36,10+jaw),(15,10+jaw))
    shape(mid,(-11,9),(8,10),(26,14+jaw),(45,9+jaw),(40,15+jaw),(18,17+jaw))
    stroke(rim,2,(4,11),(23,16+jaw),(41,13+jaw))
    for i in range(5):
        x=16+6*i
        shape(white,(x,5),(x+4,5),(x+1,11+5*(i==4)))
        shape(white,(x,12+jaw),(x+3,12+jaw),(x+3,8+jaw))
    for i in range(4):
        shape(deep,(-7,1+i*3),(-40+i*5,10+i*6),(-15,13+i*3),(3,7+i*3))
        stroke(rim,1.5,(-38+i*5,10+i*6),(-15,5+i*3),(-6,2+i*3))
    # Open whiskers run below the cheek and stream out behind the mane.
    for j in (0,1):
        nodes=[]
        for i in range(29):
            u=i/28
            x=40+7*sin(2*pi*u)-(93+16*j)*u**1.6
            y=2+(24+j*8+jaw)*(1-(1-u)**7)+u*7*sin(phase+u*8+j)
            nodes.append((x,y))
        stroke(ink,3,*nodes)
        stroke(gold,1.6,*nodes)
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
            elif kind in ('feather','fin','cloud'):
                for c,width in ((deep,16),(mid,12),(white,4)):
                    line(c,width,mouth,(ex,ey))
                for sign in (-1,1):
                    path=[jet(u,sign*(3+w*u)*sin(u*9+t*29)) for u in (i/19 for i in range(20))]
                    line(rim,5,*path)
                    line(white,1,*path)
                    if kind=='cloud':
                        for j in range(2,19,3):
                            r=round(k*(3+7*j/19))
                            pygame.draw.circle(s,(*rim,199),path[j],r)
                            pygame.draw.circle(s,white,path[j],r,1)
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
        w=max(1,round(k*(22+9*j+4*sin(phase+j))))
        pygame.draw.ellipse(s,(*rim,160-j*26),(round(base)-w,198-j,2*w,7+j*2),1)
