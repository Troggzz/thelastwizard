from math import cos, sin, pi
import pygame as pg


def flecks(x,d,t,w,slot,reduced):
    """Ballistic chips with deterministic launch angles. No gameplay RNG."""
    for j in range((9+4*w) if reduced else (19+8*w)):
        seed = j*71+slot*29
        life = .26+.038*(seed%12)
        if t >= life:
            continue
        vx = d*((seed*31)%305-117)*(1+.2*w)
        vy = -65-(seed*17)%190
        age = t+.04+.012*(j%5)
        px, py = x+vx*age, 192+vy*age+309*age**2
        if py < 200:
            yield px,py,j,1-t/life


def polar(x,y,a,r):
    return x+r*cos(a),y+r*sin(a)


def sweep(s,colors,points,width):
    """Nested ribbons taper at both ends, with highlights on one edge."""
    normals = []
    for i, (x,y) in enumerate(points):
        a,b = points[max(0,i-1)],points[min(len(points)-1,i+1)]
        dx,dy = b[0]-a[0],b[1]-a[1]
        f = width*max(0.,sin(pi*i/(len(points)-1)))**.78/max(.001,(dx*dx+dy*dy)**.5)
        normals.append((-dy*f,dx*f))
    for color,lo,hi in zip(colors,(-1,-.55,.25,.60),(1,.96,.91,.83)):
        left = [(x+dx*lo,y+dy*lo) for (x,y),(dx,dy) in zip(points,normals)]
        right = [(x+dx*hi,y+dy*hi) for (x,y),(dx,dy) in zip(points,normals)]
        pg.draw.polygon(s,color,left+right[::-1])
