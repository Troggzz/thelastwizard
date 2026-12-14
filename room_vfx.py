"""Room spells share one ground anchor and use the same contact points as combat."""
from bisect import bisect_right
from functools import lru_cache
from math import cos, sin, tau
import json
from pathlib import Path
import pygame
import room_book as book
import familiar_marks, spirit_marks
import fire_dragon_detail
import elemental_contact
import spell_fx, signature_fx
import room_matter, room_spirit, room_quick, room_control, room_ultimates

WHITE = (255,251,219)
_VFX_PATH = Path(__file__).resolve().parent / 'assets' / 'vfx' / 'elemental'

try:
    _VFX_ANCHORS = json.loads((_VFX_PATH / 'anchors.json').read_text(encoding='utf-8'))
except (OSError, ValueError):
    _VFX_ANCHORS = {}
_ACTIVE_SPRITE_SLOTS = {*range(1,8), 9, *range(19,28)}


@lru_cache(maxsize=32)
def _sheet(key):
    return pygame.image.load(str(_VFX_PATH / f'{key}.png'))


@lru_cache(maxsize=32)
def frames(key):
    """Cache a small working set. The original animation stays pixel sharp."""
    try:
        sheet = _sheet(key)
        if sheet.get_size() != (384, 192) or not sheet.get_masks()[3]:
            return None
        ax, floor = _VFX_ANCHORS[key]
        if not (0 <= ax < 96 and 0 < floor <= 96):
            return None
        scale = 2 if book.SPELLS[key].tier == 2 else 1.5
        size = int(96 * scale)
        cells = []
        for i in range(8):
            tile = sheet.subsurface((i%4*96, i//4*96, 96, 96))
            if not tile.get_bounding_rect().width or pygame.mask.from_surface(tile,0).count() == 96*96:
                return None
            cells.append(pygame.transform.scale(tile, (size, size)))
        return cells, round(ax*scale), round(floor*scale)
    except (OSError, pygame.error, ValueError, KeyError, TypeError):
        return None


def pose(spell, age):
    # Contact poses survive a render frame even when a simulation tick crosses a beat.
    beats, offsets = spell.beats, spell.offsets
    i = bisect_right(beats, age) - 1
    if i < 0:
        u = age / beats[0]
        frame = min(3, int(u * (4 if len(beats) == 1 else 2)))
        dx = offsets[0]
        if spell.variant in (0, 4):
            dx -= (dx+104)*(1-u**1.4)
        return frame, dx, -1
    elapsed = age - beats[i]
    if i == len(beats)-1:
        progress = elapsed / (spell.duration-beats[i])
        frame = 4 + min(3, int(progress*4))
        return frame, offsets[i], elapsed
    u = max(0., (elapsed-.055)/(beats[i+1]-beats[i]-.055))
    dx = offsets[i] + (offsets[i+1]-offsets[i])*u*u*(3-2*u)
    phase = (i+u)/(len(beats)-1)
    return (2 if elapsed < .06 else 3) if len(beats)==2 else 2+round(phase*2), dx, elapsed


def _motion(key, spell, t, elapsed):
    """Uniform zoom and travel relative to the planted contact point."""
    school = spell.school
    if elapsed < 0:
        u = t/spell.beats[0]
        lift = sin(u*tau*.5)
        # Keep the casting mark still until the main shape starts to grow.
        scale = .78 + .22*u - .08*sin(u*tau)
        if spell.variant in (0,4):
            arc = dict(STORM=24, WATER=13, DARK=4, EARTH=8).get(school,8)
            return scale, 0, -arc*lift
        if spell.variant in (3,18,23):
            return scale, 0, -22*lift*u
        return scale, 0, 0
    i = bisect_right(spell.beats,t)-1
    if i+1 < len(spell.beats):
        u = elapsed/(spell.beats[i+1]-spell.beats[i])
        arc = sin(u*tau*.5)
        if spell.variant == 19:
            return 1+.1*arc, 0, -17*arc
        if spell.variant in (4,8,20,23):
            return 1-.12*arc, 0, -19*arc
        return 1-.11*arc, 0, -5*arc
    u = elapsed/(spell.duration-spell.beats[-1])
    # Elastic overshoot then a slower release, with the floor held fixed.
    kick = min(1.,elapsed/.14)
    scale = 1+.105*sin(kick*tau*.5)-.17*u
    drift = max(0.,(u-.22)/.78)
    if school in ('FIRE','WIND','LIGHT'):
        return scale, 9*drift, -21*drift
    if school == 'DARK':
        return scale-.24*drift, 0, -11*drift
    return scale, 0, 0


def _draw_sprite(layer, key, spell, t, confirmed):
    # These effects animate the entire subject, including its silhouette.
    if key in ('WATER_01', 'WATER_06', 'DARK_01', 'EARTH_03'):
        return False
    if key == 'FIRE_09':
        fire_dragon_detail.draw_reference(layer, t, spell.beats)
        index, _, elapsed = pose(spell, t)
        if confirmed and elapsed >= 0:
            hit = bisect_right(spell.beats,t)-1
            elemental_contact.draw(layer,200+spell.offsets[hit],elapsed,spell,hit==len(spell.beats)-1)
        return True
    if spell.variant+1 not in _ACTIVE_SPRITE_SLOTS or key not in _VFX_ANCHORS:
        return False
    data = frames(key)
    if data is None:
        return False
    cells, ax, floor = data
    index, dx, elapsed = pose(spell, t)
    x = 200+round(dx)
    scale, sx, sy = _motion(key,spell,t,elapsed)
    image = cells[index]
    if spell.variant in (0,4) and index < 4:
        ax = image.get_bounding_rect().centerx
    size = round(image.get_width()*scale)
    if size != image.get_width():
        # Sample the original cell exactly once. Scaling an already enlarged
        # frame again causes a crawling edge on the thinnest sprite lines.
        scale = size/image.get_width()
        tile = _sheet(key).subsurface((index%4*96,index//4*96,96,96))
        image = pygame.transform.scale(tile,(size,size))
    rect = image.get_rect(topleft=(x+round(sx-ax*scale), 204+round(sy-floor*scale)))
    if confirmed and elapsed >= 0:
        hit = bisect_right(spell.beats,t)-1
        elemental_contact.draw(layer, 200+spell.offsets[hit], elapsed, spell, hit==len(spell.beats)-1)
    layer.blit(image, rect)
    if confirmed and 0 <= elapsed < .085:
        ink = book.SCHOOLS[spell.school][2]
        r = round((1-elapsed/.085)*(6+spell.tier*2))
        pygame.draw.polygon(layer,ink,[(x-r,192),(x,192-r),(x+r,192),(x,194)])
        pygame.draw.line(layer,tuple((c+255)//2 for c in ink),(x-r//2,192),(x+r//2,192))
    return True


def contact(s, x, age, radius, color, tier, final, school, variant=None):
    if not 0 <= age < .46:
        return
    if variant == 2:
        room_quick._rake_03_contact(s, school, x, age, radius, tier, final)
        return
    weight = 1 + (.23*tier if final else -.21)
    travel = 1 - (1-min(1, age/.33))**3
    fade = 1-age/.46
    ink = (*color,round(244*fade))
    dark = tuple(c//4 for c in color)
    width = round(radius*(.32+.68*travel))
    # Elliptical pressure front runs along the ground. Carbon cracks persist.
    for i in range(9):
        a = i*tau/9+.18
        dx,dy = cos(a)*width, sin(a)*width*.18
        pts = [(x,201),(x+dx*.41,201+dy*.46),(x+dx*.59,198+dy*.48),(x+dx,201+dy)]
        pygame.draw.lines(s,(*dark,round(210*fade)),False,pts,3)
        pygame.draw.lines(s,ink,False,pts,1)
    pygame.draw.ellipse(s,ink,(x-width,194,width*2,15),max(1,round(4*fade)))
    if final:
        # Material-specific aftershock. Leave the middle open for enemy reactions.
        for side in (-1,1):
            for j in range(4):
                a = (j+1)*.27
                px = x+side*width*(.32+j*.19)
                h = (24+12*tier+7*sin(j*5))*fade
                if school in ('FIRE','ICE','EARTH'):
                    skew = side*(9 if school=='ICE' else 3 if school=='EARTH' else 9*sin(24*age+j))
                    w = 9 if school=='EARTH' else 2
                    top = 202-h*(1.4 if school=='ICE' else .75 if school=='EARTH' else 1.)
                    pygame.draw.polygon(s,ink,[(px-8,202),(px+skew-w,top+5),(px+skew+w,top),(px+7,202)])
                    pygame.draw.line(s,(*WHITE,round(225*fade)),(px,200),(px+skew,top+5),2)
                elif school in ('LIGHT','STORM'):
                    tip = (px+side*h*.43,193-h*1.5)
                    points = [(px,199),tip]
                    if school=='STORM':
                        points[1:1] = [(px+11*side,191-h*.4),(px+side*2,194-h*.7)]
                    pygame.draw.lines(s,ink,False,points,3)
                    pygame.draw.lines(s,(*WHITE,round(230*fade)),False,points,1)
                else:
                    bend = -1 if school=='DARK' else 1
                    pts = [(px+side*13*bend*sin(a+u*.19),200-h*u*.12) for u in range(10)]
                    pygame.draw.lines(s,ink,False,pts,3 if school=='WATER' else 1)
                    pygame.draw.circle(s,ink,pts[-1],max(1,round(fade*3)))
    if age < .105:
        # Keep the hit-confirm flash short so it reads as a contact point,
        # not a white fog over the creature's silhouette.
        pulse = 1-age/.105
        flash = tuple(min(255, c+75) for c in color)
        for i in range(10):
            a = i*tau/10+.09
            length = (21+(i*29)%35)*weight*pulse
            dx,dy = cos(a),sin(a)
            tip = (x+length*dx,191+length*dy*(.2 if dy>0 else 1.))
            ink = WHITE if i in (0,5) else flash if i%2 else color
            pygame.draw.polygon(s,ink,
                                [(x+dy*5,191-dx*5),tip,(x-dy*5,191+dx*5)])
        pygame.draw.circle(s,flash,(x,191),round(9*weight*pulse))
    for i in range(12+4*tier):
        u = age/.46
        dx = ((i*53)%133-66)*weight
        dy = (34+i*23%66)*weight
        px,py = x+dx*u*1.65, 197-4*u*(1-u)*dy
        size = (2+i%4)*fade
        pygame.draw.polygon(s,ink if i%3 else (*WHITE,round(255*fade)),
                            [(px-size,py),(px+size,py-size),(px-dx*.05,py+size*2)])


def draw(surface,key,x,y,t,facing,beast_hit=True,confirmed=True):
    spell = book.SPELLS[key]
    # Leave space for the incoming carriage and breakers beyond the usual frame.
    center = 240 if key in ('ICE_29','WATER_29') else 200
    if not 0 <= t < spell.duration or not -center < x < surface.get_width()+center:
        return
    school = spell.school
    color = book.SCHOOLS[school][2]
    paint = (room_matter if school in ('FIRE','ICE','STORM','WATER') else room_spirit).paint
    height = 288 if key in ('WATER_28','WATER_29') else 244
    layer = pygame.Surface((center*2+1,height),pygame.SRCALPHA)
    # Each marker is a warning for the next real impact, not a decorative target.
    for i, (beat,dx) in enumerate(zip(spell.beats,spell.offsets)):
        wait = beat-t
        if spell.variant != 7 and 0 < wait <= .42:
            r = round(spell.radius*(1+wait*.65))
            pygame.draw.ellipse(layer, (*color,round(200-300*wait)),(center+dx-r,198,2*r,9),1)
            break
    art = (room_quick,room_control,room_ultimates)[spell.tier]
    # Place spray, ice and dust behind the animal so its face stays legible.
    args = (layer,school,spell.variant,t,spell.beats,spell.offsets,color,paint)
    sprite_active = spell.variant < 27 and _draw_sprite(layer, key, spell, t, confirmed)
    material = spell_fx.BY_KEY.get(key)
    signature = material and spell.variant+1 in (1,3,6,10,14,20,27,28,29)
    if signature:
        i = bisect_right(spell.beats,t)
        prev = spell.beats[i-1] if i else 0
        end = spell.beats[i] if i<len(spell.beats) else spell.duration
        u = (t-prev)/(end-prev)
        k = min(1,t/.22) * (1-u**2 if i==len(spell.beats) else 1)
        pulse = max(0,1-min(abs(t-beat) for beat in spell.beats)/.23)**2
        seal_y = 172-24*sin(tau*.5*u)
        if spell.variant == 27 and school in spell_fx.LEGENDS:
            signature_fx.draw(layer,school,center,seal_y,t,k,pulse)
        else:
            dx = pose(spell,t)[1] if spell.variant < 27 and key != 'EARTH_03' else 0
            material[0].seal(layer,center+dx,seal_y,material[1],t,k,pulse)
    if spell.variant == 7:
        marks = familiar_marks if school in ('FIRE','ICE','STORM','WATER') else spirit_marks
        marks.draw(layer,school,t,spell.beats[0],beast_hit)
        age = t-spell.beats[0]
        if beast_hit and 0 <= age < .09:
            # A brief spark where the strike actually lands, beneath the silhouette.
            w = round(spell.radius*.36*(1-age/.09))
            ink = (255,185,33) if school == 'STORM' else color
            pygame.draw.polygon(layer,ink,[(200-w,194),(200,184),(200+w,194),(200,197)])
            pygame.draw.line(layer,WHITE,(200-w//2,192),(200+w//2,192),2)
        art.draw(*args, beast_hit=beast_hit)
    elif signature and not sprite_active:
        if confirmed and i and t-prev < .08:
            pygame.draw.circle(layer,WHITE,(center+spell.offsets[i-1],192),4)
    elif not sprite_active:
        art.draw(*args)
        if school == 'FIRE':
            from fire_art import fire
            for beat,dx in zip(spell.beats,spell.offsets):
                age = t-beat
                if confirmed and 0 <= age < .18:
                    r = 48*(1-age/.18)
                    fire(layer,'nova',200+dx,192,r,r,age)
        else:
            for i, (beat,dx) in enumerate(zip(spell.beats,spell.offsets)):
                contact(layer,200+dx,t-beat,spell.radius,color,spell.tier,
                        i==len(spell.beats)-1,school,spell.variant)
    if facing<0:
        layer = pygame.transform.flip(layer,True,False)
    fade = .12 if key == 'WIND_08' and beast_hit else .34
    layer.set_alpha(round(255*min(1,t/.055,(spell.duration-t)/fade)))
    surface.blit(layer,(round(x)-center,round(y)-204))
