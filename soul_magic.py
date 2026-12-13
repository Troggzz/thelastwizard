"""Player-earned soul charge, one allied monster and its summoning seal."""
import math
from dataclasses import dataclass
import pygame
from spell_specs import PLAYER_REACH

KINDS = ('goblin', 'skeleton', 'slime', 'bat', 'ice', 'demon')
MINT = (120, 255, 209)
COST = 3


@dataclass
class Souls:
    kills: int = 0
    charge: int = 0
    imprint: tuple = ()
    ally: object = None
    seal: float = 0.
    origin: float = 0.

    @property
    def percent(self):
        return min(100, 50 + 10 * (self.kills // 8))

    def save(self):
        return {'kills': self.kills, 'charge': self.charge, 'imprint': self.imprint}

    @classmethod
    def load(cls, data):
        if not isinstance(data, dict):
            return cls()
        try:
            result = cls(max(0, int(data.get('kills', 0))))
            values = data.get('imprint')
            if (isinstance(values, list) and len(values) == 6 and values[0] in KINDS
                    and all(isinstance(n, (int, float)) and 0 < n <= 1000 for n in values[1:])):
                result.imprint = tuple(values)
                result.charge = min(COST, max(0, int(data.get('charge', 0))))
            return result
        except (ValueError, TypeError, OverflowError):
            return cls()

    def collect(self, enemy):
        previous = self.percent
        self.kills += 1
        self.charge = min(COST, self.charge + 1)
        self.imprint = (enemy.kind, enemy.max_hp, enemy.damage, enemy.speed, enemy.w, enemy.h)
        a = self.ally
        if a and self.percent != previous:
            new_hp = self.scale(a.source_hp)
            a.hp += new_hp - a.max_hp
            a.max_hp, a.damage = new_hp, self.scale(a.source_damage)

    def scale(self, value):
        return max(1, math.ceil(value * self.percent / 100))

    def summon(self, g, enemy_type):
        if self.charge < COST or not self.imprint:
            g.say(f'Cần hạ thêm {COST-self.charge} quái để gọi hồn.', 1.4)
            return
        p = g.player
        kind, hp, damage, speed, w, h = self.imprint
        x = min(g.world_w - w, max(0, p.x + p.facing * 42))
        self.ally = a = enemy_type(x, 200-h, kind, self.scale(hp), self.scale(hp),
                                   max(82, speed), self.scale(damage), w, h, p.facing)
        a.source_hp, a.source_damage = hp, damage
        self.seal, self.origin, self.charge = .84, x+w/2, 0
        g.campaign.intro_safe = False
        g.cast_pose = .4
        g.last_cast_key = 'SOUL'
        g.presentation.sound('soul')
        g.burst(self.origin, 194, MINT, 15)

    def hurt(self, g, amount):
        a = self.ally
        if not a or self.seal > .5:
            return
        a.hp -= amount
        a.hurt_timer = .14
        g.burst(a.x+6, a.y+5, MINT, 5)
        if a.hp <= 0:
            g.burst(a.x+6, a.y, MINT, 18)
            self.ally = None

    def tick(self, g, dt):
        self.seal = max(0, self.seal-dt)
        a = self.ally
        if not a or self.seal > .5:
            return
        a.anim_time += dt
        a.hurt_timer = max(0, a.hurt_timer-dt)
        a.attack_cooldown = max(0, a.attack_cooldown-dt)
        before = a.attack_anim
        a.attack_anim = max(0, before-dt)
        p = g.player
        origin, ally_x = p.x+6, a.x+a.w/2
        targets = [(e.x+e.w/2,e) for e in g.enemies if not e.dead
                   and abs(e.x+e.w/2-origin)<=PLAYER_REACH]
        if g.boss and not g.boss.dead and abs(g.boss.x+21-origin)<=PLAYER_REACH:
            targets.append((g.boss.x+21,g.boss))
        tx, target = min(targets, key=lambda pair:abs(pair[0]-ally_x),
                         default=(origin-47*p.facing,None))
        dx = tx - ally_x
        old_x = a.x
        if abs(dx) > 2 and not a.attack_anim:
            a.direction = 1 if dx > 0 else -1
        if not a.attack_anim and abs(dx) > (23 if target else 5):
            a.x += a.direction * min(abs(dx), (a.speed if target else max(145, p.speed*1.4))*dt)
            a.x = min(max(0,a.x),g.world_w-a.w)
        elif target and a.attack_cooldown <= 0:
            a.attack_cooldown, a.attack_anim = .75, .34
        a.moving = abs(a.x-old_x)>.001
        a.walk_distance += abs(a.x-old_x)
        if target and dx*a.direction>=-2 and abs(dx) <= 32 and before > .20 >= a.attack_anim:
            if target is g.boss:
                g.damage_boss(a.damage)
            else:
                g.damage_enemy(target, a.damage, target.x+6, target.y+6, allied=True)
            g.burst(tx, 188, MINT, 6)

    def draw(self, g, s):
        a = self.ally
        if not a:
            return
        x = round(a.x+a.w/2-g.camera_x)
        if self.seal > 0:
            t = 1-self.seal/.84
            cx = round(self.origin-g.camera_x)
            r = round(43*min(1,t*5)*min(1,(1-t)*4))
            if r > 1:
                for size, color in [(r,(19,102,110)),(r-2,MINT)]:
                    if size > 1:
                        pygame.draw.ellipse(s,color,(cx-size,199-size//4,size*2,size//2+1),1)
                for i in range(12):
                    angle = t*5+i*math.pi/6
                    px = cx+round(r*math.cos(angle))
                    py = 199+round(r*.25*math.sin(angle))
                    height = round((1-t)*(.5+.5*math.sin(t*11+i)**2)*r*1.9)
                    pygame.draw.polygon(s,(26,153,138),[(px-2,py),(px+2,py),(px,py-height)])
                    pygame.draw.line(s,MINT,(px,py-height),(px,py-height+4))
        if self.seal > .63:
            return
        g.presentation.enemy(s,a,g.camera_x,g.area_index,ally=True)
        pygame.draw.rect(s,(8,28,40),(x-14,143,28,4))
        pygame.draw.rect(s,MINT,(x-13,144,round(26*a.hp/a.max_hp),2))
        pygame.draw.polygon(s,MINT,[(x-4,149),(x+4,149),(x,152)])
