"""Seeded hand-shaped parallax layers. Only generated on first visit to a biome."""
from math import sin, cos, pi
import pygame


def mix(a, b, t):
    return tuple(round(u + (v-u)*t) for u, v in zip(a,b))


def poly(s,c,*points):
    pygame.draw.polygon(s,c,[(round(x),round(y)) for x,y in points])


def spray(s,rng,x,y,r,dark,light):
    # Spherical clumps overlap. Only a fraction of their upper edges catch light.
    for i in range(13):
        u = rng.randint(-r,r)
        v = round(abs(u)*.22-i*r*.055)+rng.randint(-3,3)
        a,b = rng.randint(max(2,r//5),max(3,r//2)),rng.randint(3,max(4,r//3))
        c = mix(dark,light,(i/13)**2*rng.uniform(.42,.92))
        pygame.draw.ellipse(s,c,(x+u-a,y+v-b,2*a,2*b))
        for j in range(6):
            left = x+u+rng.randint(-a,a)
            top = y+v+rng.randint(-b-2,0)
            leaf = mix(c,light,.44) if j<2 and i>6 else c
            s.fill(leaf,(left,top,rng.randint(2,4),2))
            s.fill(leaf,(left+1,top-1,2,1))


def woodland(s,rng,x,y):
    shadow,bark,rim = (11,33,44),(29,65,61),(60,103,68)
    bend = rng.randint(-14,14)
    def spine(h):
        return x+round(9*sin(h*.034+x)+bend*(1-h/y))
    for d in (-1,1):
        h = rng.randint(80,120)
        a = spine(h)
        pts = [(a,h),(a+d*26,h-26),(a+d*57,h-39),(a+d*74,h-64)]
        for k in range(3):
            pygame.draw.line(s,shadow,pts[k],pts[k+1],16-5*k)
            pygame.draw.line(s,bark,pts[k],pts[k+1],7-3*k)
        for i in range(4):
            u = a+d*(31+i*10)
            top = h-30-i*5
            height = rng.randrange(15,54)
            for n in range(height):
                p = u+round(1.5*sin(n*.19+i))
                s.fill(bark,(p,top+n,1,1))
                if n%7==2:
                    poly(s,rim,(p,top+n),(p+d*3,top+n-2),(p+d*2,top+n+3))
        for k in range(3):
            u = spine(172)+d*(20+k*13)
            poly(s,shadow,(spine(138),138),(u-d*16,176),(u,181),(u+d*14,195),(x,197))
            poly(s,bark,(spine(138),148),(u-d*16,177),(u,181),(u+d*8,190),(u-d*17,181))
    # Bark follows the bend and forks into wide roots at the bank.
    for h in range(193):
        a = spine(h)
        w = int(13+abs(h-90)*.08+max(0,h-148)*.38)
        s.fill(shadow,(a-w,h,2*w,1))
        for j in range(5):
            u=round(a+(j-2)*w*.38+2*sin(h*.09+j*7))
            length=round(3+2*sin(h*.07+j))
            s.fill(bark if j<3 else (20,48,52),(u,h,length,1))
        if h%31<20:
            s.fill(rim,(a-w+1,h,2,1))
    for j in range(4):
        h=rng.randint(102,157)
        a=spine(h)
        pygame.draw.ellipse(s,bark,(a-10,h-6,14,19),2)
        pygame.draw.ellipse(s,shadow,(a-7,h-3,8,13))
    for u in (-77,-48,-20,10,46,77):
        h = rng.randint(37,63)
        spray(s,rng,x+u,h,34,shadow,(55,115,77))
        spray(s,rng,x+u,h-23,36,(20,67,60),(131,172,82))
    for dx in (-26,22):
        spray(s,rng,x+dx,183,22,shadow,(43,105,70))


def cavern(s,rng):
    # Deep excavation with distant galleries, vertical shafts and mineral seams.
    w=s.get_width()
    for y in range(200):
        s.fill(mix((18,17,43),(114,80,111),min(1,y/141)),(0,y,w,1))
    for x in range(-12,w,34):
        h=rng.randint(37,104)
        c=mix((52,40,78),(110,75,108),rng.random()*.5)
        poly(s,c,(x-25,0),(x-18,h*.5),(x,h),(x+8,h*.6),(x+26,0))
    for layer in range(2):
        dark = ((63,49,84),(46,37,69))[layer]
        for x in range(-12,w,47+layer*24):
            yy=99+layer*36+round(7*sin(x*.032))
            s.fill(dark,(x,yy,47+layer*24,6))
            s.fill(mix(dark,(200,117,80),.24),(x,yy,47+layer*24,1))
            s.fill(dark,(x,yy,11,90))
            for d in (-1,1):
                poly(s,dark,(x+5,yy+29),(x+5+d*17,yy+9),(x+5+d*31,yy+4),(x+5,yy))
            for u in range(0,46,9):
                s.fill(dark,(x+u,yy-5,2,6))
            if rng.random()<.6:
                s.fill((175,109,82),(x+4,yy-8,2,4))
    for x in range(-10,w,8):
        h=rng.randint(8,32)+round(15*(1+sin(x*.038)))
        poly(s,(33,28,55),(x-16,0),(x,h),(x+8,h//2),(x+24,0))
        if rng.random()<.33:
            s.fill((75,63,98),(x,h//2,1,h//2))


def needles(s,rng,x,y,h,dark,lit):
    s.fill(dark,(x-2,y-h+6,5,h-6))
    for i in range(11):
        top = y-h+i*h//13
        for d in (-1,1):
            span=round((.052+.021*i)*h*rng.uniform(.75,1.18))
            u=x+span*d
            v=top+round(h*.127)+rng.randrange(-3,5)
            poly(s,dark,(x,top),(u-d*4,v-5),(u+d*4,v),(u-d*3,v),(u,v+4),(x,v-3))
            for j in range(3,span,4):
                a=x+j*d
                b=round(top+(v-top)*j/span)
                poly(s,dark,(a,b-3),(a+6*d,b+8),(a,b+5),(a-d*2,b+10))
                if rng.random()<.83:
                    s.fill(lit,(a-3,b-2,7,rng.randint(2,4)))
                    s.fill(mix(lit,(193,227,243),.32),(a-2,b-3,4,1))


def basalt(s,rng,x,y,h,dark,wall,edge):
    width=rng.randint(10,23)
    a = x+rng.randint(-24,24)
    top=y-h
    poly(s,dark,(x-width,y),(a-width//2,top+12),(a,top),(a+width//2,top+3),(x+width,y))
    poly(s,wall,(x-width,y),(a-width//2,top+12),(a,top),(x-4,y-34))
    poly(s,edge,(a-width//2,top+12),(a,top),(a+4,top+2),(a-1,top+5))
    for j in range(4):
        b=rng.randrange(15,h)
        u=round(a+(x-a)*b/h)
        poly(s,dark,(u-7,top+b),(u+6,top+b-3),(u+2,top+b+2))

def citadel(s,rng,x):
    """Varkhan's broken furnace keep and twin viaducts above basalt."""
    shadow,ash,rock=(42,23,40),(72,36,50),(100,48,52)
    rust,fire,hot=(156,63,46),(235,86,25),(255,172,53)
    for d in (-1,1):
        for i in range(3):
            u=x+d*(71+i*30)
            s.fill(ash,(u-16,118,32,6))
            s.fill(rock,(u-16,117,32,2))
            s.fill(shadow,(u-4,124,9,55))
            for side in (-1,1):
                poly(s,ash,(u,148),(u+side*8,129),(u+side*16,124),(u,121))
            for j in range(-14,16,7):
                s.fill(ash,(u+j,114,3,4))
    for dx,top,w in ((-35,75,16),(34,63,14),(-4,47,22),(-59,94,12),(54,89,11)):
        a=x+dx
        s.fill(ash,(a-w,top,2*w,148-top))
        s.fill(shadow,(a+w//3,top,w-w//3,148-top))
        for j in range(0,2*w-3,8):
            h=rng.choice((2,5,7,7,8))
            s.fill(ash,(a-w+j,top-h,5,h))
            s.fill(rock,(a-w+j,top-h,5,1))
        for y in (top,top+6,top+33):
            s.fill(shadow,(a-w-2,y,2*w+4,4))
            s.fill(rock,(a-w-2,y,2*w+4,1))
        for j in range(-w+3,w-2,7):
            h=rng.randint(5,13)
            s.fill(shadow,(a+j-1,top+13,5,h+3))
            s.fill(fire,(a+j,top+14,2,h))
            s.fill(hot,(a+j,top+15,1,h//2))
        for j in range(8):
            s.fill(rock,(a+rng.randint(-w,w-5),rng.randint(top+11,133),4,1))
        poly(s,shadow,(a-w-5,142),(a-w,top+10),(a-w+4,top+14),(a-w+3,142))
    for d in (-1,1):
        # Smoke stacks frame the forge, staggered so the silhouette stays broken.
        u=x+32*d
        v=44 if d>0 else 55
        s.fill(ash,(u-5,v,10,40))
        s.fill(shadow,(u+1,v,4,40))
        s.fill(shadow,(u-7,v-3,14,6))
        s.fill(fire,(u-6,v-3,12,1))
        for i in range(8):
            xx=u+rng.randint(-5,5)+i//2
            s.fill(rust,(xx,v-5-i*2,1,2))
    for r,c in ((27,shadow),(23,rock),(20,shadow),(15,rust),(13,fire),(8,hot)):
        pygame.draw.circle(s,c,(x,110),r)
        s.fill(c,(x-r,110,2*r+1,27))
    for j in range(-10,11,5):
        s.fill(shadow,(x+j-1,96,3,37))
    for i in range(7):
        a=pi*(1+i/6)
        u,v=x+round(cos(a)*21),110+round(sin(a)*21)
        s.fill(rust,(u-2,v-2,5,5))
    poly(s,shadow,(x-7,86),(x,77),(x+7,86),(x,96))
    poly(s,fire,(x-4,86),(x,80),(x+4,86),(x,91))


def observatory(s,rng,x):
    # Open armillary, behind the arena. The moon can be seen through its center.
    brass,shade,ice=(180,147,122),(63,60,110),(154,201,230)
    cy=75
    for r in (44,48):
        pygame.draw.circle(s,shade,(x,cy),r,3)
        pygame.draw.circle(s,brass,(x,cy),r,1)
    for j in range(16):
        a=j*pi/8
        xx,yy=x+round(cos(a)*46),cy+round(sin(a)*46)
        pygame.draw.circle(s,shade,(xx,yy),4)
        pygame.draw.circle(s,ice if j%4==0 else brass,(xx,yy),2)
    for d in (-1,1):
        pts=[]
        for j in range(61):
            a=j*pi/30
            pts.append((x+round(52*cos(a)-10*sin(a)*d),cy+round(19*d*cos(a)+11*sin(a))))
        pygame.draw.lines(s,brass,True,pts)
        u = x+d*64
        poly(s,shade,(u-12,176),(u-6,97),(u,84),(u+7,97),(u+13,176))
        poly(s,brass,(u-5,99),(u,84),(u+5,99),(u,108))
        poly(s,ice,(u-3,99),(u,87),(u+3,99),(u,104))
        for j in range(3):
            s.fill(brass,(u-7,111+j*4,15,1))
        spray(s,rng,u,172,18,(36,32,75),(101,82,151))


def stonework(s,area,rng,palette):
    _,_,far,wall,dark,road,edge=palette
    w=s.get_width()
    # Broken silhouettes at the top and bottom frame a quiet strip behind combat.
    if area in (1,3,4):
        for x in range(35,w,396):
            for d in (-1,1):
                for j in range(5):
                    u=x+d*(j*13+12)
                    v=max(1,55-17*j+j*j*2)
                    poly(s,dark,(u,0),(u,v),(u+d*14,v-11),(u+d*14,0))
                    pygame.draw.line(s,wall,(u,v),(u+d*14,v-11),2)
                if area==1:
                    for j in range(8):
                        u=x+d*rng.randint(12,86)
                        v=rng.randint(19,63)
                        poly(s,dark,(u-9,0),(u+9,0),(u+3,v-7),(u,v))
                elif area==3:
                    for j in range(3):
                        basalt(s,rng,x+d*(11+j*17),198,rng.randint(33,86),dark,mix(dark,wall,.57),mix(wall,edge,.38))
            if area==4:
                for i in range(3):
                    spray(s,rng,x+20*i-23,rng.randrange(17,27),23,(24,23,59),(96,78,154))
                spray(s,rng,x,172,25,dark,(91,69,130))
    if area==2:
        for x in range(w):
            top=round(182+4*sin(x*.06)+3*sin(x*.14)+2*sin(x*.027))
            s.fill(mix(wall,dark,.34),(x,top,1,200-top))
            s.fill(dark,(x,top+2+round(1.2*sin(x*.25)),1,200-top))
        return
    for x in range(0,w,7):
        if area==0:
            if rng.random()<.23:
                spray(s,rng,x,rng.randrange(182,195),rng.randrange(9,15),dark,(55,104,70))
            for j in range(3):
                u=x+rng.randint(-4,4)
                h=rng.randint(3,13)
                c=mix(wall,edge,rng.random()*.32)
                poly(s,c,(u,200),(u+rng.randint(-7,7),200-h),(u+2,200))
            if rng.random()<.16:
                s.fill((231,158,99),(x,192,3,2))
                s.fill((247,197,134),(x+2,191,2,2))
        elif area in (1,3):
            h=rng.randrange(4,19)
            c=mix(dark,wall,rng.random()*.55)
            poly(s,c,(x-9,200),(x-5,204-h),(x+3,200-h),(x+12,200))
            poly(s,mix(c,wall,.31),(x-5,204-h),(x+3,200-h),(x+5,203-h))


def trail(area,rng,palette):
    _,_,far,wall,dark,road,edge=palette
    s=pygame.Surface((960,70))
    ink=mix(dark,(5,6,18),.54)
    s.fill(ink)
    for y in (9,23,41,59):
        x=-15
        while x<960:
            size=rng.randint(19,56)
            end=x+size
            h=rng.randint(12,19)
            c=mix(ink,road,rng.uniform(.23,.52)*(1-y/90))
            poly(s,c,(x,y+2),(x+4,y),(end-6,y),(end-2,y+3),(end-3,y+h-3),(x+7,y+h),(x+1,y+h-4))
            poly(s,mix(c,road,.16),(x+1,y+3),(x+4,y),(end-7,y),(end-14,y+2))
            for j in range(4):
                u,v=x+rng.randrange(size-6),y+rng.randrange(3,h)
                s.fill(mix(c,ink,.52),(u,v,rng.randint(2,6),rng.choice((1,2))))
            x=end
    x=0
    while x<960:
        size=min(960-x,rng.randint(15,38))
        c=mix(road,edge,rng.random()*.15)
        s.fill(c,(x,0,size,7))
        s.fill(mix(c,edge,.67),(x,0,size,2))
        s.fill(mix(c,dark,.53),(x,6,size,2))
        if area in (0,2):
            for j in range(size//3):
                u=x+rng.randrange(size)
                v=rng.randint(4,10)
                s.fill(mix(c,edge,rng.random()*.6),(u,1,4,v))
                if area==2:
                    poly(s,mix(edge,road,.39),(u,4),(u+3,5),(u+1,rng.randint(7,19)))
                elif j%3==0:
                    a,b=u,v
                    for k in range(rng.randint(3,9)):
                        a+=rng.randint(-2,2)
                        b+=3
                        s.fill(mix(dark,road,.72-k*.06),(a,b-4,2,5))
                        s.fill(mix(dark,road,.86-k*.07),(a+(-2 if k%2 else 1),b,3,2))
        else:
            s.fill(dark,(x,2,1,5))
            s.fill(mix(road,edge,.4),(x+3,3,max(1,size-8),1))
        x+=size
    if area==4:
        for y in (11,19):
            s.fill(mix(wall,edge,.2),(0,y,960,1))
        for x in range(0,960,48):
            poly(s,wall,(x-8,15),(x,10),(x+8,15),(x,20))
            poly(s,mix(wall,edge,.55),(x-4,15),(x,12),(x+4,15),(x,18))
    if area==3:
        for x in range(13,960,71):
            points=[(x,7)]
            for j in range(rng.randint(3,7)):
                a,b=points[-1]
                points.append((a+rng.randrange(-6,10),b+rng.randint(4,8)))
            pygame.draw.lines(s,(99,43,44),False,points,3)
            pygame.draw.lines(s,(211,81,36),False,points[:3])
    return s

