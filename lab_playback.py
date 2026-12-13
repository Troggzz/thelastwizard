"""Inspection clock for the latest practice cast. Never applies damage."""
import pygame

import room_book
from spell_specs import (GRAVITY_IMPACT, METEOR_IMPACT, PLAYER_REACH,
                         SPELL_DURATIONS, SWORD_HIT_TIMES)


_TIMES = {'Q': (0.,), 'R': (0.,), 'GRAVITY': (GRAVITY_IMPACT,),
          'METEOR': (METEOR_IMPACT,), 'SWORDS': SWORD_HIT_TIMES,
          'DRAGON': (.65,), 'CHAINS': (.45,)}
_LENGTH = {**SPELL_DURATIONS, 'Q': .62, 'E': PLAYER_REACH / 145 + .55,
           'R': 1.1, 'SOUL': 2.}
_RADIUS = {'GRAVITY': 80, 'METEOR': 90, 'SWORDS': 68, 'DRAGON': 65, 'CHAINS': 65}
_READY, _HIT = (120, 217, 227), (255, 223, 130)


class Playback:
    def __init__(self):
        self.paused = self.loop = self.boxes = self.compare = self.single = False
        self.speed = 1.
        self.reset()

    def reset(self):
        self.step = False
        self.key = None
        self.age = self.duration = 0.
        self.hits = ()
        self._old_fire = ()
        self._blast = None

    def start(self, g, key):
        import training
        self.reset()
        self.key = key
        p = g.player
        self._origin, self._height, self._face = p.x + 6, p.y + 10, p.facing
        if key in training.SPELLS:
            self.hits = training.SPELLS[key][3]
            self.duration = training.duration(key)
        else:
            self.hits = _TIMES.get(key, ())
            self.duration = _LENGTH[key]
        if key == 'E':
            self._old_fire = tuple(g.projectiles)

    def record_hit(self, g, projectile=None):
        if self.key == 'SOUL' and projectile is None and self.age <= self.duration:
            self.hits += (self.age,)
        elif self.key == 'E' and not self.hits:
            if projectile is None:
                projectile = next((p for p in g.projectiles if p.effect == 'fire'
                                   and p.owner == 'player' and p.life <= 0), None)
            if projectile is not None:
                if any(projectile is old for old in self._old_fire):
                    return
                self._blast = projectile.x, projectile.y, projectile.splash
            self.hits = (self.age,)
            self.duration = self.age + .55

    def tick(self, g, dt):
        # The caller supplies simulation time after pause, slow motion and hit-stop.
        if not self.key:
            return
        self.age += dt
        if not self.loop:
            return
        end = self.duration
        if self.compare and self.key in room_book.SPELLS:
            suffix = self.key[-3:]
            end = max(room_book.SPELLS[school + suffix].duration for school in room_book.SCHOOLS)
        if self.age >= end + .26:
            g.cast_spell(self.key)
            # New sequences also advance in the current simulation step.
            self.age = dt

    def _boxes(self, g, s):
        cam, key = g.camera_x, self.key
        for enemy in g.enemies:
            if not enemy.dead:
                pygame.draw.rect(s, (181, 204, 195), (round(enemy.x-cam), round(enemy.y),
                                                       enemy.w, enemy.h), 1)
        if not key or self.age > self.duration:
            return
        if key == 'E':
            for p in g.projectiles:
                if p.owner == 'player' and p.effect == 'fire':
                    pygame.draw.rect(s, _READY, (round(p.x-cam)-p.radius, round(p.y)-p.radius,
                                                 p.radius*2, p.radius*2), 1)
            if self._blast and self.age < self.hits[0] + .15:
                x, y, r = self._blast
                pygame.draw.circle(s, _HIT, (round(x-cam), round(y)), r, 1)
            return
        if key == 'SOUL':
            a = g.souls.ally
            if a:
                x = round(a.x+a.w/2-cam)
                pygame.draw.line(s, _READY, (x-2*a.direction, 189), (x+32*a.direction, 189), 2)
            return
        if key == 'Q':
            x = round(self._origin-cam)
            pygame.draw.line(s, _HIT, (x, 188), (x+PLAYER_REACH*self._face, 188), 1)
            for arc in g.lightning_arcs:
                tx, ty = arc.points[-1]
                pygame.draw.circle(s, _READY, (round(tx-cam), round(ty)), 30, 1)
            return
        if key == 'R':
            pygame.draw.circle(s, _HIT, (round(self._origin+48*self._face-cam), round(self._height)), 70, 1)
            return
        cast = next((c for c in reversed(g.spell_sequences) if c['key'] == key), None)
        if not cast:
            return
        room = room_book.SPELLS.get(key)
        for i, beat in enumerate(self.hits):
            age = cast['age'] - beat
            if age >= .09:
                continue
            x = cast['x'] + (room.offsets[i] * cast['facing'] if room else 0)
            center = (round(x-cam), round(cast['y']-12))
            radius = room.radius if room else _RADIUS.get(key, 78)
            color = _HIT if age >= 0 else _READY
            pygame.draw.circle(s, color, center, radius, 1)
            pygame.draw.circle(s, color, center, 2)
            break

    def draw(self, g, surface, text):
        if self.boxes:
            old_clip = surface.get_clip()
            surface.set_clip(old_clip.clip((0, 41, 480, 168)))
            try:
                self._boxes(g, surface)
            finally:
                surface.set_clip(old_clip)
        if not self.key:
            return
        surface.fill((12, 23, 34), (168, 42, 141, 22))
        cursor = min(self.age, self.duration)
        label = f'{cursor:.2f}/{self.duration:.2f}s'
        if self.hits:
            t = next((t for t in self.hits if t + .09 > self.age), self.hits[-1])
            label += f'    Trúng {t:.2f}s'
        elif self.key == 'E':
            label += '    Đang bay' if self.age < PLAYER_REACH / 145 else '    Trượt'
        else:
            label += '    Gọi hồn'
        text(label.replace('.', ','), 172, 43, (225, 235, 240))
        scale = 131 / self.duration
        surface.fill((64, 83, 98), (172, 58, 133, 2))
        surface.fill(_READY, (172, 58, round(cursor * scale), 2))
        for t in self.hits:
            surface.fill(_HIT, (172+round(t*scale), 56, 2, 6))
        surface.fill((255, 255, 255), (172+round(cursor*scale), 55, 1, 8))
