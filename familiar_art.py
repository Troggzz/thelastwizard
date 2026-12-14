"""Elemental summons choreographed around the damage frame in room_book."""
from functools import lru_cache
from math import sin
from pathlib import Path
import pygame

FOLDER = Path(__file__).resolve().parent/'assets'/'familiars'
# Negative time is a fraction of wind-up. Positive time is seconds after impact.
# Time, centre x/y, rotation, width/height in px, articulated pose.
TRACK = {
    'FIRE': [(-1,200,221,14,67,84,0),(-.60,192,148,4,104,122,2),
             (-.28,194,166,12,87,104,4),(0,200,122,-4,150,146,8),
             (.09,200,116,2,154,143,9),(.25,193,105,8,131,137,10),(.52,206,28,17,68,126,4)],
    'ICE': [(-1,98,156,10,96,97,1),(-.57,91,167,13,123,91,4),
            (-.26,132,122,4,136,125,6),(0,176,146,-12,151,127,8),
            (.08,179,154,-9,149,110,9),(.23,171,142,5,132,129,10),(.52,147,152,14,111,106,11)],
    'STORM': [(-1,110,119,11,94,92,0),(-.57,129,76,16,120,126,3),
              (-.36,132,71,22,121,120,4),(-.15,158,97,9,129,148,6),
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
    'EARTH': [(-1,100,162,4,96,100,0),(-.65,85,164,9,124,106,4),
              (-.40,99,158,3,133,115,3),(-.21,124,156,-4,140,121,5),
              (0,169,150,-6,149,134,8),(.065,176,154,-6,155,126,9),
              (.17,162,140,9,140,143,10),(.32,163,151,3,139,129,11),(.55,161,166,-2,119,103,4)],
    'LIGHT': [(-1,181,145,-4,74,101,0),(-.63,181,138,3,126,146,2),
              (-.30,171,104,24,131,148,4),(-.19,175,106,20,133,152,5),
              (0,184,144,-6,145,141,8),(.09,185,145,-4,145,137,9),
              (.27,179,128,6,134,149,10),(.59,176,87,9,91,156,11)],
    'DARK': [(-1,120,132,-28,81,92,1),(-.74,181,83,-11,113,119,3),
             (-.48,260,103,21,114,116,7),(-.25,230,147,13,114,112,4),
             (0,181,118,-17,136,135,8),(.08,180,114,-9,144,142,9),
             (.21,196,140,-37,81,97,5),(.30,200,158,-83,5,12,4)],
}


# Five ink values per material. The warm rim on a thunder tiger is already
# painted on the sheet; preserve its hue separately from the cool white fur.
_INK = {
    'FIRE':  ((46, 69,104,157,227), ('300e2c','96152c','ef3520','ff9222','fff39b')),
    'ICE':   ((67,134,176,220,253), ('111637','203e85','428bce','9ee4fa','f3ffff')),
    'STORM': ((47,109,169,216,253), ('100e24','382a4c','8b83a6','cccbe0','fff6dd')),
    'WATER': ((47,101,155,210,251), ('0c113b','123677','0878ca','45dcf6','dcfff7')),
    'WIND':  ((39, 68,107,151,221), ('170f22','46232a','964322','e89036','ffe9a9')),
    'EARTH': ((41, 83,127,175,236), ('1c142b','462733','905034','cd8841','ffdb82')),
    'LIGHT': ((92,155,193,225,252), ('341536','8c4032','e68b28','ffd672','fffddd')),
    'DARK':  ((29, 53, 82,132,211), ('100b25','21133f','572984','aa50d5','ffbcfa')),
}


@lru_cache(maxsize=8)
def _ink_ramp(school):
    import numpy as np
    levels, inks = _INK[school]
    ramp = np.array([tuple(bytes.fromhex(rgb)) for rgb in inks])
    return np.stack([np.interp(np.arange(256), levels, line) for line in ramp.T],
                    axis=1).astype(np.int32)


def _ink_cell(sheet, school):
    """Grade the scan once, before any scaling or premultiplication."""
    try:
        import numpy as np
    except ImportError:
        return  # The standalone, keyboard-only install only needs pygame.
    lut = _ink_ramp(school)
    rgb = pygame.surfarray.pixels3d(sheet)
    alpha = pygame.surfarray.pixels_alpha(sheet)
    visible = alpha > 0
    paint = rgb[visible].astype(np.int32)
    r, g, b = paint.T
    value = (r*67 + g*156 + b*33) >> 8
    # Keep the original saturated accents, especially lightning and antlers.
    weight = np.clip(222 - (np.maximum(r,b)-np.minimum(g,b))//2, 86, 222)
    if school in ('STORM', 'ICE'):
        weight[r > b+32] = 38
    if school == 'WATER':
        weight[b-r < 50] = 88  # Keep the underside of the whale pale.
    shade = lut[value]
    rgb[visible] = paint + ((shade - paint) * weight[:, None] >> 8)
    # Fractional paper pixels around the feather tips read as a grey haze.
    alpha[:] = np.clip((alpha.astype(np.int16)-23)*1.22, 0, 255)


@lru_cache(maxsize=8)
def frames(school):
    path = FOLDER/(school.lower()+'.png')
    if not path.is_file():
        return ()
    sheet = pygame.image.load(str(path)).convert_alpha()
    return tuple(sheet.subsurface((i%4*144,i//4*144,144,144))
                 for i in range(12))


@lru_cache(maxsize=96)
def _inked_frame(school, index):
    # Spread grading across the animation, including in the eight-way preview.
    cell = frames(school)[index].copy()
    _ink_cell(cell, school)
    return cell.premul_alpha()


def _slope(a, b):
    # The harmonic mean preserves a continuous velocity through passing keys
    # and stops at each local extremum, e.g. the crest of the whale's breach.
    return 2*a*b/(a+b) if a*b > 0 else 0.


def pose(school, dt, beat):
    track = TRACK[school]
    # Convert all knots to seconds. The wind-up uses fractions of a beat,
    # whereas the follow-through is authored in absolute seconds.
    times = [row[0]*beat if row[0]<0 else row[0] for row in track]
    for i, (start, end) in enumerate(zip(track, track[1:])):
        if dt > times[i+1]:
            continue
        span = times[i+1] - times[i]
        p = max(0., (dt-times[i])/span)
        values = []
        for j in range(1, 7):
            a, b = start[j], end[j]
            speed = (b-a)/span
            left = ((a-track[i-1][j])/(times[i]-times[i-1])) if i else speed
            right = ((track[i+2][j]-b)/(times[i+2]-times[i+1])) if i+2<len(track) else speed
            incoming = _slope(left, speed)
            outgoing = _slope(speed, right)
            # Allow a sharp velocity break on contact for planted strikes.
            # The eagle scoops through and the whale continues into the sea.
            if school not in ('WIND','WATER','DARK'):
                if end[0] == 0:
                    outgoing = 1.65*speed
                elif start[0] == 0:
                    incoming = 1.45*speed
            values.append(round(a+(b-a)*p*p*(3-2*p) +
                                span*p*(1-p)*((1-p)*incoming-p*outgoing)))
        return tuple(values)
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
    if school == 'EARTH' and dt < 0:
        y += round(3*sin(42*t)*min(1., -dt/.09))
    # Preserve small ink breaks between stripes, feathers and stone plates.
    img = pygame.transform.scale(_inked_frame(school,index),(w,h))
    img = pygame.transform.rotate(img,angle)
    if school == 'WIND' and dt > .26:
        alpha = round(255*max(0.,(.45-dt)/.19))
        img.fill((alpha,)*4,special_flags=pygame.BLEND_RGBA_MULT)
    rect = img.get_rect(center=(x,y))
    old = s.get_clip()
    s.set_clip(old.clip((0,0,s.get_width(),205)))
    s.blit(img,rect,special_flags=pygame.BLEND_PREMULTIPLIED)
    s.set_clip(old)
    return True
