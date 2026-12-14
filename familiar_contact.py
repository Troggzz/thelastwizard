"""Near-side impacts. Coordinates here follow the struck actor, including lift."""
from math import cos, sin, tau
import pygame


# Ink, hot edge, core. Keep a single value peak at the point of contact.
PALETTE = {
    'FIRE': ((163,24,20),(255,93,18),(255,237,101)),
    'ICE': ((31,99,201),(88,201,255),(209,255,255)),
    'STORM': ((154,55,14),(255,177,15),(255,255,170)),
    'WATER': ((15,66,161),(30,175,241),(149,255,255)),
    'WIND': ((12,104,105),(58,221,171),(202,255,189)),
    'EARTH': ((73,33,28),(219,101,27),(255,213,106)),
    'LIGHT': ((160,77,25),(255,186,43),(255,255,194)),
    'DARK': ((32,9,52),(158,52,240),(255,154,246)),
}


def shard(s, base, end, width, colors):
    x,y = base
    dx,dy = end[0]-x,end[1]-y
    length = max(1,(dx*dx+dy*dy)**.5)
    u,v = -dy*width/length, dx*width/length
    mid = x+dx*.32,y+dy*.32
    for ink,k in zip(colors,(1.,.64,.26)):
        pygame.draw.polygon(s,ink,[base,(mid[0]+u*k,mid[1]+v*k),end,
                                  (mid[0]-u*k,mid[1]-v*k)])


def strike(s, school, x, y, direction, t, seed):
    colors = PALETTE[school]
    ink,hot,core = colors
    k = 1-t
    d = direction
    if school == 'STORM':
        # Three talons leave through the target's near shoulder.
        for j in (-1,0,1):
            xx = x+j*9
            shard(s,(xx-d*23*k,y-36*k),(xx+d*19,y+19),4*k,colors)
        bolt = [(x,y),(x+13*d,y-21),(x+10*d,y-18),(x+23*d,y-26),
                (x+18*d,y-20),(x+(33+int(6*sin(t*27)))*d,y-43*k)]
        for width,c in ((3,hot),(1,core)):
            pygame.draw.lines(s,c,False,bolt,width)
    elif school == 'EARTH':
        # Horizontal horn, sheared stone splinters and a broken ground seam.
        shard(s,(x-39*d*k,y+11),(x+51*d*k,y-12),8*k,colors)
        for i in range(6):
            a = i*.39-.30
            xx = x+d*(12+38*t)*(cos(a)+.44)
            yy = y-(16+38*t)*sin(a)+27*t*t
            w = (3+i%3)*k
            pygame.draw.polygon(s,ink,[(xx-w*2,yy),(xx,yy-w),(xx+w*2,yy-w),(xx+w,yy+w)])
            pygame.draw.line(s,core,(xx-2*w,yy),(xx,yy-w),2)
    elif school == 'FIRE':
        for j in (-1,0,1):
            xx = x+j*(8+9*t)
            yy = y+13-28*t
            h = (28+12*(j==0))*k
            dx = 4*sin(j*9+t*9)
            for col,r in zip(colors,(1.,.72,.39)):
                w=9*r*k
                pygame.draw.polygon(s,col,[(xx,yy),(xx-w,yy-h*.41),(xx+dx,yy-h*.56),
                    (xx+dx+j*9,yy-h*r),(xx+w,yy-h*.38),(xx+w*.8,yy-h*.17)])
    elif school == 'ICE':
        for j in (-1,1):
            shard(s,(x+j*22,y+15),(x+j*(7-15*k),y-20-6*j),8*k,colors)
            shard(s,(x+j*13,y+18),(x+j*18,y-7),5*k,colors)
        pygame.draw.lines(s,core,False,[(x-7,y-15),(x+2,y-4),(x-3,y),(x+5,y+8)],2)
    elif school == 'LIGHT':
        for dx,dy in ((0,36),(27,0),(10,12),(-10,12)):
            shard(s,(x-dx*k,y-dy*k),(x+dx*k,y+dy*k),4*k,colors)
    elif school == 'DARK':
        for j in range(5):
            a = j*tau/5 + seed + 4*t
            xx,yy = x+cos(a)*28*k,y+sin(a)*25*k
            shard(s,(xx,yy),(x+11*d,y-8),3*k,(ink,hot,ink))
            pygame.draw.line(s,core,(xx,yy),(xx+d*5,yy-2))
    elif school == 'WATER':
        for i in range(11):
            z = (i*1.683+seed)%1
            distance = (13+28*t)*(1+z*.32)
            xx=x+d*(distance*cos(z*2.3)-6)
            yy=y+13-distance*sin(z*2.3)+16*t*t
            if i%3 == 0:
                shard(s,(x-9*d,y+13),(xx,yy-5),5*k,colors)
            pygame.draw.circle(s,(core if i%3 else hot),(round(xx),round(yy)),round((1+z*3)*k))
    else:
        # Different sections of the same rising column sweep each victim.
        for j in range(2):
            a = seed+j*2.3+9*t
            points=[(x+29*cos(a+i*.14),y+17-i*.95-j*10-8*t) for i in range(22)]
            pygame.draw.lines(s,hot,False,points,3)
            pygame.draw.lines(s,core,False,points[5:],1)
            shard(s,points[1],points[6],3*k,colors)


def draw(game, surface, targets):
    if not targets:
        return
    layer = pygame.Surface((108,98),pygame.SRCALPHA)
    for enemy in targets:
        age = game.presentation.elapsed-enemy.recoil[0]
        if age >= .235 or not enemy.summon_contact:
            continue
        school, facing = enemy.summon_contact
        dx, lift, stretch, _ = game.presentation.recoil_transform(enemy)
        x = round(enemy.x+enemy.w*.5-game.camera_x+dx)
        y = round(enemy.y+enemy.h-lift-16*stretch)
        layer.fill((0,0,0,0))
        # Keep the centre clear. Only a short, low accent follows each target,
        # especially when four sprites are flung through the same column.
        strike(layer,school,54,50,facing,age/.235,enemy.patrol_origin*.153)
        accent = pygame.transform.scale(layer,(68,56))
        accent.set_alpha(round((164 if len(targets)>1 else 192)*(1-age/.235)**1.35))
        surface.blit(accent,(x-34,y-22))
