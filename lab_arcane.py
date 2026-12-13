"""Animated arcane experiments for the spell room, drawn in native game pixels."""
from math import pi, tau, sin, cos, atan2

import pygame as pg

from lab_celestial import _ease, _sat, _light, _ribbon, _star


_IVORY = (255, 252, 218)
_GOLD = (255, 195, 72)
_BRONZE = (155, 77, 33)
_CYAN = (159, 250, 255)


def _polar(x, y, a, r):
    return x + r*cos(a), y + r*sin(a)


def _burst(s, x, y, age, color, size=1.):
    if not 0 <= age < .64:
        return
    u = age/.64
    if u < .25:
        _light(s, x, y, color, 52)
        _star(s, x, y, 24*size*(1-u*4), _IVORY)
    for i in range(23):
        a = (i+.5)*pi/23
        length = (50+32*cos(i*51)**2)*size
        d = length * _ease(u*1.5)
        px, py = x+d*cos(a), y-d*sin(a)+38*u*u
        if py>y+4:
            continue
        if i%4:
            end = _polar(px,py,-a,10*(1-u)**2)
            pg.draw.line(s,color,(px,py),end,1+i%2)
        else:
            _star(s,px,py,round(4*(1-u)),_IVORY)


def _clock(s, x, floor, t):
    y = floor-76
    grow = _ease(t/.35)
    age = max(0, t-.74)
    split = _ease(age/.51)
    r = 61*grow
    if r < 4:
        return
    _light(s, x, y, (245,134,27), 92)
    # The casing, enamel and marks stay attached as each sector breaks loose.
    for i in range(12):
        a = tau*i/12-pi/2
        d = split*(26+29*sin(77*i)**2)
        cx, cy = _polar(x,y+age*age*120,a,d)
        b = a+age*sin(i*48)*1.6
        def p(offset, radius):
            return _polar(cx,cy,b+offset*pi/6,r*radius)
        segment = [p(j/10, 1) for j in range(-5,6)]
        pg.draw.polygon(s,(30,22,45,221),[p(0,.13)] + segment)
        for radius,color,width in ((1.04,_BRONZE,4),(1.06,_GOLD,1),(1,_IVORY,2),
                                   (.93,_GOLD,1),(.65,_BRONZE,1),(.58,_GOLD,1)):
            pg.draw.lines(s,color,False,[p(j/10,radius) for j in range(-5,6)],width)
        for j in range(-2,3):
            pg.draw.line(s,_GOLD,p(j/5,.91),p(j/5,.85 if j else .74),2 if not j else 1)
        pg.draw.polygon(s,_GOLD,[p(0,.56),p(.07,.39),p(0,.24),p(-.07,.39)])
        pg.draw.polygon(s,(86,45,52),[p(0,.55),p(.04,.39),p(0,.26)])
        if i%3 == 0:
            pg.draw.polygon(s,_BRONZE,[p(0,1.27),p(.14,1.02),p(0,.91),p(-.14,1.02)])
            _star(s,*p(0,1.07),5,_IVORY)
        else:
            pg.draw.circle(s,_GOLD,p(0,1.035),2)
        if age:
            pg.draw.lines(s,_GOLD,False,[p(-.5,1),p(-.43,.68),p(-.6,.43),p(0,.13)])
            _star(s,*p(.4,.69),3,_IVORY)
    if age < .32:
        for speed, length, color in ((2,.54,_GOLD),(12,.87,_IVORY)):
            tick = min(.74,t)*speed
            angle = -pi/2+(int(tick)+_ease((tick%1)*3)) * pi/6
            q = lambda u,v: _polar(*_polar(x,y,angle,u*r),angle+pi/2,v)
            pg.draw.polygon(s,color,[q(-.22,0),q(.12,-3),q(length,0),q(.12,3)])
            pg.draw.circle(s,_GOLD,q(-.17,0),3,1)
        pg.draw.circle(s,_BRONZE,(x,y),6)
        pg.draw.circle(s,_IVORY,(x,y),4,2)
    if 0 < age < .27:
        _star(s,x,y,43*(1-age/.27),_IVORY)
    _burst(s,x,floor-8,t-.74,_GOLD)


def _mirror(s,x,floor,t):
    y = floor-74
    grow = _ease(t/.36)
    _light(s,x,y,(66,182,236),86)
    # A tall beveled gateway assembled from a 6 by 4 stained-glass mosaic.
    # Its peak and shoulders give the silhouette a clear dimensional doorway.
    rows = [(-24,-77,24),(-39,-54,39),(-45,-23,45),(-42,9,42),(-35,39,35),(-28,64,28)]
    verts = []
    for left, yy, right in rows:
        verts.append([(x+left*grow,y+yy*grow),(x+right*grow,y+yy*grow)])
    cells=[]
    palette=[(37,70,129),(46,89,153),(59,104,166),(38,74,115),(71,101,163),(45,99,147)]
    for row in range(len(rows)-1):
        for col in range(4):
            u = (col+.5)/4
            top = (verts[row][0][0]*(1-u)+verts[row][1][0]*u,
                   verts[row][0][1]*(1-u)+verts[row][1][1]*u)
            low = (verts[row+1][0][0]*(1-u)+verts[row+1][1][0]*u,
                   verts[row+1][0][1]*(1-u)+verts[row+1][1][1]*u)
            a,b,c,d = verts[row][0],top,low,verts[row+1][0]
            # Alternating diagonals read as cut, bevelled glass instead of a web.
            triangles = [(a,b,c),(a,c,d)] if (row+col)%2 else [(a,b,d),(b,c,d)]
            cells.extend((tri, row*4+col, tri_i) for tri_i,tri in enumerate(triangles))
    # Facets stay joined until their specific impact pulse, then fly apart.
    for i,(points,cell,tri_i) in enumerate(cells):
        hit = (.50,.73,.96)[cell%3]
        u = _sat((t-hit+.17)/.17)**2
        age=max(0,t-hit)
        mx=sum(q[0] for q in points)/3;my=sum(q[1] for q in points)/3
        angle=sin(i*19)*.8
        dx=(sin(i*29)*7*u+sin(i*13)*_ease(age/.39)*101)
        dy=u*42+168*age*age-(58+24*sin(i*9))*sin(min(pi,age*4.8))
        ca,sa=cos(angle*u+age*3),sin(angle*u+age*3)
        moved=[(mx+dx+(px-mx)*ca-(py-my)*sa,my+dy+(px-mx)*sa+(py-my)*ca) for px,py in points]
        shade=palette[(cell+tri_i*2)%len(palette)]
        pg.draw.polygon(s,shade,moved)
        pg.draw.line(s,(115,190,224,135),moved[0],moved[2],1)
        pg.draw.line(s,(214,242,255,150),moved[0],moved[1],1)
        glint=(mx+dx-8,my+dy-9)
        if cell%3==0 and u<.08:
            pg.draw.line(s,(224,250,255,175),glint,(glint[0]+3,glint[1]+11),1)
    reflection=round(172*grow*(1-.7*_ease(max(0,t-.5)/.25)))
    echo=pg.Surface((48,96),pg.SRCALPHA)
    pg.draw.polygon(echo,(51,154,209,reflection),[(22,23),(6,78),(42,78),(27,23)])
    pg.draw.polygon(echo,(157,232,246,reflection),[(22,25),(12,71),(26,66),(38,77),(31,34)])
    pg.draw.polygon(echo,(27,52,124,reflection),[(11,26),(18,9),(37,16),(45,25),(27,22),(20,29)])
    pg.draw.circle(echo,(218,247,255,reflection),(27,28),7)
    pg.draw.polygon(echo,(108,218,246,reflection),[(13,23),(28,0),(44,26)])
    echo.set_alpha(reflection)
    s.blit(echo,(x-24,y-59))
    for i in range(5):
        yy=y-58+i*20+round(3*sin(t*8+i))
        pg.draw.line(s,(183,236,255,74),(x-29,yy),(x+28,yy),1)
        if 0<u<1:
            pg.draw.line(s,_CYAN,(mx,my),(x+sin(i*3)*38,y-6+cos(i*4)*57))
    # Etched brass-blue frame and a glowing lintel persist through all three breaks.
    frame=[(x+left*grow,y+yy*grow) for left,yy,right in rows]
    right_frame=[(x+right*grow,y+yy*grow) for left,yy,right in rows]
    for path in (frame,right_frame):
        pg.draw.lines(s,(19,36,74),False,path,7)
        pg.draw.lines(s,(85,170,223),False,path,3)
        pg.draw.lines(s,(210,241,255),False,path,1)
    pg.draw.lines(s,(179,234,255),False,[verts[0][0],verts[0][1]],2)
    for i,hit in enumerate((.50,.73,.96)):
        age=t-hit
        if -.05<age<.21:
            w = 6*(1-_sat(age/.21))
            direction = (-.61,.61,.04)[i]
            points = [(x+q,floor-29+q*direction+q*q*.001) for q in range(-87,88,8)]
            _ribbon(s,points,w,(72,141,255))
            _ribbon(s,points,w*.48,_IVORY)
        _burst(s,x,floor-9,age,_CYAN,.78)


def _serpent(s,x,floor,t):
    emerald = (38,228,149)
    ink = (12,39,46)
    scale = _ease(t/.34)*(1-.55*_ease((t-1.16)/.56))
    bite = _sat((t-.43)/.19)**2*(1-_ease((t-.67)/.6))
    hx = x+(-31+31*bite+5*sin(8*t)*(1-bite))*scale
    hy = floor-(113-80*bite+5*cos(8*t)*(1-bite))*scale
    _light(s, hx, hy, (33,208,125), 70)
    # Continuous raised body coils around the strike lane; spaced scale plates
    # follow the outer ridge so the silhouette reads as a creature, not beads.
    body=[]
    for i in range(65):
        u=i/64
        q=1-u
        bx=(q**3*(x+50)+3*q*q*u*(x+124)+3*q*u*u*(x-102)+u**3*hx)
        by=(q**3*(floor-9)+3*q*q*u*(floor-143)+3*q*u*u*(floor-130)+u**3*hy)
        by-=24*scale*bite*sin(pi*u)
        body.append((bx,by))
    _ribbon(s,body,14*scale,ink)
    _ribbon(s,[(px,py-3*scale) for px,py in body],10*scale,(12,104,79))
    _ribbon(s,[(px,py-4*scale) for px,py in body],6.5*scale,(20,177,111))
    _ribbon(s,[(px,py-5.2*scale) for px,py in body],2*scale,emerald)
    for i in range(4,62,3):
        u=i/64
        px,py=body[i]
        a,b=body[i-1],body[i+1]
        angle=atan2(b[1]-a[1],b[0]-a[0])
        r=(4+8*u)*scale
        for side in (-1,1):
            sx=px+side*(-sin(angle))*r*.48
            sy=py+side*cos(angle)*r*.48
            pg.draw.polygon(s,(56,211,128),[(sx,sy),(sx+cos(angle)*2,sy+sin(angle)*2),
                                             (sx+side*(-sin(angle))*2,sy+side*cos(angle)*2)])
    # Hood, jaws, fangs and crests follow the head's pitch into the strike.
    a = -.24+.45*bite
    def p(u,v):
        return hx+(u*cos(a)-v*sin(a))*scale, hy+(u*sin(a)+v*cos(a))*scale
    def poly(color, points):
        pg.draw.polygon(s, color, [p(*pt) for pt in points])
    for sign in (-1,1):
        def side(color,points):
            poly(color,[(u*sign,v) for u,v in points])
        side(ink,[(0,-19),(26,-41),(22,-28),(39,-31),(31,-19),(45,-20),(37,3),(18,20),(0,13)])
        side((27,135,98),[(6,-10),(23,-36),(19,-23),(35,-28),(25,-14),(41,-18),(33,3),(16,18)])
        for j in range(4):
            side(emerald,[(12,6+j*3),(35-j*5,-21+j*9),(28-j*4,-7+j*7)])
        side(_GOLD,[(4,-10),(24,-39),(18,-20)])
    poly(ink,[(-24,-10),(-16,-27),(0,-33),(16,-27),(24,-10),(17,9),(9,23),(0,27),(-9,23),(-17,9)])
    poly((101,22,60),[(-16,-2),(16,-2),(8,19),(0,23),(-8,19)])
    poly((241,74,91),[(-7,16),(0,11),(7,16),(0,22)])
    poly((24,173,113),[(-22,-10),(-14,-25),(0,-31),(14,-25),(22,-10),(10,0),(0,5),(-10,0)])
    for sign in (-1,1):
        side((149,255,164),[(1,-27),(13,-23),(22,-14),(11,-17)])
        side(ink,[(5,-8),(19,-17),(15,-6),(8,-4)])
        side(_GOLD,[(7,-8),(17,-14),(13,-7),(9,-6)])
        side(ink,[(12,-11),(13,-7),(11,-6)])
        side(_IVORY,[(8,0),(16,-3),(12,14),(7,20),(9,10)])
        side(_CYAN,[(14,-2),(16,-3),(12,14),(7,20)])
        side(ink,[(2,-1),(5,-4),(4,1)])
    poly(_GOLD,[(0,-25),(4,-19),(0,-10),(-4,-19)])
    _star(s,*p(0,-18),3*scale,_IVORY)
    _burst(s,x,floor-8,t-.62,emerald)


def _comet(s, x, floor, t):
    violet = (183,104,255)
    for i, hit in enumerate((.44,.60,.76,.92,1.08)):
        age = t-hit
        side = (-2,2,-1,1,0)[i]
        target = x+side*15
        if -.44 <= age < .16:
            u = _sat(1+age/.44)**1.65
            tx, ty = target+side*33*(1-u),floor-10-156*(1-u)
            stretch = (1-_sat(age/.16))*_ease(u/.47)
            _light(s, tx, ty, (127,49,252), 48)
            for k in (-1,0,1):
                path=[]
                for j in range(15):
                    w = j/14
                    dy=stretch*w*(131-41*abs(k))
                    path.append((tx+dy*side*.21+k*10*stretch*sin(w*2.8)+4*w*sin(w*7+t*32),ty-dy))
                _ribbon(s,path,9 if not k else 4,(94,38,207))
                _ribbon(s,path,5 if not k else 1.8,violet)
                _ribbon(s,path,2 if not k else .7,(228,201,255))
            for radius,color in [(18,(109,53,227)), (14,(220,143,255)),(10,_IVORY)]:
                star = [_polar(tx,ty,t*3.3+j*pi/5,radius*(1 if j%2 else .43)) for j in range(10)]
                pg.draw.polygon(s,color,star)
            _star(s,tx,ty,12,_IVORY)
        _burst(s,target,floor-9,age,violet,.66)
        if 0 <= age < .55:
            w = round(4+43*_ease(age/.55))
            pg.draw.ellipse(s,violet,(target-w,floor-7,w*2,10),max(1,round(4-age*8)))


_SPELLS = {'CLOCK': _clock, 'MIRROR': _mirror, 'SERPENT': _serpent, 'COMET': _comet}


def draw(surface, key, x, y, age, facing):
    if not 0 < age < 1.75 or key not in _SPELLS:
        return
    layer = pg.Surface((321, 235), pg.SRCALPHA)
    _SPELLS[key](layer, 160, 205, age)
    layer.set_alpha(round(255*min(_sat(age/.11),_sat((1.75-age)/.51))))
    if facing < 0 and key != 'CLOCK':
        layer = pg.transform.flip(layer,True,False)
    surface.blit(layer,(round(x)-160,round(y)-205))
