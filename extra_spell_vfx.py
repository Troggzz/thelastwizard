"""Rồng lôi và xiềng linh hồn: hình ảnh thuần, không tính sát thương."""
import math
import pygame

DRAGON_CONTACT=.65
DRAGON_DURATION=1.25
CHAINS_CONTACT=.45
CHAINS_RELEASE=1.25
CHAINS_DURATION=1.6

def _poly(layer,color,points):
    pygame.draw.polygon(layer,color,[(round(x),round(y)) for x,y in points])

def _line(layer,color,points,width=1):
    if len(points)>1:pygame.draw.lines(layer,color,False,[(round(x),round(y)) for x,y in points],width)

def _dragon(layer,x,y,t,facing,travel):
    """A coiling sky dragon dives snout-first into the impact point."""
    age=t-DRAGON_CONTACT
    if age<.145:
        reveal=min(1.,t/.11)
        q=max(0.,min(1.,(t-.11)/(DRAGON_CONTACT-.11)))
        a=round(255*reveal*min(1.,(.145-age)/.12))
        ink=(8,20,49,a);deep=(14,59,107,a);blue=(26,125,180,a)
        ice=(92,228,242,a);white=(233,255,249,a);gold=(255,200,91,a)
        # The snout lands exactly at the selected world-space contact.
        angle=-.32+.29*q+.70*q**5
        c,s=math.cos(angle),math.sin(angle)
        scale=.55+.45*reveal
        start=min(24,travel*.3)
        hx=x+facing*(start+(travel-start)*(q*.7+.3*q*q)-26*c*scale)
        hy=y-(12*reveal+43*math.sin(math.pi*q*.93))-max(0,age)*60
        def point(dx,dy):
            return hx+facing*scale*(dx*c-dy*s),hy+scale*(dy*c+dx*s)
        def shape(color,*pts):_poly(layer,color,[point(*p) for p in pts])
        def line(color,*pts,w=1):_line(layer,color,[point(*p) for p in pts],w)
        # Draw overlapping plates from tail to neck along a travelling wave.
        def spine(u):
            wave=math.sin(10*u-t*14)*math.sin(math.pi*u)
            return (hx-facing*(9+(64+94*q)*u)*scale,
                    hy-8*s+scale*(22*wave-28*u*q+7*math.sin(u*5)))
        for k in range(26,0,-1):
            u=k/26;px,py=spine(u);tx,ty=spine(u-1/26)
            w=(1-u**1.5)*9*scale+.5
            if k%2==0:
                _poly(layer,ice,[(px-facing*2,py),(px-facing*(w+8),py-w*2.05),(tx,ty-w*.35)])
            for color,offset,width in ((ink,0,2*w+3),(deep,0,2*w),(blue,-w*.22,w*1.25),(ice,w*.46,w*.48)):
                _line(layer,color,[(px,py+offset),(tx,ty+offset)],max(1,round(width)))
            _line(layer,ice,[(px,py-w*.85),(tx,ty-w*.8),(px+facing*1,py-w*.12)],1)
            if k%4==0:_line(layer,white,[(px,py-w),(tx,ty-w)],1)
        # Backlit mane with separated flame locks and two swept antlers.
        for i in range(7):
            dy=i*5-15;tip=-36-8*math.sin(20*t+i*5)-6*(i%2)
            shape(ink,(-2,dy*.6-5),(tip+10,dy-4),(tip,dy*1.45),(-12,dy+5))
            shape(blue,(-4,dy*.6-3),(tip+13,dy-3),(tip+2,dy*1.45),(-11,dy+4))
            line(ice,(-8,dy*.6),(tip+12,dy-1),(tip+2,dy*1.45))
        for dx,dy in ((7,-3),(-5,0)):
            shape(ink,(dx+2,-9),(dx-11,-27+dy),(dx-10,-21),(dx-31,-32+dy),(dx-17,-16),(dx-6,-6))
            shape(gold,(dx,-10),(dx-10,-24+dy),(dx-9,-18),(dx-28,-30+dy),(dx-15,-16),(dx-5,-8))
            line(white,(dx-3,-11),(dx-10,-17),(dx-26,-28+dy))
        jaw=round(4*math.sin(q*math.pi)+4*q**4)
        shape(ink,(-18,-8),(-3,-17),(10,-11),(14,-5),(25,-7),(28,2),(21,5),(5,4),(20,7+jaw),(25,5+jaw),(22,12+jaw),(4,15+jaw),(-14,9))
        shape(blue,(-15,-6),(-4,-14),(9,-9),(13,-3),(24,-5),(26,1),(15,3),(4,1),(-8,9))
        shape(ice,(-12,-7),(-5,-12),(7,-10),(14,-3),(23,-5),(20,-1),(9,0),(1,-5))
        shape(white,(-14,-15),(3,-12),(11,-5),(0,-8))
        shape(ink,(-7,-9),(8,-5),(3,-1),(-3,-3))
        shape(gold,(-3,-7),(6,-5),(1,-3))
        line(white,(0,-6),(2,-5),w=2)
        line(ink,(21,-2),(24,-3),w=2)
        shape(ice,(-11,4),(4,10+jaw),(21,9+jaw),(24,7+jaw),(21,11+jaw),(3,13+jaw),(-8,10))
        for i in (9,14,20):shape(white,(i,2),(i+3,2),(i+1,6+(i==20)*2))
        shape(white,(17,10+jaw),(19,5+jaw),(20,10+jaw))
        shape(ice,(-2,0),(-19,-4),(-13,1),(-22,6),(-12,6),(-14,12))
        for sign in (-1,1):
            line(gold,(21,1),(14,sign*6),(5,sign*15),(-16,sign*(19+3*math.sin(t*20))),(-31,sign*14),(-38,sign*18))
    if age<0:return
    cx=x+facing*travel
    fade=max(0,1-age/(DRAGON_DURATION-DRAGON_CONTACT))
    # A forked return stroke and a fan of rapidly cooling ground discharges.
    for i in range(11):
        direction=-math.pi+.14+i*.285
        reach=(1-(1-min(1,age/.14))**3)*41+20
        if i==5:reach=123-age*80
        pts=[(cx,y)]
        for j in range(1,9):
            r=reach*j/8
            pts.append((cx+math.cos(direction)*r+math.sin(j*5+i+int(age*16))*5,
                        y+math.sin(direction)*r+math.cos(i+j*2)*4))
        brightness=fade**(1 if i%2 else 2)
        for color,width in (((25,84,174),6),((57,218,252),3),((246,255,235),1)):
            _line(layer,(*color,round(240*brightness)),pts,width if i==5 else max(1,width-2))
    if age<.10:
        r=46*(1-age/.1)
        _poly(layer,(247,255,239,255),[(cx,y-r),(cx+7,y-6),(cx+r,y),(cx+6,y+5),(cx,y+12),(cx-7,y+4),(cx-r,y),(cx-5,y-7)])
    for i in range(22):
        px=cx+math.sin(i*2.4)*(6+age*125);py=y+6-age*(62+i%5*31)+age*age*297
        if py>200:continue
        _poly(layer,(118,189,214,round(230*fade)),[(px-3,py),(px,py-4),(px+2,py+1),(px,py+2)])

def _link(layer,cx,cy,dx,dy,index,alpha,tension):
    """Mắt xích rỗng có viền thép và cạnh phản sáng, xen kẽ hướng."""
    nx,ny=-dy,dx
    length=4.6;halfwidth=2.6 if index%2 else 1.0
    P=lambda a,b:(cx+dx*a+nx*b,cy+dy*a+ny*b)
    points=[P(-length,0),P(-length*.55,-halfwidth),P(length*.55,-halfwidth),
            P(length,0),P(length*.55,halfwidth),P(-length*.55,halfwidth),P(-length,0)]
    _line(layer,(29,23,38,alpha),points,3)
    _line(layer,(140,94,178,alpha),points,1)
    _line(layer,(255,213,145,alpha) if tension else (211,182,245,alpha),points[:4],1)

def _chains(layer,x,y,t,facing):
    floor=200
    forming=min(1,t/CHAINS_CONTACT)
    tighten=max(0,min(1,(t-CHAINS_CONTACT)/.13))
    release=max(0,min(1,(t-CHAINS_RELEASE)/(CHAINS_DURATION-CHAINS_RELEASE)))
    alpha=round(255*(1-release))
    if alpha<=0:return
    # Raised hooks whip across the target, lock, then break into loose links.
    age=t-CHAINS_CONTACT
    snap=min(1,max(0,(forming-.7)/.3))**2
    lift=1-(1-min(1,forming/.7))**3
    bind_y=floor-26
    for side in (-1,1):
        for row in (0,1):
            ax=x+side*(60-row*23)
            ex=ax-side*((13+row*6)*lift+(67-16*row)*snap)
            ey=floor-(72-row*24)*lift+(26-row*4)*snap
            bow=side*(18*lift*(1-snap)+math.sin(55*max(0,age))*5*math.exp(-16*max(0,age)))
            count=max(1,round(math.hypot(ex-ax,ey-floor)/7))
            for j in range(count+1):
                u=j/count
                px=ax+(ex-ax)*u+bow*math.sin(math.pi*u)+release*side*(9+j%4*6)
                py=floor+(ey-floor)*u+release*(release*50-25-j%3*8)
                vx=ex-ax+math.pi*bow*math.cos(math.pi*u);vy=ey-floor
                length=math.hypot(vx,vy) or 1
                _link(layer,px,py,vx/length,vy/length,j,alpha,age>=0)
            _poly(layer,(58,27,85,alpha),[(ax-9,floor),(ax-4,floor-9),(ax,floor-4),(ax+6,floor-14),(ax+8,floor)])
            _line(layer,(206,150,255,alpha),[(ax-9,floor),(ax-4,floor-9),(ax,floor-4),(ax+6,floor-14)],1)
    if age>=0:
        for i in range(13):
            _link(layer,x+(i-6)*6,bind_y+math.sin(i*math.pi/12)*9-release*36,1,0,i,alpha,True)
        # A faceted seal remains readable through the hold.
        cy=bind_y+5-release*32
        for size,col in [(14,(32,14,52)),(11,(251,194,112)),(9,(84,28,118)),(5,(236,163,255))]:
            _poly(layer,(*col,alpha),[(x,cy-size),(x+size*.72,cy),(x,cy+size),(x-size*.72,cy)])
        if age<.23:
            u=age/.23
            for k in range(17):
                a=k*2.399;r=(13+u**.5*(30+k%5*5))
                dx,dy=math.cos(a)*r,math.sin(a)*r*.75
                _poly(layer,(255,212,155,round(255*(1-u))),[(x+dx,cy+dy),(x+dx*.5-2,cy+dy*.5),(x+dx*.5+2,cy+dy*.5+2)])
    # Soul wisps pulled from the floor follow inward paths then burn away.
    for i in range(12):
        phase=(i*.127+t*.8)%1
        px=x+math.sin(i*5.3)*60*(1-phase)
        py=floor-phase*39-release*20
        _poly(layer,(140,105,157,round(145*(1-phase)*(1-release))),
              [(px,py-4),(px+2,py),(px+1,py+5),(px-2,py+1)])

def draw(surface,key,x,y,age,facing,camera=0,travel=180):
    """Vẽ tại tọa độ thế giới; caller giữ đồng hồ và xử lý tác dụng thật."""
    duration={'DRAGON':DRAGON_DURATION,'CHAINS':CHAINS_DURATION}.get(key)
    if duration is None or age<0 or age>=duration:return
    x-=camera
    if x<-300 or x>surface.get_width()+300:return
    layer=pygame.Surface(surface.get_size(),pygame.SRCALPHA)
    if key=='DRAGON':_dragon(layer,x,y,age,facing,travel)
    else:_chains(layer,x,y,age,facing)
    surface.blit(layer,(0,0))
