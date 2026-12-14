"""Âm thanh, hoạt ảnh và lớp phản hồi chiến đấu của bản Pygame."""
import json
import math
import random
import pygame
import audio_config
import actor_art
import legacy_vfx
import extra_spell_vfx
from spell_specs import GRAVITY_IMPACT, SWORD_HIT_TIMES, METEOR_IMPACT, SPELL_DURATIONS

class FireNumber(list):
    """Mark only numbers produced by a fire contact, preserving the HUD tuple layout."""


class ImpactChip:
    """Reusable, short-lived shard emitted only after confirmed damage."""
    __slots__ = ('x', 'y', 'vx', 'vy', 'life', 'duration', 'length', 'width',
                 'angle', 'spin', 'color', 'highlight')

    def __init__(self):
        self.x = self.y = self.vx = self.vy = 0.
        self.life = self.duration = 0.
        self.length, self.width = 0., 0.
        self.angle = self.spin = 0.
        self.color = (255, 220, 145)
        self.highlight = False

    def reset(self, x, y, vx, vy, life, length, width, angle, spin, color, highlight):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life = self.duration = life
        self.length, self.width = length, width
        self.angle, self.spin, self.color = angle, spin, color
        self.highlight = highlight

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 190 * dt
        self.vx *= max(0., 1.-1.35*dt)
        self.angle += self.spin * dt
        self.life -= dt


class Presentation:
    def __init__(self, assets):
        self.sounds = {}
        self.mix_dir = assets / audio_config.MIX
        self.levels = audio_config.Levels()
        self.gains = {}
        self.last_sound = {}
        self.effects = []
        self.numbers = []
        self.impact_chips = []
        self._free_impact_chips = [ImpactChip() for _ in range(96)]
        self.impact_kick = None
        self._sequence_layer = None
        self._sequence_size = None
        self._event_layer = None
        self._event_size = None
        self._fireball_layer = pygame.Surface((144, 72), pygame.SRCALPHA)
        self.freeze = 0.0
        self.beast_kick = None
        self.frames = {}
        self.elapsed = 0.0
        self.magic = {}
        self.magic_active = []
        self.sequences = []
        self.legacy_active = []
        for path in (assets/'magic').glob('*.json'):
            data = json.loads(path.read_text())
            meta = data['meta']['pixelfx']
            sheet = pygame.image.load(str(path.with_suffix('.png'))).convert_alpha()
            scale = {'fireball':.78,'frost-nova':.54,'lightning-strike':.68,'black-hole':.75,
                     'magic-circle-cast':.45,'healing-bloom':.65,'blink-in':.7,
                     'small-explosion':.65,'whirlpool':.55,'meteor':1.02,
                     'dark-explosion':.72,'sword-slash':.65}.get(path.stem,.6)
            frames=[]
            for item in data['frames']:
                r=item['frame']
                image=sheet.subsurface((r['x'],r['y'],r['w'],r['h']))
                frames.append(pygame.transform.scale(image,(round(r['w']*scale),round(r['h']*scale))))
            self.magic[path.stem]=(frames,tuple(round(v*scale) for v in meta['pivot']),meta['fps'])
        # Tạo sẵn biến thể chất liệu một lần; không tô màu/đổi cỡ lúc chiến đấu.
        self.legacy_materials={}
        for key,name,scale,tint in [('R','dark-explosion',.90,None),
                                    ('FIRE_HIT','small-explosion',.82,None),
                                    ('J','sword-slash',.66,(214,218,209))]:
            if name not in self.magic:continue
            frames,pivot,fps=self.magic[name]
            prepared=[]
            for frame in frames:
                image=pygame.transform.scale(frame,(max(1,round(frame.get_width()*scale)),max(1,round(frame.get_height()*scale))))
                if tint:
                    image=pygame.transform.grayscale(image)
                    image.fill((*tint,255),special_flags=pygame.BLEND_RGBA_MULT)
                prepared.append(image)
            self.legacy_materials[key]=(prepared,tuple(round(value*scale) for value in pivot),fps)
        if pygame.mixer.get_init():
            pygame.mixer.set_num_channels(24)
            pygame.mixer.set_reserved(6)  # Summon, two ambiences, fireball, music, UI.
            for name, path in audio_config.files(assets).items():
                self.sounds[name] = pygame.mixer.Sound(str(path))
                self.gains[name] = audio_config.gain(name, path.parent == self.mix_dir)
            self.set_volume(self.volume)
        manifest = assets/'reference'/'frames.json'
        if manifest.exists():
            self.frames = actor_art.enemy_frames(manifest.parent)
        self.animations = {}
        for key in self.frames:
            self.animations.setdefault(key.rsplit('-', 1)[0], []).append(key)
        for keys in self.animations.values():
            keys.sort(key=lambda key: int(key.rsplit('-', 1)[1]))
        self.shadows = {}
        for width in (22, 30, 38):
            shadow = pygame.Surface((width, 7), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (12, 11, 30, 74), shadow.get_rect())
            pygame.draw.ellipse(shadow, (12, 11, 30, 135), shadow.get_rect().inflate(-9, -3))
            self.shadows[width] = shadow
        self.glows = {}
        self.merchants=[self.make_merchant(i) for i in range(4)]
        for color in [(90,205,255),(190,110,255),(255,125,50),(130,80,255),(255,220,145)]:
            glow = pygame.Surface((96,96),pygame.SRCALPHA)
            for radius in range(46,0,-2):
                pygame.draw.circle(glow,(*color,int(3+24*(1-radius/48)**2)),(48,48),radius)
            self.glows[color] = glow

    @staticmethod
    def make_merchant(area):
        """Separate authored silhouette: round cap, beard, apron and travel pack."""
        s=pygame.Surface((48,62),pygame.SRCALPHA)
        coat=[(65,104,79),(102,76,113),(74,105,130),(130,75,58)][area]
        dark=(35,30,39); trim=(218,177,102); skin=(220,162,116)
        # Backpack, rolled blanket and leather straps.
        pygame.draw.rect(s,(74,48,39),(4,23,14,28),border_radius=4)
        pygame.draw.rect(s,(148,114,73),(2,19,18,7),border_radius=3)
        for x in (6,15):pygame.draw.line(s,trim,(x,20),(x,47),1)
        for x in (15,27):
            pygame.draw.rect(s,dark,(x,49,8,10))
            pygame.draw.rect(s,(82,50,35),(x-2,56,12,5),border_radius=2)
        pygame.draw.polygon(s,dark,[(16,23),(34,23),(40,53),(10,53)])
        pygame.draw.polygon(s,coat,[(17,24),(32,24),(37,51),(12,51)])
        pygame.draw.rect(s,(163,112,67),(18,34,15,20),border_radius=2)
        pygame.draw.rect(s,(107,68,43),(21,39,9,7),border_radius=1)
        pygame.draw.line(s,trim,(16,33),(34,33),2)
        pygame.draw.rect(s,trim,(25,32,4,4))
        pygame.draw.ellipse(s,skin,(17,9,17,22))
        pygame.draw.polygon(s,(220,212,188),[(17,21),(23,24),(33,20),(31,33),(24,37),(19,31)])
        pygame.draw.polygon(s,(255,241,205),[(18,22),(24,25),(30,22),(26,30),(21,29)])
        pygame.draw.line(s,dark,(21,18),(23,18),1)
        pygame.draw.line(s,dark,(28,18),(30,18),1)
        pygame.draw.rect(s,(124,75,44),(13,8,25,6),border_radius=3)
        pygame.draw.ellipse(s,(168,113,57),(16,2,20,12))
        pygame.draw.line(s,trim,(19,6),(29,4),1)
        pygame.draw.line(s,coat,(35,29),(42,38),6)
        pygame.draw.circle(s,skin,(42,38),3)
        pygame.draw.rect(s,dark,(38,41,9,12),border_radius=2)
        pygame.draw.rect(s,(255,203,95),(40,43,5,7))
        pygame.draw.rect(s,(255,248,185),(41,44,2,4))
        return s

    def draw_merchant(self,surface,x,foot,area,time):
        image=self.merchants[area]
        surface.blit(image,(x-24,foot-image.get_height()+round(math.sin(time*2)*.6)))
        for i in range(3):
            pygame.draw.circle(surface,(244,199,100),(x+18+round(math.sin(time+i)*3),foot-15-i*4),1)

    @property
    def volume(self):
        return self.levels.volume

    @property
    def muted(self):
        return self.levels.muted

    @muted.setter
    def muted(self, value):
        self.levels.muted = bool(value)
        if self.muted and pygame.mixer.get_init():
            pygame.mixer.stop()

    def set_volume(self, value):
        self.levels.volume = min(1., max(0., float(value)))
        if self.volume > 0:
            self.muted = False
        if pygame.mixer.get_init():
            for name, sound in self.sounds.items():
                sound.set_volume(self.gains[name] * self.volume)

    def ui_sound(self, action):
        # Menu time is frozen, so bypass the combat sound debounce.
        sound = self.sounds.get(audio_config.UI[action])
        if sound and not self.muted and pygame.mixer.get_init():
            pygame.mixer.Channel(5).play(sound)

    def sound(self, name):
        if self.muted or self.elapsed-self.last_sound.get(name,-10) < .065:
            return
        sound = self.sounds.get(name)
        if sound:
            if name.startswith('beast-'):
                pygame.mixer.Channel(0).play(sound)
            else:
                sound.play()
        self.last_sound[name] = self.elapsed

    def fire_loop(self, active):
        if not pygame.mixer.get_init() or 'fire-loop' not in self.sounds:
            return
        channel = pygame.mixer.Channel(3)
        if not active or self.muted:
            if channel.get_busy():
                channel.stop()
        elif not channel.get_busy():
            channel.play(self.sounds['fire-loop'], loops=-1, fade_ms=35)

    def cast(self, key, x, y, facing):
        color = {'Q':(90,205,255),'E':(255,125,50),'R':(130,80,255),
                 'GRAVITY':(190,110,255),'SWORDS':(90,205,255),
                 'METEOR':(255,125,50),'DRAGON':(130,225,255),'CHAINS':(210,150,95)}[key]
        self._append_bounded(self.effects, [x,y,.34,.34,color,key,facing], 50)
        self.sound(audio_config.CASTS[key])

    def spell_sequence(self, key, x, y, facing=1, *, travel=180):
        """Cùng mốc thời gian với sát thương; không chạy khi thế giới tạm dừng."""
        duration=SPELL_DURATIONS[key]
        self._append_bounded(self.sequences,
            {'key':key,'x':x,'y':y,'facing':facing,'age':0.,'duration':duration,'travel':travel}, 12)

    def training_sound(self, key, hit=False):
        """Give each optional training spell a sound of its own."""
        self.sound(key.lower() + ('-hit' if hit else ''))

    def clear_sequences(self):
        self.sequences.clear()

    def legacy(self,key,x,y,facing=1,source=None):
        """Phản hồi tức thì tại điểm đánh, không thay đổi luật sát thương."""
        self._append_bounded(self.legacy_active,
            {'key':key,'x':x,'y':y,'facing':facing, 'source':source,
             'age':0.,'duration':legacy_vfx.DURATIONS[key]}, 24)

    @staticmethod
    def _append_bounded(queue, event, limit):
        if len(queue) >= limit:
            del queue[0]
        queue.append(event)

    def _emit_impact_chips(self, x, y, color, direction, heavy, reduced):
        count = (7 if heavy else 4) if not reduced else (3 if heavy else 2)
        for index in range(count):
            if not self._free_impact_chips:
                break
            chip = self._free_impact_chips.pop()
            speed = random.uniform(48, 104 if heavy else 82)
            angle = -math.pi/2 + direction * random.uniform(.12, .92)
            life = random.uniform(.18, .34 if heavy else .29)
            chip.reset(x, y, math.cos(angle)*speed, math.sin(angle)*speed,
                       life, random.uniform(5., 9. if heavy else 7.),
                       random.uniform(1.4, 2.6), angle+random.uniform(-.85,.85),
                       random.uniform(-9.,9.), color, index%3 == 0)
            self.impact_chips.append(chip)

    def _layer(self, surface, attribute, size_attribute):
        size = surface.get_size()
        layer = getattr(self, attribute)
        if layer is None or getattr(self, size_attribute) != size:
            layer = pygame.Surface(size, pygame.SRCALPHA)
            setattr(self, attribute, layer)
            setattr(self, size_attribute, size)
        else:
            layer.fill((0, 0, 0, 0))
        return layer

    def draw_fireball(self,surface,x,y,age,facing=1):
        # Bề mặt nhỏ cục bộ tránh cấp phát một lớp toàn màn cho mỗi viên lửa.
        layer=self._fireball_layer
        layer.fill((0,0,0,0))
        anchor=108 if facing>0 else 36
        legacy_vfx.fireball(layer,anchor,36,age,facing)
        # Le PixelFX original apporte ses volutes de suie et paillettes animées.
        # Il reste derrière le noyau façonné, de rayon comparable à la collision.
        if 'fireball' in self.magic:
            self.blit_magic(layer,'fireball',anchor,36,age,facing)
        surface.blit(layer,(round(x-anchor),round(y-36)))

    def draw_legacy_material(self,layer,event,camera):
        key=event['key']
        if key not in self.legacy_materials:return
        frames,pivot,fps=self.legacy_materials[key]
        t=event['age'];duration=event['duration']
        # Dùng pha bùng nổ ngay lúc sát thương, không phát lại phần chờ.
        source=({'R':.56+t*3.2/1.1,
                 'FIRE_HIT':(.035+t*2.8 if t<.22 else .651+(t-.22)*4.7/.33),
                 'J':.06+t*.69/.2})[key]
        index=min(len(frames)-1,max(0,round(source*fps)))
        image=frames[index]
        x,y=event['x']-camera,event['y']
        ax,ay=pivot
        if key=='R':y+=13
        elif key=='FIRE_HIT':y+=17
        elif key=='J':
            x-=event['facing']*15;y+=23
            if event['facing']<0:
                image=pygame.transform.flip(image,True,False);ax=image.get_width()-ax
        layer.blit(image,(round(x-ax),round(y-ay)))

    def tick_sequences(self, dt):
        for sequence in self.sequences:
            before=sequence['age']; after=before+dt; sequence['age']=after
            key=sequence['key']
            if key in ('DRAGON','CHAINS'):
                if before < (.65 if key=='DRAGON' else .45) <= after:
                    self.sound('dragon-hit' if key=='DRAGON' else 'chains-hit')
                continue
            events=([(GRAVITY_IMPACT,'gravity-collapse')] if key=='GRAVITY' else
                    [(time,'sword-hit' if i%4==0 else f'sword-hit-{i%4+1}')
                     for i,time in enumerate(SWORD_HIT_TIMES)] if key=='SWORDS' else
                    [(METEOR_IMPACT,'meteor-impact')])
            for time,name in events:
                if before < time <= after:self.sound(name)
        self.sequences=[s for s in self.sequences if s['age']<s['duration']]

    @staticmethod
    def _blade(layer, tip, direction, alpha=255, length=28, variant=0):
        """Thép tối, cạnh bạc mỏng; tránh chuôi vàng và lưỡi nhựa xanh."""
        dx,dy=direction; nx,ny=-dy,dx; x,y=tip
        point=lambda along,side:(round(x-dx*along+nx*side),round(y-dy*along+ny*side))
        width=1.3+(variant%3)*.3
        pygame.draw.polygon(layer,(24,29,44,alpha),[point(-1,0),point(7,-width-1),point(length,-width-1),point(length,width+1),point(7,width+1)])
        pygame.draw.polygon(layer,(78,92,111,alpha),[point(0,0),point(8,-width),point(length,-width),point(length,width),point(8,width)])
        pygame.draw.polygon(layer,(163,188,194,alpha),[point(1,0),point(length,-width),point(length,0)])
        pygame.draw.line(layer,(225,232,221,alpha),point(1,0),point(length,-width),1)
        pygame.draw.line(layer,(59,65,85,alpha),point(length,-3),point(length,3),2)
        pygame.draw.line(layer,(151,172,178,alpha),point(length,-3),point(length,-1),1)
        pygame.draw.line(layer,(39,33,46,alpha),point(length+1,0),point(length+6,0),2)

    @staticmethod
    def _fissures(layer,x,y,radius,color,alpha,seed=0):
        """Vết đất nứt phân nhánh, không dùng vòng tròn trang trí."""
        for i in range(7):
            a=i*2.399+seed*.37; span=radius*(.65+.35*math.sin(i*7+seed)**2)
            points=[(x+math.cos(a+.14*math.sin(j*5+i))*span*j/4,
                     y+math.sin(a+.14*math.sin(j*5+i))*span*j/4*.19) for j in range(1,5)]
            pygame.draw.lines(layer,(20,19,29,round(alpha*.8)),False,points,3)
            pygame.draw.lines(layer,(*color,alpha),False,points,1)

    def sword_rain(self, layer, x, y, t, facing):
        # Paired racks close in from both edges. The last three blades converge.
        for i, hit in enumerate(SWORD_HIT_TIMES):
            dt=t-hit
            if dt>.31: continue
            side=(-1 if i%2==0 else 1)*facing
            center=x+side*(46-6*i)
            final=i==7
            for j in (-1,0,1):
                appear=.025+i*.048+(j+1)*.018
                if t<appear: continue
                ox=x+side*(88-11*i)+j*10
                oy=y-84-(i%4)*11-abs(j)*7
                tx=center+j*(13 if final else 9)
                ty=y-9+abs(j)*3
                dx,dy=tx-ox,ty-oy
                length=math.hypot(dx,dy)
                dx,dy=dx/length,dy/length
                u=min(1,max(0,1+dt/.13))**2.5
                px,py=ox+(tx-ox)*u,oy+(ty-oy)*u
                fade=min(1,(t-appear)/.09,max(0,1-dt/.18))
                size=51 if final and j==0 else 29+4*(i%3)
                if fade>0:
                    if u>0:
                        tail=(px-dx*size*1.9,py-dy*size*1.9)
                        pygame.draw.polygon(layer,(82,184,222,round(145*fade)),[(px-5,py),(px+5,py),tail])
                        pygame.draw.line(layer,(233,253,255,round(245*fade)),tail,(px,py),2)
                    self._blade(layer,(px,py),(dx,dy),round(255*fade),size,i)
                    pygame.draw.line(layer,(255,222,132,round(250*fade)),(px-5-dx*size,py-dy*size),(px+5-dx*size,py-dy*size),2)
            if dt<0: continue
            u=dt/.31
            alpha=round(255*(1-u)**1.5)
            self._fissures(layer,center,y-1,55 if final else 32,(146,201,217),alpha,i)
            for k in range(13 if final else 8):
                angle=-2.98+2.83*((k*.618+i*.27)%1)
                r=(7+u**.6*(32+k%4*7))*(1.4 if final else 1)
                dx,dy=r*math.cos(angle),r*math.sin(angle)
                px,py=center+dx,y-8+dy+u*u*21
                pygame.draw.polygon(layer,(*( (255,218,139) if k%3 else (185,245,255)),alpha),[(px,py),(px-dx*.44-1,py-dy*.44),(px-dx*.44+1,py-dy*.44+2)])
            if dt<.09:
                h=(80 if final else 44)*(1-dt/.09)
                pygame.draw.polygon(layer,(250,255,237,alpha),[(center,y-h),(center+4,y-13),(center+26,y-9),(center+3,y-6),(center,y+2),(center-4,y-6),(center-26,y-9),(center-4,y-13)])

    def draw_sequences(self, surface, camera):
        if not self.sequences:return
        layer=self._layer(surface, '_sequence_layer', '_sequence_size')
        for s in self.sequences:
            key,t,x,y=s['key'],s['age'],s['x']-camera,s['y']
            if key in ('DRAGON','CHAINS'):continue
            if x < -180 or x > surface.get_width()+180:continue
            if key=='GRAVITY':
                if t<GRAVITY_IMPACT:
                    strength=min(1,t/.24); radius=round(106*strength)
                    self._fissures(layer,x,y-3,radius,(102,72,142),round(150*strength),3)
                    for i in range(26):
                        phase=(i/26+t*.8)%1; r=108*(1-phase)**.7
                        a=i*2.399+t*3+phase*3
                        px=x+math.cos(a)*r; py=y-29+math.sin(a)*r*.44
                        qx=x+math.cos(a-.12)*(r+7); qy=y-29+math.sin(a-.12)*(r+7)*.44
                        pygame.draw.line(layer,(138,113,172,round(40+150*phase)),(qx,qy),(px,py),1)
                        if i%4==0:
                            size=2+int((1-phase)*3)
                            pygame.draw.polygon(layer,(65,60,77,230),[(px,py-size),(px+size,py),(px,py+size),(px-size,py)])
                    # PixelFX tạo đĩa xoay và các mảnh vụn bị hút.
                    self.blit_magic(layer,'black-hole',x,y+20,t*1.7)
                else:
                    u=(t-GRAVITY_IMPACT)/(SPELL_DURATIONS[key]-GRAVITY_IMPACT)
                    self.blit_magic(layer,'dark-explosion',x,y+8,0,progress=(.52+u*3.28)/3.8)
                    self._fissures(layer,x,y-3,100,(192,165,222),round(220*(1-u)),3)
            elif key=='SWORDS':
                self.sword_rain(layer,x,y,t,s['facing'])
            else:
                if t<METEOR_IMPACT:
                    r=round(61*(.7+.3*t/METEOR_IMPACT))
                    self._fissures(layer,x,y-1,r,(181,87,43),round(70+90*t/METEOR_IMPACT),7)
                    for i in range(9):
                        phase=(t*1.8+i*.137)%1
                        px=x+math.sin(i*5.3)*r;py=y-phase*24
                        pygame.draw.rect(layer,(197,128,69,round(110*(1-phase))),(round(px),round(py),1,2))
                # Ghép mốc chạm đất PixelFX .62s vào đúng mốc sát thương.
                if t>=.2:
                    source=.62*(t-.2)/(METEOR_IMPACT-.2) if t<METEOR_IMPACT else .65+(t-METEOR_IMPACT)*4.35/(SPELL_DURATIONS[key]-METEOR_IMPACT)
                    self.blit_magic(layer,'meteor',x,y,0,s['facing'],source/5.)
                    if t<METEOR_IMPACT:
                        q=max(0,min(1,(t-.2)/(METEOR_IMPACT-.2)))
                        k=.35*q*q+.65*q
                        mx=x-s['facing']*112*1.02*(1-k);my=y-142*1.02*(1-k)
                        radius=9+round(q*4)
                        rocks=[(mx+math.cos(i*math.tau/7)*radius*(1.08 if i%2 else .85),
                                my+math.sin(i*math.tau/7)*radius) for i in range(7)]
                        pygame.draw.polygon(layer,(185,74,32,255),rocks)
                        pygame.draw.polygon(layer,(77,40,44,255),[(mx-radius*.8,my-radius*.3),(mx-radius*.3,my-radius*.8),
                                           (mx+radius*.4,my-radius*.4),(mx+radius*.25,my+radius*.4),(mx-radius*.5,my+radius*.3)])
                        pygame.draw.lines(layer,(255,218,114,255),False,[(mx-radius*.5,my-radius*.6),(mx,my),(mx-radius*.15,my+radius*.5)],2)
                        pygame.draw.arc(layer,(255,246,205,255),(round(mx-radius),round(my-radius),radius*2,radius*2),-.1,1.5,3)
                if t>=METEOR_IMPACT:
                    u=(t-METEOR_IMPACT)/(SPELL_DURATIONS[key]-METEOR_IMPACT)
                    radius=round(8+92*(1-(1-u)**3))
                    self._fissures(layer,x,y-1,radius,(231,126,53),round(235*(1-u)),7)
                    if u<.12:
                        pygame.draw.polygon(layer,(255,246,218,round(255*(1-u/.12))),[(x,y-62),(x+6,y-12),(x+35,y-7),(x+5,y-3),(x,y+9),(x-5,y-3),(x-35,y-7),(x-6,y-12)])
        surface.blit(layer,(0,0))

    def animate(self, name, x, y, duration=.8, facing=1):
        if name in self.magic:
            self.magic_active.append([name,x,y,0.,duration,facing])
            self.magic_active=self.magic_active[-24:]

    def blit_magic(self,surface,name,x,y,age,facing=1,progress=None):
        if name not in self.magic:return False
        frames,pivot,fps=self.magic[name]
        index=min(len(frames)-1,int(progress*len(frames))) if progress is not None else int(age*fps)%len(frames)
        frame=frames[max(0,index)]
        ax,ay=pivot
        if facing<0:
            frame=pygame.transform.flip(frame,True,False)
            ax=frame.get_width()-ax
        surface.blit(frame,(round(x-ax),round(y-ay)))
        return True

    def impact(self, x, y, damage, heavy=False, *, generic_sound=True,
               color=(255, 220, 145), direction=1, reduced=False):
        self._append_bounded(self.effects, [x,y,.3,.3,(255,220,145),'hit',1], 50)
        self._append_bounded(self.numbers, [x,y,str(damage),.75], 40)
        self._emit_impact_chips(x, y, color, 1 if direction >= 0 else -1, heavy, reduced)
        # Preserve the authored hit-stop clock. Spell damage beats share the
        # gameplay update loop, so longer freezes would move later contacts.
        self.freeze = max(self.freeze, .045 if heavy else .025)
        strength = (3.1 if heavy else 1.8) * (1 if direction >= 0 else -1)
        if self.impact_kick is None or self.elapsed-self.impact_kick[0] >= .095:
            self.impact_kick = (self.elapsed, strength)
        elif abs(strength) > abs(self.impact_kick[1]):
            self.impact_kick = (self.elapsed, strength)
        if generic_sound:
            self.sound('heavy' if heavy else 'hit')

    def camera_kick(self):
        kick = self.beast_kick or self.impact_kick
        if not kick:
            return 0
        start, strength = kick
        duration = .16 if self.beast_kick else .095
        phase = min(1., max(0., (self.elapsed - start) / duration))
        # Kick in the strike direction, snap back once, then settle.
        return round(strength * math.cos(2*math.pi*phase) * (1-phase)**1.55)

    def recoiling(self, enemy):
        return enemy.recoil and self.elapsed - enemy.recoil[0] < .32

    def recoil_transform(self, enemy):
        start, dx, lift, squash, tint = enemy.recoil
        age = self.elapsed - start
        compression = min(1., max(0., 1 - (age-.042) / .07))
        arc = min(1., max(0., (age - .07) / .25))
        flight = math.sin(math.pi * arc**.72)
        stretch = 1 - squash * compression + .14 * flight
        return round(dx * (flight + compression * .4)), round(lift * flight), stretch, compression

    def recoil_pose(self, enemy, image, anchor, foot_anchor):
        dx, lift, stretch, compression = self.recoil_transform(enemy)
        width = round(image.get_width() * (1.45 - .45 * stretch))
        height = round(image.get_height() * stretch)
        anchor = round(anchor * width / image.get_width())
        foot_anchor = round(foot_anchor * height / image.get_height())
        image = pygame.transform.scale(image, (width, height))
        if compression > 0:
            tint = enemy.recoil[-1]
            # A short colour accent, with enough headroom for the lit armour.
            image.fill(tuple(round(v * .28 * compression**2) for v in tint), special_flags=pygame.BLEND_RGB_ADD)
        return image, anchor - dx, foot_anchor + lift

    def tick(self, dt):
        self.elapsed += dt
        if self.beast_kick and self.elapsed - self.beast_kick[0] >= .16:
            self.beast_kick = None
        if self.impact_kick and self.elapsed - self.impact_kick[0] >= .095:
            self.impact_kick = None
        for event in self.legacy_active:event['age']+=dt
        self.legacy_active=[event for event in self.legacy_active if event['age']<event['duration']]
        for effect in self.magic_active:effect[3]+=dt
        self.magic_active=[e for e in self.magic_active if e[3]<e[4]]
        self.freeze = max(0,self.freeze-dt)
        for index in range(len(self.effects)-1, -1, -1):
            self.effects[index][2] -= dt
            if self.effects[index][2] <= 0:
                self.effects.pop(index)
        for number in self.numbers:
            number[1] -= dt*27
            if isinstance(number,FireNumber):
                age = .75-number[3]
                number[1] -= 11*(math.sin(min(math.pi,(age+dt)*14))-math.sin(min(math.pi,age*14)))
            number[3] -= dt
        for index in range(len(self.numbers)-1, -1, -1):
            if self.numbers[index][3] <= 0:
                self.numbers.pop(index)
        for index in range(len(self.impact_chips)-1, -1, -1):
            chip = self.impact_chips[index]
            chip.update(dt)
            if chip.life <= 0:
                self.impact_chips.pop(index)
                self._free_impact_chips.append(chip)

    def enemy(self, surface, enemy, camera, area, ally=False):
        prefix = getattr(enemy,'sprite_prefix',None)
        if not prefix:
            # Training dummies and allied spirits use their original art.
            prefix = {'slime':('slime-lightning','slime-ice','slime-ice','slime-fire')[area],
                      'goblin':'tree','bat':'bat','skeleton':('skeleton-lightning','skeleton-lightning','skeleton-ice','skeleton-fire')[area],
                      'ice':'skeleton-ice','demon':'knight'}.get(enemy.kind)
        state,index = actor_art.pose(enemy,prefix,self.animations)
        keys = self.animations.get(f'{prefix}-{state}')
        if not keys:
            return False
        normal, flipped, ax, ay = self.frames[keys[index]]
        image = normal if enemy.direction < 0 else flipped
        anchor = ax if enemy.direction < 0 else image.get_width()-ax
        cx, foot = round(enemy.x + enemy.w / 2 - camera), round(enemy.y + enemy.h)
        if not enemy.dead:
            shadow = self.shadows[22 if prefix == 'bat' else 38 if prefix == 'tree' else 30]
            ground = getattr(enemy, 'airborne_ground', None)
            if ground is not None and ground - enemy.y > 32:
                shadow = self.shadows[22]
            shadow_y = foot if ground is None else round(ground + enemy.h)
            surface.blit(shadow, shadow.get_rect(center=(cx, shadow_y)))
        if ally:
            image = actor_art.spirit(image)
        elif self.recoiling(enemy):
            image, anchor, ay = self.recoil_pose(enemy, image, anchor, ay)
        if state == 'death' and enemy.death_timer < .15:
            image = image.copy()
            image.set_alpha(round(255*enemy.death_timer/.15))
        surface.blit(image, (cx-anchor, foot-ay))
        return True

    def draw(self, surface, camera, text, font, *, reduced=False):
        for name,x,y,age,duration,facing in self.magic_active:
            if name=='lightning-strike' and any(event['key']=='Q' for event in self.legacy_active):continue
            self.blit_magic(surface,name,x-camera,y,age,facing,age/duration)
        self.draw_sequences(surface,camera)
        for event in self.sequences:
            if event['key'] in ('DRAGON','CHAINS'):
                extra_spell_vfx.draw(surface,event['key'],event['x'],event['y'],event['age'],event['facing'],camera,event['travel'])
        layer = None
        if self.effects or self.legacy_active or self.impact_chips:
            layer = self._layer(surface, '_event_layer', '_event_size')
        for event in self.legacy_active:
            legacy_vfx.draw(layer,event,camera)
            self.draw_legacy_material(layer,event,camera)
        for x,y,life,total,color,kind,facing in self.effects:
            progress = 1-life/total
            center = (round(x-camera),round(y))
            if center[0] < -100 or center[0] > 580:
                continue
            alpha=round((145 if reduced else 255)*(1-progress)**1.4)
            if kind == 'hit':
                for i in range(6):
                    a=-math.pi/2+(i-2.5)*.57+math.sin(x*.1)*.3
                    radius=(6+progress*(22+i*3))
                    start=(center[0]+math.cos(a)*radius*.48,center[1]+math.sin(a)*radius*.48+progress*progress*13)
                    end=(center[0]+math.cos(a)*radius,center[1]+math.sin(a)*radius+progress*progress*13)
                    pygame.draw.line(layer,(216,202,162,alpha),start,end,1)
                if progress<.16:
                    pygame.draw.line(layer,(255,244,215,alpha),(center[0]-8,center[1]+12),(center[0]+7,center[1]-16),2)
            else:
                # Mỗi vật liệu có chuyển động riêng thay cho vòng tròn chung.
                if kind in ('E','METEOR'):
                    for i in range(9):
                        u=(progress+i*.073)%1
                        px=center[0]+facing*(u*24+math.sin(i*4)*7)
                        py=center[1]-u*(13+i%3*6)
                        pygame.draw.rect(layer,(*(color if i%3 else (245,212,149)),round(alpha*(1-u))),
                                         (round(px),round(py),1+(i%2),2+(i%3)))
                elif kind in ('R','GRAVITY'):
                    for i in range(5):
                        a=i*2.399+progress*2
                        r=26*(1-progress)+3
                        px=center[0]+math.cos(a)*r;py=center[1]+math.sin(a)*r*.7
                        pygame.draw.polygon(layer,(137,110,173,alpha),[(px-2,py+3),(px+2,py-5),(px+3,py+1)])
                elif kind=='Q':
                    pts=[(center[0]-facing*4,center[1]+9),(center[0]+facing*6,center[1]),
                         (center[0]+facing*2,center[1]-7),(center[0]+facing*16,center[1]-17)]
                    pygame.draw.lines(layer,(158,201,222,alpha),False,pts,1)
                elif kind=='SWORDS':
                    for i in range(3):
                        px=center[0]+facing*(4+i*7);py=center[1]-progress*18-i*3
                        pygame.draw.line(layer,(185,206,209,alpha),(px-2,py+4),(px+1,py-7),1)
                else:
                    for i in range(4):
                        px=center[0]-facing*(i*8+progress*24)
                        pygame.draw.line(layer,(143,128,173,alpha),(px,center[1]+i*3-9),(px-facing*16,center[1]+i*3-9),1)
        if layer is not None:
            for chip in self.impact_chips:
                life_ratio=max(0.,chip.life/chip.duration)
                alpha=round((210 if reduced else 255)*life_ratio)
                ux,uy=math.cos(chip.angle),math.sin(chip.angle)
                nx,ny=-uy*chip.width,ux*chip.width
                half=chip.length*.5
                px,py=chip.x-camera,chip.y
                points=[(round(px-ux*half),round(py-uy*half)),
                        (round(px+ux*half*.28+nx),round(py+uy*half*.28+ny)),
                        (round(px+ux*half*.58),round(py+uy*half*.58)),
                        (round(px+ux*half*.28-nx),round(py+uy*half*.28-ny))]
                color=(255,239,187) if chip.highlight else chip.color
                pygame.draw.polygon(layer,(*color,alpha),points)
                if not reduced and chip.length>6:
                    pygame.draw.line(layer,(255,250,224,alpha),points[0],points[1],1)
            surface.blit(layer,(0,0))
        for x,y,value,life in self.numbers:
            text(surface,value,int(x-camera),int(y), (255,224,150),font,True)
