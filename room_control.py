"""Control spells, drawn in the 401 x 244 target layer, facing right.

Each school has its own choreography. Poses follow the supplied strike clock,
including offset changes. Ground splashes and damage are owned by room_vfx.
"""
from math import atan2, cos, hypot, pi, sin, tau
import pygame

INK = (20, 15, 38)
SIDES = (-1, 1)
# Deepest material, midtone, hot reflected light; main colour comes from the room.
RAMPS = {
    'FIRE': ((89,19,46),(205,48,30),(255,217,77)),
    'ICE': ((21,38,95),(54,107,196),(192,247,255)),
    'STORM': ((46,22,92),(99,63,193),(255,220,81)),
    'WATER': ((9,40,89),(12,103,178),(112,255,223)),
    'WIND': ((8,54,73),(16,129,135),(193,255,221)),
    'EARTH': ((63,31,40),(136,70,46),(255,214,123)),
    'LIGHT': ((90,42,65),(211,119,48),(255,243,172)),
    'DARK': ((33,15,61),(104,39,149),(255,114,187)),
}


def sat(x):
    return min(1.,max(0.,x))


def mix(a,b,p):
    return a+(b-a)*p


def polar(x,y,r,a):
    return x+r*cos(a), y+r*sin(a)


def arc(x,y,w,h,a=0,b=tau,n=20):
    return [(x+w*cos(mix(a,b,j/n)),y+h*sin(mix(a,b,j/n))) for j in range(n+1)]


class Stroke:
    def __init__(self,s,school,t,beats,offsets,color,paint):
        self.s,self.school,self.t,self.paint=s,school,t,paint
        self.shade,self.mid,self.hot=RAMPS[school]
        self.col=color[:3]
        self.hits=[(t-b,200+dx) for b,dx in zip(beats,offsets)]
        self.k=1-(1-sat(t/beats[0]))**3
        self.tail=sat((t-beats[-1]-.065)/.485)
        self.k*=1-self.tail**2
        self.index=min(range(len(beats)),key=lambda i:abs(t-beats[i]))
        self.age,self.target=self.hits[self.index]
        self.p=sat(1-abs(self.age)/(.23 if self.age<0 else .18))**2
        # Follow moving anchors continuously, meeting every contact exactly.
        self.x=200+offsets[0]
        self.run=mix(68,self.x,sat(t/beats[0]))
        for i,beat in enumerate(beats[1:]):
            u=sat((t-beats[i])/(beat-beats[i]))
            step=(offsets[i+1]-offsets[i])*u
            self.x+=step
            self.run+=step

    def line(self,col,w,pts):
        pygame.draw.lines(self.s,col,False,pts,max(1,round(w)))

    def fill(self,col,pts):
        pygame.draw.polygon(self.s,col,pts)

    def stroke(self,pts,w=7):
        self.line(INK,w+4,pts)
        self.line(self.mid,w+2,pts)
        self.line(self.col,w*.68,pts)
        self.line(self.hot,w*.2,pts)

    def gem(self,x,y,r,mode=0,a=0):
        if r>1:
            self.paint(self.s,self.school,x,y,r,self.t,mode,a)

    def blade(self,base,tip,w):
        x,y=base
        u,v=tip
        length=max(1,hypot(u-x,v-y))
        dx,dy=(y-v)/length*w,(u-x)/length*w
        a,b=mix(x,u,.26),mix(y,v,.26)
        left,right=(a+dx,b+dy),(a-dx,b-dy)
        self.fill(self.mid,[base,left,tip,right])
        self.fill(self.col,[base,left,tip])
        self.line(INK,2,[base,left,tip,right,base])
        self.line(self.hot,max(1,w*.2),[left,tip])

    def stream(self,pts,w):
        # A swept nib gives each ribbon a pointed tail and a solid leading edge.
        sides=[[],[]]
        for i,(x,y) in enumerate(pts):
            a,b=pts[max(i-1,0)]
            c,d=pts[min(i+1,len(pts)-1)]
            f=w*(i/(len(pts)-1))**.8/max(1,hypot(c-a,d-b))
            for side,edge in zip(SIDES,sides):
                edge.append((x+side*(b-d)*f,y+side*(c-a)*f))
        body=sides[0]+sides[1][::-1]
        self.fill(self.mid,body)
        self.fill(self.col,sides[0]+pts[::-1])
        self.line(INK,2,body)
        self.line(self.hot,2,sides[0][len(pts)//3:])

    def paths(self,span=.42):
        # Nothing travels after it lands. The common contact pass owns the hit.
        for i,(age,x) in enumerate(self.hits):
            if -span<=age<=.085:
                yield i,x,sat(1+age/span)

    def dive(self,start,x,p,bend=0,mode=0,r=16):
        a,b=start
        pts=[]
        for j in range(13):
            u=max(0,p-(12-j)*.038)
            pts.append((mix(a,x,u)+bend*sin(pi*u),mix(b,193,u*u)))
        self.stream(pts,r*.56)
        self.gem(*pts[-1],r,mode,atan2(pts[-1][1]-pts[-2][1],pts[-1][0]-pts[-2][0]))

    def flash(self,x,y,r,angle=0):
        for a in (angle,angle+pi/2):
            for d in SIDES:
                self.blade((x,y),polar(x,y,d*r,a),r*.19)

    def curl(self,x,y,r,d,turn):
        self.stream([(x+d*r*u*cos(turn+u*5),y+r*u*sin(turn+u*5))
                     for u in (1-j/23 for j in range(23))],r*.33)

    def fire(self,v):
        x,k,p,t=self.x,self.k,self.p,self.t
        def flame(a,y,h,w,lean=0):
            sway=sin(t*17+a*.13)*.16
            for scale,col in ((1.09,INK),(1,self.mid),(.77,self.col),(.46,self.hot)):
                self.fill(col,[(a+w*scale*(u+sway*f)+lean*f*scale,y-h*f*scale) for u,f in
                    ((-.55,0),(-1,.27),(-.55,.71),(-.36,.45),(.13,1),(.54,.53),(.86,.69),(.76,.37),(1,.24),(.51,0))])
        if v==9:  # Rising fire helix, alternating tongues peel off the outside.
            for d in SIDES:
                pts=[(x+d*(63-29*j/23)*k*cos(7*t+j*.29),193-j*(4.6+p)*k) for j in range(24)]
                self.stream(pts,12*k)
                for a,y in pts[4::6]: flame(a,y,32*k,10,d*13)
            flame(x,199,39*p,12)
        elif v==10:  # Furnace vents close, then throw the lid into the air.
            for d in SIDES:
                for j in range(3):
                    a=x+d*(67+18*j-32*p)
                    flame(a,198,(96-j*22+30*p)*k,16,-d*(26-j*3))
            self.gem(x,78-30*self.tail,24*k,1)
        elif v==11:
            for j in range(5,-1,-1):
                flame(self.run-j*13,199,(28+14*(5-j)+25*p)*k,16,-35+k*17)
            self.gem(self.run,189,22*k,2)
        elif v==12:
            for i,(age,a) in enumerate(self.hits):
                if age<-.38:
                    self.gem(x+(i-1)*68,66+abs(i-1)*32,22*k,1)
            for i,a,u in self.paths(.38): self.dive((x+(i-1)*68,66+abs(i-1)*32),a,u,35*(-1)**i,0,22)
        elif v==13:
            for i,(age,a) in enumerate(self.hits):
                d=(-1)**i
                for j in range(13):
                    u=sat(1+age/.46)*j/12
                    self.gem(a+d*(1-u)*113,82+110*u-30*sin(u*pi),k*(12 if j%2 else 9),1)
        elif v==14:
            for d in SIDES:
                flame(200+98*d,197,k*135,24,13*d)
            for i,a,u in self.paths(.33):
                for d in (SIDES if i==2 else ((-1)**(i+1),)):
                    self.dive((200+98*d,128),a,u,-18*d,3,20)
        elif v==15:
            for j in range(8):
                a=t*1.4+j*pi/4
                self.blade(polar(x,96,30*k,a),polar(x,96,(66+16*p)*k,a+.43),11*k)
            self.gem(x,96,40*k,1)
            for _,a,u in self.paths(.25): self.dive((x,96),a,u,0,2,17)
        elif v==16:
            for _,a,u in self.paths(.5):
                for d in SIDES:
                    for j in range(3):
                        flame(a+d*(52+j*13-36*u**3),200,(76-j*15)*u,10,-d*u*26)
        else:
            for i,(age,a) in enumerate(self.hits):
                if age>.2: continue
                u=sat(1+age/.34)**2
                y=mix(69+26*abs(i-1),191,u)
                b=a+(i-1)*33*(1-u)
                flame(b,y,45*k,13,(i-1)*20)
                self.gem(b,y,21*k,3,pi/2)
                self.blade((b-11,y-5),(b,y+18),5)

    def ice(self,v):
        x,k,p,t=self.x,self.k,self.p,self.t
        if v==9:  # Blizzard of tilted ice knives falls on a corkscrew path.
            for i in range(16):
                u=(t*1.52+i/16)%1
                a=u*7+t*6+i*pi
                y=49+147*u
                b=x+k*(96-86*u)*cos(a)
                self.blade((b+19*sin(a),y-29*k),(b,y),7*k)
        elif v==10:
            for d in SIDES:
                for j in range(3):
                    b=x+d*(71+14*j-31*p)
                    self.blade((b,199),(b+d*(-31+j*21),199-k*(134-j*27)),18*k)
            self.gem(x,67,26*k,1)
        elif v==11:
            for j in range(5,-1,-1):
                a=self.run-j*18
                self.blade((a,200),(a+28,199-k*(95-14*j+34*p)),15*k)
                self.blade((a-5,199),(a-14,199-k*(52-j*8)),8*k)
        elif v==12:
            for i,(age,a) in enumerate(self.hits):
                if age>.08: continue
                u=sat(1+age/.29)**3
                b=mix(200+(i-1)*76,a,u)
                y=mix(90-25*(i%2),192,u)
                self.blade((b,y-52*k),(b,y),14*k)
                self.gem(b,y-30*k,18*k,1)
        elif v==13:
            for i,(age,a) in enumerate(self.hits):
                d=(-1)**i
                for j in range(9):
                    u=sat(1+age/.46-j*.09)
                    b=a+d*(8-j)*15
                    y=193-62*sin(pi*j/8)
                    self.blade((b,y),(b+14*d,y-41*k*u),10*u)
                    if u>.15: self.gem(b,y,10*u,3)
        elif v==14:
            for d in SIDES:
                for j in range(3):
                    b=200+d*(89+13*j)
                    self.blade((b,199),(b-24*d,198-(92+26*j)*k),13*k)
            for i,a,u in self.paths(.34):
                for d in (SIDES if i==2 else ((-1)**(i+1),)):
                    b=mix(200+d*100,a,u*u)
                    self.blade((b+d*41,95+72*u),(b,119+74*u),12*k)
        elif v==15:
            for n in range(6):
                a=n*pi/3+.25*t
                self.blade(polar(x,103,15*k,a),polar(x,103,(56+16*p)*k,a),12*k)
            self.gem(x,103,29*k,1)
            for _,a,u in self.paths(.33): self.gem(a,117+74*u*u,17,2,pi/2)
        elif v==16:
            for _,a,u in self.paths(.55):
                for d in SIDES:
                    for j in range(4):
                        y=199-j*14
                        b=a+d*(61+6*j-26*u)
                        self.blade((b,y),(b-d*(25+j*3)*u,y-(13+j*6)*sin(u*pi)),10*u)
        else:
            for i,(age,a) in enumerate(self.hits):
                if age>.13: continue
                z=sat(1+age/.35)**2
                b=a+24*(i-1)*(1-z)
                y=mix(89-(i%2)*27,179,z)
                self.blade((a+(i-1)*69,197),(b,y),12*k)
                for d in SIDES:
                    self.blade((b,y),(b+27*d,y-33*k),12*k)
                    self.blade((b+d*8,y),(b+d*6,y+19*k),6*k)
                self.gem(b,y-4,19*k,3)

    def storm(self,v):
        x,k,p,t=self.x,self.k,self.p,self.t
        def bolt(start,end,w=5):
            a,b=start
            u,v=end
            length=max(1,hypot(u-a,v-b))
            off=min(length*.14,14)
            pts=[start]
            for j in range(1,9):
                d=off*sin(j*3.65+int(t*23)*6.91+a)/length
                pts.append((mix(a,u,j/9)+(b-v)*d,mix(b,v,j/9)+(u-a)*d))
            self.stroke(pts+[end],w)
        if v==9:
            for i in range(3):
                a=t*6+i*tau/3
                b=polar(x,111,69*k,a)
                self.gem(*b,18*k,1)
                bolt(b,(x,113),4)
            self.gem(x,111,28*k,2)
            if p>.12: bolt((x,111),(x,193),9*p)
        elif v==10:
            for d in SIDES:
                b=x+d*(73-42*p)*k
                self.blade((b,191),(b,72),12*k)
                self.gem(b,86,19*k,2)
                bolt((b,86),(x,56),5)
                bolt((b,86),(x,193),3+4*p)
        elif v==11:
            a=self.run
            for j in range(3):
                self.stroke([(a-83,190-j*37),(a-28,175-j*37),(a-49,169-j*37),(a,157-j*37)],6)
            bolt((a,73),(a,192),8+p*6)
        elif v==12:
            for i,(age,a) in enumerate(self.hits):
                if age>.15: continue
                b=200+(i-1)*71
                y=76+23*cos(t*7+i*2)
                self.gem(b,y,22*k,2)
                if age>-.19: bolt((b,y),(a,mix(y,194,sat(1+age/.19))),7)
        elif v==13:
            for i,(age,a) in enumerate(self.hits):
                d=(-1)**i
                b=a+d*104
                self.gem(b,88,22*k,3,d*pi/2)
                if age>-.39:
                    u=sat(1+age/.39)
                    mid=(a+d*57,61)
                    bolt((b,88),mid)
                    bolt(mid,(mix(mid[0],a,u),mix(61,192,u)),5+5*p)
        elif v==14:
            for d in SIDES:
                b=200+96*d
                self.gem(b,117,46*k,1,d*t)
            for i,a,u in self.paths(.26):
                for d in (SIDES if i==2 else ((-1)**(i+1),)):
                    bolt((200+96*d,117),(mix(200+96*d,a,u),117+75*u),8)
        elif v==15:
            for j in range(5):
                a=x+(j-2)*28
                b=57+18*abs(j-2)+p*16
                self.gem(a,b,26*k,2)
                if j: bolt((a-28,b),(a,b),3)
            for _,a,u in self.paths(.19):
                for d in SIDES: bolt((x+d*46,87),(a,87+105*u),7)
        elif v==16:
            for _,a,u in self.paths(.51):
                for d in SIDES:
                    b=a+d*(56-39*u**3)
                    self.gem(b,165,29*u,3,pi/2+d*pi/2)
                    if u>.64: bolt((b,165),(a,192),4)
        else:
            for i,(age,a) in enumerate(self.hits):
                if age>.15: continue
                u=sat(1+age/.22)**2
                b=200+(i-1)*76
                y=83-25*(i%2)
                tip=mix(b,a,u),mix(y,190,u)
                bolt((b-21,y-27),tip,8)
                self.gem(*tip,20*k,3,pi/2)
                for d in SIDES: self.blade(tip,(tip[0]+d*30,tip[1]-17),7*k)

    def water(self,v):
        x,k,p,t=self.x,self.k,self.p,self.t
        def wave(a,h,d):
            pts=[(a+d*(-54+54*u+15*sin(u*4)),193-h*sin(u*2.22)) for u in (j/22 for j in range(23))]
            self.stream(pts,16*k)
            self.gem(*pts[-1],30*k,0,0 if d>0 else pi)
        if v==9:
            for j in range(3):
                a=t*4+j*tau/3
                self.stream([(x+cos(a+6*u)*u*111*k,193-36*u+sin(a+6*u)*31*u*k)
                             for u in (1-i/27 for i in range(28))],13*k)
            self.gem(x,184,22*k,1)
        elif v==10:
            r=(71-26*p)*k
            self.stroke(arc(x,132,r,r*.96,n=36),7)
            self.line(self.hot,3,arc(x,132,r*.82,r*.77,3.5,4.35))
            for j in range(7):
                a=j*tau/7+t*2
                self.gem(*polar(x,132,r,a),7+5*cos(j),2)
        elif v==11:
            wave(self.run+5,(113+17*p)*k,1)
            wave(self.run-37,58*k,1)
        elif v==12:
            for i,(age,a) in enumerate(self.hits):
                if age>.11: continue
                u=sat(1+age/.59)
                b=200+(i-1)*96
                pos=mix(b,a,u),192-125*sin(pi*u)*k
                self.gem(*pos,23*k,2)
                self.line(self.col,2,[(mix(b,a,j/17),192-125*sin(pi*j/17)*k) for j in range(18)])
        elif v==13:
            for i,(age,a) in enumerate(self.hits):
                d=(-1)**i
                u=sat(1+age/.52)
                pts=[(a+d*(1-q)*109+21*sin(q*8)*sin(pi*q),193-101*sin(q*pi)) for q in (j*u/22 for j in range(23))]
                self.stream(pts,11*k)
                self.gem(*pts[-1],14*k,1)
        elif v==14:
            for d in SIDES: wave(200+d*(82-32*p),117*k,-d)
            for i,a,u in self.paths(.29):
                self.dive((200+(-1)**(i+1)*77,127),a,u,15,3,20)
        elif v==15:
            for j in range(3):
                self.stroke(arc(x,192-j*8,(103-j*25)*k,12+j*5),4)
            for d in SIDES:
                for j in range(3):
                    self.gem(x+d*(43+21*j),182-(42+p*50)*k*(1-j*.24),14*k,2)
            self.gem(x,169-41*k-28*p,32*k,1)
        elif v==16:
            for _,a,u in self.paths(.56):
                for d in SIDES:
                    self.curl(a+d*(44-24*u),165,36*u,d,-1.2+u*3.3)
                    self.blade((a+d*39,169),(a+d*(42-41*u),193),8*u)
        else:
            for i,(age,a) in enumerate(self.hits):
                if age>.12:continue
                u=sat(1+age/.31)**2
                b=200+100*(i-1)
                y=178-k*(1-u)*(87+32*(i%2))
                tip=mix(b,a,u),y
                self.stream([(mix(b,tip[0],j/20)+17*sin(t*7+j*.32)*sin(pi*j/20),mix(200,y,j/20)-45*u*sin(pi*j/20)) for j in range(21)],15*k)
                self.gem(*tip,25*k,0,pi/2*u)

    def wind(self,v):
        x,k,p,t=self.x,self.k,self.p,self.t
        def feather(a,y,r,ang):
            for j in range(5):
                base=polar(a,y,j*.15*r,ang)
                tip=polar(*base,r*(1-j*.11),ang-.96+j*.09)
                self.blade(base,tip,r*.12)
        if v==9:
            for j in range(3):
                self.stream([(x+cos(8*u+j*tau/3+9*t)*k*(16+68*u),193-126*u*k+sin(8*u+j*tau/3+9*t)*10)
                             for u in (i/29 for i in range(30))],9*k)
        elif v==10:
            for d in SIDES:
                r=79*k-25*p
                self.stream(arc(x,125,r,64*k,pi/2*d+t,pi/2*d+t+2.76),15*k)
                self.gem(*polar(x,125,r,pi/2*d+t+2.76),18*k,1)
        elif v==11:
            for j in range(3):
                a=self.run-j*24
                self.stream(arc(a-39,143,41,56*k,-1.45,1.49),10)
                self.gem(a,140,18*k,3)
        elif v==12:
            for i,(age,a) in enumerate(self.hits):
                if age>.11:continue
                u=sat(1+age/.36)
                b=mix(200+88*cos(5*t+i*tau/3),a,u*u)
                y=mix(95+43*sin(5*t+i*tau/3),190,u*u)
                self.gem(b,y,27*k,1)
        elif v==13:
            for i,(age,a) in enumerate(self.hits):
                d=(-1)**i
                pts=[]
                for j in range(23):
                    u=j/22*sat(1+age/.52)
                    pts.append((a+d*(1-u)*124,193-(1-u)*68-38*sin(t*7+9*u)*sin(pi*u)))
                self.stream(pts,11*k)
                self.gem(*pts[-1],20*k,0,pi/2)
        elif v==14:
            for d in SIDES:
                b=200+85*d
                for j in range(5):
                    self.blade((b,177-j*7),(b+d*(60-14*j),174-k*(36+j*21)),12*k)
            for i,a,u in self.paths(.35): self.dive((200+85*(-1)**(i+1),115),a,u,21,0,19)
        elif v==15:
            for j in range(3):
                self.stream(arc(x,85+j*40,77*k+j*9,26*k,t+j*2,t+j*2+5.5),7*k)
            self.gem(x,108+79*p,36*k,2,pi/2)
        elif v==16:
            for _,a,u in self.paths(.5):
                for d in SIDES:
                    ang=pi/2+d*(1-u)*1.41
                    self.stream(arc(a,147,42*u,45*u,ang-d*2.5,ang),11*u)
        else:
            for i,(age,a) in enumerate(self.hits):
                if age>.1:continue
                u=sat(1+age/.34)**2
                b=a-(1-u)*53
                y=184-(1-u)*(92+33*(i%2))
                feather(b,y,k*44,-1.81+u*.52)
                self.gem(b,y,20*k,0,.86)

    def earth(self,v):
        x,k,p,t=self.x,self.k,self.p,self.t
        def crag(a,b,w,h,lean=0):
            ridge=[(a-w+lean,b-h*.85),(a+w*.23+lean,b-h),(a+w+lean,b-h*.81)]
            pts=[(a-w,b),*ridge,(a+w,b)]
            self.fill(self.shade,pts)
            self.fill(self.mid,[pts[0],ridge[0],ridge[1],(a+lean*.34,b-h*.43),(a+w*.49,b-h*.3),(a,b)])
            self.fill(self.col,[*ridge,(a+lean,b-h*.72)])
            self.line(INK,3,pts+[pts[0]])
            self.line(self.hot,2,ridge)
        if v==9:
            for i in range(9):
                a=i*tau/9+t*3
                r=(88-46*p)*k
                b=x+r*cos(a)
                y=142+47*sin(a)+8*sin(a*5)
                self.gem(b,y,(17+4*sin(a))*k,1,a)
                self.line(self.mid,2,arc(x,142,r,47,a-.34,a))
        elif v==10:
            for d in SIDES:
                b=x+d*(64-29*p)
                crag(b,200,16,110*k,-d*12)
                for j in range(3):
                    crag(b-d*15,169-j*28,9,20*k,-d*14*k)
            crag(x,97-25*k,71*k,23*k)
        elif v==11:
            for j in range(4,-1,-1):
                a=self.run-27*j
                crag(a,200,14*k,(126-24*j)*k,15)
                if j<3: self.gem(a,200-(109-24*j)*k,13*k,0)
        elif v==12:
            for i,(age,a) in enumerate(self.hits):
                if age>.16:continue
                u=sat(1+age/.31)**3
                y=mix(78+20*abs(i-1)+6*sin(t*6+i),181,u)
                self.gem(a,y,(22+6*(i%2))*k,1,t*2)
                for d in SIDES:self.gem(a+d*23,y-13-u*32,8*k,0)
        elif v==13:
            for i,(age,a) in enumerate(self.hits):
                d=(-1)**i
                u=sat(1+age/.49)
                for j in range(8):
                    f=u*j/7
                    b=a+d*(1-f)*100
                    y=197-78*sin(pi*f)
                    crag(b,y,10*k,25*k,-d*7)
        elif v==14:
            for d in SIDES:
                a=200+104*d
                for j in range(3): crag(a,198-j*37*k,21*k,38*k,d*(j%2)*6)
                crag(a,198-111*k,31*k,19*k)
            for i,a,u in self.paths(.4):
                for d in (SIDES if i==2 else ((-1)**(i+1),)):
                    self.gem(mix(200+d*104,a,u),111+79*u-45*sin(pi*u),19*k,1,u*7)
        elif v==15:
            for j in range(3):
                crag(x,147-j*29+39*p,(44-j*10)*k,26*k)
            for d in SIDES:
                for j in range(3): crag(x+d*(49+24*j),199,12*k,(12+33*p)*(1-j*.25))
        elif v==16:
            for _,a,u in self.paths(.53):
                for d in SIDES:
                    b=a+d*(51-22*u*u)
                    crag(b,200,19*u,48*u,-d*12)
                    for j in range(3):crag(b+d*(j-1)*11,177-13*u,6*u,(29-6*j)*u,-d*10*u)
        else:
            for i,(age,a) in enumerate(self.hits):
                if age>.15:continue
                u=sat(1+age/.34)**2
                h=(90+36*(i%2))*(1-u)*k
                b=a+20*(i-1)*(1-u)
                crag(a,200,15*k,h,b-a)
                crag(b,192-h,24*k,37*k)
                for d in SIDES:
                    self.blade((b+9*d,177-h),(b+22*d,168-h),6*k)
                    self.blade((b+15*d,190-h),(b+9*d,205-h),6*k)

    def light(self,v):
        x,k,p,t=self.x,self.k,self.p,self.t
        def ray(a,b,w):
            self.line(self.shade,w+5,[a,b])
            self.line(self.mid,w+2,[a,b])
            self.line(self.hot,w,[a,b])
        if v==9:
            for j in range(7):
                a=j*tau/7+t*3
                r=(72-31*p)*k
                self.blade(polar(x,117,r*.48,a),polar(x,117,r,a+.76),14*k)
            self.flash(x,117,31*k,t)
            ray((x,130),(x,135+58*p),5)
        elif v==10:
            for d in SIDES:
                b=x+d*(64-23*p)
                ray((b,198),(b,110),5)
                self.stroke(arc(x,110,abs(b-x),58,-pi/2,-pi/2+d*pi/2),5)
                self.flash(b,110,17*k)
            self.gem(x,57,25*k,0)
        elif v==11:
            for j in range(5):
                y=181-j*22
                b=self.run-j*6
                self.blade((b-52,y+5),(b+19,y-19),10*k)
            self.flash(self.run,187,18*k)
        elif v==12:
            for i,(age,a) in enumerate(self.hits):
                if age>.15:continue
                y=68+35*abs(i-1)
                b=200+80*(i-1)
                self.flash(b,y,31*k,t*.7)
                if age>-.23:
                    u=sat(1+age/.23)
                    ray((b,y),(mix(b,a,u),mix(y,192,u)),7)
        elif v==13:
            for i,(age,a) in enumerate(self.hits):
                d=(-1)**i
                u=sat(1+age/.43)
                for j in range(10):
                    q=j*u/9
                    b=a+d*(1-q)*109
                    y=58+134*q+16*sin(q*pi)
                    self.stroke(arc(b,y,10 if j%2 else 6,9,n=8),3)
                self.flash(b,y,17*k)
        elif v==14:
            for d in SIDES:
                b=200+d*96
                self.stroke([(b-22,116),(b,52),(b+22,116),(b,181),(b-22,116)],5)
                self.flash(b,116,19*k)
            for i,a,u in self.paths(.28):
                for d in (SIDES if i==2 else ((-1)**(i+1),)):
                    b=200+d*96
                    ray((b,116),(mix(b,a,u),116+77*u),7)
        elif v==15:
            y=63+17*p
            self.stroke(arc(x,y-4,10,13),4)
            for d in SIDES:
                pts=[(x+d*w*k,y+h*k) for w,h in ((0,0),(19,5),(33,24),(37,54),(52,73),(52,80),(0,80))]
                self.fill(self.shade,pts)
                self.fill(self.col,[pts[1],pts[2],pts[3],pts[4],(x+d*22*k,y+64*k)])
                self.line(self.hot,2,pts)
                self.line(self.mid,3,arc(x,y+80*k,51*k,7*k))
            self.flash(x,y+40*k,18*k)
            ray((x,y+80*k),(x,mix(y+81*k,192,p)),6)
        elif v==16:
            for _,a,u in self.paths(.45):
                for d in SIDES:
                    b=a+d*(71-54*u*u)
                    self.blade((b,130),(b-d*21,193),10*u)
                    self.blade((b-13,144),(b+13,144),6*u)
                    self.flash(b,130,11*u)
        else:
            for i,(age,a) in enumerate(self.hits):
                if age>.15:continue
                u=sat(1+age/.31)**3
                y=mix(92-34*(i%2),182,u)
                for d in SIDES:
                    for j in range(3): self.blade((a,y),(a+d*(22+j*7),y+6-j*15),6*k)
                self.flash(a,y,24*k)
                self.line(self.hot,2,arc(a,y-25,18*k,5*k))

    def dark(self,v):
        x,k,p,t=self.x,self.k,self.p,self.t
        def eye(a,y,r,ang=0):
            pts=[polar(a,y,r,ang),polar(a,y,r*.6,ang+pi/2),polar(a,y,r,ang+pi),polar(a,y,r*.6,ang-pi/2)]
            self.fill(self.shade,pts)
            self.line(self.col,2,pts+[pts[0]])
            self.blade((a,y-r*.49),(a,y+r*.5),r*.2)
        if v==9:
            for d in SIDES:
                self.stream(arc(x,120,92*k,67*k,t*3+d*pi/2,t*3+d*pi/2+2.63),17*k)
            self.gem(x,120,47*k,3,t)
            for i in range(8):
                u=(2*t+i*.37)%1
                self.gem(*polar(x,120,(103-73*u)*k,i*tau/8-t),10*k,1,i)
        elif v==10:
            for d in SIDES:
                b=x+d*(77-44*p)
                self.stream([(b+d*27*sin(5*j/22),199-j*5.5*k) for j in range(23)],13*k)
                for j in range(4): self.blade((b,195-j*23),(b-d*26,167-j*23),9*k)
            eye(x,74,37*k)
        elif v==11:
            for j in range(9):
                u=(j/9+t*.7)%1
                self.gem(self.run-94*u,188-108*sin(u*pi),k*(25-12*u),1,-.45+u)
            eye(self.run,181,21*k)
        elif v==12:
            for i,(age,a) in enumerate(self.hits):
                if age>.14:continue
                b=200+(i-1)*79
                y=54+38*abs(i-1)
                eye(b,y,29*k)
                if age>-.35:self.dive((b,y),a,sat(1+age/.35),-34*(-1)**i,3,17)
        elif v==13:
            for i,(age,a) in enumerate(self.hits):
                d=(-1)**i
                for j in range(12):
                    q=sat(1+age/.52)*j/11
                    b=a+d*(1-q)*118
                    y=66+126*q-29*sin(pi*q)
                    self.stroke(arc(b,y,10 if j%2 else 5,9,n=8),3)
                self.gem(b,y,18*k,2,pi/2)
        elif v==14:
            for d in SIDES:
                b=200+d*101
                self.fill(self.shade,arc(b,121,29*k,69*k,n=24))
                for j in range(3):
                    a=j*tau/3+d*t*4
                    self.stream(arc(b,121,32*k,73*k,a,a+1.83),8*k)
                eye(b,121,19*k)
            for i,a,u in self.paths(.31):
                for d in (SIDES if i==2 else ((-1)**(i+1),)):
                    self.dive((200+d*101,121),a,u,-d*26,1,18)
        elif v==15:
            for d in SIDES:
                for j in range(4):
                    a=x+d*(16+j*21)
                    self.blade((a,115),(a+d*23,47+17*j+26*p),16*k)
            eye(x,106,47*k)
            self.stream(arc(x,155,91*k,25*k,t*4,t*4+4.8),6)
            for _,a,u in self.paths(.37): self.dive((x,106),a,u,16,2,20)
        elif v==16:
            for _,a,u in self.paths(.54):
                for d in SIDES:
                    y=193 if d>0 else 164-63*(1-u**3)
                    self.stroke([(a-43,y+d*9),(a,y),(a+43,y+d*9)],8)
                    for j in range(5):
                        b=a+(j-2)*17
                        self.blade((b,y+d*3*abs(j-2)),(b+5*d,y-d*(15+7*(j%2))),7)
        else:
            for i,(age,a) in enumerate(self.hits):
                if age>.2:continue
                u=sat(1+age/.31)**2
                b=mix(200+(i-1)*77,a,u)
                y=mix(88-30*(i%2),171,u)
                self.stroke([(mix(200,b,j/20)+16*sin(pi*j/20)*sin(j*.3+5*t),mix(199,y,j/20)-61*u*sin(pi*j/20)) for j in range(21)],11*k)
                for d in SIDES:
                    pts=[(b+d*h*k,y+v*k) for h,v in ((0,-15),(24,-24),(19,-9),(29,-4),(17,15),(0,18))]
                    self.fill(self.mid,pts)
                    self.line(INK,3,pts)
                    self.blade((b+d*11,y+8),(b+d*7,y+26),6*k)
                eye(b,y,21*k)


def draw(s,school,variant,t,beats,offsets,color,paint):
    stroke=Stroke(s,school,t,beats,offsets,color,paint)
    getattr(stroke,school.lower())(variant)

