"""Campaign soundscape and music on dedicated mixer channels."""
from math import sqrt

import pygame

from day_cycle import night_strength
from audio_config import BEDS, SCORE


class WorldAudio:
    def __init__(self, presentation):
        self.presentation = presentation
        self.layers = ()
        self.current_cue = None
        self.scene = None
        self.track = None

    def stop(self):
        if pygame.mixer.get_init():
            if self.track:
                pygame.mixer.Channel(4).stop()
            for channel in self.layers:
                channel.stop()
            if self.current_cue:
                self.current_cue.stop()
        self.layers = ()
        self.current_cue = None
        self.scene = None
        self.track = None

    def music(self, track):
        if track == self.track:
            return
        channel = pygame.mixer.Channel(4)
        sound = self.presentation.sounds.get(SCORE.get(track))
        if sound:
            channel.play(sound, loops=-1, fade_ms=360)
        else:
            channel.stop()
        channel.set_volume(.30)
        self.track = track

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
        if scene == 'play' and game.character_intro > 0:
            scene = 'memory'
        elif scene in ('play','boss_finish'):
            scene = game.area_index
        if scene != self.scene:
            self.stop()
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
        if self.layers:
            self.music('battle' if game.boss and not game.boss.dead else 'journey')
            dark = night_strength(game.day_time)
            # Keep the vault echo, glacier wind or volcanic rumble audible
            # under the shared night drone. Only the forest changes beds fully.
            mix = dark if scene == 0 else dark*.74
            level = .17 if game.campaign.shop_open or game.boss else .32
            self.layers[0].set_volume(level*sqrt(1-mix))
            self.layers[1].set_volume(level*.8*sqrt(mix))
        elif scene in ('menu', 'lobby', 'victory'):
            self.music('home')
