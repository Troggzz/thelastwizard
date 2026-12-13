"""Prepare small combat sprites once, at the game's native pixel resolution."""
from functools import lru_cache
import json

import pygame


def _curve(power, gain):
    return bytes(min(255, round(gain * (i / 255) ** power)) for i in range(256))


# Lift dark cloth and cool the wood shadows while keeping bright spell cores.
_CLOTH = (_curve(.88, 277), _curve(.86, 268), _curve(.86, 304))
_BARK = (_curve(1.08, 279), _curve(.99, 291), _curve(.75, 255))
_ARMOR = (_curve(.99, 275), _curve(.98, 277), _curve(.95, 282))
_ALPHA = bytes(max(0, min(255, (a - 43) * 2)) for a in range(256))


def clean_edges(image, frame=''):
    """Remove baked matte from a newly scaled enemy frame before mirroring it."""
    w,h = image.get_size()
    if frame.startswith('ma_vuong_hoa_nguc_4_'):
        # The upper half of the eruption contains an opaque red backdrop.
        # Fade its low-energy pixels away, leaving the incandescent jet intact.
        for y in range(round(h*.77)):
            floor = round(255*max(0,y/h-.59)/.18)
            for x in range(w):
                r,g,b,a = image.get_at((x,y))
                if a and r < 137:
                    image.set_at((x,y),(r,g,b,min(a,max(floor,(r-51)*3))))
    elif frame.startswith('cu_long_bang_gia_5_'):
        # Fade the rectangular backdrop at both shoulders of the crystal.
        for y in range(round(h*.49)):
            for x in range(round(w*.30),round(w*.72)):
                r,g,b,a = image.get_at((x,y))
                if a and b < 205:
                    depth = min(1., max(0., (y/h-.18)/.31))
                    beam = max(0., 1-abs(x/w-.50)/.16)
                    alpha = max(depth**2, (b-145)/60, beam * y/h)
                    image.set_at((x,y),(r,g,b,round(a*alpha)))
    # Only tint near-white samples touching transparency. Never key out the
    # whole white palette, which would also erase eyes and spell cores.
    coverage = pygame.mask.from_surface(image,80)
    pale = pygame.mask.from_threshold(image,(255,255,255,255),(30,30,30,90))
    for rect in pale.get_bounding_rects():
        for y in range(rect.top,rect.bottom):
            for x in range(rect.left,rect.right):
                if not pale.get_at((x,y)):
                    continue
                neighbors = [(u,v) for u,v in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))
                             if 0<=u<w and 0<=v<h and coverage.get_at((u,v))]
                if len(neighbors)==4:
                    continue
                pixel = image.get_at((x,y))
                if not neighbors:
                    pixel.a = 0
                else:
                    # Pick up the hue of the adjacent armor, fire or frost.
                    tint = max((image.get_at(p) for p in neighbors),
                               key=lambda c:max(c[:3])-min(c[:3]))
                    pixel = pixel.lerp(tint,.56)
                    pixel.a = min(pixel.a,190)
                image.set_at((x,y),pixel)
    return image


def _prepare(raw, size, palette, light):
    # Average coverage before snapping the edge. A single nearest sample can
    # otherwise erase the staff shaft, pupils and narrow branches between poses.
    scaled = pygame.transform.smoothscale(raw.premul_alpha(), size)
    data = bytearray(pygame.image.tobytes(scaled, 'RGBA'))
    for i, lut in enumerate((*palette, _ALPHA)):
        data[i::4] = data[i::4].translate(lut)
    body = pygame.image.frombytes(bytes(data), size, 'RGBA')
    # Reinstate local contrasts lost in averaging fabric folds and facial detail.
    soft = pygame.transform.smoothscale(body, tuple(max(1, d // 2) for d in size))
    soft = pygame.transform.smoothscale(soft, size)
    hi, lo = body.copy(), soft.copy()
    hi.blit(soft, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
    lo.blit(body, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
    for layer, blend in ((hi, pygame.BLEND_RGB_ADD), (lo, pygame.BLEND_RGB_SUB)):
        layer.fill((175, 175, 175), special_flags=pygame.BLEND_RGB_MULT)
        body.blit(layer, (0, 0), special_flags=blend)
    if palette is not _CLOTH:
        clean_edges(body)
    mask = pygame.mask.from_surface(body, 96)
    ink = mask.to_surface(setcolor=(20, 13, 33, 225), unsetcolor=None)
    rim = mask.to_surface(setcolor=(*light, 165), unsetcolor=None)
    sprite = pygame.Surface(size, pygame.SRCALPHA)
    sprite.blit(ink, (0, 1))
    sprite.blit(ink, (1, 0))
    sprite.blit(ink, (-1, 0))
    if palette is _CLOTH:
        sprite.blit(rim, (0, -1))
    sprite.blit(body, (0, 0))
    return sprite


def mage(frame, height=49):
    size = (max(1, int(frame.get_width() * height / frame.get_height())), height)
    return _prepare(frame, size, _CLOTH, (185, 152, 255))


# Position of the visible eye on each native frame. The canopy and shoulders
# move independently during the slam, so a fixed offset would drift off the face.
_TREE_EYES = {
    'move': [(16,13),(16,13),(17,14),(19,14),(18,13),(19,13),(15,13),(16,13)],
    'idle': [(18,14),(18,14),(17,14),(17,14),(17,14),(17,14)],
    'attack': [(18,13),(18,13),(16,14),(14,14),(19,13),(19,14),(19,13),(18,13)],
    'hurt': [(17,12),(19,9),(22,8),(17,10)],
}


def enemy(raw, size, key):
    if key in {f'skeleton-fire-attack-{i}' for i in range(3,7)}:
        # These four atlas crops include slivers of the adjacent pose. Remove
        # only disconnected islands on the border, before filtering the image.
        raw = raw.copy()
        for box in pygame.mask.from_surface(raw,50).get_bounding_rects():
            if (box.left == 0 or box.right == raw.get_width()) and box.width < raw.get_width()*.1:
                raw.fill((0,0,0,0), box.inflate(3,3))
    if key.startswith('tree-'):
        sprite = _prepare(raw, size, _BARK, (195, 220, 95))
        _, state, index = key.split('-')
        poses = _TREE_EYES.get(state, ())
        if int(index) < len(poses):
            x, y = poses[int(index)]
            pygame.draw.line(sprite, (48, 24, 18), (x-2,y+1), (x+2,y-1), 3)
            pygame.draw.line(sprite, (184, 255, 42), (x-1,y+1), (x+1,y))
            sprite.set_at((x,y), (254, 255, 183))
            sprite.set_at((x-4,y), (193, 248, 71))
        return sprite
    rim = ((255, 162, 82) if '-fire-' in key else (135, 228, 255) if '-ice-' in key
           else (255, 217, 122) if '-lightning-' in key else (209, 158, 255))
    return _prepare(raw, size, _ARMOR, rim)


@lru_cache(maxsize=2)
def enemy_frames(folder):
    frames = {}
    for key, meta in json.loads((folder / 'frames.json').read_text()).items():
        raw = pygame.image.load(str(folder / (key + '.png'))).convert_alpha()
        scale = 39 / meta.get('refHeight', 192)
        size = tuple(max(1, round(d * scale)) for d in raw.get_size())
        image = enemy(raw, size, key)
        frames[key] = (image, pygame.transform.flip(image, True, False),
                       round(meta.get('ax', 0) * scale), round(meta.get('ay', 0) * scale))
        if key.startswith('knight-'):
            # Frost guard shares the knight's pose and pivot. Shift only the
            # violet trim and enchantment, preserving metal, eyes and shadows.
            ice = image.copy()
            for y in range(size[1]):
                for x in range(size[0]):
                    r,g,b,a = image.get_at((x,y))
                    if a and b-g>12 and r>g and b>60:
                        ice.set_at((x,y),(g,min(255,round(r*1.14)),min(255,b+21),a))
            frames[key.replace('knight-', 'knight-ice-', 1)] = (
                ice, pygame.transform.flip(ice, True, False), *frames[key][2:])
    for state, count in [('move', 8), ('attack', 6), ('hurt', 3), ('death', 6)]:
        for i in range(count):
            image = _bat(state, i)
            frames[f'bat-{state}-{i}'] = image, pygame.transform.flip(image, True, False), 24, 44
    for state,count in [('idle',6),('move',8),('attack',8),('hurt',4),('death',6)]:
        for i in range(count):
            image = _mushroom(state,i)
            frames[f'mushroom-{state}-{i}'] = image, pygame.transform.flip(image,True,False), 32, 44
    return frames


def _mushroom(state, i):
    """A forest guardian. Its cap dips as the forward fist lands on frame 4."""
    image = pygame.Surface((64,46),pygame.SRCALPHA)
    ink, dark, bark = (29,17,34), (71,37,45), (132,74,45)
    honey, pale = (234,161,72), (255,228,146)
    def shape(color, *points):
        pygame.draw.polygon(image,color,[(cx+x,cy+y) for x,y in points])
    def dot(c,x,y,r=1):
        pygame.draw.circle(image,c,(cx+x,cy+y),r)
    step = (0,2,3,2,0,-2,-3,-2)[i] if state=='move' else 0
    lunge = (0,-2,-4,-3,7,6,3,1)[i] if state=='attack' else 0
    collapse = (0,2,6,10,14,18)[i] if state=='death' else 0
    cx = 32-lunge+(4-i if state=='hurt' else 0)
    cy = 28+collapse-(abs(step)//2 if step else int(i in (2,3)))
    if state=='death':
        image.set_alpha(255-45*i)
    for side in (-1,1):
        dx=side*(5+step)
        dy=12+abs(step)//2-(2 if step*side<0 else 0)
        dot(ink,dx,dy,4); dot(bark,dx,dy,3); dot(honey,dx-1,dy-1,2)
    shape(ink,(-9,-6),(8,-7),(11,7),(5,13),(-6,13),(-10,7))
    shape(bark,(-7,-6),(6,-5),(8,7),(4,11),(-5,11),(-8,7))
    shape(honey,(-7,0),(1,1),(5,8),(2,11),(-4,10),(-7,7))
    shape(dark,(-8,-4),(6,-4),(4,4),(-2,7),(-8,4))
    for eye in (-6,0):
        dot(ink,eye,2,3); dot((247,199,66),eye,2,2);dot((255,252,188),eye-1,1)
    for side in (1,-1):
        dx=side*10-(max(0,lunge)*3//2 if side<0 else 0)
        dy=6+(step*side//2)-(4 if side<0 and lunge>3 else 0)
        pygame.draw.line(image,ink,(cx+side*6,cy+4),(cx+dx,cy+dy),6)
        dot(ink,dx,dy,5);dot(bark,dx,dy,4);dot(honey,dx-1,dy-2,2)
    cy += 2 if lunge>3 else 0
    shape(ink,(-18,-2),(-16,-9),(-11,-13),(-7,-19),(2,-20),(9,-17),(13,-10),(17,-6),(17,-1),(8,1),(-5,-2),(-13,0))
    shape(dark,(-16,-3),(-11,-9),(12,-8),(15,-2),(8,-1),(-5,-4))
    shape((156,40,41),(-16,-5),(-13,-10),(-9,-13),(-6,-17),(2,-18),(8,-15),(13,-8),(15,-4),(5,-6),(-6,-7))
    shape((226,64,37),(-15,-6),(-11,-11),(-6,-17),(2,-18),(7,-15),(9,-10),(0,-9),(-5,-8))
    shape((255,124,48),(-13,-8),(-6,-16),(2,-17),(-4,-14),(-6,-11))
    for x,y,r in ((-8,-11,2),(-2,-15,2),(4,-12,3),(11,-7,1),(-13,-7,1)):
        dot(honey,x,y,r);dot(pale,x,y-1,max(1,r-1))
    shape(ink,(1,-17),(3,-24),(7,-26),(7,-22),(13,-23),(10,-18),(5,-16))
    shape((89,150,56),(3,-18),(4,-23),(6,-24),(6,-20),(11,-22),(8,-18))
    dot((183,217,78),4,-22); dot((183,217,78),8,-20)
    return image


def _bat(state, index):
    """A garnet cave bat. Wing joints fold in before its diving bite."""
    image = pygame.Surface((48, 44), pygame.SRCALPHA)
    beat = (-8, -5, 0, 6, 9, 5, 0, -6)[index]
    dive = (0, -2, 3, 7, 4, 1)[index] if state == 'attack' else 0
    x = 24 - dive
    y = 22 + beat // 4 + dive
    if state == 'death':
        y += index * 4
        image.set_alpha(255 - index * 46)
    outline = (24, 14, 46)
    for side in (-1, 1):
        def point(u, v):
            return x + side * u, y + v
        wrist = point(11, -9 + beat // 2)
        tip = point(22 - abs(beat) // 2, -3 + beat)
        wing = [point(3, -3), wrist, tip, point(17, 4 + beat), point(14, 3 + beat // 2),
                point(12, 9 + beat // 2), point(8, 6 + beat // 3), point(5, 10), point(2, 4)]
        pygame.draw.polygon(image, (115, 36, 107), wing)
        pygame.draw.polygon(image, (205, 58, 123), [wrist, tip, wing[4], wing[5], point(8, 0)])
        pygame.draw.lines(image, outline, True, wing, 2)
        pygame.draw.lines(image, (198, 142, 246), False, wing[:3])
        for joint in (3, 5, 7):
            pygame.draw.line(image, (74, 36, 100), wrist, wing[joint])
        ear = [point(7, -11), point(1, -5), point(5, 1)]
        pygame.draw.polygon(image, (255, 134, 150), ear)
        pygame.draw.polygon(image, outline, ear, 2)
    pygame.draw.ellipse(image, outline, (x-7, y-6, 14, 16))
    pygame.draw.ellipse(image, (95, 63, 153), (x-6, y-5, 11, 9))
    pygame.draw.ellipse(image, (147, 113, 197), (x-5, y-5, 8, 4))
    pygame.draw.ellipse(image, outline, (x-6, y-2, 10, 6))
    for dx in (-5, 0):
        pygame.draw.rect(image, (255, 100, 56), (x+dx, y, 3, 2))
        image.set_at((x+dx, y), (255, 255, 183))
        pygame.draw.line(image, (255, 231, 216), (x+dx+1, y+4), (x+dx+1, y+5+max(0, dive//3)))
    return image


@lru_cache(maxsize=320)
def spirit(image):
    ghost = pygame.transform.grayscale(image)
    ghost.fill((75, 222, 227), special_flags=pygame.BLEND_RGB_MULT)
    ghost.fill((15, 77, 89), special_flags=pygame.BLEND_RGB_ADD)
    rim = pygame.mask.from_surface(image).to_surface(setcolor=(125, 255, 219), unsetcolor=None)
    result = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    result.blit(rim, (0, -1))
    result.blit(ghost, (0, 0))
    result.set_alpha(211)
    return result


def pose(enemy,prefix,clips):
    """Adapt the source clip contact indices to our 140 ms wind-up / 200 ms recovery."""
    if enemy.dead:
        state = 'death'
    elif enemy.frozen>0 or enemy.stagger>0:
        state = 'hurt'
    elif enemy.attack_anim>0:
        state = 'attack'
    elif enemy.hurt_timer>0:
        state = 'hurt'
    elif enemy.moving or prefix=='bat':
        state = 'move'
    else:
        state = 'idle'
    if f'{prefix}-{state}' not in clips:
        state = 'move' if f'{prefix}-move' in clips else 'idle'
    count = len(clips.get(f'{prefix}-{state}',()))
    if count<2:
        return state,0
    if state=='attack':
        contact = 2 if prefix.startswith('slime-') and count==8 else 4 if count==8 else 3
        elapsed = .20-enemy.attack_anim
        if elapsed<0:
            index = min(contact-1,int((.14+elapsed)/.14*contact))
        elif elapsed<.075:
            index = contact
        else:
            index = contact+1+int((elapsed-.075)/.125*(count-contact-1))
    elif state=='death':
        index = int((1-enemy.death_timer/.85)*count)
    elif state=='hurt':
        index = int((1-enemy.hurt_timer/.18)*count)
    elif prefix=='bat':
        index = int(enemy.anim_time*15)%count
    elif state=='move':
        stride = 31 if prefix=='tree' else 26 if prefix.startswith('slime-') else 34
        index = int(enemy.walk_distance/stride*count)%count
    else:
        index = int(enemy.anim_time/.18+enemy.patrol_phase)%count
    return state,max(0,min(count-1,index))
