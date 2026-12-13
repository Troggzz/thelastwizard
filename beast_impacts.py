"""Ground reactions for confirmed familiar strikes. Positive X is the attack direction."""
from math import sin, cos, pi
import pygame

# Outlines, shaded faces, lit edges. The school colour fills the middle plane.
PIGMENTS = {
    'FIRE': ((69,15,40),(207,42,28),(255,231,103)),
    'ICE': ((21,32,90),(39,113,207),(217,253,255)),
    'STORM': ((55,25,60),(233,127,22),(255,247,162)),
    'WATER': ((12,44,99),(14,100,190),(153,255,239)),
    'WIND': ((11,62,72),(17,144,133),(213,255,174)),
    'EARTH': ((41,23,39),(125,65,47),(255,202,108)),
    'LIGHT': ((90,46,39),(213,117,40),(255,250,173)),
    'DARK': ((15,10,36),(74,22,135),(246,161,255)),
}


def beast_contact(s,x,age,radius,color,school):
    if not 0 <= age < .44:
        return
    t = age/.44
    spread = 1-(1-min(1,age/.23))**3
    live = 1-max(0,(t-.23)/.77)**1.35
    alpha = round(255*live)
    dark, shade, edge = ((*c,alpha) for c in PIGMENTS[school])
    body = (255,194,48,alpha) if school=='STORM' else (*color[:3],alpha)
    y = 203

    def poly(c,*pts):
        pygame.draw.polygon(s,c,[(round(a),round(b)) for a,b in pts])

    def line(c,pts,width=1):
        pygame.draw.lines(s,c,False,pts,max(1,round(width*live)))

    def fork(pts,width=4):
        line(dark,pts,width+2)
        line(shade,pts,width)
        line(edge,pts,1)

    def splinter(a,b,r):
        dx,dy=b[0]-a[0],b[1]-a[1]
        k=r*live/max(1,(dx*dx+dy*dy)**.5)
        cx,cy=a[0]+dx*.38,a[1]+dy*.38
        left,right=(cx+dy*k,cy-dx*k),(cx-dy*k,cy+dx*k)
        poly(shade,a,left,b,right)
        poly(body,a,left,b)
        line(edge,[left,b])

    # A moving fracture reaches deeper in the direction of travel. The heel of
    # the hit stays low, leaving the silhouette and the struck enemy readable.
    for d in (-1,1):
        length = radius*(1 if d>0 else .68)
        w = length*(.63+.37*spread)
        pts = [(x,y),(x+d*w*.21,y-3),(x+d*w*.34,y+2),
               (x+d*w*.57,y-2),(x+d*w*.67,y+1),(x+d*w,y-1)]
        if school in ('FIRE','ICE','STORM','EARTH','LIGHT','DARK'):
            fork(pts,5 if school=='EARTH' else 3)
            for i in (2,4):
                a,b=pts[i]
                line(dark,[(a,b),(a+d*3,b+5),(a+d*14,b+8)],3)
                line(body,[(a,b),(a+d*3,b+5),(a+d*14,b+8)])
        # A short travelling lip, with a separate small chip at its leading end.
        if age < .19:
            z = 1-age/.19
            a = x+d*w
            poly(shade,(x,y),(a-d*12,y-8*z),(a+d*12*z,y-2),(a-d*7,y+1))
            poly(edge,(a-d*24,y-3),(a-d*11,y-7*z),(a+d*10*z,y-2))
        lift=(.7+.3*sin(min(1,t*3)*pi))*live*(1 if d>0 else .79)
        if school=='FIRE':
            for j in range(4):
                a = x+d*w*(.35+.2*j)
                h = (30,58,42,26)[j]*lift
                curl = d*(8+7*sin(37*age+j*3))
                for k,c in ((1.12,dark),(1,shade),(.76,body),(.42,edge)):
                    r=10*k*live
                    v=y-h*k
                    poly(c,(a-r*d,y),(a-r*d,y-h*k*.34),(a+curl*.25,v+h*k*.25),
                         (a+curl,v),(a+curl*.6+r*d*.33,v+h*k*.55),
                         (a+r*d*1.5,v+h*k*.35),(a+r*d,y-4),(a+r*d*.62,y))
        elif school=='ICE':
            for j in range(4):
                a=x+d*w*(.27+.2*j)
                h=(22,52,36,25)[j]*lift
                tip=(a+d*(9+4*j)*live,y-h)
                poly(dark,(a-9,y),(a-6,y-10*live),tip,(a+8,y-9*live),(a+11,y))
                splinter((a,y+1),tip,8 if j==1 else 6)
                if t<.49:
                    line(edge,[(a-4,y-4),(a+d*5,y-h*.33),(a+2,y-h*.45)])
        elif school=='STORM':
            phase=int(age*32)
            for j in range(2):
                a=x+d*w*(.32+j*.36)
                r=lift*(1 if j else .67)
                jitter=sin(phase*37+d+j)*6
                bolt=[(a,y),(a+d*14,y-13*r),(a+d*5,y-15*r),
                      (a+d*(22+jitter),y-34*r),(a+d*14,y-31*r),(a+d*27,y-56*r)]
                fork(bolt,5 if j else 3)
                b,c=bolt[3]
                fork([(b,c),(b+d*12,c-3*r),(b+d*10,c-9*r),(b+d*24,c-15*r)],2)
                b,c=bolt[1]
                line(body,[(b,c),(b+d*11,c-5*r),(b+d*20,c+2*r)],2)
        elif school=='WATER':
            for j in (0,1):
                r=w*(1 if not j else .68)
                h=(46 if not j else 30)*lift
                a=x+d*r
                crest=(a+d*9,y-h)
                poly(dark,(x,y),(x+d*r*.56,y-h*.22),(a-d*11,y-h*.91),crest,
                     (a+d*14,y-h*.79),(a+d*3,y-h*.68),(a+d*13,y-3),(a,y+2))
                poly(shade,(x,y),(x+d*r*.66,y-h*.24),(a-d*8,y-h*.89),crest,
                     (a+d*6,y-h*.76),(a,y-h*.55),(a+d*11,y-3),(a,y))
                poly(body,(x+d*r*.38,y),(a-d*13,y-h*.4),(a-d*5,y-h*.91),crest,
                     (a,y-h*.73),(a-d*4,y-h*.28),(a+d*4,y-5))
                line(edge,[(a-d*16,y-h*.46),(a-d*11,y-h*.78),(a-d*6,y-h*.96),
                           crest,(a+d*13,y-h*.83),(a+d*7,y-h*.78)],3)
                line(edge,[(x+d*6,y),(a-d*9,y-5),(a+d*5,y-4)],2)
        elif school=='WIND':
            for j in range(3):
                # The free end of each curl folds back toward the impact.
                pts=[]
                for i in range(18):
                    a=i*.19+t*.95
                    r=(1-.022*i)*w*(1-j*.14)
                    pts.append((x+d*(.56*w-r*.64*cos(a)),y-(9+j*15)*live-17*lift*sin(a)))
                line(dark,pts,6-j)
                line(body,pts[2:],4-j)
                line(edge,pts[4:14])
                splinter(pts[-3],(pts[-1][0]-d*14,pts[-1][1]-6),4)
        elif school=='EARTH':
            for j in range(3):
                a=x+d*w*(.38+.27*j)
                v=y-lift*(24,41,18)[j]
                b=a+d*(8+j*2)*live
                poly(dark,(a-11,y),(b-11,v+3),(b+6,v-4),(b+12,v+5),(a+9,y))
                poly(shade,(a-8,y),(b-9,v+6),(b+4,v+2),(a+4,y-6))
                poly(body,(b-10,v+4),(b+5,v-3),(b+9,v+4),(b-3,v+9))
                line(edge,[(b-10,v+4),(b+5,v-3),(b+8,v+1)],2)
                line(dark,[(a-5,y-3),(b+1,v+12),(b-4,v+7)],2)
        elif school=='LIGHT':
            for j in range(2):
                h=(36+24*j)*lift
                a=x+d*w*(.42+.31*j)
                branch=[(x+d*6,y),(a-d*9,y-h*.22),(a-d*3,y-h*.50),
                        (a+d*11,y-h*.62),(a+d*15,y-h)]
                fork(branch,5-j)
                for i in (1,2,3):
                    b,c=branch[i]
                    u,v=b+d*(12 if i==1 else -11),c-(8+2*i)*lift
                    fork([(b,c),(u,v),(u+d*2,v-6*lift)],2)
                    splinter((u,v),(u+5*d,v-11*lift),4)
                a,b=branch[-1]
                poly(edge,(a-5,b),(a-1,b-2),(a,b-9),(a+1,b-2),(a+5,b),(a,b+7))
        else:
            for j in range(3):
                a=x+d*length*(.46+j*.27)*(1-.59*spread)
                v=y-(57-14*j)*lift
                b=a+d*15*cos(j+t*4)
                poly(dark,(x+d*6,y),(a-d*11,v+22),(b,v),(a+d*9,v+13),(a+d*13,y-7))
                poly(shade,(x+d*9,y),(a,v+24),(b,v),(a+d*7,v+15),(a+d*6,y-9))
                line(body,[(b,v),(a-d*8,v+19),(x+d*12,y-3)],2)
                splinter((a,v+18),(b+d*6,v+7),3)
        # Advected debris starts above the ground on the very first frozen frame.
        for j in range(10):
            q=min(1,t*(1+j%4*.13))
            if q==1:
                continue
            dist=length*(.19+(j*7%11)*.061+q*(.46+j%3*.17))
            a=x+d*dist
            if school in ('WIND','DARK'):
                a=x+d*length*(.33+j*.084)*(1-q*.96)
            h=(22+j*31%56)*(1 if d>0 else .78)
            v=y-(1-q)*(7+j*17%31)-4*q*(1-q)*h
            r=(2+j%4)*(1-q*.72)
            rot=j+age*(12+j)
            if school=='WATER':
                pygame.draw.circle(s,body,(round(a),round(v)),max(1,round(r*.8)))
                line(edge,[(a-1,v),(a+d*2,v-r)],2)
            elif school=='EARTH':
                poly(dark,(a-r,v-r),(a+r,v-r*1.2),(a+r*1.4,v+r),(a-r,v+r*.6))
                poly(body,(a-r,v-r),(a+r,v-r*1.2),(a+r*.3,v),(a-r,v+r*.2))
            else:
                splinter((a-r*cos(rot),v+r*sin(rot)),(a+r*cos(rot),v-r*sin(rot)),r*.65)

