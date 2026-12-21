"""Campaign soundscape and music on dedicated mixer channels."""
from math import hypot, sqrt

import pygame

from day_cycle import night_strength
from audio_config import (BEDS, GATE_VOICES, SCORE, SCORE_CHANNELS, SCORE_COMBAT_ENTER,
                          SCORE_COMBAT_EXIT, SCORE_COMBAT_RELEASE, SCORE_DUCK_ATTACK,
                          SCORE_DUCK_RELEASE, SCORE_FADE, SCORE_VOICE_DUCK, SCORE_VOLUME, VOICES)


class WorldAudio:
    def __init__(self, presentation):
        self.presentation = presentation
        self.layers = ()
        self.current_cue = None
        self.scene = None
        self.track = None
        self._lanes = {}
        self._mix_time = None
        self._score_trim = 1.
        self._combat = False
        self._clear_since = None
        self._voice = None
        self._voiced_line = None

    def _stop_voice(self):
        if self._voice is not None and pygame.mixer.get_init():
            self._voice.stop()
        self._voice = None

    def _gate_voice(self, game):
        campaign = game.campaign
        line = campaign.current
        # Match the merchant bubble's camera limits on the 480 px game canvas.
        if (game.state != 'play' or game.character_intro > 0 or not campaign.merchant_ready
                or not line or line['anchor'] != 'npc' or campaign.area != game.area_index
                or not -25 <= int(campaign.npc_x - game.camera_x) <= 505):
            self._stop_voice()
            return
        if line is self._voiced_line:
            if self._voice is not None:
                self._voice.set_volume(self.presentation.volume * .85)
            return
        self._stop_voice()
        # Keep the object even if playback ends early, is muted, or is paused.
        self._voiced_line = line
        stem = GATE_VOICES.get((campaign.area, line['speaker'], line['text']))
        if not stem or self.presentation.volume <= 0:
            return
        folder = game.asset_dir / VOICES
        for suffix in ('.wav', '.ogg'):
            path = folder / (stem + suffix)
            if not path.is_file():
                continue
            try:
                sound = pygame.mixer.Sound(str(path))
            except (pygame.error, OSError):
                continue  # An unusable optional take must never interrupt the campaign.
            sound.set_volume(self.presentation.volume * .85)
            sound.play(maxtime=max(1, int(campaign.remaining * 1000)))
            self._voice = sound
            break

    def _stop_scene(self):
        self._stop_voice()
        if pygame.mixer.get_init():
            for channel in self.layers:
                channel.stop()
            if self.current_cue:
                self.current_cue.stop()
        self.layers = ()
        self.current_cue = None
        self.scene = None
        self._combat = False
        self._clear_since = None

    def stop(self):
        self._stop_scene()
        if pygame.mixer.get_init():
            for index in self._lanes:
                pygame.mixer.Channel(index).stop()
        self._lanes.clear()
        self._mix_time = None
        self._score_trim = 1.
        self.track = None

    def music(self, track, now):
        # Hai kênh trộn chéo; quay lại bản đang mờ dần không phát lại từ đầu.
        elapsed = 0. if self._mix_time is None else max(0., now - self._mix_time)
        self._mix_time = now
        # Hạ nhạc khi thoại đang phát, không chạm gain của thoại/hiệu ứng.
        ducking = self._voice is not None and self._voice.get_num_channels() > 0
        if ducking:
            self._score_trim = max(SCORE_VOICE_DUCK, self._score_trim -
                                   elapsed * (1 - SCORE_VOICE_DUCK) / SCORE_DUCK_ATTACK)
        else:
            self._score_trim = min(1., self._score_trim +
                                   elapsed * (1 - SCORE_VOICE_DUCK) / SCORE_DUCK_RELEASE)
        step = elapsed * SCORE_VOLUME / SCORE_FADE
        for index, (playing, gain) in list(self._lanes.items()):
            target = SCORE_VOLUME if playing == self.track else 0.
            gain = min(target, gain + step) if gain < target else max(target, gain - step)
            channel = pygame.mixer.Channel(index)
            if gain == 0 and playing not in (self.track, track):
                channel.stop()
                del self._lanes[index]
            else:
                channel.set_volume(gain * self._score_trim)
                self._lanes[index] = (playing, gain)

        if track != self.track and not any(playing == track for playing, _ in self._lanes.values()):
            sound = self.presentation.sounds.get(SCORE.get(track))
            if sound:
                if not self._lanes:
                    pygame.mixer.set_reserved(max(SCORE_CHANNELS) + 1)
                # If a third cue arrives during a fade, retain the louder loop.
                index = min(SCORE_CHANNELS, key=lambda index: self._lanes.get(index, (None, -1.))[1])
                channel = pygame.mixer.Channel(index)
                channel.set_volume(0.)
                channel.play(sound, loops=-1)
                self._lanes[index] = (track, 0.)
        self.track = track

    def _play_score(self, game):
        if game.state == 'boss_finish' or (game.boss and not game.boss.dead):
            return 'boss'
        threshold = SCORE_COMBAT_EXIT if self._combat else SCORE_COMBAT_ENTER
        x = game.player.x + 6
        y = game.player.y + 10
        danger = not game.campaign.shop_open and any(
            not e.dead and hypot(e.x + e.w / 2 - x, e.y + e.h / 2 - y) <= threshold
            for e in game.enemies)
        if danger:
            self._combat = True
            self._clear_since = None
        elif self._combat:
            if self._clear_since is None:
                self._clear_since = game.time
            elif game.time - self._clear_since >= SCORE_COMBAT_RELEASE:
                self._combat = False
        return 'battle' if self._combat else 'journey'

    def cue(self, name):
        if self.presentation.muted or not pygame.mixer.get_init():
            return
        sound = self.presentation.sounds.get('world-'+name)
        if sound:
            if self.current_cue:
                self.current_cue.stop()
            sound.play()
            self.current_cue = sound

    def update(self, game):
        if self.presentation.muted or game.training or not pygame.mixer.get_init():
            if self.scene is not None or self.current_cue:
                self.stop()
            return
        scene = game.state
        if scene == 'play' and game.character_intro > 0 and game.area_index == 0:
            scene = 'memory'
        elif scene in ('play','boss_finish'):
            scene = game.area_index
        if scene != self.scene:
            self._stop_scene()
            self.scene = scene
            if isinstance(scene,int):
                self.layers = (pygame.mixer.Channel(1),pygame.mixer.Channel(2))
                for channel,name in zip(self.layers,BEDS[scene]):
                    sound = self.presentation.sounds.get('world-'+name)
                    if sound:
                        channel.set_volume(0.)
                        channel.play(sound,loops=-1,fade_ms=420)
            elif scene in ('memory','ending','gameover'):
                self.cue('defeat' if scene=='gameover' else scene)
        self._gate_voice(game)
        if self.layers:
            self.music(self._play_score(game), game.time)
            dark = night_strength(game.day_time)
            # Keep the vault echo, glacier wind or volcanic rumble audible
            # under the shared night drone. Only the forest changes beds fully.
            mix = dark if scene == 0 else dark*.74
            level = .17 if game.campaign.shop_open or game.boss else .32
            self.layers[0].set_volume(level*sqrt(1-mix))
            self.layers[1].set_volume(level*.8*sqrt(mix))
        elif scene in ('menu', 'lobby', 'victory'):
            self.music('home', game.time)
        elif self.track is not None or self._lanes:
            self.music(None, game.time)
