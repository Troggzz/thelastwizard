"""Rebuild campaign ambience and cues offline with pygame and numpy.

Place the following CC0 sources in review/ (use the original filenames):
Forest_Ambience.mp3 — TinyWorlds, https://opengameart.org/content/forest-ambience
cricketsounds090613.mp3 — syncopika, https://opengameart.org/content/cricket-sounds
RPGsounds_Kenney.zip — Kenney Vleugels, https://kenney.nl/assets/rpg-audio
All filters, pitched layers and original melodic cues are generated here.
"""
import io
import os
from pathlib import Path
import wave
from zipfile import ZipFile

import numpy as np
import pygame

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'review'
OUTPUT = ROOT/'assets'/'audio'
RATE = 22050


def decode(source):
    buf = pygame.mixer.Sound(file=source).get_raw()
    x = np.frombuffer(buf, dtype='<i2').astype(float)/32768
    return x - x.mean()


def export(name, x, loop=False):
    if not loop:
        x[:50] *= np.linspace(0, 1, 50)
        x[-600:] *= np.linspace(1, 0, 600)
    gain = min(.87/np.max(np.abs(x)), (.12 if loop else .21)/np.std(x))
    with wave.open(str(OUTPUT/f'world-{name}.wav'), 'wb') as out:
        out.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        out.writeframes(np.rint(x*gain*32767).astype('<i2').tobytes())


def bed(filename, length):
    # Equal-power crossfade the last second onto the first, then rotate the
    # seam back into the source so the next sample is always contiguous.
    x = decode(str(SOURCE/filename))[RATE:RATE*(length+2)]
    phase = np.linspace(0, np.pi/2, RATE)
    x[-RATE:] = x[-RATE:]*np.cos(phase) + x[:RATE]*np.sin(phase)
    return x[RATE:]


def texture(signal, *bands):
    # Reshape the wind in a circular FFT so the loop has no filter transient.
    f = np.fft.rfftfreq(len(signal), 1/RATE)
    weights = sum(gain*np.exp(-.5*((f-centre)/width)**2)
                  for centre,width,gain in bands)
    return np.fft.irfft(np.fft.rfft(signal)*weights*(1-np.exp(-(f/55)**2)))


def bell(hz, seconds, attack=.008):
    t = np.arange(round(RATE*seconds))/RATE
    wavelet = sum(vol*np.sin(2*np.pi*hz*ratio*t)*np.exp(-decay*t/seconds)
                  for ratio,vol,decay in ((1,1,5),(2.01,.35,8),(3.84,.2,12)))
    return wavelet*np.minimum(t/attack, 1.)


def cue(name, *layers):
    result = np.zeros(max(round(start*RATE)+len(x) for start,x in layers))
    for start,x in layers:
        i = round(start*RATE)
        result[i:i+len(x)] += x
    export(name, result)


def knock():
    """One knuckle tap. The ending timeline triggers each knock separately."""
    t = np.arange(round(RATE*.16))/RATE
    noise = np.random.default_rng(424).standard_normal(t.size)
    tap = texture(noise, (1450, 790, 1), (3100, 830, .46))
    panel = sum(gain*np.sin(2*np.pi*hz*t)*np.exp(-t/decay)
                for hz, gain, decay in ((180, .68, .031), (370, 1, .020),
                                        (630, .62, .012), (1080, .33, .008)))
    export('knock', panel + 1.3*tap*np.exp(-t/.004))


def build():
    os.environ['SDL_AUDIODRIVER'] = 'dummy'
    pygame.mixer.init(RATE,-16,1,allowedchanges=0)
    OUTPUT.mkdir(exist_ok=True,parents=True)
    knock()
    forest = bed('Forest_Ambience.mp3',25)
    export('day', forest, True)
    export('night', bed('cricketsounds090613.mp3',23), True)
    # Darker rooms share a low night layer in place of outdoor insects.
    wind = np.roll(forest, RATE*6)[:RATE*14].copy()
    phase = np.linspace(0, np.pi/2, RATE)
    wind[-RATE:] = wind[-RATE:]*np.cos(phase) + wind[:RATE]*np.sin(phase)
    wind = wind[RATE:]
    export('vault', texture(wind,(108,17,1),(290,65,.42)), True)
    export('frost', texture(wind,(460,310,.45),(1080,70,.8),(1900,480,.38)), True)
    export('ash', texture(wind,(180,92,1),(670,320,.35)), True)
    export('depth', texture(wind,(74,12,1),(150,15,.45),(420,70,.10)), True)
    with ZipFile(SOURCE/'RPGsounds_Kenney.zip') as bank:
        def foley(name, speed=1.):
            x = decode(io.BytesIO(bank.read('OGG/'+name+'.ogg')))
            active = np.flatnonzero(abs(x)>.015*np.max(abs(x)))
            x = x[max(0,active[0]-96):active[-1]+128]
            return np.interp(np.arange(0,len(x),speed),np.arange(len(x)),x)/np.max(abs(x))

        cue('memory', (0,foley('bookOpen')*.55),(.08,bell(294,1.8,.12)),(.41,bell(440,1.3,.09)*.55))
        cue('boss', (0,foley('doorClose_3',.56)),(0,bell(73.42,1.4)),(.26,bell(77.78,1.2,.08)*.65))
        cue('seal', (0,foley('metalPot1',.73)),(.09,bell(146.83,1.1)),(.24,bell(440,.79)*.62))
        cue('gate', (0,foley('metalLatch')),(.12,foley('doorOpen_2',.8)*.68),(.19,bell(293.66,.86,.04)*.5))
        cue('relic', (0,foley('metalClick')*.5),(0,bell(880,.43)),(.095,bell(1318.51,.62)*.72))
        cue('cross', (0,foley('cloth2',.59)),(.07,bell(220,.61,.08)),(.25,bell(329.63,.7,.09)*.55))
        cue('defeat', (0,foley('dropLeather',.65)),(.04,bell(164.81,1.2)),(.32,bell(110,1.3)))
        cue('ending', (0,foley('bookClose')*.5),
            *((i*.48,bell(hz,2.25,.045)*.7) for i,hz in enumerate((294,440,587,554,440,370,330,440,587,740,880,587))))
    pygame.mixer.quit()


if __name__ == '__main__':
    build()
