"""Fire choreography. All positions here are visual, in world pixels."""
from math import sin, cos, pi, tau, atan2, degrees
from presentation import FireNumber
import pygame as pg
import room_book
import fire_art
import spell_fx


def active(key):
    return key in PROFILES or key in spell_fx.BY_KEY


# Path, number of filaments, crest height, relative weight.
PROFILES = {
 'FIRE_01':('dart',1,22,0), 'FIRE_02':('hook',2,44,0), 'FIRE_03':('talon',3,55,0),
 'FIRE_04':('vent',1,68,0), 'FIRE_05':('shell',3,50,0), 'FIRE_06':('rift',2,33,0),
 'FIRE_07':('skip',1,28,0), 'FIRE_08':('wing',2,70,2), 'FIRE_09':('coil',1,74,1),
 'FIRE_10':('coil',2,94,1), 'FIRE_11':('cage',4,68,1), 'FIRE_12':('skip',2,47,1),
 'FIRE_13':('shell',1,110,1), 'FIRE_14':('coil',3,36,1), 'FIRE_15':('vent',2,62,1),
 'FIRE_16':('sun',6,64,1), 'FIRE_17':('talon',4,78,1), 'FIRE_18':('wing',3,52,1),
 'FIRE_19':('hammer',3,108,2), 'FIRE_20':('wing',4,96,2), 'FIRE_21':('rain',3,105,2),
 'FIRE_22':('root',3,88,2), 'FIRE_23':('sun',9,92,2), 'FIRE_24':('rain',1,132,2),
 'FIRE_25':('cage',6,108,2), 'FIRE_26':('lantern',3,90,2), 'FIRE_27':('orbit',3,116,2),
 'METEOR':('rain',2,127,2), 'PHOENIX':('wing',2,94,1), 'FIREWAVE':('hook',3,54,1),
 'MAGMA_CORE':('rift',4,59,2), 'PLASMA_RIFT':('rift',2,96,2), 'STEAM_DRAGON':('coil',2,77,2),
 'E':('dart',1,8,0)}
RED=(204,49,26); ORANGE=(255,116,27); GOLD=(255,210,79); WHITE=(255,251,200)


def path(kind,u,j,n,h,beat):
    # Local coordinates relative to the next authored contact, mirrored at draw time.
    v=1-u; side=1 if j%2 else -1; a=tau*j/n; k=j-(n-1)/2
    if kind=='dart':return -104*v,-h*sin(pi*u)
    if kind=='hook':return -h*sin(pi*v)*(-1)**beat,-(h+9*k)*v*v
    if kind=='talon':return (-52+13*k)*v+6*k,-h*v+10*k
    if kind=='vent':return k*26*v+5*sin(u*9)*v,9-h*sin(pi*u)
    if kind=='shell':return (-70+23*k)*v,-h*4*u*v+7*k*v
    if kind=='rift':return side*(70+8*j)*v,7-h*.35*abs(sin(u*11+j))*v
    if kind=='skip':return -58*v,-h*abs(sin(pi*u))+k*8
    if kind=='wing':return side*(h-6*j)*v,-h*(v**.6)+sin(pi*u*2)*9-j*3
    if kind=='coil':return cos(a+u*8)*v*42,-h*v+sin(a+u*8)*7
    if kind=='cage':return 12*k*(1-u**4),-h*v**.72
    if kind=='sun':return cos(a+v*2)*48*v,(-h+sin(a+v*2)*32)*v
    if kind=='hammer':return k*10-32*v*v,-h*v**.5
    if kind=='rain':return -v*(46+beat*6)+k*13,-v*h+6*k
    if kind=='root':return k*36*v+6*sin(u*14+j)*v,-h*sin(pi*u*.96)
    if kind=='lantern':return k*38*v+7*v*sin(7*u+j),-(h-18*abs(k))*v
    return cos(a+u*6)*65*v,(-h*.72+sin(a+u*6)*35)*v


def ribbon(s,x,y,d,profile,u,beat):
    kind,n,h,w=profile
    for j in range(n):
        points=[]
        for i in range(8):
            dx,dy=path(kind,max(0,u-(7-i)*.047),j,n,h,beat)
            points.append((round(x+dx*d),round(y+dy)))
        tx,ty=points[-1]; px,py=points[-3]
        dx,dy=tx-px,ty-py
        # Burn through the arc with tapering, independently animated flame tips.
        size=18+w*4
        for z in (1,3,5):
            px,py=points[z]
            fire_art.fire(s,'nova',px,py,size*z/6,size*z/6,u+j*.17+z*.04)
        fire_art.fire(s,'comet',tx-dx*.5,ty-dy*.5,size*1.8,size,u+j*.12,degrees(atan2(-dy,dx)))


def charge(s,x,y,t,d,w):
    r=(1-t)*(22+4*w)+3
    for j in range(6+w):
        a=j*tau/(6+w)+d*t*2.5
        pg.draw.line(s,ORANGE,(x+cos(a)*r,y+sin(a)*r),(x+cos(a-.24*d)*(r+4),y+sin(a-.24*d)*(r+4)),2)
    pg.draw.circle(s,RED,(x,y),round(2+6*t))
    pg.draw.circle(s,GOLD,(x,y),round(1+4*t))
    pg.draw.circle(s,WHITE,(x,y),round(2*t))


def launch(g,s):
    for seq in g.spell_sequences:
        key=seq['key']
        if key in spell_fx.BY_KEY and 'fire_beats' in seq:
            spell_fx.launch(g,s,seq)
        if key not in PROFILES:continue
        profile=PROFILES[key];w=profile[-1];d=seq['facing'];t=seq['age'];i=seq['next_hit']
        if 'fire_beats' not in seq:continue
        beats=seq['fire_beats']
        if i>=len(beats):continue
        prev=beats[i-1] if i else 0
        u=(t-prev)/(beats[i]-prev)
        if not i and t<.16:
            charge(s,round(seq['fire_source']-g.camera_x)+d*11,181,t/.16,d,w)
        spec=room_book.SPELLS.get(key)
        x=seq['x']-g.camera_x+(d*spec.offsets[i] if spec else 0)
        u=max(0,(u-.19)/.81) if not i else u
        if u>0 and not (spec and 8<=spec.variant<=17):
            ribbon(s,x,185,d,profile,u**1.55,i)
    for p in g.projectiles:
        if p.owner=='player' and p.effect=='fire':
            age=2.5-p.life;d=1 if p.vx>0 else -1
            x,y=round(p.x-g.camera_x),round(p.y)
            if age<.1:charge(s,round(p.origin_x-g.camera_x),y,age*10,d,0)
            fire_art.fire(s,'comet',x-d*13,y,59,33,age,0,d<0)


class FireFX:
    """Fixed ring of impacts. No game RNG, no damage or simulation time changes."""
    def __init__(self):
        self.pool=[{} for _ in range(24)]
        self.cursor=0
        self.reduced=False
        self.frame=None
        self.hold=0.

    def clear(self):
        for event in self.pool:event.clear()
        self.frame=None
        self.hold=0.

    def hit(self,g,key,x,d,first,final=True):
        if not active(key):return
        profile = PROFILES.get(key)
        tint = ORANGE if profile else spell_fx.BY_KEY[key][0].COLOR
        w = (profile[-1] if profile else spell_fx.weight(key)) if final else 0
        event=self.pool[self.cursor];self.cursor=(self.cursor+1)%len(self.pool)
        self.frame=None
        self.hold=(.045,.060,.083)[w]
        event.update(key=key,kind=profile[0] if profile else None,x=x,d=d,w=w,age=0.,stop=self.hold)
        p=g.presentation
        p.beast_kick=(p.elapsed,d*(2+2*w))
        for i in range(first,len(p.numbers)):
            number=p.numbers[i]=FireNumber(p.numbers[i])
            number[1]=max(128,min(number[1]-9,145))
            for other in reversed(p.numbers[:i]):
                if abs(other[0]-number[0])<18 and abs(other[1]-number[1])<14:
                    number[1]=other[1]-15
            for e in g.enemies:
                if not e.dead and min(abs(e.x+6-number[0]),abs(e.x+e.w/2-number[0]))<.01 and not p.recoiling(e):
                    e.recoil=(p.elapsed,d*(5+3*w),6+4*w,.18+.055*w,tint)
                    e.summon_contact=None

    def tick(self,dt):
        self.hold=max(0,self.hold-dt)
        for e in self.pool:
            if e:
                e['age']+=dt
                if e['age']>.78:e.clear()

    def draw(self,s,camera):
        for e in self.pool:
            if not e:continue
            x=round(e['x']-camera);d=e['d'];w=e['w'];t=e['age']
            if not -110<x<590:continue
            if e['key'] in spell_fx.BY_KEY:
                spell_fx.impact(s,e,x,self.reduced)
                if not e['kind']:continue
            fade=(1-t/.78)**.7
            width=round((26+w*12)*fade)
            if width:
                pg.draw.ellipse(s,(54,27,38),(x-width,199,width*2,4))
                for j in range(7):
                    a=x+round((j-3)*width/4)
                    pg.draw.line(s,(round(230*fade+22),round(95*fade+16),23),(a,201),(a+width//6,199+j%3))
            if t<e['stop'] and not self.reduced:
                for j in range(6+w*2):
                    a=j*tau/(6+w*2)+.25
                    r=(26+10*w)*(1 if j%2 else .65)
                    pg.draw.polygon(s,WHITE if j%2 else GOLD,[(x-4,185),(x+cos(a)*r,185+sin(a)*r*.72),(x+4,189)])
            u=max(0,t-e['stop']*.68)
            fire_art.burst(s,x,d,w,u,e['kind'],self.reduced)
            for j in range(11+w*6):
                life=.24+.045*(j*7%11)
                if u>=life:continue
                vx=d*(34+(j*79)%171)*(-.48 if j%4==0 else 1)
                vy=-46-(j*59)%159
                px=x+vx*u;py=186+vy*u+230*u*u
                if py>202:continue
                color=(WHITE,GOLD,ORANGE,RED)[int(4*u/life)]
                pg.draw.line(s,color,(px,py),(px-vx*.029,py-(vy+460*u)*.029),2 if j%3==0 else 1)
