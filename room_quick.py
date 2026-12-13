"""Nine elemental quick casts. Screen-local coordinates, with the ground at y=204."""
from math import atan2, cos, pi, sin, tau
from typing import NamedTuple
import pygame
import beasts_wild, beasts_spirit
import familiar_art


def _sat(t):
    return max(0., min(t, 1.))


def _ribbon(s, points, width, ink, color, light):
    """Tapered slash, with a dark back and a sharp, slightly off-center edge."""
    verts = []
    for i, (x, y) in enumerate(points):
        a, b = points[max(0, i-1)], points[min(len(points)-1, i+1)]
        angle = atan2(b[1]-a[1], b[0]-a[0])
        w = width*sin(pi*i/(len(points)-1))**.7
        verts.append((x, y, w*sin(angle), -w*cos(angle)))
    for c, u, v in ((ink,-1,1), (color,-.75,.92), (light,.12,.75)):
        pygame.draw.polygon(s, c, [(x+u*a, y+u*b) for x,y,a,b in verts] +
                            [(x+v*a, y+v*b) for x,y,a,b in reversed(verts)])


class _Pounce(NamedTuple):
    approach: float
    gather: float
    extend: float
    land: float
    spring: float
    recovery: float


def _pounce(age, beat, hit):
    # Pull back over 110 ms, then cover the last 61% in a 135 ms dive.
    dt = age-beat
    rise = _sat(age/(beat-.245))
    pull = _sat((dt+.245)/.11)
    dive = _sat(1+dt/.135)
    gather = pull*pull*(3-2*pull)*(1-dive)**2
    approach = .51*(1-(1-rise)**2) - .12*pull*pull*(3-2*pull) + .61*dive*dive
    extend = sin(pi*dive)*dive*1.65
    # The feet plant immediately. A miss carries through without compression.
    land = (1-_sat(dt/.115))**2 if hit and dt>=0 else 0.
    hold = .035 if hit else 0.
    recovery = _sat((dt-hold)/(.48-hold))
    spring = sin(pi*_sat(recovery/.52))
    return _Pounce(approach,gather,extend,land,spring,recovery)


def _summon(s, school, t, beat, hit):
    if familiar_art.draw(s,school,t,beat,hit):
        return
    art = beasts_wild if school in ('FIRE','ICE','STORM','WATER') else beasts_spirit
    motion = _pounce(t,beat,hit)
    dissolve = _sat((motion.recovery-.32)/.68)
    if not dissolve:
        art.draw(s,school,t,motion,.72)
        return
    # Erode only the animal, from back to front, leaving ground effects intact.
    body = pygame.Surface(s.get_size(),pygame.SRCALPHA)
    art.draw(body,school,t,motion,.72)
    bounds = body.get_bounding_rect()
    for y in range(bounds.top,bounds.bottom,3):
        front = dissolve + .16*sin(y*2.37)*sin(pi*dissolve)
        width = round(bounds.width*_sat(front))
        body.fill((0,0,0,0),(bounds.left,y,width,3))
    s.blit(body,(0,0))


# Material strokes sample a spine in screen space. Each has its own edge,
# negative space and motion; the silhouette survives even with no particles.
_INKS = {
    'FIRE':  ('#751633', '#ee4120', '#ff9125', '#fff08b'),
    'ICE':   ('#203469', '#3574c6', '#7ee8ff', '#e4ffff'),
    'STORM': ('#341658', '#7436cf', '#c4a2ff', '#fff292'),
    'WATER': ('#0b3966', '#046cbe', '#0ccecb', '#bcfffa'),
    'WIND':  ('#0e4951', '#149685', '#66f1be', '#e4ffda'),
    'EARTH': ('#411f2a', '#934836', '#db893d', '#ffe391'),
    'LIGHT': ('#98431f', '#e7831d', '#ffcf4c', '#fffbd3'),
    'DARK':  ('#130e29', '#511c84', '#bd45e9', '#ff91d1'),
}


def _stroke(s, school, points, width, t):
    if width < .4:
        return
    ink, base, rim, glint = _INKS[school]
    n = len(points)-1
    # A local normal keeps ice facets, breaking lips and embers aligned
    # with the travel direction, even at a turn or a change of facing.
    def edge(i, amount):
        a, b = points[max(0,i-1)], points[min(n,i+1)]
        angle = atan2(b[1]-a[1], b[0]-a[0])
        x, y = points[i]
        return x + amount*sin(angle), y - amount*cos(angle)

    if school == 'STORM':
        phase = int(t*20)
        snap = [edge(i, (1 if i%2 else -1)*width*(.72+.54*sin(i*4+phase)))
                if 0 < i < n else points[i] for i in range(n+1)]
        for i in range(3,n,5):
            side = 1 if i%2 else -1
            fork = [snap[i],edge(i-1,side*width*1.8),edge(i,side*width*1.6),
                    edge(i-2,side*width*(2.7+.5*cos(phase+i)))]
            pygame.draw.lines(s,base,False,fork,3)
            pygame.draw.lines(s,rim,False,fork)
        for col, k in ((ink,1.48),(base,1.15),(rim,.62),(glint,.24)):
            pygame.draw.lines(s,col,False,snap,max(1,round(width*k)))
    elif school in ('ICE','EARTH'):
        stone = school == 'EARTH'
        for i in range(0,n,3):
            j = min(i+3,n)
            w = width*(.4+.8*sin(pi*(i+j)/2/n))
            idx = (i+j)//2
            u, v = edge(idx,w),edge(idx,-w)
            a,b = points[i],points[j]
            if stone:
                up, down = edge(j-1,w*1.18),edge(j,-w*.53)
                pygame.draw.polygon(s,ink,[a,edge(i,w*.6),up,b,down,v])
                pygame.draw.polygon(s,base,[a,up,b,down,v])
                pygame.draw.polygon(s,rim,[a,edge(i,w*.55),up,b])
                pygame.draw.lines(s,glint,False,[edge(i,w*.56),up,b],2)
            else:
                tip = edge(min(j+2,n),w*.58)
                pygame.draw.polygon(s,ink,[a,u,tip,b,v])
                pygame.draw.polygon(s,base,[a,tip,v])
                pygame.draw.polygon(s,rim,[a,u,tip,b])
                pygame.draw.lines(s,glint,False,[u,tip,a],2)
    elif school == 'FIRE':
        _ribbon(s,points,width,ink,base,rim)
        for i in range(2,n,2):
            k = i-2
            side = 1 if i%4 else -1
            w = side*width*sin(pi*i/n)
            end = edge(k,w*(1.75+.65*sin(i+t*28)))
            pygame.draw.polygon(s,base,[points[i+1],end,edge(i,w*.2)])
            pygame.draw.polygon(s,rim,[points[i+1],edge(i-1,w*1.07),points[i-1]])
            pygame.draw.circle(s,glint,(end[0]-1,end[1]-5-4*sin(i+t*17)),max(1,round(width*.13)))
        _ribbon(s,points,width*.42,rim,glint,glint)
    elif school == 'WATER':
        crest = [edge(i,width*(.47*sin(i*.87+t*14)+.47)) for i in range(n+1)]
        _ribbon(s,points,width*1.28,ink,base,rim)
        _ribbon(s,crest,width*.51,base,rim,glint)
        for i in range(1,n,3):
            r = max(1,round(width*(.18+.1*cos(i+11*t))))
            pygame.draw.circle(s,glint,edge(i,width*(1.1+.56*sin(i+t*13))),r)
    elif school == 'WIND':
        for side in (-1,0,1):
            strand = [edge(i,side*width*1.6*sin(pi*i/n)**.7 +
                           width*.35*sin(i*.48+17*t+side)) for i in range(n+1)]
            _ribbon(s,strand,width*(.32 if side else .72),ink,base,glint if side else rim)
    elif school == 'LIGHT':
        _ribbon(s,points,width*.86,ink,rim,glint)
        for i in range(2,n,4):
            h = width*(1.8+.74*sin(13*t+i))
            pygame.draw.polygon(s,glint,[points[i-1],edge(i,h),points[i+1],edge(i,-h)])
        pygame.draw.lines(s,glint,False,points,max(1,round(width*.26)))
    else:
        _ribbon(s,points,width*1.4,rim,ink,base)
        for i in range(2,n,3):
            d = 1 if i%2 else -1
            w = width*d*(1.85+.73*cos(i+14*t))
            pygame.draw.polygon(s,ink,[points[i+1],edge(i-2,w),points[i-1]])
            pygame.draw.line(s,rim,edge(i-2,w),edge(i,width*d*.45),2)
        _ribbon(s,points,width*.23,base,rim,glint)


# Flight height, horizontal easing, lateral curve and leading emblem.
_PATHS = {
    'FIRE':  (46, 1.75, 11, 0), 'ICE': (72, 1.4, -14, 0),
    'STORM': (33, .80, 19, 3), 'WATER': (53, 1.1, -25, 0),
    'WIND':  (84, .96, 28, 3), 'EARTH': (16, 2.2, -3, 0),
    'LIGHT': (65, 1.25, 0, 1), 'DARK': (91, 1.7, -35, 0),
}


def _bend(school, u):
    # Zero at both ends so every trajectory lands on the indicated beat.
    if school == 'STORM':
        return 1-abs((u*6)%2-1)
    if school == 'LIGHT':
        return 1-abs(2*u-1)
    if school == 'WATER':
        return sin(pi*u)**2*(1+.35*sin(tau*u))
    if school == 'EARTH':
        return abs(sin(pi*2*u))
    if school == 'ICE':
        return min(1,3*u,1.7*(1-u))
    return sin(pi*u)


# Skill 03 has eight authored silhouettes. Keep these local to the move so
# changing this set cannot recolor or reshape the other 26 abilities.
_RAKE_COLORS = {
    'FIRE':  ((92,20,24),(204,48,27),(255,111,31),(255,220,96)),
    'ICE':   ((39,76,113),(81,151,195),(170,236,248),(242,255,255)),
    'STORM': ((54,34,110),(124,78,231),(203,255,83),(255,255,222)),
    'WATER': ((12,53,99),(21,111,197),(32,204,194),(204,255,246)),
    'WIND':  ((44,91,76),(90,190,129),(170,246,185),(238,255,235)),
    'EARTH': ((79,52,38),(142,91,53),(201,147,76),(244,205,124)),
    'LIGHT': ((111,76,7),(191,143,10),(244,202,39),(255,249,171)),
    'DARK':  ((24,14,36),(77,25,71),(165,39,105),(255,119,184)),
}


def _rake_03(s, school, x, age, lead, tail):
    """One impact of the three-hit attack, with element-specific geometry."""
    dark, base, bright, glint = _RAKE_COLORS[school]
    windup = _sat(1 + age / lead)
    swing = windup*windup*(3-2*windup)
    remain = _sat(1-age/.34)
    if age < 0:
        alpha = round(255*(.45+.55*windup))
    else:
        alpha = round(255*remain)
    if alpha <= 0:
        return
    C = lambda c: (*c,alpha)
    white = C(glint)
    y = 188
    # Before impact, the attack silhouette gathers above its marked point.
    lift = 1-swing
    if school == 'FIRE':
        # Three hooked bird toes flare from a shared palm, each with a hot core.
        for j in range(3):
            side = j-1
            sx = x + side*7
            lean = side*8 + (1 if j==2 else -1)*4
            tip_y = y-35*lift
            pts = [(sx-4,y-4),(sx-8+lean*.35,y-17),(sx-4+lean,y-31*lift),
                   (sx+lean+3,y-23*lift),(sx+2,y-12),(sx+6,y-7)]
            pygame.draw.polygon(s,C(dark),pts)
            pygame.draw.polygon(s,C(base),[(sx-2,y-5),(sx-4+lean*.35,y-17),
                                  (sx-2+lean,y-28*lift),(sx+lean+1,y-21*lift),
                                  (sx+1,y-12),(sx+4,y-7)])
            pygame.draw.line(s,C(bright),(sx-2,y-10),(sx+lean,y-27*lift),2)
            pygame.draw.circle(s,C(glint),(round(sx+lean),round(tip_y)),2)
        pygame.draw.line(s,C(dark),(x-13,y+1),(x+13,y+1),2)
    elif school == 'ICE':
        # Faceted shards thrust diagonally down from a suspended frost shelf.
        for j, side in enumerate((-1,0,1)):
            sx = x+side*(12 if side else 0)
            width = 7 if side else 9
            top = y-48*lift-5
            points = [(sx-width,top+8),(sx-2,top),(sx+width//2,top+11),
                      (sx+width//2,y-2),(sx,y+5),(sx-width//2,y-8)]
            pygame.draw.polygon(s,C(dark),points)
            pygame.draw.polygon(s,C(base),[(sx-width+2,top+9),(sx-2,top+3),
                                  (sx+width//2-2,top+12),(sx+2,y-3),(sx-width//2,y-9)])
            pygame.draw.polygon(s,C(glint),[(sx-2,top+3),(sx+width//2-2,top+12),(sx+2,y-3)])
            pygame.draw.line(s,C(bright),(sx-width//2,y-9),(sx+2,y-3),1)
        pygame.draw.line(s,C(bright),(x-19,y-4),(x+19,y-4),1)
    elif school == 'STORM':
        # A target triangle charges in three corners; each hit snaps one vertex.
        nodes = [(x-19,y-27),(x+19,y-27),(x,y-55)]
        points = nodes + [nodes[0]]
        pygame.draw.lines(s,C(dark),False,points,5)
        pygame.draw.lines(s,C(base),False,points,2)
        selected = nodes[round(swing*2)%3]
        if age >= 0:
            selected = (x,y-4)
        bolt = [(selected[0],selected[1]),(selected[0]-5,y-18),(x+4,y-25),
                (x-3,y-34),(x,y)]
        pygame.draw.lines(s,C(dark),False,bolt,5)
        pygame.draw.lines(s,C(bright),False,bolt,2)
        pygame.draw.circle(s,C(glint),(x,y-2),3)
        for nx,ny in nodes:
            pygame.draw.circle(s,C(bright),(nx,ny),3)
    elif school == 'WATER':
        # Three liquid lashes curl from a crest, with a long delayed tail.
        for j, side in enumerate((-1,0,1)):
            start=(x+side*25,y-47*lift-3)
            end=(x+side*2,y-2)
            bend=side*19+12
            pts=[]
            for n in range(13):
                u=n/12
                px=start[0]*(1-u)+end[0]*u + bend*sin(pi*u)
                py=start[1]*(1-u)+end[1]*u - 7*sin(2*pi*u)
                pts.append((round(px),round(py)))
            pygame.draw.lines(s,C(dark),False,pts,6)
            pygame.draw.lines(s,C(base),False,pts,4)
            pygame.draw.lines(s,C(glint),False,pts[2:-2],1)
            hx,hy=pts[-1]
            pygame.draw.ellipse(s,C(bright),(hx-4,hy-5,8,8))
        for j in (-1,1):
            pygame.draw.circle(s,C(glint),(x+j*18,y-20),2)
    elif school == 'WIND':
        # Three almost invisible razor cuts, split leaves, and plenty of air.
        for j, side in enumerate((-1,0,1)):
            start=(x+side*23,y-49*lift-2)
            end=(x+side*3,y-1)
            mid=(round((start[0]+end[0])*.5+side*8),round((start[1]+end[1])*.5))
            pygame.draw.lines(s,C(dark),False,[start,mid,end],3)
            pygame.draw.lines(s,C(bright),False,[start,mid,end],1)
            leafx, leafy = round(mid[0]+side*5),round(mid[1]-4)
            pygame.draw.polygon(s,C(base),[(leafx,leafy-5),(leafx+4,leafy),
                                           (leafx,leafy+4),(leafx-2,leafy)])
            pygame.draw.line(s,C(glint),(leafx-1,leafy+2),(leafx+2,leafy-3),1)
        pygame.draw.line(s,C(glint),(x-8,y-1),(x+8,y-1),1)
    elif school == 'EARTH':
        # Square stone stakes punch upward, leaving a blocky fracture pattern.
        for j, side in enumerate((-1,0,1)):
            sx=x+side*13
            rise=37*swing
            top=y-rise-5
            width=9 if side else 12
            block=[(sx-width,top+8),(sx-width+4,top),(sx+width,top+5),
                   (sx+width,y-3),(sx-2,y+3),(sx-width,y-2)]
            pygame.draw.polygon(s,C(dark),block)
            pygame.draw.polygon(s,C(base),[(sx-width+2,top+9),(sx-width+5,top+3),
                                    (sx+2,top+7),(sx+2,y-1),(sx-2,y+1)])
            pygame.draw.polygon(s,C(bright),[(sx-width+5,top+3),(sx+2,top+7),
                                    (sx+width-2,top+8),(sx+2,y-1)])
            pygame.draw.line(s,C(glint),(sx-2,top+8),(sx+2,y-2),1)
            pygame.draw.line(s,C(dark),(sx-width-3,y+3),(sx-width-9,y+7),2)
            pygame.draw.line(s,C(dark),(sx+width,y+2),(sx+width+7,y+6),2)
    elif school == 'LIGHT':
        # A narrow sword descends through a three-ring seal, point-first.
        side=(x-13 if swing<.34 else x+13 if swing<.68 else x)
        angle=(-.20 if swing<.34 else .20 if swing<.68 else 0)
        tip=(x,y-2+20*lift)
        shoulder=(round(side+angle*12),y-37*lift-6)
        hilt=(round(shoulder[0]-angle*8),shoulder[1]+8)
        pygame.draw.polygon(s,C(dark),[(shoulder[0]-5,shoulder[1]),tip,
                                       (shoulder[0]+5,shoulder[1])])
        pygame.draw.polygon(s,C(bright),[(shoulder[0]-2,shoulder[1]+2),tip,
                                         (shoulder[0]+1,shoulder[1]+2)])
        pygame.draw.line(s,C(glint),(shoulder[0]-4,shoulder[1]+5),
                         (shoulder[0]+5,shoulder[1]+5),2)
        pygame.draw.line(s,C(base),(hilt[0],hilt[1]),(hilt[0],hilt[1]+8),3)
        for rad in (10,17,24):
            pygame.draw.circle(s,C(base),(x,y-4),rad,1)
        pygame.draw.line(s,C(glint),(x-3,y-4),(x+3,y-4),1)
    else:  # DARK
        # Three torn-space eyes open, slash, then fold inward at the edges.
        width=8+round(5*windup)
        top=y-49*lift-2
        left=[(x-width,top),(x-width-4,y-34),(x-width+2,y-26),
              (x-width-5,y-15),(x-2,y-2)]
        right=[(x+width,top+4),(x+width+4,y-33),(x+width-3,y-25),
               (x+width+5,y-12),(x+2,y-2)]
        pygame.draw.polygon(s,C(dark),left+list(reversed(right)))
        pygame.draw.lines(s,C(base),False,left,2)
        pygame.draw.lines(s,C(base),False,right,2)
        pygame.draw.ellipse(s,C(bright),(x-6,y-12,12,8))
        pygame.draw.ellipse(s,C(glint),(x-2,y-10,4,4))
        for side in (-1,1):
            pygame.draw.line(s,C(base),(x+side*14,y-13),(x+side*5,y-5),2)
        pygame.draw.line(s,C(dark),(x-6,y+2),(x-12,y+7),2)
        pygame.draw.line(s,C(dark),(x+6,y+2),(x+12,y+7),2)


def _rake_03_contact(s, school, x, age, radius, tier, final):
    """Material-specific hit mark replaces the shared white star and dust."""
    if not -.08 <= age < .34:
        return
    dark, base, bright, glint = _RAKE_COLORS[school]
    k=_sat(1-age/.34) if age >= 0 else .45
    a=round(255*k)
    C=lambda c:(*c,a)
    y=188
    w=max(5,round(radius*.16*k))
    if school == 'FIRE':
        for i in range(5):
            px=x+round((i-2)*w*.58)
            pygame.draw.polygon(s,C(base),[(px-3,y+3),(px-2,y-5-i%2*3),
                                           (px,y-9-i%3*2),(px+2,y-3),(px+3,y+3)])
        pygame.draw.ellipse(s,C(bright),(x-4,y-3,8,6))
    elif school == 'ICE':
        for i in range(6):
            ang=i*tau/6
            tip=(round(x+cos(ang)*w),round(y+sin(ang)*w*.62))
            pygame.draw.line(s,C(base),(x,y),tip,2)
            pygame.draw.polygon(s,C(glint),[(x,y-3),(x+3,y),(x,y+3),(x-3,y)])
    elif school == 'STORM':
        for side in (-1,1):
            pts=[(x,y),(x+side*3,y-4),(x+side*1,y-7),(x+side*w,y-12),
                 (x+side*(w-2),y-17)]
            pygame.draw.lines(s,C(bright),False,pts,2)
            pygame.draw.line(s,C(glint),(x,y-1),(x-side*w,y+4),1)
        pygame.draw.circle(s,C(base),(x,y),3)
    elif school == 'WATER':
        pygame.draw.arc(s,C(base),(x-w,y-9,w*2,18),.1,pi-.1,3)
        pygame.draw.arc(s,C(glint),(x-w+3,y-7,w*2-6,14),.15,pi-.15,1)
        for side in (-1,1):
            pygame.draw.ellipse(s,C(bright),(x+side*(w-2),y-6,3,5))
        pygame.draw.ellipse(s,C(glint),(x-3,y-2,6,4))
    elif school == 'WIND':
        for side in (-1,1):
            pts=[(x-side*w,y+3),(x-side*3,y-3),(x+side*w,y-8)]
            pygame.draw.lines(s,C(bright),False,pts,1)
            pygame.draw.polygon(s,C(base),[(x+side*3,y-4),(x+side*7,y-8),
                                            (x+side*5,y),(x+side*2,y+2)])
        pygame.draw.line(s,C(glint),(x-3,y),(x+3,y),1)
    elif school == 'EARTH':
        pygame.draw.polygon(s,C(dark),[(x-4,y-2),(x-2,y-6),(x+3,y-4),
                                       (x+5,y+1),(x+1,y+4),(x-3,y+3)])
        for side in (-1,1):
            pygame.draw.line(s,C(bright),(x+side*3,y+2),(x+side*w,y+7),2)
            pygame.draw.line(s,C(base),(x+side*2,y-2),(x+side*w,y-8),2)
    elif school == 'LIGHT':
        pygame.draw.line(s,C(glint),(x,y-14),(x,y+7),3)
        pygame.draw.line(s,C(base),(x-w,y),(x+w,y),2)
        pygame.draw.polygon(s,C(glint),[(x,y-4),(x+4,y),(x,y+4),(x-4,y)])
    else:
        pygame.draw.ellipse(s,C(dark),(x-w,y-7,w*2,14),2)
        pygame.draw.ellipse(s,C(base),(x-w+3,y-5,w*2-6,10),1)
        pygame.draw.ellipse(s,C(glint),(x-3,y-2,6,4))
    # Keep the core visibly pinned to the exact authoritative impact center.
    if school not in ('FIRE','ICE','STORM','WATER','WIND','EARTH','LIGHT','DARK'):
        pygame.draw.circle(s,C(bright),(x,y),2)


def draw(s, school, variant, t, beats, offsets, color, paint, beast_hit=True):
    if variant == 7:
        _summon(s,school,t,beats[0],beast_hit)
        return
    lift, ease, skew, crest = _PATHS[school]
    b = beats[0]
    p = _sat(t/b)
    tail = _sat(1-(t-beats[-1])/.36)
    if not tail:
        return
    xs = [200+off for off in offsets]

    def mark(x, y, r, shape=0, angle=0):
        paint(s, school, x, y, r, t, shape, angle)

    def ribbon(points, width):
        _stroke(s, school, points, width, t)

    if variant == 0:  # Lance winds back, then breaks through its target.
        q = _sat((p-.17)/.83)**ease
        x = 70-14*sin(pi*p) + (xs[0]-70)*q + 95*(1-tail**3)
        y = 186+6*q-lift*.6*_bend(school,p)
        scale = (.23+.77*_sat(p*2.8))*tail
        for side in (-1, 1):
            ribbon([(x-114*scale*i/12, y+side*13*scale*sin(i*.42+t*21)*i/12)
                    for i in range(13)], 3*scale)
        ribbon([(x-90*scale*i/15,y+skew*.42*sin(pi*i/15)*scale) for i in range(16)],11*scale)
        mark(x-11*scale,y,23*scale,crest,.19*sin(11*t))
    elif variant == 1:  # Crescent describes an eccentric orbit on the return pass.
        def flight(age):
            if age < b:
                u = _sat(age/b)
                return 70+(xs[0]-70)*u**ease, 186+6*u-lift*_bend(school,u)
            if age < beats[1]:
                u = (age-b)/(beats[1]-b)
                return xs[0]+(xs[1]-xs[0])*u+(57+skew)*sin(pi*u), 192-lift*_bend(school,u)**2
            u = _sat((age-beats[1])/.36)
            return xs[1]+(70-xs[1])*u, 192-6*u-29*sin(pi*u)
        x,y = flight(t)
        ribbon([flight(t-i*.018) for i in range(13)],7*tail)
        a = t*13
        r = (17+22*_sat(t/.18))*tail
        ribbon([(x+r*cos(a+i*.19), y+r*(.6+lift/180)*sin(a+i*.19)) for i in range(-10,11)],10*tail)
        mark(x,y,18*tail,2,a)
    elif variant == 2:  # Eight unique material silhouettes for the triple strike.
        lead = {'FIRE':.19,'ICE':.27,'STORM':.12,'WATER':.25,
                'WIND':.10,'EARTH':.31,'LIGHT':.20,'DARK':.28}[school]
        for x,beat in zip(xs,beats):
            age=t-beat
            if -lead < age < .34:
                _rake_03(s,school,x,age,lead,tail)
    elif variant == 3:  # Celestial gate opens, column drops and breaks into rays.
        x = xs[0]
        w = 57*_sat(p*2.6)*tail
        for side in (-1,1):
            axis = [(x+w*cos(i*pi/20),55+side*13*sin(i*pi/20)) for i in range(21)]
            ribbon(axis,4*tail)
            mark(x+side*w,55,11*tail,1,t*6)
        tip = 55+137*_sat((p-.45)/.55)**(ease+1)
        width = (4+15*p+24*sin(pi*(1-tail)))*tail
        if tip > 56:
            ribbon([(x+skew*.66*_bend(school,i/22),55+(tip-55)*i/22)
                    for i in range(23)],width*1.26)
        for i in range(3):
            v = (t*3+i/3)%1
            mark(x+cos(v*tau)*width,54+(tip-54)*v,10*tail,0,pi*.5)
        for d in (-1,1):
            ribbon([(x+d*width*(1.3+.39*sin(i*.6+t*17)),55+(tip-55)*i/16)
                    for i in range(17)],5*tail)
        mark(x,tip,23*tail,3,pi*.5)
    elif variant == 4:  # High bounces; each facet points along the local tangent.
        def flight(age):
            start, sx, sy = 0., 70, 186
            for i, beat in enumerate(beats):
                if age <= beat:
                    u = _sat((age-start)/(beat-start))
                    return (sx+(xs[i]-sx)*u**ease+skew*.45*sin(pi*u),
                            sy+(192-sy)*u-lift*(.8,1.27,.95)[i]*_bend(school,u))
                start, sx, sy = beat, xs[i], 192
            u = _sat((age-start)/.36)
            return sx+47*u, 192-32*sin(pi*u)
        x,y = flight(t)
        px,py = flight(t-.012)
        ribbon([flight(t-i*.014) for i in range(18)],6*tail)
        for i in (3,2,1):
            mark(*flight(t-i*.04), (12-2*i)*tail,1,t*9+i)
        mark(x,y,19*tail,0,atan2(y-py,x-px))
    elif variant == 5:  # Lob a seed, sprout a whorl of petals, then scatter it.
        x = 70+(xs[0]-70)*p**ease
        y = 186+6*p-(lift+20)*_bend(school,p)
        bloom = _sat((t-b)/(beats[1]-b))
        x += (xs[1]-xs[0])*bloom
        if t >= b:
            for i in range(8):
                a = -pi*(i+.5)/8
                grow = (1-(1-bloom)**2)*.72+.28*bloom**5
                r = (13+64*grow+42*(1-tail))*(.76+.24*(i%2))
                dx,dy = r*cos(a),r*sin(a)*(1+lift*.005)
                ribbon([(x+dx*j/12+skew*.7*_bend(school,j/12),y+dy*j/12) for j in range(13)],
                       (3+6*bloom)*tail)
                mark(x+dx,y+dy,(4+9*bloom)*tail,0,a)
        mark(x,y,(11+17*bloom)*tail,1,t*5)
    elif variant == 6:  # Helical cutting ridges ride the point through all four hits.
        x = 70+(xs[0]-70)*p**ease
        phase = p
        for i in range(1,len(beats)):
            u = _sat((t-beats[i-1])/(beats[i]-beats[i-1]))
            x += (xs[i]-xs[i-1])*u**ease
            if u > 0:
                phase = u
        x += 58*(1-tail**2)
        y = 186+6*p-lift*.33*_bend(school,phase)
        size = tail*(.2+.8*_sat(p*1.9))
        ribbon([(x-4*i*size,y+skew*.25*sin(i*pi/18)) for i in range(19)],14*size)
        for side in (-1,1):
            ribbon([(x-i*3*size, y+side*i*.86*size*sin(i*.59+t*27))
                    for i in range(25)],8*size)
        for i in (4,3,2,1):
            mark(x-i*15*size,y,(3+i*4)*size,2,23*t-i)
        mark(x,y,9*size,0)
    else:  # Opposing diagonal arcs linger just long enough to form an X.
        for i,(x,beat) in enumerate(zip(xs,beats)):
            age = t-beat
            if not -.5 < age < .41:
                continue
            d = 1 if i else -1
            progress = _sat(1+age/min(.39,beat))**(ease+1)
            head = 1.22*progress + .32*_sat(age/.09)
            end = 1.22*_sat((age-.09)/.32)**2
            def path(u):
                bend = _bend(school,_sat(u/1.22))
                return x+d*((u-1.22)*88+skew*bend),192+(u-1.22)*51-lift*.7*bend
            track = [path(end+(head-end)*j/24) for j in range(25)]
            width = (3+13*progress)*_sat(1-age/.41)
            ribbon([(u-16*d,v+5) for u,v in track],width*.24)
            ribbon(track,width)
            mark(*path(head),(9+10*progress)*_sat(1-age/.28),0,1.02 if i else 2.12)
