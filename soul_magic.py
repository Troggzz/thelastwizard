"""Soul charge, captured bosses and the summoned party."""
import math
from dataclasses import dataclass, field
import soul_art
import pygame
from spell_specs import PLAYER_REACH

KINDS = ('goblin', 'skeleton', 'slime', 'bat', 'ice', 'demon')
MINT = (120, 255, 209)
COST = 3
GUARDIANS = ('roots', 'poison', 'ice', 'fire')
COOLDOWN = 12.
LEVEL_XP = (0, 8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 87, 94, 101, 108, 114)
SLOTS = (5, 10, 15, 16)


def valid_imprint(values):
    if (isinstance(values, (list, tuple)) and len(values) == 6 and values[0] in KINDS
            and all(isinstance(n, (int, float)) and 0 < n <= 1000 for n in values[1:])):
        return tuple(values)
    return ()


@dataclass
class Souls:
    kills: int = 0
    charge: int = 0
    imprint: tuple = ()
    previous: tuple = ()
    guardians: list = field(default_factory=list)
    cooldown: float = 0.
    skins: tuple = ('', '')
    allies: list = field(default_factory=list)
    seal: float = 0.

    @property
    def guardian(self):
        return self.guardians[-1] if self.guardians else ''

    @property
    def ally(self):
        return self.allies[0] if self.allies else None

    @ally.setter
    def ally(self, value):
        self.allies = [value] if value is not None else []

    def bind(self, style):
        if style in GUARDIANS and style not in self.guardians:
            self.guardians.append(style)
            self.charge = COST

    @property
    def xp(self):
        # The first binding of each boss is worth two ordinary captures.
        return self.kills + 2*len(self.guardians)

    @property
    def level(self):
        return sum(self.xp >= threshold for threshold in LEVEL_XP)

    @property
    def capacity(self):
        return 1 + sum(self.level >= level for level in SLOTS)

    @property
    def progress(self):
        level = self.level
        if level == len(LEVEL_XP):
            return 'TỐI ĐA'
        start = LEVEL_XP[level-1]
        return f'XP {self.xp-start}/{LEVEL_XP[level]-start}'

    @property
    def percent(self):
        # Vitality of an ordinary imprint. Attack scales separately with the mage.
        return min(80, 50 + 10 * (self.level-1))

    def save(self):
        return dict(kills=self.kills, charge=self.charge, imprint=self.imprint,
                    previous=self.previous, guardians=list(self.guardians),
                    cooldown=self.cooldown, skins=self.skins)

    @classmethod
    def load(cls, data):
        if not isinstance(data, dict):
            return cls()
        try:
            result = cls(max(0, int(data.get('kills', 0))))
            result.imprint = valid_imprint(data.get('imprint'))
            result.previous = valid_imprint(data.get('previous'))
            styles = data.get('guardians', [data.get('guardian')])
            if isinstance(styles, list):
                for style in styles:
                    result.bind(style)
            skins = data.get('skins')
            if isinstance(skins, (tuple, list)) and len(skins) == 2 and all(isinstance(s, str) for s in skins):
                result.skins = tuple(skins)
            result.cooldown = min(COOLDOWN, max(0., float(data.get('cooldown', 0))))
            if result.imprint or result.guardian:
                result.charge = min(COST, max(0, int(data.get('charge', 0))))
            return result
        except (ValueError, TypeError, OverflowError):
            return cls()

    def collect(self, enemy):
        previous = self.percent
        self.kills += 1
        self.charge = min(COST, self.charge + 1)
        self.previous = self.imprint
        self.skins = (getattr(enemy, 'sprite_prefix', '') or '', self.skins[0])
        self.imprint = (enemy.kind, enemy.max_hp, enemy.damage, enemy.speed, enemy.w, enemy.h)
        if previous == self.percent:
            return
        for a in self.allies:
            new_hp = self.scale(a.source_hp)
            a.hp += new_hp - a.max_hp
            a.max_hp = new_hp

    def scale(self, value):
        return max(1, math.ceil(value * self.percent / 100))

    def summon(self, g, enemy_type):
        if self.cooldown > 0 and not g.training:
            g.say(f'Gọi Hồn hồi sau {self.cooldown:.1f}s.', 1.2)
            return
        if self.charge < COST or not (self.imprint or self.guardian):
            g.say(f'Cần hạ thêm {COST-self.charge} quái để gọi hồn.', 1.4)
            return
        p = g.player
        roster = [(('guardian', p.max_hp, 0, 96, 32, 36), style)
                  for style in reversed(self.guardians)]
        roster.extend((mark, skin) for mark, skin in zip((self.imprint, self.previous), self.skins) if mark)
        self.allies.clear()
        for i, ((kind, hp, damage, speed, w, h), skin) in enumerate(roster[:self.capacity]):
            center = self.formation(g, i, casting=True)
            x = min(g.world_w - w, max(0, center-w/2))
            hp = min(hp, p.max_hp * .625)
            a = enemy_type(x, 200-h, kind, self.scale(hp), self.scale(hp),
                           max(82, speed), self.strength(p), w, h, p.facing)
            if kind == 'guardian':
                a.boss_style = skin
            elif skin:
                a.sprite_prefix = skin
            a.source_hp = hp
            a.summon_x = x+w/2
            a.attack_cooldown = i*.15
            self.allies.append(a)
        self.seal, self.charge = .84, 0
        self.cooldown = 0. if g.training else COOLDOWN
        g.campaign.intro_safe = False
        g.cast_pose = .4
        g.last_cast_key = 'SOUL'
        g.presentation.sound('soul')
        g.burst(self.ally.summon_x, 194, MINT, 15)

    @staticmethod
    def formation(g, i, casting=False):
        p = g.player
        facing = p.facing
        if p.x < 208:
            facing = -1
        elif p.x > g.world_w - 208:
            facing = 1
        if casting and not i and 50 < p.x < g.world_w-50:
            return p.x+6+p.facing*42
        return p.x+6-facing*(42 + 39*i)

    @staticmethod
    def strength(p):
        # Half a basic spell, with a capped character-level bonus.
        return math.ceil((8 + 3*p.power)/2) + min(3, 1+(p.level-1)//4)

    def hurt(self, g, amount, a=None):
        a = a or self.ally
        if not a or self.seal > .5:
            return
        a.hp -= amount
        a.hurt_timer = .14
        g.burst(a.x+6, a.y+5, MINT, 5)
        if a.hp <= 0:
            g.burst(a.x+6, a.y, MINT, 18)
            self.allies = [member for member in self.allies if member is not a]

    def tick(self, g, dt):
        self.cooldown = max(0., self.cooldown-dt)
        self.seal = max(0, self.seal-dt)
        if self.seal > .5:
            return
        for slot, a in enumerate(self.allies):
            self._tick_member(g, dt, a, slot)
            if g.state != 'play':
                break

    def _tick_member(self, g, dt, a, slot):
        a.anim_time += dt
        a.hurt_timer = max(0, a.hurt_timer-dt)
        a.attack_cooldown = max(0, a.attack_cooldown-dt)
        before = a.attack_anim
        a.attack_anim = max(0, before-dt)
        p = g.player
        a.damage = self.strength(p)
        origin, ally_x = p.x+6, a.x+a.w/2
        targets = [(e.x+e.w/2,e) for e in g.enemies if not e.dead
                   and abs(e.x+e.w/2-origin)<=PLAYER_REACH]
        if g.boss and not g.boss.dead and abs(g.boss.x+21-origin)<=PLAYER_REACH:
            targets.append((g.boss.x+21,g.boss))
        tx, target = min(targets, key=lambda pair:abs(pair[0]-ally_x),
                         default=(self.formation(g, slot),None))
        dx = tx - ally_x
        old_x = a.x
        if abs(dx) > 2 and not a.attack_anim:
            a.direction = 1 if dx > 0 else -1
        if not a.attack_anim and abs(dx) > (26-(slot%3)*8 if target else 5):
            a.x += a.direction * min(abs(dx), (a.speed if target else max(145, p.speed*1.4))*dt)
            a.x = min(max(0,a.x),g.world_w-a.w)
        elif target and a.attack_cooldown <= 0:
            a.attack_cooldown, a.attack_anim = 1.05 + .13*(len(self.allies)-1), .34
        a.moving = abs(a.x-old_x)>.001
        a.walk_distance += abs(a.x-old_x)
        if target and dx*a.direction>=-2 and abs(dx) <= 32 and before > .20 >= a.attack_anim:
            if target is g.boss:
                g.damage_boss(a.damage)
            else:
                g.damage_enemy(target, a.damage, target.x+6, target.y+6, allied=True)
            g.burst(tx, 188, MINT, 6)

    def draw(self, g, s):
        for slot, a in enumerate(self.allies):
            self._draw_member(g, s, a, slot)

    def _draw_member(self, g, s, a, slot):
        x = round(a.x+a.w/2-g.camera_x)
        if self.seal > 0:
            t = 1-self.seal/.84
            cx = round(a.summon_x-g.camera_x)
            r = round((43 if not slot else 21)*min(1,t*5)*min(1,(1-t)*4))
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
        if a.kind == 'guardian':
            soul_art.draw_guardian(g,s,a)
        else:
            g.presentation.enemy(s,a,g.camera_x,g.area_index,ally=True)
        y = round(a.y)-17
        for other in self.allies[:slot]:
            if abs(other.x+other.w/2-a.x-a.w/2)<29:
                y = min(y, 146-slot*9)
                break
        pygame.draw.rect(s,(8,28,40),(x-14,y,28,4))
        pygame.draw.rect(s,MINT,(x-13,y+1,round(26*a.hp/a.max_hp),2))
        pygame.draw.polygon(s,MINT,[(x-4,y+5),(x+4,y+5),(x,y+8)])
