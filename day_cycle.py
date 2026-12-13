"""Campaign daylight. Only the play loop advances elapsed time."""
from math import isfinite, pi, sin
from functools import lru_cache
import pygame

CYCLE_SECONDS = 180.0


def normalize(seconds):
    try:
        value = float(seconds)
    except (ValueError, TypeError, OverflowError):
        return 0.
    return value % CYCLE_SECONDS if isfinite(value) else 0.


def _ramp(a,b,x):
    u=max(0.,min(1.,(x-a)/(b-a)))
    return u*u*(3-2*u)


def light(seconds):
    t = normalize(seconds) / CYCLE_SECONDS
    # 18 s of dusk after 18:00, 54 s of full night and 18 s of dawn.
    # The sky warms before sunset and cools gradually after sunrise.
    night = _ramp(.50,.60,t)*(1-_ramp(.90,1.,t))
    sunset = _ramp(.39,.50,t)*(1-_ramp(.50,.59,t))
    dawn = _ramp(.91,1.,t) if t>.5 else 1-_ramp(0.,.09,t)
    return t,night,sunset,dawn


def night_strength(day_time):
    """Darkness shared by combat, the environment and the campaign clock."""
    return light(day_time)[1]


def clock_text(day_time):
    minutes = (360+int(normalize(day_time)*1440/CYCLE_SECONDS)) % 1440
    return f'{minutes//60:02d}:{minutes%60:02d}'


@lru_cache(maxsize=16)
def _bloom(radius,rgb):
    s=pygame.Surface((radius*2,radius*2))
    for r in range(radius,0,-2):
        c=tuple(round(v*(1-r/radius)**2) for v in rgb)
        pygame.draw.circle(s,c,(radius,radius),r)
    return s


def _glow(s,x,y,radius,rgb,amount):
    if amount <= .01:
        return
    halo=_bloom(radius,rgb)
    if amount<.98:
        halo=halo.copy()
        v=round(255*amount)
        halo.fill((v,v,v),special_flags=pygame.BLEND_RGB_MULT)
    s.blit(halo,(x-radius,y-radius),special_flags=pygame.BLEND_RGB_ADD)


# Match the warm danger bars next to the clock. Short, upward wisps leave
# the centre of the enemy silhouette and the attack lane unobstructed.
_NIGHT_FLAMES = ((247,108,67), (244,90,120), (252,126,98), (255,142,45))


def enemy_aura(s, x, foot, seconds, area):
    dark = night_strength(seconds)
    if dark <= .01:
        return
    color = _NIGHT_FLAMES[area]
    phase = seconds*1.3
    aura = pygame.Surface((56,27), pygame.SRCALPHA)
    for side in (-1, 1):
        for i in range(3):
            u = (phase + i/3 + .13*side) % 1
            height = round(4 + u*17)
            dx = 18 + round(4*sin(u*pi) + 2*sin(phase*4+i))
            px, py = 28 + side*dx, 25-height
            alpha = round(245*dark*sin(pi*u)**.6)
            pygame.draw.polygon(aura, (*color,alpha), [
                (px-2*side,py+4), (px+side,py+1), (px+2*side,py-4),
                (px+2*side,py+2), (px,py+4)])
            aura.fill((255,206,123,alpha),(px,py+1,1,2))
        _glow(s,x+side*18,foot-5,13,(121,33,16),dark*.84)
    s.blit(aura,(x-28,foot-25))


@lru_cache(maxsize=1)
def _aurora():
    # A repeating curtain for the glacier. The ridge is painted over it.
    lights = pygame.Surface((960,112))
    for x in range(0,480,2):
        a = 2*pi*x/480
        base = round(75 + 13*sin(2*a) + 6*sin(5*a))
        height = round(38 + 14*sin(3*a) + 7*sin(23*a))
        brightness = .66 + .26*sin(4*a) + .08*sin(81*a)
        for rise in range(0,height,2):
            u = rise/height
            level = brightness*(1-u)**1.6
            color = (round(15*level),round(119*level),round(81*level))
            lights.fill(color,((x+rise//3)%480,base-rise,3,3))
    lights.blit(lights,(480,0),(0,0,480,112))
    return lights


def celestial(s,area,t,night):
    if area==1:
        return
    if area == 2 and night > .01:
        band = _aurora().subsurface((round(t*480),0,480,112)).copy()
        gain = round(255*night*(.84+.16*sin(24*pi*t)))
        band.fill((gain,)*3,special_flags=pygame.BLEND_RGB_MULT)
        s.blit(band,(0,0),special_flags=pygame.BLEND_RGB_ADD)
    for moon,amount in ((False,1-night),(True,night)):
        if amount<=.01: continue
        progress=((t-.50)%1)/.50 if moon else ((t+.10)%1)/.70
        x=round(65+360*progress)
        y=round(115-64*sin(pi*progress))
        color=(206,244,255) if moon else (255,246,181)
        if area==3 and moon:
            color=(255,160,115)
        _glow(s,x,y,71,(83,112,159) if moon else (137,91,39),amount)
        disc=pygame.Surface((40,40),pygame.SRCALPHA)
        pygame.draw.circle(disc,(*color,round(255*amount)),(20,20),16)
        if moon:
            pygame.draw.circle(disc,(0,0,0,0),(27,15),14)
        s.blit(disc,(x-20,y-20))


def lanterns(s,area,camera,seconds,night,sunset):
    if area == 4:
        return
    for center in (187,610,1040):
        x=center-int(camera*.32)
        # Fixed world coordinates keep the glow attached during camera moves.
        if x < -210 or x > 680:
            continue
        if area == 0:
            _glow(s,x,137,35,(9,77,61),night*(.84+.15*sin(seconds*3)))
            continue
        if area == 2:
            _glow(s,x+132,84,33,(113,69,19),night*.8)
            continue
        if area == 3:
            for side in (-1,1):
                _glow(s,x-15+side*36,136,34,(146,54,8),night*(.85+.14*sin(seconds*5+side)))
            continue
        for dx in (-96,96,0):
            xx=x+dx
            if not -40<=xx<520: continue
            y=140 if dx else 82
            pulse=.91+.06*sin(seconds*7+center+dx)+.03*sin(seconds*13)
            strength=pulse*(.4+.6*night+.24*sunset)
            _glow(s,xx,y,38,(184,90,25),strength)
            pygame.draw.polygon(s,(255,230,153),[(xx-2,y),(xx,y-6),(xx+2,y),(xx,y+5)])
