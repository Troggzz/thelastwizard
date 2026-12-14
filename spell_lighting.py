"""A short, local exposure change at contact. No alpha flash over the HUD."""
from functools import lru_cache
import pygame
import room_book

INK = {'Q':(92,173,255),'E':(253,109,41),'R':(176,66,237),'METEOR':(253,119,41),
       'DRAGON':(53,194,252),'CHAINS':(239,165,70),'GRAVITY':(173,88,248),
       'SWORDS':(143,208,243),'J':(255,192,82),'SOUL':(59,250,183)}


def _ink_for_key(key):
    """Keep contact lighting available for any school ID, including future slots."""
    if key in INK:
        return INK[key]
    school = key.split('_', 1)[0]
    entry = room_book.SCHOOLS.get(school)
    return entry[2] if entry else (192, 186, 224)


@lru_cache(maxsize=40)
def _halo(color, radius):
    light=pygame.Surface((radius*2,radius*2))
    for i in range(radius,0,-2):
        falloff=(1-i/radius)**2
        pygame.draw.circle(light,tuple(round(c*falloff) for c in color),(radius,radius),i)
    return light


def draw(g,s,spells):
    cues=[]
    for key,x,y,age,facing in g.accents:
        strength = .28 if key=='J' else .44 if key=='SWORDS' else .85
        cues.append((strength*(1-age/.28),x,y-10,_ink_for_key(key),key))
    for spell in g.spell_sequences:
        key = spell['key']
        if key not in spells:
            continue
        _,_,color,times,_=spells[key]
        age = spell['age']
        elapsed = min((age-hit for hit in times if age>=hit),default=age-times[0])
        if elapsed<0:
            power = .38*max(0,1+elapsed/.38)**2
        else:
            power = (1 if elapsed<.04 else 1-(elapsed-.04)/.33)
        wx = spell['x']
        if key in room_book.SPELLS:
            spec = room_book.SPELLS[key]
            if elapsed >= 0 and not spell.get('confirmed'):
                continue
            if spec.variant == 7:
                # The combat resolver sets this flag only on a successful strike.
                if not spell.get('beast_hit') or not 0 <= elapsed < .21:
                    continue
                power = 1-(elapsed/.21)**.75
                if spec.school == 'STORM':
                    color = (255,189,39)
                if spec.school in ('WATER','EARTH','STORM'):
                    wx += spell['facing']*spec.radius*.5*(1-power)
            index = max(0,spell['next_hit']-1)
            wx += spec.offsets[index]*spell['facing']
            if index < len(times)-1:
                power *= .7
        cues.append((power,wx,188 if spell.get('beast_hit') else 165,color,key))
    if g.souls.seal and g.souls.ally:
        cues.append((.76*max(0,1-abs(g.souls.seal-.51)/.32),g.souls.ally.summon_x,174,INK['SOUL'],'SOUL'))
    if not cues:
        return
    power,wx,y,color,key = max(cues,key=lambda cue:cue[0])
    if power<=0 or not -90<wx-g.camera_x<570:
        return
    cx,cy=round(wx-g.camera_x),round(y)
    beast = key in room_book.SPELLS and room_book.SPELLS[key].variant == 7
    if beast:
        # Push the scenery into shadow for the impact hold, then restore it.
        shade = 255-round(91*power)
        s.fill((shade,shade,shade+round(20*power)),(0,0,480,215),special_flags=pygame.BLEND_RGB_MULT)
    else:
        shade=255-round(47*power)
        s.fill((shade,shade,min(255,shade+8)),(0,0,480,215),special_flags=pygame.BLEND_RGB_MULT)
    radius=43 if key=='J' else 99 if beast else 86
    src=_halo(color,radius)
    light=src.copy()
    # The sprite carries its own highlights. Bounce just a little colour off
    # the scenery, below the action, so horn and jaw silhouettes stay dark.
    gain=round(power*(67 if beast else 83))
    light.fill((gain,)*3,special_flags=pygame.BLEND_RGB_MULT)
    if beast:
        # Pool the light along the floor, leaving room for the beast's head.
        light=pygame.transform.scale(light,(radius*2,76))
        s.blit(light,(cx-radius,cy-38),(0,0,2*radius,209-cy+38),special_flags=pygame.BLEND_RGB_ADD)
        return
    visible = pygame.Rect(0,0,2*radius,215-cy+radius)
    s.blit(light,(cx-radius,cy-radius),visible,special_flags=pygame.BLEND_RGB_ADD)
