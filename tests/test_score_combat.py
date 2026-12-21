"""Battle score selection and offline PCM playback through SDL's dummy driver."""
import os
import tempfile
from array import array
from math import sqrt
from pathlib import Path
from types import SimpleNamespace as NS
import unittest
import wave

import numpy as np

os.environ['SDL_AUDIODRIVER'] = 'dummy'
import pygame

from audio_config import GATE_VOICES, files, gain
from world_audio import WorldAudio


ASSETS = Path(__file__).resolve().parents[1] / 'assets'


class CombatScoreTests(unittest.TestCase):
    def setUp(self):
        pygame.mixer.init()
        bank = files(ASSETS)
        self.sounds = {name: pygame.mixer.Sound(str(path))
                       for name, path in bank.items() if name.startswith('score-')}
        self.audio = WorldAudio(NS(sounds=self.sounds, muted=False))
        self.addCleanup(self.audio.stop)
        self.game = NS(state='play', time=0., training=False, character_intro=0,
                       area_index=0, day_time=0., boss=None,
                       campaign=NS(current=None, merchant_ready=False, shop_open=False),
                       player=NS(x=0., y=0., w=12, h=15), enemies=[])

    def step(self, time):
        self.game.time = time
        self.audio.update(self.game)
        return self.audio.track

    def test_live_enemy_uses_near_and_far_thresholds_and_a_release_delay(self):
        enemy = NS(x=170., y=0., w=12, h=15, dead=False)
        self.game.enemies = [enemy]
        self.assertEqual(self.step(0.), 'journey')
        enemy.x = 100.
        self.assertEqual(self.step(.1), 'battle')
        enemy.x = 170.
        self.assertEqual(self.step(3.), 'battle')
        enemy.x = 220.
        self.assertEqual(self.step(3.1), 'battle')
        enemy.x = 170.
        self.assertEqual(self.step(3.9), 'battle')
        enemy.dead = True
        self.assertEqual(self.step(4.), 'battle')
        self.assertEqual(self.step(5.5), 'battle')
        self.assertEqual(self.step(6.2), 'journey')

    def test_score_overlaps_on_transition_and_settles_without_replaying(self):
        self.assertEqual(self.step(0.), 'journey')
        self.step(.8)
        journey = pygame.mixer.Channel(4)
        battle = pygame.mixer.Channel(6)
        enemy = NS(x=90., y=0., w=12, h=15, dead=False)
        self.game.enemies = [enemy]
        self.assertEqual(self.step(1.), 'battle')
        self.assertEqual(journey.get_sound(), self.sounds['score-journey'])
        self.assertEqual(battle.get_sound(), self.sounds['score-battle'])
        self.step(1.2)
        self.assertGreater(journey.get_volume(), 0.)
        self.assertGreater(battle.get_volume(), 0.)
        self.step(2.)
        self.assertFalse(journey.get_busy())
        first_volume = battle.get_volume()
        self.step(2.1)
        self.assertGreater(first_volume, .27)
        self.assertEqual(battle.get_volume(), first_volume)
        self.game.training = True
        self.step(2.2)
        self.assertFalse(battle.get_busy())

    def test_boss_has_distinct_score_through_finisher_and_can_return_to_battle(self):
        self.game.enemies = [NS(x=100., y=0., w=12, h=15, dead=False)]
        self.game.boss = NS(dead=False)
        self.assertEqual(self.step(0.), 'boss')
        self.game.state, self.game.boss.dead = 'boss_finish', True
        self.assertEqual(self.step(.7), 'boss')
        self.game.state = 'play'
        self.assertEqual(self.step(1.), 'battle')

    def test_pcm_assets_decode_and_have_bar_length_headroom_and_small_loop_seam(self):
        for name, bpm in (('home', 110), ('journey', 124), ('battle', 148), ('boss', 168)):
            with self.subTest(name=name):
                with wave.open(str(ASSETS / 'audio' / f'score-{name}.wav'), 'rb') as clip:
                    rate = clip.getframerate()
                    self.assertEqual((rate, clip.getnchannels(), clip.getsampwidth()), (22050, 1, 2))
                    self.assertEqual(clip.getnframes(), round(32 * 60 * rate / bpm))
                    pcm = array('h', clip.readframes(clip.getnframes()))
                self.assertGreater(max(pcm), 12000)
                rms = sqrt(sum(sample**2 for sample in pcm) / len(pcm)) / 32768
                # Nhạc phải nổi rõ nhưng không clip; boss/journey phải có thân lực.
                rms_lo = .065 if name == 'home' else .082
                rms_hi = .11
                self.assertTrue(rms_lo <= rms <= rms_hi, (name, rms))
                self.assertLess(max(max(pcm), -min(pcm)), 29500)
                self.assertLess(abs(pcm[0] - pcm[-1]), 700)
                length = self.sounds[f'score-{name}'].get_length()
                self.assertAlmostEqual(length, len(pcm) / rate, places=3)
                # PCM attacks should fall on the sixteenth-note grid, not merely
                # fit the nominal WAV duration. Compare positive transient energy.
                total = on_beat = previous = 0.
                step = rate // 200
                subdivision = 15 / bpm
                for i in range(step, len(pcm) - step, step):
                    energy = sqrt(sum((pcm[j] - pcm[j-1])**2 for j in range(i, i+step)) / step)
                    attack = max(0., energy - previous)
                    time = (i + step) / rate
                    if abs(time - round(time / subdivision) * subdivision) < .02:
                        on_beat += attack
                    total += attack
                    previous = energy
                # Nhịp rõ: transient phải rơi đúng lưới (tránh pad ru ngủ).
                threshold = .72 if name == 'home' else .80
                self.assertGreater(on_beat / total, threshold, (name, on_beat/total))

    def test_boss_phrase_stays_relentless_and_hits_downbeat(self):
        with wave.open(str(ASSETS / 'audio' / 'score-boss.wav'), 'rb') as clip:
            rate = clip.getframerate()
            pcm = np.frombuffer(clip.readframes(clip.getnframes()), '<i2') / 32768.
        beat = 60 / 168
        # Boss không được "ru ngủ" bằng khoảng trống dài: cuối ô 16 vẫn có thân lực.
        late_bar = pcm[round(15.5 * beat * rate):round(16 * beat * rate)]
        downbeat = pcm[round(16 * beat * rate):round(16.45 * beat * rate)]
        self.assertGreater(np.sqrt(np.mean(late_bar**2)), .05)
        self.assertGreater(np.sqrt(np.mean(downbeat**2)), .14)
        self.assertGreater(np.max(np.abs(downbeat)), .20)

    def test_master_gain_and_active_gate_voice_apply_separately_to_music(self):
        self.audio.presentation.volume = .8
        self.sounds['score-journey'].set_volume(.8 * gain('score-journey', False))
        self.step(0.)
        self.step(.6)
        channel = pygame.mixer.Channel(4)
        base = channel.get_volume() * channel.get_sound().get_volume()
        # SCORE_VOLUME*.8 (master) * score gain => nhạc nổi rõ hơn, chưa lấn clip.
        self.assertTrue(.42 < base < .50, base)

        area, speaker, text = next(key for key in GATE_VOICES if key[0] == 0)
        self.game.campaign = NS(current={'anchor': 'npc', 'speaker': speaker, 'text': text},
                                area=area, npc_x=40, merchant_ready=True, shop_open=False,
                                remaining=2.)
        self.game.camera_x = 0
        with tempfile.TemporaryDirectory() as folder:
            self.game.asset_dir = Path(folder)
            directory = self.game.asset_dir / 'audio' / 'voices'
            directory.mkdir(parents=True)
            with wave.open(str(directory / (GATE_VOICES[(area, speaker, text)] + '.wav')), 'wb') as clip:
                clip.setparams((1, 2, 22050, 0, 'NONE', 'uncompressed'))
                clip.writeframes(b'\0\0' * 44100)
            self.step(.62)
            self.step(.74)
            self.assertGreater(self.audio._voice.get_num_channels(), 0)
            self.assertAlmostEqual(self.audio._voice.get_volume(), .68, delta=.01)
            ducked = channel.get_volume() * channel.get_sound().get_volume()
            self.assertTrue(.17 < ducked < .22, ducked)
            self.game.campaign.current = None
            self.step(.80)
            self.assertLess(channel.get_volume() * channel.get_sound().get_volume(), base)
            self.step(1.23)
            self.assertAlmostEqual(channel.get_volume() * channel.get_sound().get_volume(), base)

    def test_revoiced_combat_cues_keep_latency_and_level_with_a_stronger_body(self):
        bank = files(ASSETS)
        for cue, duration, low_energy, max_low in (('hit', .15, .50, .83),
                                                   ('heavy', .19, .78, .94),
                                                   ('storm', .605, .54, .75)):
            with self.subTest(cue=cue):
                sound = pygame.mixer.Sound(str(bank[cue]))
                self.assertAlmostEqual(sound.get_length(), duration, places=3)
                with wave.open(str(bank[cue]), 'rb') as clip:
                    self.assertEqual(clip.getnchannels(), 1)
                    rate = clip.getframerate()
                    pcm = np.frombuffer(clip.readframes(clip.getnframes()), '<i2') / 32768.
                self.assertLess(np.max(np.abs(pcm)), .93)
                self.assertTrue(.155 < np.sqrt(np.mean(pcm**2)) < .201)
                self.assertGreater(np.max(np.abs(pcm[:int(rate * .008)])), .15)
                power = np.abs(np.fft.rfft(pcm))**2
                frequencies = np.fft.rfftfreq(len(pcm), d=1/rate)
                body = power[(frequencies >= 48) & (frequencies < 250)].sum() / power.sum()
                self.assertTrue(low_energy < body < max_low, (cue, body))
