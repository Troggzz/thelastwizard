"""Render the training-room spell bank with Python and NumPy, without audio inputs."""
from pathlib import Path
import wave

import numpy as np


RATE = 44100
DEST = Path(__file__).resolve().parents[1] / 'assets' / 'audio'
TAU = np.pi * 2


class Sound:
    def __init__(self, name, seconds=.55):
        self.name = name
        self.rng = np.random.default_rng(int.from_bytes(name.encode(), 'little'))
        self.buffer = np.zeros(round(RATE * seconds))

    def add(self, start, length, amplitude, oscillator, attack=.002, decay=4.):
        offset = round(RATE * start)
        clip = self.buffer[offset:offset + round(RATE * length)]
        t = np.arange(len(clip)) / RATE
        envelope = np.minimum(1., t / attack) * np.exp(-decay * t / length)
        envelope *= np.clip((len(clip) - 1 - t * RATE) / (RATE * .014), 0, 1)
        clip += amplitude * oscillator(t) * envelope

    def note(self, start, length, amplitude, hz, end=None, **env):
        # Exponential pitch envelope gives an immediate attack followed by a stable pitch.
        target = hz if end is None else end
        speed = 6 / length
        def tone(t):
            phase = target*t + (hz-target) * (1-np.exp(-speed*t)) / speed
            return np.sin(TAU * phase)
        self.add(start, length, amplitude, tone, **env)

    def noise(self, start, length, amplitude, center, octaves=1., **env):
        def band(t):
            spectrum = np.fft.rfft(self.rng.normal(size=len(t)))
            hz = np.fft.rfftfreq(len(t), 1/RATE)
            spectrum *= np.exp(-.5 * (np.log2(np.maximum(hz, 1) / center) / octaves)**2)
            noise = np.fft.irfft(spectrum, n=len(t))
            return noise / noise.std()
        self.add(start, length, amplitude, band, **env)

    def ring(self, start, length, amp, pitch, ratios=(1., 2.13, 3.67)):
        for i, ratio in enumerate(ratios):
            self.note(start, length/(1+i*.45), amp/(1+i), pitch*ratio)

    def write(self):
        data = self.buffer
        # Keep the tails quiet, and leave headroom for repeated strikes.
        data = np.tanh(data / (np.sqrt(np.mean(data**2)) * 5))
        peak = {'tempest-hit': .66, 'tidal-hit': .75, 'kraken-hit': .78, 'wolf-hit': .78,
                'bell-hit': .63, 'mirror-hit': .71, 'comet-hit': .69}.get(self.name, .85)
        output = np.rint(data * peak * 32767 / np.max(np.abs(data))).astype('<i2')
        with wave.open(str(DEST / (self.name + '.wav')), 'wb') as wav:
            wav.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
            wav.writeframes(output.tobytes())


def frost():
    a, b = Sound('frost-lab'), Sound('frost-hit', .48)
    a.noise(0, .55, .13, 3650, .52, attack=.49, decay=.1)
    for i, f in enumerate((784, 1175, 1568, 2349, 2637)):
        a.ring(.09*i, .32, .26, f)
    b.noise(0, .088, .56, 3800)
    b.note(0, .18, .76, 380, 95)
    for i in range(20):
        b.ring(.001*i**2, .155, .29*(1-i/22), b.rng.uniform(1050, 2700))
    b.ring(.012, .46, .34, 928)
    return a, b


def thorns():
    a, b = Sound('thorns'), Sound('thorns-hit', .42)
    for i, delay in enumerate((0, .154, .279, .37, .45, .504)):
        a.noise(delay, .11, .32, 930 + 210*i, .68)
        a.ring(delay, .092, .7, 148 + 43*i, (1., 2.84, 4.13))
    a.noise(.04, .5, .28, 290, .7, attack=.49, decay=.12)
    for delay, pitch in ((0, 145), (.039, 235), (.093, 186), (.17, 345)):
        b.noise(delay, .061, .44, 1820, 1.25)
        b.ring(delay, .16, .89, pitch, (1., 2.83, 5.21))
    b.noise(.032, .38, .19, 550)
    return a, b


def tidal():
    a, b = Sound('tidal'), Sound('tidal-hit', .47)
    for clip, delay, freq, count in ((a,.036,245,16), (b,.043,385,12)):
        for i in range(count):
            f = clip.rng.uniform(.7, 2.) * (freq + i*16)
            clip.note(delay+i*.026, .082, .23, f, f*1.65)
    for i, f in enumerate((160, 450, 1420)):
        a.noise(.09*i, .55-.09*i, .18, f, .65, attack=.48-i*.07, decay=.1)
    b.note(0, .21, 1.32, 188, 67)
    b.noise(0, .25, .66, 310, 1.1, attack=.006)
    b.noise(.032, .43, .32, 2400, 1.4, attack=.039)
    return a, b


def quake():
    a, b = Sound('quake'), Sound('quake-hit', .69)
    a.noise(0, .55, .44, 98, .75, attack=.44, decay=.09)
    for i in range(9):
        a.note(.058*i, .13, .16+.07*i, 118+i*7, 52)
        a.noise(.058*i, .056, .18, 520)
    b.note(0, .59, 1.8, 146, 41)
    b.note(.024, .49, .82, 228, 73)
    b.noise(0, .62, .68, 125, 1.35)
    b.noise(0, .13, .43, 1650)
    for i in range(19):
        delay = b.rng.uniform(.056, .59)
        b.noise(delay, .085, .37*(1-delay), b.rng.uniform(330,1250), .7)
    return a, b


def phoenix():
    a, b = Sound('phoenix'), Sound('phoenix-hit', .64)
    for delay, pitch in ((0, 520), (.047, 646), (.105, 771)):
        a.note(delay, .44, .21, pitch, pitch*2.31, attack=.082, decay=2)
        a.noise(delay, .38, .19, pitch, .86, attack=.12, decay=1.1)
    b.noise(0, .59, .62, 254, 1.18, attack=.013)
    b.note(0, .31, .91, 233, 49)
    b.noise(.025, .52, .25, 1670, 1.07, attack=.036)
    for i in range(32):
        delay = b.rng.uniform(.06, .59)
        b.noise(delay, .025, .36*(1-delay), b.rng.uniform(1150,4450), attack=.0004)
    return a, b


def eclipse():
    a, b = Sound('eclipse'), Sound('eclipse-hit', .67)
    for pitch in (110, 113, 165, 220):
        a.note(0, .55, .29, pitch, pitch*.65, decay=.04, attack=.45)
    a.noise(0, .55, .17, 635, .7, attack=.51, decay=.04)
    a.ring(.055, .38, .37, 522, (1., 1.414, 3.19))
    b.note(0, .61, .95, 220, 41, decay=3.)
    b.noise(0, .15, .35, 680, 1.63)
    for i, pitch in enumerate((185, 123, 92.5)):
        b.ring(.075*i, .45, .31, pitch, (1., 1.414, 3.19))
    b.noise(.131, .47, .16, 155, .56, attack=.18)
    return a, b


def tempest():
    a, b = Sound('tempest'), Sound('tempest-hit', .155)
    for i in range(6):
        a.noise(.072*i, .19, .4, 450+i*390, .58, attack=.076, decay=1.5)
        a.note(.072*i, .11, .23, 230+110*i, 870+170*i)
    b.noise(0, .102, .54, 2750, 1.54, attack=.0006)
    b.note(0, .135, .89, 410, 116)
    for i in range(6):
        b.noise(.009 + i*.014, .018, .34, 3250, attack=.0005)
    return a, b


def lotus():
    a, b = Sound('lotus'), Sound('lotus-hit', .65)
    for i, pitch in enumerate((392, 494, 587, 740, 880)):
        a.ring(i*.097, .39, .56, pitch, (1., 2., 3.01))
        a.note(i*.097, .41, .21, pitch*1.005)
    for i, pitch in enumerate((196, 392, 494, 587, 784, 988)):
        b.ring(.023*i, .64, .66/(1+.18*i), pitch, (1., 2., 3.01))
    b.noise(0, .27, .24, 1260, 1.42)
    b.note(0, .33, .69, 396, 98)
    return a, b


def kraken():
    a, b = Sound('kraken', .60), Sound('kraken-hit', .48)
    # Deep pressure swell and uneven suction pops beneath a wet slap.
    a.noise(0, .6, .49, 132, .67, attack=.41, decay=.5)
    a.note(0, .59, .36, 44, 117, attack=.38, decay=.5)
    for i in range(11):
        t = .048 * i
        f = a.rng.uniform(80, 179)
        a.note(t, .09, .23, f*3.8, f)
        a.noise(t, .044, .13, 630)
    b.note(0, .36, 1.28, 295, 55)
    b.noise(0, .16, .67, 490, 1.4)
    b.noise(.021, .41, .38, 1750, 1.2, attack=.04)
    for i in range(8):
        b.note(.039+i*.031, .054, .23, 280+53*i, 84+45*i)
    return a, b


def scarab():
    a, b = Sound('scarab', .76), Sound('scarab-hit', .59)
    # Overlapping wingbeats accelerate, then separate into brittle clicks.
    for voice in (0, 5, 11):
        def wings(t, rate=voice):
            wing = TAU*((84+rate)*t + 49*t*t)
            return np.tanh(2*np.sin(wing)) * (.6 + .4*np.sin(TAU*(13+rate)*t))
        a.add(0, .76, .25, wings, attack=.52, decay=.17)
    for i in range(23):
        a.noise(.031*i, .057, .04+.007*i, 2180+220*np.cos(i), .75)
    b.noise(0, .32, .47, 218, 1.25)
    b.note(0, .24, .78, 279, 109)
    for t in sorted(b.rng.uniform(.002, .52, 45)):
        f = b.rng.uniform(370,1290)
        b.ring(t, .033, .44*(1-t), f, (1, 2.61, 3.42))
        b.noise(t, .018, .18, 2450)
    return a, b


def wolf():
    a, b = Sound('wolf', .48), Sound('wolf-hit', .36)
    # A rising formant and fading howl, followed by a short guttural rip.
    def howl(t):
        pitch = 265 + 226*np.sin(np.pi*t/.51)**.7 + 8*np.sin(TAU*9*t)
        phase = TAU*np.cumsum(pitch)/RATE
        return np.sin(phase) + .38*np.sin(phase*2) + .13*np.sin(phase*3)
    a.add(0, .48, .42, howl, attack=.13, decay=.87)
    a.noise(0, .47, .14, 730, .58, attack=.09)
    b.noise(0, .127, .42, 1430, 1.29)
    for i in range(10):
        t = i*.023
        b.noise(t, .041, .34*(1-i*.078), 423-i*15, .73)
        b.note(t, .064, .58-i*.052, 235-i*14, 72)
    b.note(0, .29, .66, 182, 63)
    return a, b


def bell():
    a, b = Sound('bell', .65), Sound('bell-hit', .69)
    # Reverse bronze shimmer, then inharmonic partials of a heavy temple bell.
    for i, ratio in enumerate((.5, 1., 1.194, 1.51, 2.005, 2.67, 3.86)):
        pitch = 293.66*ratio
        a.note(.035*i, .65-.035*i, .18/(1+i*.18), pitch*1.013, pitch,
               attack=.61-.035*i, decay=.06)
        b.note(0, .69, .52/(1+i*.24), pitch, decay=2.4+i*.24)
        b.note(.009, .68, .15/(1+i*.2), pitch*1.007, decay=3.2+i*.18)
    a.noise(0,.65,.11,1510,.8,attack=.61,decay=.2)
    b.noise(0,.07,.34,920,1.47)
    b.note(0,.19,.64,277,74)
    return a, b


def clock():
    a, b = Sound('clock', .74), Sound('clock-hit', .57)
    for i, t in enumerate((0, .19, .35, .48, .58, .65, .698)):
        a.ring(t, .059, .68, (780, 594)[i%2], (1., 2.24, 3.06))
        a.noise(t, .032, .41, 1720)
    a.noise(0, .74, .12, 530, .39, attack=.71, decay=.14)
    b.ring(0, .28, .71, 216, (1., 2.71, 6.02))
    b.noise(0, .091, .45, 2280)
    b.note(0, .52, .68, 788, 44)
    for i in range(12):
        b.ring(.04+i*.036, .036, .27*(1-i/13), 1260-91*i)
    return a, b


def mirror():
    a, b = Sound('mirror', .50), Sound('mirror-hit', .31)
    for i, f in enumerate((550, 825, 1100, 1650)):
        a.note(.032*i, .5-.032*i, .16, f, f*1.5, attack=.27, decay=.69)
        a.note(.032*i, .5-.032*i, .16, f*2., f*1.501, attack=.33, decay=.69)
    b.noise(0, .072, .46, 3270, .93)
    for i in range(8):
        f = 948+127*i
        b.ring(.008*i, .24, .43/(1+i*.27), f, (1., 1.999, 2.79))
    b.note(0, .16, .61, 345, 117)
    return a, b


def serpent():
    a, b = Sound('serpent', .62), Sound('serpent-hit', .56)
    # Narrowband hiss moving up in steps and a dry rattle at the tail.
    for i in range(9):
        a.noise(.057*i, .17, .21+.023*i, 1750+i*370, .36, attack=.052, decay=1.73)
    for i in range(16):
        a.ring(i*.036, .034, .23, 399+83*(i%2))
    b.noise(0, .094, .58, 1600, 1.29)
    b.note(0, .24, .74, 592, 66)
    for i in range(7):
        b.noise(.05+i*.051, .156, .28*(1-i*.109), 5100-i*450, .41, attack=.01)
    b.ring(.047, .42, .37, 173, (1., 1.44, 2.6))
    return a, b


def comet():
    a, b = Sound('comet', .44), Sound('comet-hit', .21)
    for i in range(4):
        a.note(i*.063, .44-i*.063, .24, 1820+216*i, 185+45*i, attack=.12, decay=.4)
    a.noise(0, .44, .38, 870, 1.23, attack=.41, decay=.09)
    b.note(0, .2, .96, 311, 61)
    b.noise(0, .14, .49, 806, 1.47)
    b.noise(.024, .17, .25, 1930)
    b.ring(.012, .13, .17, 1478)
    return a, b


def soul():
    a = Sound('soul', .84)
    # Breath into a slightly detuned spectral choir, then a low arrival beat.
    a.noise(0, .71, .22, 860, .63, attack=.37, decay=.86)
    for i, pitch in enumerate((147, 174.61, 220, 293.66)):
        for ratio in (.992, 1.009):
            a.note(.038*i, .77, .175, pitch*.45, pitch*ratio, attack=.3, decay=1.95)
    a.note(.36, .43, .81, 184, 55)
    a.ring(.378, .46, .32, 587.32, (1., 1.49, 2.005))
    return a


def firewave():
    a, b = Sound('firewave', .92), Sound('firewave-hit', .34)
    for i in range(3):
        start = .20 * i
        a.noise(start, .43, .27, 930 + i * 280, 1.25, attack=.11, decay=1.3)
        a.note(start, .38, .20, 310 + i * 70, 92, attack=.07, decay=1.6)
        a.noise(start + .09, .28, .15, 2600 + i * 340, 1.1)
    b.noise(0, .13, .46, 1760, 1.2, attack=.0007)
    b.note(0, .24, .88, 210, 61)
    b.noise(.03, .30, .26, 890, 1.1)
    return a, b


def frostlance():
    a, b = Sound('frostlance', .74), Sound('frostlance-hit', .46)
    for i, hz in enumerate((587, 784, 1175, 1760, 2350)):
        a.ring(.085 * i, .34, .33, hz, (1, 2.01, 3.98))
    a.noise(.14, .54, .18, 3460, .66, attack=.5, decay=.23)
    b.noise(0, .11, .60, 3850, .61)
    b.note(0, .23, .83, 352, 73)
    for i in range(13):
        b.ring(.009 * i, .19, .34 * (1 - i / 14), 1250 + i * 103)
    return a, b


def thunderclap():
    a, b = Sound('thunderclap', .56), Sound('thunderclap-hit', .39)
    a.noise(0, .53, .38, 190, .68, attack=.46, decay=.12)
    for i in range(7):
        a.ring(.055 * i, .18, .24, 440 + i * 195, (1, 2.3, 4.2))
    b.noise(0, .10, .69, 2550, .81, attack=.0005)
    b.note(0, .34, 1.15, 164, 48)
    b.noise(.02, .32, .38, 570, .7)
    for i in range(4):
        b.ring(.027 * i, .115, .30, 910 + i * 280)
    return a, b


def groundbreak():
    a, b = Sound('groundbreak', .98), Sound('groundbreak-hit', .42)
    a.noise(0, .95, .47, 112, .76, attack=.88, decay=.08)
    for i in range(8):
        t = .11 * i
        a.note(t, .18, .18 + .025 * i, 135 + i * 14, 48)
        a.noise(t, .07, .17, 580 + i * 105)
    b.note(0, .39, 1.22, 168, 43)
    b.noise(0, .35, .66, 142, .78)
    for i in range(17):
        t = .018 + .018 * i
        b.noise(t, .055, .31 * (1 - i / 20), 730 + i * 97, .9)
    return a, b


def holysmite():
    a, b = Sound('holysmite', .72), Sound('holysmite-hit', .58)
    for i, hz in enumerate((220, 330, 440, 554.37, 659.25, 880)):
        a.note(.035 * i, .69 - i * .035, .18, hz, hz * 1.003, attack=.61, decay=.12)
        a.ring(.07 * i, .34, .19, hz * 2, (1, 2, 3.01))
    b.noise(0, .13, .30, 1680, .88)
    b.note(0, .48, 1.05, 247, 57)
    for i, hz in enumerate((494, 659, 880, 1175, 1568)):
        b.ring(.023 * i, .52, .32 / (1 + i * .22), hz, (1, 2, 3.01))
    return a, b


def shadowrift():
    a, b = Sound('shadowrift', .82), Sound('shadowrift-hit', .37)
    a.noise(0, .8, .32, 240, .5, attack=.72, decay=.1)
    for i in range(8):
        t = .085 * i
        a.note(t, .22, .18, 650 - i * 44, 175, attack=.09, decay=1.5)
        a.noise(t, .12, .16, 1700 + i * 190, 1.3)
    b.noise(0, .09, .63, 3140, .91)
    b.note(0, .30, .97, 284, 62)
    for i in range(8):
        b.ring(.017 * i, .2, .34 * (1 - i / 9), 1320 + i * 111, (1, 2.01, 3.4))
    return a, b


def bladestorm():
    a, b = Sound('bladestorm', 1.05), Sound('bladestorm-hit', .28)
    for i in range(10):
        t = .075 * i
        a.noise(t, .13, .19, 1280 + i * 210, 1.3, attack=.028)
        a.note(t, .16, .18, 340 + i * 52, 920 + i * 120, attack=.04)
    a.ring(.12, .84, .22, 640, (1, 1.5, 2.01, 3.01))
    b.noise(0, .07, .52, 2850, .75, attack=.0005)
    for i, hz in enumerate((1760, 1320, 990, 740)):
        b.ring(.012 * i, .21, .44 / (1 + i * .25), hz, (1, 2.01, 3.01))
    b.note(0, .19, .72, 310, 115)
    return a, b


def spiritbarrage():
    a, b = Sound('spiritbarrage', 1.15), Sound('spiritbarrage-hit', .25)
    for i in range(5):
        start = .13 * i
        a.note(start, .31, .19, 720 + i * 110, 1140 + i * 130, attack=.12, decay=1.25)
        a.noise(start, .30, .14, 920 + i * 185, .7, attack=.15)
    b.noise(0, .10, .40, 1810, 1.1, attack=.0006)
    b.ring(0, .23, .57, 587, (1, 1.49, 2.01, 2.99))
    b.note(0, .18, .69, 245, 77)
    return a, b


def magma_core(a, b):
    a.noise(0, .64, .27, 108, .8, attack=.55, decay=.2)
    for delay in a.rng.uniform(0, .57, 24):
        f = a.rng.uniform(135, 330)
        a.note(delay, .08, .29, f, f*1.9)
        a.noise(delay, .05, .12, 790)
    b.noise(0, .35, .58, 207, 1.4)
    b.note(0, .33, .98, 155, 53)
    for t in b.rng.uniform(.03, .31, 28):
        b.noise(t, .032, .22, b.rng.uniform(1250, 3950), .78, attack=.0004)


def permafrost(a, b):
    for i, f in enumerate((1175, 880, 1568, 1319, 2349, 3136)):
        a.ring(i*.108, .32, .32, f, (1, 1.43, 2.79))
    a.noise(.08, .64, .12, 4450, .45, attack=.57, decay=.1)
    b.note(0, .42, .79, 470, 86)
    b.noise(0, .104, .68, 3970, .86)
    for t in b.rng.uniform(.008, .59, 36):
        b.ring(t, .154, .36*(1-t), b.rng.uniform(1250, 3600), (1, 1.57, 2.1))


def storm_cage(a, b):
    a.add(0, .56, .4, lambda t: np.sin(TAU*(85*t+215*t*t)+2*np.sin(TAU*120*t)),
          attack=.42, decay=.18)
    for t in a.rng.uniform(0, .53, 19):
        a.noise(t, .028, .25, 3450, attack=.0003)
    for t in (0, .009, .03, .063):
        b.noise(t, .053, .49, 2520, 1.2, attack=.0003)
        b.note(t, .048, .45, 2490, 155)
    b.noise(.015, .245, .64, 174, .9)


def leviathan(a, b):
    a.add(0, .68, .49, lambda t: np.sin(TAU*(105*t + 297*t*t - 240*t**3)
                                       + 1.5*np.sin(TAU*8*t)), attack=.2, decay=1.1)
    for i, f in enumerate((116, 370, 1070)):
        a.noise(i*.13, .68-i*.13, .19, f, .68, attack=.32, decay=.2)
    b.noise(0, .29, .67, 435, 1.15)
    b.noise(.032, .28, .26, 2850, .84, attack=.036)
    for t in b.rng.uniform(.025, .23, 11):
        f = b.rng.uniform(313, 845)
        b.note(t, .075, .31, f, f*1.66)


def gale_reapers(a, b):
    for i in range(6):
        a.noise(i*.05, .17, .3, 480+380*i, .44, attack=.073, decay=1.07)
    a.note(.01, .39, .12, 1770, 534, attack=.23, decay=.5)
    b.noise(0, .178, .48, 1180, 1.38, attack=.006)
    b.note(0, .105, .56, 1280, 169)
    b.noise(.023, .18, .27, 4300, .48, attack=.014)


def stone_titan(a, b):
    for i, t in enumerate((0, .21, .36, .45, .52, .565)):
        a.noise(t, .158, .29, 240+65*i, .66)
        a.ring(t, .19, .47, 82+19*i, (1, 2.43, 4.06))
    b.note(0, .414, 1.48, 193, 41, decay=3.1)
    b.noise(0, .33, .72, 121, .9)
    for t in b.rng.uniform(.006, .348, 17):
        b.noise(t, .073, .43*(1-t), b.rng.uniform(480, 1170), .75)
        b.note(t, .058, .38, 340, 125)


def solar_flare(a, b):
    for i, f in enumerate((196, 294, 392, 494, 587, 784, 1175)):
        a.note(i*.07, .88-i*.07, .18, f*.91, f, attack=.44, decay=.32)
    a.noise(.3, .58, .149, 1470, 1.2, attack=.53, decay=.25)
    b.note(0, .57, 1.22, 305, 73)
    b.noise(0, .28, .44, 850, 1.28)
    for i, f in enumerate((392, 494, 587, 784, 988, 1175, 1568)):
        b.ring(.018*i, .684, .34, f, (1, 2, 3.01))


def umbral_grasp(a, b):
    for i in range(3):
        a.noise(.144*i, .3, .23, 1550/(i+1), .46, attack=.24, decay=.1)
        a.note(.144*i, .3, .4, 490/(i+1), 70, attack=.19, decay=.24)
    b.add(0, .41, .66, lambda t: np.sin(TAU*(122*t-94*t*t))*(1+.55*np.sin(TAU*27*t)))
    for i in range(3):
        b.noise(i*.042, .093, .39, 710-i*174, .77)
        b.note(i*.042, .19, .52, 362-i*74, 118-i*21)


def steam_dragon(a, b):
    def roar(t):
        pitch = 93 + 69*np.sin(np.pi*t/.72) + 7*np.sin(TAU*31*t)
        phase = TAU*np.cumsum(pitch)/RATE
        return np.tanh(2*np.sin(phase) + np.sin(phase*2.012) + .55*np.sin(phase*4))
    a.add(0, .72, .49, roar, attack=.13, decay=.74)
    a.noise(0, .72, .27, 680, .59, attack=.17, decay=.72)
    a.noise(.26, .46, .26, 3400, .41, attack=.27, decay=.11)
    b.note(0, .28, .9, 240, 56)
    b.noise(0, .27, .62, 294, 1.2)
    b.noise(.017, .37, .42, 2950, .6, attack=.021, decay=2.7)


def prism_catastrophe(a, b):
    for i, f in enumerate((523, 659, 784, 988, 1046, 1318, 1568, 1976)):
        a.ring(.065*i, .29, .32, f, (1, 2.002, 4.015))
        a.note(.065*i, .28, .11, f*1.5, f, attack=.048, decay=1.5)
    b.noise(0, .09, .33, 3060, .73)
    for i, f in enumerate((2093, 1568, 1318, 988, 784)):
        b.ring(.016*i, .16, .44, f, (1, 1.499, 2.05))
    b.note(0, .156, .72, 523, 131)


def plasma_rift(a, b):
    for detune in (0, 7):
        a.add(0, .7, .32, lambda t: np.sin(TAU*((181+detune)*t+433*t*t) +
                                        3*np.sin(TAU*(89*t+183*t*t))), attack=.54, decay=.31)
    b.add(0, .4, .56, lambda t: np.sin(TAU*109*t + 7*np.sin(TAU*57*t)*np.exp(-8*t)))
    b.note(0, .22, .63, 2610, 185)
    b.noise(0, .22, .45, 930, 1.2)
    b.noise(.079, .34, .25, 3290, .61, attack=.054)


def glacier_break(a, b):
    a.noise(0, .62, .28, 137, .42, attack=.48, decay=.25)
    for i in range(5):
        t = i*.12
        a.note(t, .19, .19, 1670-i*207, 391-i*49)
        a.noise(t, .092, .21, 2670, .54)
    b.noise(0, .16, .46, 2490, .94)
    b.note(0, .35, 1.1, 178, 45)
    for t in b.rng.uniform(.024, .28, 15):
        b.ring(t, .08, .32, b.rng.uniform(350, 1180), (1, 2.7, 4.11))


def thunder_root(a, b):
    for i in range(9):
        t = .061*i
        a.ring(t, .099, .53, 121+i*27, (1, 2.61, 5.89))
        a.noise(t, .045, .22, 1760, .91)
    a.note(.21, .34, .26, 142, 710, attack=.31, decay=.23)
    for i, f in enumerate((175, 294, 227)):
        b.ring(.054*i, .19, .76, f, (1, 1.96, 4.86))
        b.noise(.054*i, .09, .43, 1460, 1.16)
    for t in b.rng.uniform(.098, .354, 12):
        b.note(t, .043, .26, 2490, 476)
        b.noise(t, .018, .25, 3770, .7)


def eclipse_dive(a, b):
    for f in (440, 466, 659):
        a.add(0, .8, .22, lambda t: np.sin(TAU*f*(t-.56*t*t)), attack=.54, decay=.6)
    a.noise(.15, .65, .26, 687, 1.1, attack=.59, decay=.17)
    b.note(0, .78, 1.16, 165, 38, decay=3.4)
    b.noise(0, .25, .59, 264, 1.58)
    for i, f in enumerate((146.8, 220, 311, 587.3)):
        b.ring(i*.053, .66, .36, f, (1, 1.41, 2.01))
    b.noise(.21, .62, .16, 740, .52, attack=.135, decay=2.7)


def void_torrent(a, b):
    for i in range(3):
        a.noise(i*.085, .35, .23, 1450/(2**i), .53, attack=.29, decay=.21)
    a.add(0, .52, .48, lambda t: np.sin(TAU*64*t)*(1+.59*np.cos(TAU*15*t)),
          attack=.38, decay=.33)
    b.noise(0, .28, .34, 205, .79)
    for i in range(5):
        b.note(.036*i, .14, .57, 82+i*9, 396-i*42)
        b.noise(.036*i, .081, .22, 1060-i*141, .33)


def astral_orbit(a, b):
    for i, f in enumerate((587, 880, 1175, 880, 1319)):
        a.note(.084*i, .21, .26, f*.72, f, attack=.042, decay=2.17)
        a.note(.084*i, .205, .14, f*1.25, f*2, attack=.045, decay=2.39)
    b.ring(0, .224, .63, 440, (1, 2.99, 5.02))
    b.ring(.042, .17, .29, 659, (1, 2, 4.01))
    b.noise(0, .065, .3, 1340, .78)
    b.note(0, .14, .44, 330, 110)


ELEMENTS = {
    magma_core: .36, permafrost: .75, storm_cage: .26, leviathan: .32,
    gale_reapers: .21, stone_titan: .43, solar_flare: .82, umbral_grasp: .42,
    steam_dragon: .39, prism_catastrophe: .22, plasma_rift: .44, glacier_break: .36,
    thunder_root: .41, eclipse_dive: .86, void_torrent: .31, astral_orbit: .225,
}


def render_elements():
    import sys
    sys.path.insert(0, str(DEST.parents[1]))
    from lab_elements import BEATS, DURATION

    # The game schedules repeated strikes. Only the wind-up belongs in the first file.
    for synth, tail in ELEMENTS.items():
        name = synth.__name__
        beats = BEATS[name.upper()]
        gaps = [end-start for start, end in zip(beats, (*beats[1:], DURATION))]
        if tail > min(gaps):
            raise ValueError(f'{name}: hit sample extends past the next beat')
        charge, hit = Sound(name, beats[0]), Sound(name+'-hit', tail)
        synth(charge, hit)
        charge.write()
        hit.write()


def render_originals():
    for spell in (frost, thorns, tidal, quake, phoenix, eclipse, tempest, lotus,
                  kraken, scarab, wolf, bell, clock, mirror, serpent, comet,
                  firewave, frostlance, thunderclap, groundbreak, holysmite,
                  shadowrift, bladestorm, spiritbarrage):
        charge, hit = spell()
        charge.write()
        hit.write()
    soul().write()


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--elements-only', action='store_true', help='Render only pages 5 and 6')
    if not parser.parse_args().elements_only:
        render_originals()
    render_elements()
