"""Pixel joystick for the mirrored wrist, on the 480 × 270 playfield."""
from functools import lru_cache
import math

import pygame

from balance_config import DASH_COOLDOWN


_INK = (7, 15, 28)
_GOLD = (255, 225, 131)
_COOL = (197, 168, 255)
_RIM = tuple((round(24 * math.sin(i*math.tau/96)), -round(24 * math.cos(i*math.tau/96)))
             for i in range(97))


@lru_cache(maxsize=1)
def _base():
    pad = pygame.Surface((54, 54), pygame.SRCALPHA)
    for radius, color in ((26, (*_INK, 200)), (25, (135, 192, 210, 230)),
                          (24, (10, 23, 40, 211)), (17, (23, 44, 65, 182)),
                          (9, (38, 70, 91, 190))):
        pygame.draw.circle(pad, color, (27, 27), radius)
    for start, end in (((11, 27), (43, 27)), ((27, 11), (27, 43))):
        pygame.draw.line(pad, (99, 143, 169, 170), start, end)
    return pad


def _chevron(surface, x, y, u, v, color):
    pygame.draw.lines(surface, color, False, ((x-2*u-2*v, y-2*v+2*u), (x, y),
                                             (x-2*u+2*v, y-2*v-2*u)), 2)


def draw(surface, navigation, cooldown, *, training=False):
    """Draw while calibrated. Input state and the cooldown clock belong to the game."""
    if not navigation or navigation.get('center') is None:
        return
    x, y = 37, 171 if training else 173
    surface.blit(_base(), (x-27, y-27))
    dx, dy = navigation.get('move', 0.), navigation.get('stick_y', 0.)
    travel = 10 / max(1., math.hypot(dx, dy))
    kx, ky = x+round(dx*travel), y+round(dy*travel)
    locked = navigation.get('dash_locked', False)
    progress = navigation.get('dash_progress', 0.)
    if cooldown > 0 or progress > 0:
        # A rising gold rim charges the dash. Violet drains while it recovers.
        amount = cooldown / DASH_COOLDOWN if cooldown > 0 else progress
        arc = [(x+u, y+v) for u,v in _RIM[:1+max(1,round(96*min(amount,1.)))]]
        pygame.draw.lines(surface, _COOL if cooldown > 0 else _GOLD, False, arc, 2)

    for u,v in ((-1,0), (1,0), (0,-1), (0,1)):
        active = dx*u+dy*v > (.08 if u else .28)
        _chevron(surface, x+21*u, y+21*v, u, v, _GOLD if active else (148, 188, 204))

    # Keep the thumb's displacement visible even when dash is on cooldown.
    pygame.draw.circle(surface, _INK, (kx,ky+1), 8)
    pygame.draw.circle(surface, _GOLD if locked else (217, 252, 255), (kx,ky), 7)
    pygame.draw.circle(surface, (126, 72, 37) if locked else (31, 92, 122), (kx,ky), 6)
    pygame.draw.circle(surface, (223, 139, 60) if locked else (67, 183, 196), (kx-1,ky-1), 5)
    if locked:
        # Point back toward neutral to show that the wrist must be released.
        side = 1 if dx >= 0 else -1
        pygame.draw.line(surface, _INK, (kx-3,ky), (kx+2,ky), 2)
        _chevron(surface, kx-3*side, ky, -side, 0, _INK)
    else:
        pygame.draw.circle(surface, (165, 249, 235), (kx-2,ky-2), 3)
        surface.fill((237, 255, 248), (kx-3,ky-4,3,2))
