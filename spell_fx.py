"""Material passes driven by the same clocks as combat."""
from functools import lru_cache
from math import sin, cos, pi, tau
import pygame as pg
import room_book
import ice_fx
import water_fx
import storm_fx

MATERIALS = (water_fx, storm_fx, ice_fx,)
BY_KEY = {}
for material in MATERIALS:
    for slot in range(1, 28):
        BY_KEY[f'{material.SCHOOL}_{slot:02}'] = (material, slot)
    for slot, key in enumerate(material.EXTRAS, 28):
        BY_KEY.setdefault(key, (material, slot))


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
    module.impact(surface,x,d,t,w,slot,reduced)
