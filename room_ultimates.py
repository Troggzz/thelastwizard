"""Nine large elemental finishers, timed by the room's actual damage markers."""
from math import atan2, cos, pi, sin, tau
import river_dragon
import pygame
from room_ultimates_material import stream, bend


def _unit(x):
    return max(0., min(1., x))


def _ease(x):
    return 1-(1-_unit(x))**3


def _ray(x,y,a,r):
    return x+r*cos(a), y+r*sin(a)


class _Art:
    def __init__(self,s,school,variant,t,beats,offsets,color,paint):
        self.s, self.school, self.variant = s, school, variant
        self.t, self.beats, self.offsets, self.paint = t, beats, offsets, paint
        self.ink = (19,17,41)
        self.dark = tuple(round(v*.39+13) for v in color[:3])
        self.c = tuple(color[:3])
        self.light = tuple(round(v*.43+145) for v in self.c)
        self.white = (255,251,223)

    def poly(self, col, *pts):
        pygame.draw.polygon(self.s,col,pts)

    def line(self, col, w, *pts):
        pygame.draw.lines(self.s,col,False,pts,max(1,round(w)))

    def gem(self,x,y,r,a=0):
        if r>=1:
            self.paint(self.s,self.school,x,y,r,self.t,self.variant,a)

    def disc(self,col,x,y,r,w=0):
        pygame.draw.circle(self.s,col,(round(x),round(y)),max(1,round(r)),w)

    def hammer(self):
        age = self.t-self.beats[0]
        p = _unit(1+age/.32)**3
        x = 200+self.offsets[0]+bend(self.school,p)
        y = 123-24*_ease(self.t/.46)+93*p-21*_ease((age-.05)/.38)
        for d in (-1,1):
            flare = 5*sin(self.t*6+d)
            stream(self,(x+d*39,y-15),(x+d*(87+flare),y-74+flare),15,d)
            stream(self,(x+d*40,y-10),(x+d*88,y-26+flare),9,d)
            if -.22 < age < .21:
                stream(self,(x+d*31,y-104),(x+d*33,y-28),9*(1-_ease(age/.21)),d)
        self.line(self.ink,14,(x,y-25),(x,y-79))
        self.line(self.c,7,(x,y-25),(x,y-79))
        for h in range(39,81,9):
            self.line(self.light,2,(x-5,y-h),(x+5,y-h-4))
        self.poly(self.ink,(x-46,y),(x-47,y-38),(x-32,y-46),(x+32,y-46),(x+47,y-38),(x+46,y))
        for d in (-1,1):
            self.poly(self.dark,(x,y-40),(x+42*d,y-35),(x+40*d,y-6),(x,y-5))
            self.line(self.c,4,(x+28*d,y-40),(x+23*d,y-28),(x+26*d,y-6))
            self.line(self.light,2,(x+39*d,y-33),(x+38*d,y-7),(x,y-4))
            self.poly(self.c,(x+33*d,y-46),(x+51*d,y-42),(x+51*d,y-1),(x+35*d,y-3))
            self.poly(self.light,(x+35*d,y-44),(x+49*d,y-40),(x+39*d,y-34))
            self.line(self.ink,3,(x+44*d,y-34),(x+44*d,y-8))
            self.line(self.light,2,(x+48*d,y-34),(x+48*d,y-8))
        self.disc(self.ink,x,y-29,25)
        self.disc(self.light,x,y-29,23,2)
        self.disc(self.c,x,y-29,19,2)
        self.gem(x,y-29,11+7*_ease(self.t/self.beats[0]),pi/2)
        self.line(self.white,3,(x-49,y-3),(x+49,y-3))

    def dragons(self):
        for i,(beat,offset) in enumerate(zip(self.beats,self.offsets)):
            d = 1 if i==0 else -1
            # Grow fins, icicles or stone plates from the breach, behind the head.
            rise = _ease((self.t-.12*i)/(.6*beat))*(1-_ease((self.t-beat-.08)/.52))
            x = 200+offset-69*d
            for side in (-1,1):
                stream(self,(x,199),(x+38*rise*side,199-44*rise),9*rise,side)
            river_dragon.draw(self.s, self.school, self.t, (beat,), 200+offset,
                              direction=d, scale=.87, delay=.12*i)

    def blades(self):
        for i,b in enumerate(self.beats):
            age = self.t-b
            for j in (-1,1,0):
                u=_unit(1+age/.28)**2
                x=200+self.offsets[i]+j*(12-3*u)+(i-2)*11*(1-u)+bend(self.school,u,(-1)**i)*.5
                y=123+69*u-20*abs(j)+(5*sin(i+self.t*7)-22*_unit(1-abs(age+.23)/.19))*(1-u)
                h=72-39*abs(j)
                k=(i-2)*5+9*j
                if age>.13:
                    h*=1-_ease((age-.13)/.48)
                if h<2: continue
                w=10 if j==0 else 5
                a,v=x+k,y-h
                if -.18<age<0 and j==0:
                    self.line((*self.c,120),w,(a,v),(a-k*.45,v-62*u))
                if j:
                    self.poly(self.dark,(x,y),(a-w,v),(a+w,v))
                    self.line(self.light,1,(x,y),(a,v))
                    continue
                stream(self,(a,v),(x,y),w*.93,i)
                # Retain a tapered steel spine through all eight enchantments.
                self.poly(self.ink,(a-5,v),(a+5,v),(x+.2*k+3,y-.2*h),(x,y),(x+.2*k-3,y-.2*h))
                self.poly(self.light,(a-3,v),(a+3,v),(x+.2*k+1,y-.2*h),(x,y))
                self.line(self.c,1,(a,v),(x,y))
                self.line(self.ink,7,(a,v),(a,v-17))
                self.line(self.c,3,(a,v),(a,v-17))
                guard=((a-w-5,v-6),(a,v),(a+w+5,v-6))
                self.line(self.ink,6,*guard)
                self.line(self.light,3,*guard)
                if j==0:
                    self.disc(self.ink,a,v,10)
                    self.gem(a,v,8,pi/2)

    def tree(self):
        first,last = self.beats
        q = _ease(self.t/first)
        bloom = _ease((self.t-first+.09)/(last-first))
        x=200+self.offsets[0]
        reach = {'EARTH':.92,'ICE':.83,'WIND':1.2,'LIGHT':1.05,'DARK':1.13}.get(self.school,1.)
        for d in (-1,1):
            for j in range(3):
                w = (52+j*15)*q
                self.poly(self.dark,(x,193),(x+d*12,160),(x+d*w*.53,185-j*6),(x+d*w,194))
                self.line(self.c,2,(x+d*4,179),(x+d*w*.53,185-j*6),(x+d*w,194))
        trunk=[(x,193),(x-6,193-38*q),(x+5,193-62*q)]
        for j,(a,b) in enumerate(zip(trunk,trunk[1:])):
            self.line(self.ink,24-j*6,a,b)
            self.line(self.dark,20-j*6,a,b)
            self.line(self.c,2,a,b)
        for i in range(7):
            dx=(i-3)*25*q*reach
            top=193-q*(139-abs(i-3)*12)+4*sin(self.t*5+i)
            if self.school == 'WIND':
                dx += q*26*sin(4*self.t)
            if self.school in ('DARK','WATER'):
                top += q*(28*sin(i*2+self.t*3)+21)
            top += (i%2)*9*q
            stream(self,trunk[2],(x+dx,top),(5+2*bloom)*q,i)
            self.disc(self.dark,x+dx,top,(8+5*bloom)*q)
            self.gem(x+dx,top,(7+6*bloom)*q,dx*.02-pi/2)
            if first<self.t<=last:
                p=_unit((self.t-first)/(last-first))**2
                tx=200+self.offsets[1]
                self.line(self.light,1,(x+dx,top),(x+dx+(tx-x-dx)*p,top+(192-top)*p))
        for b,dx in zip(self.beats,self.offsets):
            age=self.t-b
            if -.26<=age<.25:
                self.gem(200+dx,113+79*_unit(1+age/.26),19*(1-_ease(age/.25)),pi/2)

    def eclipse(self):
        age=self.t-self.beats[0]
        x=200+self.offsets[0]
        r=12+30*_ease(self.t/self.beats[0])
        for i in range(8):
            a=i*tau/8+self.t*.7
            stream(self,_ray(x,79,a,r*.77),_ray(x,79,a+.35,r*(1.62+.21*sin(i+self.t*7))),r*.19,i)
        self.disc(self.light,x,79,r+2)
        self.disc(self.ink,x+17*(1-_unit(1+age/.75)),79,r-2)
        self.disc(self.c,x,79,r+12,1)
        self.gem(x,79,12,pi/2)
        if -.25<=age<.55:
            p=_unit(1+age/.25)**2
            w=(5+29*p)*(1-_ease(age/.55))
            y=79+113*p
            tip = x+bend(self.school,p)*p,y
            stream(self,(x,79),tip,w*.79)
            self.gem(*tip,w*.64,pi/2)

    def stars(self):
        for i,b in enumerate(self.beats):
            age=self.t-b
            d=(-1)**i
            u=_unit(1+age/.5)**2
            x=200+self.offsets[i]+d*54*(1-u)+bend(self.school,u,d)
            y=54+138*u
            r=(10+7*u)*(1-_ease(age/.52))
            if r<1: continue
            past=max(0,u-.71)
            origin=(200+self.offsets[i]+d*54*(1-past)+bend(self.school,past,d),54+138*past)
            stream(self,origin,(x,y),r*.94,i)
            for j in range(5):
                a=tau*j/5+self.t*4
                self.poly(self.light,_ray(x,y,a-.8,r*.64),_ray(x,y,a,r*1.55),_ray(x,y,a+.8,r*.64))
            self.gem(x,y,r,atan2(138,-77*d))

    def jaws(self):
        idx = min(range(len(self.beats)),key=lambda i: abs(self.t-self.beats[i]))
        age = self.t-self.beats[idx]
        bite = _unit(1+age/.225)**3 if age<0 else 1-_ease((age-.07)/.21)
        u = _unit((self.t-self.beats[0])/(self.beats[1]-self.beats[0]))
        x=200+self.offsets[0]+(self.offsets[1]-self.offsets[0])*u*u*(3-2*u)
        x+=bend(self.school,bite)*.42
        for d in (-1,1):
            def side(*pts):
                return [(x+d*u,v) for u,v in pts]
            y=63+90*bite
            self.poly(self.ink,*side((0,y-42),(52,y-32),(88,y-51),(72,y-13),(80,y+12),(0,y)))
            self.poly(self.dark,*side((0,y-38),(47,y-28),(80,y-44),(66,y-13),(74,y+6),(0,y-5)))
            self.poly(self.c,*side((9,y-15),(63,y-26),(37,y-9)))
            self.disc(self.white,x+34*d,y-16,4)
            stream(self,(x+66*d,y-16),(x+75*d,198),11,d)
            self.line(self.dark,7,*side((75,198),(72,204),(0,205)))
            for j in range(4):
                u=8+17*j
                h=(39,27,23,34)[j]
                if j in (0,3):
                    stream(self,(x+d*u,y-2),(x+d*u,y+h),7,j)
                else:
                    self.poly(self.c,*side((u-8,y),(u+7,y),(u,y+h)))
                    self.poly(self.light,*side((u-8,y),(u,y),(u,y+h)))
                self.poly(self.light,*side((u,203),(u+14,203),(u+8,182+j%2*8)))
        self.gem(x,y-16,14,pi/2)
        if bite>.83:
            self.gem(x,192,16*bite,pi/2)

    def cathedral(self):
        for i,b in enumerate(self.beats):
            age=self.t-b
            x=200+self.offsets[i]
            y=192-(118+35*(i==2))*_ease(self.t/(b*.75))
            for d in (-1,1):
                a=x+21*d
                self.poly(self.ink,(a-7,194),(a-5,y+27),(a,y),(a+6,y+27),(a+8,194))
                self.line(self.c,3,(a,192),(a,y+29))
                stream(self,(a,y+29),(x,y-12),7,d)
                self.line(self.light,1,(a+d*4,192),(a+d*4,y+27),(x,y))
                self.line(self.dark,3,(a-d*6,192),(a-d*6,y+38),(x,y+16))
                self.line(self.light,2,(a-7,y+33),(a+7,y+33))
            self.disc(self.dark,x,y+32,14)
            self.disc(self.c,x,y+32,14,1)
            self.gem(x,y+32,11,self.t*2)
            if -.24<age<.43:
                v=y+45+(147-y)*_unit(1+age/.24)**2
                w=18*(1-_ease(age/.43))
                drift=bend(self.school,_unit(1+age/.24),(-1)**i)
                stream(self,(x,y+44),(x+drift,v),w*.65,i)

    def end(self):
        age=self.t-self.beats[-1]
        fall=_unit(1+age/.35)**3
        cx=200+self.offsets[-1]+bend(self.school,fall)*fall
        y=72+120*fall
        r=15+28*_ease(self.t/self.beats[-1])
        for i in range(8):
            a=tau*i/8+self.t*2
            stream(self,_ray(cx,y,a,r*.91),_ray(cx,y,a+.51,r*1.72),r*.2,i)
        self.disc(self.ink,cx,y,r)
        self.disc(self.c,cx,y,r,3)
        self.gem(cx,y,r*.7,self.t*4)
        for i,b in enumerate(self.beats[:-1]):
            a=self.t-b
            if not -.33<a<.26: continue
            x=200+self.offsets[i]
            p=_unit(1+a/.33)**2
            tip=(cx+(x-cx)*p+bend(self.school,p,(-1)**i)*p,72+120*p)
            stream(self,(cx,72),tip,13*(1-_ease(a/.26)),i)
            self.gem(*tip,13,pi/2)


_MOVES = (_Art.hammer,_Art.dragons,_Art.blades,_Art.tree,_Art.eclipse,_Art.stars,
          _Art.jaws,_Art.cathedral,_Art.end)


def draw(s, school, variant, t, beats, offsets, color, paint):
    _MOVES[variant-18](_Art(s,school,variant,t,beats,offsets,color,paint))
