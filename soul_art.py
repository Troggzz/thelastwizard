"""Boss soul transfer and allied guardian sprites, in world camera coordinates."""
from functools import lru_cache
from math import cos, pi, sin, tau

import pygame


INK = (12, 40, 59)
JADE = (21, 150, 141)
MINT = (99, 246, 200)
PEARL = (199, 255, 216)


def _ease(t):
    t = min(1., max(0., t))
    return t*t*(3-2*t)


@lru_cache(maxsize=48)
def _spirit(sprite, left):
    """Keep each boss's painted detail under a jade edge, never tint the source."""
    bounds = sprite.get_bounding_rect(min_alpha=32)
    if not bounds:
        return pygame.Surface((1, 1), pygame.SRCALPHA)
    ratio = min(46/bounds.w, 36/bounds.h)
    size = (max(1, round(bounds.w*ratio)), max(1, round(bounds.h*ratio)))
    body = pygame.transform.scale(sprite.subsurface(bounds), size)
    if left:
        body = pygame.transform.flip(body, True, False)
    body.fill((143, 218, 212), special_flags=pygame.BLEND_RGB_MULT)
    body.fill((0, 36, 35), special_flags=pygame.BLEND_RGB_ADD)
    mask = pygame.mask.from_surface(body, 95)
    edge = mask.to_surface(setcolor=(*JADE, 255), unsetcolor=(0, 0, 0, 0))
    out = pygame.Surface((size[0]+2, size[1]+2), pygame.SRCALPHA)
    for off in ((1, 2), (0, 1), (2, 1)):
        out.blit(edge, off)
    edge.fill(MINT, special_flags=pygame.BLEND_RGB_MAX)
    out.blit(edge, (1, 0))
    out.blit(body, (1, 1))
    return out


def _shard(s, x, y, r, color):
    x, y = round(x), round(y)
    pygame.draw.polygon(s, color, ((x, y-2*r), (x+r, y), (x, y+r), (x-r, y)))


def draw_capture(g, s, boss, progress):
    """Lift a recognizable imprint, arc to the casting staff, then close its seal."""
    if not 0 < progress < 1:
        return
    p = g.player
    sx, sy = int(boss.x-g.camera_x)+21, 143
    tx = int(p.x+6-g.camera_x)+p.facing*17
    ty = int(p.y+22)-55
    lift = _ease(progress/.28)
    fly = _ease((progress-.24)/.60)
    arc = min(61, 22+abs(tx-sx)*.16)

    def point(u, drift=0):
        return (round(sx+(tx-sx)*u + sin(pi*u)*drift),
                round(sy+(ty-sy)*u - 27*lift*(1-u) - arc*4*u*(1-u)))

    # A dotted thread travels from the staff to the rising imprint.
    if .14 < progress < .84:
        lead = 1-(1-fly)*_ease((progress-.14)/.23)
        for j in range(10):
            q = (j*.1+progress*1.1)%1
            start = lead+(1-lead)*q
            end = min(1., start+(1-lead)*.052)
            if end-start > .002:
                pygame.draw.line(s, INK, point(start), point(end), 3)
                pygame.draw.line(s, MINT, point(start), point(end), 1)
    # Leave a tapering wake behind the imprint. Fragments lag on separate
    # paths and catch the staff after the solid shape has been absorbed.
    if 0 < fly and progress < .93:
        tail = max(0., fly-.26*(1-_ease((progress-.74)/.19)))
        for drift, color, width in ((0, INK, 4), (0, JADE, 2), (5, MINT, 1)):
            path = [point(tail+(fly-tail)*i/16, drift) for i in range(17)]
            pygame.draw.lines(s, color, False, path, width)
    for j in range(17):
        u = (progress-.035-j*.018)/.59
        if 0 < u < 1:
            a = j*2.4 + u*5
            r = (12+j%5*4)*(1-u)
            x, y = point(_ease(u), 9*sin(a))
            _shard(s, x+r*cos(a), y+r*sin(a), 1+j%2, (MINT, JADE, PEARL)[j%3])

    if progress < .84:
        x, y = point(fly)
        sprite = _spirit(g.boss_sprites[boss.style][0], tx < sx)
        scale = (1.42-.55*fly)*(1-_ease((progress-.67)/.17))
        size = tuple(max(1, round(n*scale)) for n in sprite.get_size())
        image = pygame.transform.scale(sprite, size)
        image.set_alpha(round(240*_ease(progress/.12)))
        s.blit(image, image.get_rect(center=(x, y)))
    if progress > .51:
        power = _ease((progress-.51)/.26)*(1-_ease((progress-.83)/.17))
        radius = round(20*power)
        if radius >= 3:
            for j in range(4):
                a = j*pi/2 + tau*progress
                path = [(tx+round(radius*cos(a+i*.15)), ty+round(radius*sin(a+i*.15)))
                        for i in range(8)]
                pygame.draw.lines(s, JADE, False, path, 2)
                _shard(s, *path[0], 1 if radius < 12 else 2, MINT)
            _shard(s, tx, ty, max(1, radius//5), PEARL)


def draw_guardian(g, s, a):
    """Draw the allied boss below its HUD. Attack contact is at .20 remaining."""
    x = round(a.x+a.w/2-g.camera_x)
    y = round(a.y+a.h)
    if not -40 < x < s.get_width()+40:
        return
    t, facing = a.anim_time, a.direction
    frame = 0
    lunge = 0.
    if a.attack_anim > 0:
        frame = 1 if a.attack_anim > .24 else 2
        lunge = _ease((.34-a.attack_anim)/.14)*_ease(a.attack_anim/.20)
    image = _spirit(g.boss_sprites[a.boss_style][frame], facing < 0)
    if a.hurt_timer > 0:
        image = image.copy()
        image.fill((78, 40, 22), special_flags=pygame.BLEND_RGB_ADD)
    pygame.draw.ellipse(s, INK, (x-16, y-3, 32, 5))
    pygame.draw.ellipse(s, JADE, (x-14, y-3, 28, 4), 1)
    for j in range(5):
        f = (t*1.25+j*.2)%1
        px = x+(-1 if j%2 else 1)*(13+4*sin(j+f*pi))
        _shard(s, px, y-2-23*f, 1, MINT if f < .55 else JADE)
    foot = y-3-round((1-lunge)*2*sin(t*5))
    s.blit(image, image.get_rect(midbottom=(x+round(6*facing*lunge), foot)))
