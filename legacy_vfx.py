"""Hiệu ứng phép có chất liệu riêng; thời gian chỉ điều khiển hình ảnh."""
import math
import pygame

DURATIONS={'Q':.62,'R':1.1,'BLINK':.55,'J':.2,'FIRE_HIT':.55}

def poly(layer,color,points):
    pygame.draw.polygon(layer,color,[(round(x),round(y)) for x,y in points])

def stroke(layer,color,points,width=1):
    pygame.draw.lines(layer,color,False,[(round(x),round(y)) for x,y in points],width)

def lightning(layer,x,y,t):
    """Cột sét phân nhánh chạm mục tiêu ngay khung đầu tiên."""
    fade=max(0,1-t/.62)
    # Trois retours courts, puis le canal refroidit en fragments discontinus.
    pulse=max(0,1-t/.075,max(0,1-abs(t-.135)/.035)*.8,
              max(0,1-abs(t-.235)/.025)*.48)
    alpha=round(255*max(pulse,fade*.24)); phase=int(t*22)
    points=[]
    for i in range(13):
        z=i/12
        points.append((x+math.sin(i*3.17+phase*.9)*13*math.sin(z*math.pi),y-156+156*z))
    if t<.29:
        stroke(layer,(39,75,118,round(alpha*.48)),points,11)
        stroke(layer,(82,160,215,alpha),points,5)
        stroke(layer,(232,248,241,alpha),points,2)
    else:
        for i in range(11):
            if (i*7+int(t*31))%5>1:stroke(layer,(100,145,166,round(alpha*.65)),points[i:i+2],1)
    for branch in (3,5,7,9):
        bx,by=points[branch]; side=-1 if branch%4==1 else 1
        forks=[(bx,by),(bx+side*18,by+7),(bx+side*12,by+24),(bx+side*36,by+33),(bx+side*29,by+48)]
        stroke(layer,(88,157,204,round(alpha*.7)),forks,2)
        stroke(layer,(219,236,225,round(alpha*.85)),forks,1)
    for i in range(9):
        a=i*2.399; r=10+t*(110+i*5)
        end=(x+math.cos(a)*r,y+12+math.sin(a)*r*.35)
        start=(x+math.cos(a)*r*.65,y+12+math.sin(a)*r*.25)
        stroke(layer,(162,209,223,alpha),[start,end],1)
    for i in range(13):
        speed=55+(i*17%66); a=-math.pi/2+math.sin(i*5.7)*1.1
        px=x+math.cos(a)*speed*t;py=y+12+math.sin(a)*speed*t+125*t*t
        size=1+i%2
        poly(layer,(81,78,87,round(210*fade)),[(px-size,py),(px,py-size*2),(px+size,py+size)])
        if t<.18:stroke(layer,(213,228,221,round(255*fade)),[(px,py),(px-math.cos(a)*4,py-math.sin(a)*4)],1)
    if t<.09:
        r=18*(1-t/.09)
        poly(layer,(244,252,239,alpha),[(x,y-r*1.4),(x+3,y-3),(x+r,y),(x+3,y+3),(x,y+r),(x-3,y+3),(x-r,y),(x-3,y-3)])

def void_tear(layer,x,y,t):
    """Vết rách đen cao, viền đỏ tím và mảnh đá bay ngược lên."""
    y-=27
    u=t/1.1; strength=max(0,1-u)**.6
    height=68*strength;width=(17+7*math.sin(t*16))*strength
    points=[]
    for i in range(12):
        yy=y-height+i*height*2/11
        jag=(.55+.45*math.sin(i*6.7+int(t*16))**2)*math.sin(i*math.pi/11)**.48
        points.append((x-width*jag,yy))
    for i in range(11,-1,-1):
        yy=y-height+i*height*2/11
        jag=(.5+.5*math.cos(i*4.3+int(t*16))**2)*math.sin(i*math.pi/11)**.48
        points.append((x+width*jag,yy))
    # Outer ripped shadow, bruised red rim, narrow silver-violet edge.
    poly(layer,(49,20,53,round(190*strength)),[(x+(px-x)*1.8,y+(py-y)*1.06) for px,py in points])
    poly(layer,(126,48,99,round(235*strength)),[(x+(px-x)*1.22,y+(py-y)*1.02) for px,py in points])
    poly(layer,(8,8,17,255),points)
    for i in range(0,23,3):
        stroke(layer,(188,139,193,round(240*strength)),points[i:i+3],1)
        if t<.09:stroke(layer,(255,216,239,round(255*(1-t/.09))),points[i:i+2],2)
    for i in range(5):
        yy=y-45+i*19
        side=-1 if i%2 else 1
        stroke(layer,(80,43,79,round(210*strength)),[(x+side*width,yy-5),(x+side*width*.3,yy+3),(x-side*width*.2,yy+9)],1)
    for i in range(22):
        side=-1 if i%2 else 1
        phase=(i*.071+t*.8)%1
        px=x+side*(18+(1-phase)*(18+i%5*9));py=y+36-phase*(85+i%4*12)
        length=4+i%4*2
        poly(layer,(62+i%3*16,46,76+i%3*17,round(220*strength)),[(px,py-length),(px+3,py),(px-1,py+length),(px-4,py+1)])
        stroke(layer,(149,86,139,round(160*strength)),[(px,py-length),(px+3,py)],1)
    # Des langues de plasma montent sur les bords, sans élargir la zone touchée.
    for i in range(9):
        side=-1 if i%2 else 1
        phase=(i*.157+t*1.7)%1
        yy=y+45-phase*100
        xx=x+side*width*(.62+.18*math.sin(i*3+t*13))
        length=(5+i%3*5)*strength
        poly(layer,(124,57,108,round(195*strength)),[(xx,yy+length),(xx+side*5,yy),
              (xx+side*2,yy-length),(xx-side*3,yy-3)])
        stroke(layer,(221,153,203,round(225*strength)),[(xx,yy+length*.7),(xx+side*2,yy-length*.7)],1)
    if t<.1:
        stroke(layer,(235,196,217,round(220*(1-t/.1))),[(x-35,y+36),(x-5,y+6),(x+7,y-12),(x+21,y-44)],2)

def blink(layer,x,y,t,facing,source):
    u=t/.55;fade=max(0,1-u)
    sx,sy=source if source else (x-facing*100,y)
    for i in range(5):
        phase=i/5
        gx=sx+(x-sx)*phase;gy=sy+(y-sy)*phase
        alpha=round(95*fade*(.45+.55*phase))
        # Abstract robe + pointed hat + tilted shoulders, no generic capsule ghost.
        poly(layer,(83,66,116,alpha),[(gx-9,gy+18),(gx-5,gy-4),(gx+5,gy-6),(gx+12,gy+18),(gx+2,gy+14),(gx-3,gy+20)])
        poly(layer,(139,123,171,alpha),[(gx-8,gy-13),(gx+1,gy-33),(gx+5,gy-13),(gx+11,gy-10),(gx-12,gy-9)])
        stroke(layer,(174,159,194,alpha),[(gx+3,gy-8),(gx+5,gy+8)],1)
    for i in range(13):
        py=y-22+(i*19%42);tail=13+(i%4)*9
        start=sx+(x-sx)*((i*.173+u*.7)%1)
        stroke(layer,(138,123,168,round(175*fade)),[(start,py),(start-facing*tail,py+math.sin(i)*2)],1)
    for px,py in ((sx,sy),(x,y)):
        for side in (-1,1):
            seam=[(px+side*(2+math.sin(i*4+u*8)*3),py-30+i*8) for i in range(7)]
            stroke(layer,(182,161,210,round(245*fade)),seam,1)

def slash(layer,x,y,t,facing):
    u=t/.2; fade=1-u
    center=(x-facing*21,y+8)
    radius=32+u*12
    angles=[-1.5+i*.16+u*.5 for i in range(14)]
    outer=[(center[0]+facing*math.cos(a)*radius,center[1]+math.sin(a)*radius) for a in angles]
    inner=[(center[0]+facing*math.cos(a)*(radius-3-8*math.sin(i*math.pi/13)),center[1]+math.sin(a)*(radius-3-8*math.sin(i*math.pi/13))) for i,a in enumerate(angles)]
    poly(layer,(129,158,170,round(160*fade)),outer+inner[::-1])
    stroke(layer,(235,231,212,round(245*fade)),outer[2:11],1)
    for i in range(4):
        px=x+facing*(10+u*34+i*4);py=y-16+i*9
        stroke(layer,(188,192,185,round(190*fade)),[(px-facing*12,py+2),(px,py)],1)

def fireball(layer,x,y,age,facing):
    """Boule de feu: silhouette en flammes, fumée lourde, cœur craquelé."""
    # Rear soot clumps provide contrast without a round bullet silhouette.
    for i in range(8,0,-1):
        phase=age*9+i*1.7
        px=x-facing*(14+i*5);py=y+math.sin(phase)*4-i*.4
        radius=2+i%3
        pygame.draw.circle(layer,(39,32,40,round(115*(1-i/10))),(round(px),round(py)),radius)
    for i in range(7):
        offset=math.sin(age*28+i*2.7)*4
        length=22+(i*13%25)+math.sin(age*19+i)*5
        sy=y-9+i*3
        poly(layer,(156+i%3*32,42+i%2*17,23,220),[(x+facing*5,sy),(x-facing*length,sy+offset),(x-facing*(length*.5),sy+3+offset),(x+facing*9,sy+3)])
    outline=[(x+facing*13,y+1),(x+facing*8,y-9),(x-facing*3,y-11),(x-facing*12,y-5),(x-facing*10,y+7),(x+facing*4,y+10)]
    poly(layer,(81,33,29,255),outline)
    poly(layer,(239,115,32,255),[(x+facing*11,y),(x+facing*6,y-7),(x-facing*1,y-6),(x-facing*6,y+2),(x+facing*2,y+7)])
    poly(layer,(255,224,132,255),[(x+facing*11,y),(x+facing*4,y-4),(x+facing*1,y),(x+facing*4,y+4)])
    stroke(layer,(255,188,71,255),[(x-facing*7,y-4),(x-facing*1,y-1),(x-facing*4,y+4)],1)
    # Tourbillons de la surface: petits rubans chauds emportés vers l'arrière.
    for i in range(4):
        phase=(age*3.1+i*.25)%1;a=phase*math.tau+i*.8
        px=x+math.cos(a)*7;py=y+math.sin(a)*6
        stroke(layer,(255,174+15*(i%3),74,round(235*(1-phase*.6))),
               [(px-facing*2,py+2),(px,py),(px-facing*5,py-2)],1)
    for i in range(8):
        phase=(age*2.8+i*.163)%1
        px=x-facing*(8+phase*58);py=y+math.sin(i*4.7)*phase*17
        pygame.draw.rect(layer,(219,133,63,round(230*(1-phase))),(round(px),round(py),1,1))

def fire_hit(layer,x,y,t):
    u=t/.55;fade=1-u
    # Một khối khí cháy có cạnh xé, ngay lúc va chạm đã phủ mục tiêu.
    heat=max(0,1-t/.24)
    if heat>0:
        radius=13+min(1,t/.08)*12
        body=[(x+math.cos(i*math.tau/15)*radius*(.72+.28*math.sin(i*4.7+t*28)**2),
               y+math.sin(i*math.tau/15)*radius*(.7+.3*math.cos(i*3.2)**2)) for i in range(15)]
        poly(layer,(177,55,23,round(235*heat)),body)
        poly(layer,(242,137,45,round(240*heat)),[(x+(px-x)*.64,y+(py-y)*.64) for px,py in body])
    for i in range(11):
        a=i*2.399;travel=6+(1-(1-u)**3)*(17+i%4*9)
        px=x+math.cos(a)*travel;py=y+math.sin(a)*travel*.75+u*u*21
        size=(8-i%4)*fade
        poly(layer,(181+i%3*23,63+i%3*28,28,round(245*fade)),[(px-size,py+size*.4),(px-size*.4,py-size),(px+size,py-size*.2),(px+size*.5,py+size)])
        if i%3==0:stroke(layer,(255,191,88,round(230*fade)),[(px,py),(px+math.cos(a)*8,py+math.sin(a)*8)],1)
    for i in range(7):
        px=x+math.sin(i*3.8)*(8+u*23);py=y-u*(26+i%3*11)
        pygame.draw.circle(layer,(52,43,48,round(130*fade)),(round(px),round(py)),max(1,round((4+i%3)*u)))
    if t<.085:
        r=23*(1-t/.085)
        poly(layer,(255,231,174,round(255*(1-t/.085))),[(x-r,y-3),(x-4,y-7),(x,y-r),(x+5,y-6),(x+r,y),(x+5,y+4),(x,y+r*.6),(x-4,y+4)])

def draw(layer,event,camera):
    key,t=event['key'],event['age'];x,y=event['x']-camera,event['y'];facing=event['facing']
    if x < -200 or x > layer.get_width()+200:return
    if key=='Q':lightning(layer,x,y,t)

    elif key=='R':void_tear(layer,x,y,t)
    elif key=='J':slash(layer,x,y,t,facing)
    elif key=='FIRE_HIT':fire_hit(layer,x,y,t)
    else:
        source=event.get('source')
        if source:source=(source[0]-camera,source[1])
        blink(layer,x,y,t,facing,source)
