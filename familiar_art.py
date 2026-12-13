"""Elemental summons choreographed around the damage frame in room_book."""
from functools import lru_cache
from math import sin
from pathlib import Path
import pygame

FOLDER = Path(__file__).resolve().parent/'assets'/'familiars'
# Negative time is a fraction of wind-up. Positive time is seconds after impact.
# Time, centre x/y, rotation, width/height in px, articulated pose.
TRACK = {
    'FIRE': [(-1,200,221,14,67,84,0),(-.60,192,152,4,104,122,2),
             (-.28,198,157,8,91,108,4),(0,200,122,-4,150,146,8),
             (.09,200,116,2,154,143,9),(.25,193,105,8,131,137,10),(.52,206,28,17,68,126,4)],
    'ICE': [(-1,93,156,10,96,97,1),(-.52,105,164,15,123,91,4),
            (-.24,136,121,4,136,125,6),(0,176,146,-12,151,127,8),
            (.08,179,154,-9,149,110,9),(.23,171,142,5,132,129,10),(.52,147,152,14,111,106,11)],
    'STORM': [(-1,110,119,11,94,92,0),(-.57,133,77,16,120,126,3),
              (-.36,134,75,20,126,121,4),(-.13,163,99,9,129,148,6),
              (0,194,139,-6,143,142,8),(.055,196,147,-7,152,128,9),
              (.19,216,111,12,121,126,10),(.46,282,81,22,89,91,2)],
    'WATER': [(-1,132,249,42,113,121,1),(-.67,145,149,32,128,143,3),
              (-.39,165,94,15,147,146,4),(-.22,174,96,0,146,143,5),
              (0,195,135,-23,152,140,8),(.07,209,145,-32,146,137,9),
              (.23,241,192,-53,137,137,10),(.41,261,269,-69,112,130,11)],
    'WIND': [(-1,94,91,7,109,107,0),(-.69,108,65,11,136,128,2),
             (-.42,110,65,-21,125,120,3),(-.24,124,83,-38,118,132,5),
             (-.10,149,120,-28,132,145,6),(0,171,150,-13,149,139,8),
             (.042,182,158,-6,159,121,8),(.095,211,133,6,157,137,9),
             (.18,245,92,19,147,144,10),(.29,272,60,24,139,125,11),
             (.45,304,20,32,91,92,11)],
    'EARTH': [(-1,100,162,4,96,100,0),(-.65,90,161,9,124,106,4),
              (-.40,106,158,3,133,115,3),(-.21,129,156,-4,140,121,5),
              (0,169,150,-6,149,134,8),(.065,176,154,-6,155,126,9),
              (.17,162,140,9,140,143,10),(.32,163,151,3,139,129,11),(.55,161,166,-2,119,103,4)],
    'LIGHT': [(-1,181,145,-4,74,101,0),(-.63,181,138,3,126,146,2),
              (-.28,179,111,21,131,148,4),(-.16,177,110,20,133,152,5),
              (0,184,144,-6,145,141,8),(.09,185,145,-4,145,137,9),
              (.27,179,128,6,134,149,10),(.59,176,87,9,91,156,11)],
    'DARK': [(-1,120,132,-28,81,92,1),(-.74,181,83,-11,113,119,3),
             (-.48,260,103,21,114,116,7),(-.25,230,147,13,114,112,4),
             (0,181,118,-17,136,135,8),(.08,180,114,-9,144,142,9),
             (.21,196,140,-37,81,97,5),(.30,200,158,-83,5,12,4)],
}


@lru_cache(maxsize=8)
def frames(school):
    path = FOLDER/(school.lower()+'.png')
    if not path.is_file():
        return ()
    sheet = pygame.image.load(str(path)).convert_alpha()
    # Make contiguous buffers: a subsurface still has the stride of the atlas.
    return tuple(sheet.subsurface((i%4*144,i//4*144,144,144)).copy().premul_alpha()
                 for i in range(12))


def pose(school, dt, beat):
    track = TRACK[school]
    clock = dt / beat if dt < 0 else dt
    for start, end in zip(track, track[1:]):
        if clock <= end[0]:
            p = max(0., (clock-start[0])/(end[0]-start[0]))
            # Drive into the landing, ease away afterwards. Keep the passing
            # keys continuous so a wingbeat does not stop the whole flight.
            if end[0] == 0 and school not in ('WIND','WATER','DARK'):
                p = p*p
            elif start[0] == 0:
                p = p*(2-p)
            return tuple(round(a+(b-a)*p) for a,b in zip(start[1:],end[1:]))
    return None


def draw(s,school,t,beat,hit):
    clip = frames(school)
    if not clip:
        return False
    dt = t-beat
    key = pose(school,dt,beat)
    if key is None:
        return True
    x,y,angle,w,h,index = key
    if dt > 0 and not hit and school == 'WIND':
        # The talons skid past an empty target without the upward wing stroke.
        p = min(1.,dt/.45)
        x,y,angle = round(171+185*p),round(150-86*p*p),round(-13+30*p)
        index = 8+round(3*p)
    elif dt > 0 and not hit:
        # Pass through on a miss, without the planted recoil pose.
        carry = min(1.,dt/.28)
        if school in ('STORM','EARTH','ICE'):
            x += round(59*carry)
        else:
            y -= round(33*carry)
        index = 8+round(3*carry)
    if school == 'EARTH' and dt < -.04:
        y += round(3*sin(42*t))
    # Premultiply before filtering to keep colour out of transparent texels.
    img = pygame.transform.smoothscale(clip[index],(w,h))
    img = pygame.transform.rotate(img,angle)
    if school == 'WIND' and dt > .26:
        alpha = round(255*max(0.,(.45-dt)/.19))
        img.fill((alpha,)*4,special_flags=pygame.BLEND_RGBA_MULT)
    rect = img.get_rect(center=(x,y))
    old = s.get_clip()
    s.set_clip(old.clip((0,0,s.get_width(),205)))
    if school in ('STORM','EARTH','WIND') and -.12 < dt < .048:
        # The tips of talons and horns lead the charge, the silhouette trails it.
        tint = {'STORM': (255,174,36), 'WIND': (56,239,190), 'EARTH': (233,125,44)}[school]
        for lag,opacity in ((.076,63),(.038,105)):
            previous = pose(school,dt-lag,beat)
            if previous is None:
                continue
            px,py = previous[:2]
            if abs(x-px)+abs(y-py)<8:
                continue
            echo = img.copy()
            echo.fill((*tint,255),special_flags=pygame.BLEND_RGBA_MULT)
            echo.fill((opacity,)*4,special_flags=pygame.BLEND_RGBA_MULT)
            s.blit(echo,echo.get_rect(center=(px,py)),special_flags=pygame.BLEND_PREMULTIPLIED)
    s.blit(img,rect,special_flags=pygame.BLEND_PREMULTIPLIED)
    s.set_clip(old)
    return True
