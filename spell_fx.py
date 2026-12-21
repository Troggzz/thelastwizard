"""Material passes driven by the same clocks as combat."""
from functools import lru_cache
from math import cos, sin, tau
import pygame as pg
import room_book
import ice_fx
import water_fx
import storm_fx
import light_fx, earth_fx, wind_fx, dark_fx
import fire_art
import signature_fx
import fire_legend, ice_legend, storm_legend, water_legend


class Lantern:
    COLOR = signature_fx.GLOW

    @staticmethod
    def charge(s,x,y,d,u,n):
        fire_art.fire(s,'flame',x,y-8,21+17*u,22+21*u,u*.26)

    @staticmethod
    def impact(s,x,d,t,w,n,reduced):
        fire_art.burst(s,x,d,w,t,'lantern',reduced)


# The school artwork also numbers its legacy extras. Public 28 and 29
# therefore need explicit routes independent of the artist's internal index.
MATERIALS = (water_fx, storm_fx, ice_fx, wind_fx, earth_fx, light_fx, dark_fx)
LEGENDS = {'FIRE': fire_legend, 'ICE': ice_legend, 'STORM': storm_legend, 'WATER': water_legend}
BY_KEY = {'FIRE_28': (Lantern, 28)}
for school, legend in LEGENDS.items():
    BY_KEY[f'{school}_29'] = (legend, 29)
for material in MATERIALS:
    start = 28 if material.SCHOOL in LEGENDS else 29
    for slot in range(1, start):
        BY_KEY[f'{material.SCHOOL}_{slot:02}'] = (material, slot)
    for slot, key in enumerate(material.EXTRAS, start):
        BY_KEY.setdefault(key, (material, slot))
    if start == 28:
        # Only charge and impact use the material. signature_fx animates the body.
        BY_KEY[f'{material.SCHOOL}_28'] = (material, 0)
    else:
        BY_KEY[f'{material.SCHOOL}_29'] = (material, start + len(material.EXTRAS))


def weight(key):
    spell = room_book.SPELLS.get(key)
    if spell:
        return 2 if spell.variant == 7 else spell.tier
    return 0 if key == 'Q' else 2


@lru_cache(maxsize=80)
def glow(rgb, r):
    disk = pg.Surface((2*r+1,2*r+1))
    for i in range(r,0,-1):
        pg.draw.circle(disk, tuple(int(c*(1-i/r)**2*.68) for c in rgb), (r,r), i)
    return disk


def light(s, x, y, color, radius):
    s.blit(glow(color,radius), (round(x)-radius,round(y)-radius), special_flags=pg.BLEND_RGB_ADD)


def _bright(color, amount=.48):
    return tuple(min(255, round(c*(1-amount) + 255*amount)) for c in color)


def release(s, x, y, color, u):
    """Vòng chớp ngắn lúc nhả chiêu; u là phần đã trôi của cửa sổ."""
    core = _bright(color, .55)
    r = round(8 + 10*u)
    pg.draw.ellipse(s, core, (round(x)-r, round(y)-r//2, r*2, r), 1)
    for side in (-1, 1):
        tip = 10 + round(8*(1-u))
        pg.draw.line(s, core, (round(x)+side*5, round(y)-3),
                     (round(x)+side*tip, round(y)-10), 2)


def contact(s, x, y, color, w, u):
    """Vòng shock và vài tia ngắn tại điểm trúng; tự tắt sau 0.16s."""
    if u < 0. or u > .16:
        return
    fade = 1 - u/.16
    r = round((9 + 4*w) * (.62 + .7*u/.16))
    core = _bright(color)
    pg.draw.ellipse(s, core, (x-r, y-r//2, r*2, r), 1)
    pg.draw.ellipse(s, color, (x-r//2, y-r//4, r, max(2, r//2)), 1)
    for j in range(4+w):
        a = j*tau/(4+w) + .3
        dx, dy = cos(a), sin(a)
        inner = r + 2
        outer = inner + round((5 + 2*w)*fade)
        pg.draw.line(s, core,
                     (x+round(dx*inner), y+round(dy*inner*.55)),
                     (x+round(dx*outer), y+round(dy*outer*.55)), 1)


def launch(g, surface, seq):
    key = seq['key']
    module, slot = BY_KEY[key]
    i = seq['next_hit']
    beats = seq['fire_beats']
    if i >= len(beats):
        return
    t, d = seq['age'], seq['facing']
    source = seq['fire_source']-g.camera_x+d*12
    center = seq['x']-g.camera_x
    spec = room_book.SPELLS.get(key)
    x = center+(spec.offsets[i]*d if spec else 0)
    prev = beats[i-1] if i else 0
    windup = min(.145, beats[0]*.33)
    if not i and t < windup:
        if not g.fire.reduced:
            light(surface,source,181,module.COLOR,26)
        module.charge(surface,source,181,d,t/windup,slot)
        return
    if not i and not getattr(getattr(g, 'fire', None), 'reduced', False) and t-windup < .055:
        # Short release pop: the cast crossing its windup stays readable.
        release(surface,source,181,module.COLOR,max(0.,(t-windup)/.055))
    if spec and spec.variant == 27 and spec.school in LEGENDS:
        return  # Full motion lives in signature_fx, including all in-flight arcs.
    if i:
        source = center+(spec.offsets[i-1]*d if spec else 0)
    else:
        prev = windup
    u = min(1.,max(0.,(t-prev)/(beats[i]-prev)))
    module.travel(surface,source,x,d,u,slot,i,weight(key))


def impact(surface, event, x, reduced):
    key, w, d = event['key'], event['w'], event['d']
    module, slot = BY_KEY[key]
    t = max(0., event['age']-event['stop']*.72)
    if not reduced and t < .18:
        light(surface, x, 182, module.COLOR, (3+w)*(22-int(t*100)))
        contact(surface,x,182,module.COLOR,w,t)
    module.impact(surface,x,d,t,w,slot,reduced)
