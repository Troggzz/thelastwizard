"""Campaign soundscape. Channels 1 and 2 are reserved by Presentation."""
from math import sqrt

import pygame

from day_cycle import night_strength


# The underground, glacier and citadel have no forest insects at night.
BEDS = (('day','night'), ('vault','depth'), ('frost','depth'), ('ash','depth'))


class WorldAudio:
    def __init__(self, presentation):
        self.presentation = presentation
        self.layers = ()
        self.current_cue = None
        self.scene = None

    def stop(self):
        if pygame.mixer.get_init():
            for channel in self.layers:
                channel.stop()
            if self.current_cue:
                self.current_cue.stop()
        self.layers = ()
        self.current_cue = None
        self.scene = None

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
            if self.scene or self.current_cue:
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
            dark = night_strength(game.day_time)
            # Keep the vault echo, glacier wind or volcanic rumble audible
            # under the shared night drone. Only the forest changes beds fully.
            mix = dark if scene == 0 else dark*.74
            level = .17 if game.campaign.shop_open or game.boss else .32
            self.layers[0].set_volume(level*sqrt(1-mix))
            self.layers[1].set_volume(level*.8*sqrt(mix))
