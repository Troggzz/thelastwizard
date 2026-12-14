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

def _wyrm(layer, x, y, t, facing, travel):
    """Lead with the muzzle. The neck follows the dive before the tail uncoils."""
    age = t - DRAGON_CONTACT
    if age >= .235:
        return
    reveal = min(1., t/.145)
    q = max(0., min(1., (t-.09)/(DRAGON_CONTACT-.09)))
    dive = max(0., (q-.57)/.43)
    recoil = 1-(1-max(0., age)/.235)**2
    alpha = round(255*reveal*min(1., (.235-age)/.16))
    ink, navy, blue, jade, ice, light, rust, gold, ivory = [(*rgb, alpha) for rgb in (
        (7,12,34), (20,36,76), (30,86,145), (21,160,185), (68,230,227),
        (179,255,238), (164,77,37), (252,175,49), (255,240,157))]
    angle = -.73 + .75 * (1-(1-q)**3) + .88*dive**2 - .38*recoil
    c, s = math.cos(angle), math.sin(angle)
    scale = .57 + .43*reveal
    start = min(travel*.3, 26)
    # Coil just before the dive and spend the final tenth of a second lunging.
    snap = max(0., (q-.79)/.21)
    nose = start + (travel-start)*(.83*q + .17*snap**2 - .072*math.sin(dive*math.pi))
    hx = x + facing*(nose - 29*c*scale - 13*recoil)
    hy = y - 29*s*scale - (28*reveal*(1-q)+69*math.sin(math.pi*q)**.87) - 17*recoil

    def point(a, b):
        return hx+facing*scale*(a*c-b*s), hy+scale*(a*s+b*c)

    def shape(color, *pts):
        _poly(layer, color, [point(*p) for p in pts])

    def line(color, *pts, w=1):
        _line(layer, color, [point(*p) for p in pts], w)

    # A single smooth contour avoids seams between articulated scales. The
    # belly and back are offset along the local normal, including on steep turns.
    def spine(u):
        amp = math.sin(math.pi*u)
        sway = (26*math.sin(8.7*u-t*9.5) + 9*math.sin(4.1*u-t*7))*amp
        lag = -(64*dive**1.7+17*recoil)*math.sin(u*2.75)
        return (hx-facing*scale*(7*c+(87+77*q)*u),
                hy+scale*(-7*s+sway+lag+u*(21-12*q)+9*u**3*math.sin(18*t+u*10)))

    centers = [spine(i/48) for i in range(49)]
    normals = []
    for i, (px, py) in enumerate(centers):
        ax, ay = centers[max(i-1, 0)]
        bx, by = centers[min(i+1, 48)]
        w = scale*(11*(1-(i/48)**1.3)+.65) / max(.1, math.hypot(ax-bx, ay-by))
        normals.append(((by-ay)*w*facing, (ax-bx)*w*facing))

    def band(i, h):
        px, py = centers[i]
        nx, ny = normals[i]
        return px+nx*h, py+ny*h

    for i in range(43, 2, -3):
        px, py = band(i, -1.6)
        length = (1-i/49)*9
        tip = px-facing*length, py-length*(.65+.24*math.sin(20*t+i))
        _poly(layer, ink, [band(i-2, -.58), band(i, -1.45), tip, band(i+2, -.67)])
        _poly(layer, jade, [band(i-1, -.7), band(i, -1.28), tip, band(i+1, -.75)])
        _line(layer, ice, [band(i-1, -.93), band(i, -1.25), tip])
    for lo, hi, color in [(-1.12, 1.14, ink), (-.96, .97, navy), (-.84, .21, blue),
                          (-.9, -.54, jade), (.42, .92, jade), (.62, .9, light)]:
        _poly(layer, color, [band(i, lo) for i in range(49)]+[band(i, hi) for i in range(48,-1,-1)])
    for i in range(44, 1, -2):
        _line(layer, navy, [band(i, .38), band(i-1, .95)])
        _line(layer, ice if i%6 else light, [band(i, -.81), band(i+1, -.42), band(i-1, -.16)])
        _line(layer, jade, [band(i-1, -.12), band(i, .14), band(i-1, .22)])
    # Stray current runs back towards the tail as the jaws open.
    for j in range(3):
        idx = 5+round((t*51+j*13)%35)
        arc = [band(idx+i, -1.3-.77*math.sin(math.pi*i/6)-.23*math.sin(i*8+j)) for i in range(7)]
        _line(layer, blue, arc, 3)
        _line(layer, light, arc)

    # Articulated forelegs. The back talons stay curled until the head dives.
    for far, joint in ((True, 15), (False, 9)):
        sx, sy = band(joint,.46)
        extension = dive**2 * (1-recoil)
        def paw(dx, dy):
            return sx+facing*scale*dx,sy+scale*dy
        elbow = paw(-13 if far else -6, 15)
        palm = paw((-8 if far else 9)+extension*17, 23+extension*8-6*recoil)
        arm = [(sx,sy),elbow,palm]
        _line(layer,ink,arm,9)
        _line(layer,navy if far else blue,arm,6)
        _line(layer,jade if far else ice,arm,2)
        for finger in range(3):
            spread = (finger-1)*(5+3*extension)
            knuckle = palm[0]+facing*(8+spread),palm[1]+3-spread*.5
            claw = knuckle[0]+facing*(2+spread*.2), knuckle[1]+6+extension*3
            _line(layer,ink,[palm,knuckle,claw],4)
            _line(layer,gold,[palm,knuckle],2)
            _line(layer,ivory,[knuckle,claw],1)

    # Uneven swept mane. Hair and barbels lag behind the skull rotation.
    for i, (length, spread) in enumerate(((41,-22),(49,-13),(43,-4),(53,2),(45,12),(36,19),(30,23))):
        v = i*3-9
        tip = -length+4*math.sin(t*22+i), spread+4*math.sin(t*16-i)
        shape(ink, (-2,v-6),(-24,v-6),(-31,v-1),tip,(-26,v+6),(-14,v+8))
        shape(blue, (-8,v-5),(-23,v-5),(-28,v),tip,(-26,v+4),(-12,v+6))
        shape(jade, (-9,v-5),(-23,v-4),(-28,v+1),tip,(-24,v+3))
        line(ice if i%2 else light, (-10,v-5),(-22,v-4),(-27,v),tip)
    for dx, dy in ((6,-4),(-6,1)):
        # Split antler tines and warm ochre undersides.
        def horn(color, *pts):
            shape(color, *((dx+a,dy+b) for a,b in pts))
        horn(ink, (2,-8),(-6,-23),(-8,-18),(-17,-22),(-20,-32),(-22,-24),
             (-37,-31),(-25,-19),(-12,-14),(-5,-6))
        horn(rust, (0,-9),(-6,-20),(-7,-16),(-19,-21),(-20,-28),(-21,-22),
             (-34,-29),(-24,-20),(-12,-15),(-5,-8))
        horn(gold, (0,-9),(-6,-20),(-7,-16),(-19,-21),(-20,-28),(-21,-22),
             (-34,-29),(-23,-21),(-8,-14))
        line(ivory, (dx-2,dy-12),(dx-7,dy-16),(dx-18,dy-21),(dx-32,dy-28))
    gape = round((2+8*math.sin(q*math.pi*.92)**2+5*dive)*(1-.86*recoil))
    shape(ink, (-17,-9),(-9,-16),(4,-14),(12,-8),(17,-4),(25,-8),(30,-5),(29,3),
          (22,6),(8,4),(21,7+gape),(26,5+gape),(23,12+gape),(2,15+gape),(-16,11))
    shape((108,29,60,alpha), (-2,1),(21,4),(7,4),(21,8+gape),(4,9+gape))
    shape(blue, (-15,-7),(-7,-14),(5,-11),(14,-5),(20,-4),(25,-7),(28,-4),(26,2),
          (15,3),(7,0),(-4,7),(-13,6))
    shape(jade, (-14,-4),(-7,-13),(4,-11),(14,-5),(18,-3),(24,-6),(27,-4),(25,0),
          (16,1),(9,-2),(-4,2))
    shape(light, (8,-6),(17,-3),(23,-6),(27,-5),(23,-4),(17,0))
    shape(ink, (-9,-10),(0,-10),(10,-5),(5,-1),(-2,-1))
    shape(gold, (-5,-8),(7,-5),(2,-3),(-1,-4))
    line(ivory, (-1,-6),(3,-5),w=2)
    line(ink, (2,-6),(2,-4))
    shape(ice, (-17,-17),(-4,-13),(3,-13),(12,-6),(0,-9),(-7,-10))
    line(light, (-16,-17),(-6,-12),(3,-12),(10,-7))
    line(ink, (21,-2),(24,-3),w=2)
    shape(jade, (-10,5),(2,10+gape),(20,9+gape),(25,6+gape),(22,11+gape),(3,13+gape),(-9,10))
    line(light, (2,10+gape),(20,9+gape),(24,7+gape))
    for i in (9,14,20):
        shape(ivory, (i,2),(i+3,2),(i+1,6+(i==20)*3))
    shape(ivory, (16,10+gape),(19,5+gape),(20,10+gape))
    shape(navy, (2,-2),(-22,-7),(-16,0),(-26,6),(-14,6),(-18,16),(-3,10))
    shape(ice, (2,0),(-18,-5),(-11,1),(-22,5),(-10,4),(-14,12),(-4,8))
    shape(jade, (-2,1),(-15,4),(-9,3),(-11,9))
    for sign in (-1,1):
        whisker = [(23-64*u, 1+sign*(16*math.sin(math.pi*u)+u*(13+6*math.sin(t*17+5*u))))
                   for u in (i/18 for i in range(19))]
        line(ink, *whisker, w=2)
        line(gold, *whisker)
        line(ivory, *whisker[:5])


def _dragon(layer,x,y,t,facing,travel):
    age=t-DRAGON_CONTACT
    if age < 0:
        _wyrm(layer, x, y, t, facing, travel)
        return
    cx=x+facing*travel
    fade=max(0,1-age/(DRAGON_DURATION-DRAGON_CONTACT))
    # A forked return stroke and a fan of rapidly cooling ground discharges.
    for i in range(7):
        direction=-math.pi+.16+i*.47
        reach=(1-(1-min(1,age/.14))**3)*41+20
        if i==3:reach=116-age*80
        pts=[(cx,y)]
        for j in range(1,9):
            r=reach*j/8
            pts.append((cx+math.cos(direction)*r+math.sin(j*5+i+int(age*16))*5,
                        y+math.sin(direction)*r+math.cos(i+j*2)*4))
        brightness=fade**(1 if i%2 else 2)
        for color,width in (((20,48,114),5),((32,150,213),3),((145,242,238),1)):
            _line(layer,(*color,round(240*brightness)),pts,width if i==3 else max(1,width-2))
    if age<.10:
        r=25*(1-age/.1)
        _poly(layer,(166,246,229,240),[(cx,y-r),(cx+7,y-6),(cx+r,y),(cx+6,y+5),(cx,y+12),(cx-7,y+4),(cx-r,y),(cx-5,y-7)])
    for i in range(22):
        px=cx+math.sin(i*2.4)*(6+age*125);py=y+6-age*(62+i%5*31)+age*age*297
        if py>200:continue
        _poly(layer,(118,189,214,round(230*fade)),[(px-3,py),(px,py-4),(px+2,py+1),(px,py+2)])

    _wyrm(layer, x, y, t, facing, travel)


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
