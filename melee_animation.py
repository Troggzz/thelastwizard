"""Staff strike pose and timing shared by gameplay and rendering."""
import math
import pygame

DURATION = .30
COOLDOWN = .46
CONTACT = .085
_bodies = {}

def lean(age):
    if age < .055: return -2
    if age < .12: return 3
    return round(3 * max(0., (DURATION-age)/.18))

def body(sprite, facing):
    key = (id(sprite), facing)
    if key not in _bodies:
        clean = sprite.copy()
        w, h = clean.get_size()
        # Idle sprite's raised staff lies outside the robe/head silhouette.
        points = [(w*.72,0),(w,0),(w,h*.83),(w*.67,h*.83),(w*.72,h*.46)]
        if facing < 0: points = [(w-x,y) for x,y in points]
        pygame.draw.polygon(clean,(0,0,0,0),points)
        _bodies[key] = clean
    return _bodies[key]

def draw_weapon(surface, x, foot, age, facing):
    # Three held poses separated by a fast accelerating arc through contact.
    if age < .055:
        angle = -2.0 - .35*(age/.055)
    elif age < CONTACT:
        u = (age-.055)/(CONTACT-.055)
        angle = -2.35 + 2.50*u*u
    elif age < .135:
        angle = .15 + .75*((age-CONTACT)/(.135-CONTACT))
    else:
        u = min(1.,(age-.135)/(DURATION-.135))
        angle = .90 - 2.0*(u*u*(3-2*u))
    hand = (round(x+facing*(6+lean(age))), foot-22)
    tip = (round(hand[0]+facing*math.cos(angle)*30),round(hand[1]+math.sin(angle)*30))
    butt = (round(hand[0]-facing*math.cos(angle)*8),round(hand[1]-math.sin(angle)*8))
    pygame.draw.line(surface,(33,20,45),butt,tip,5)
    pygame.draw.line(surface,(128,81,74),butt,tip,3)
    pygame.draw.line(surface,(233,187,121),butt,tip,1)
    pygame.draw.polygon(surface,(102,54,166),[(tip[0],tip[1]-5),(tip[0]+4,tip[1]),(tip[0],tip[1]+5),(tip[0]-4,tip[1])])
    pygame.draw.line(surface,(244,224,255),(tip[0],tip[1]-3),(tip[0],tip[1]+1),2)
    pygame.draw.circle(surface,(234,185,154),hand,2)
