"""Render the original, seamless Lantern motif. Only rebuilding requires NumPy."""
from pathlib import Path
import wave
import numpy as np

RATE = 22050
OUTPUT = Path(__file__).resolve().parents[1] / 'assets' / 'audio'
THEME = ((69, 74, 76, 77), (72, 69, 65), (67, 69, 72, 76), (74, 69),
         (69, 74, 76, 81), (79, 77, 72), (76, 72, 69, 67), (64, 69, 73))
HARMONY = ((50, 53, 57), (46, 50, 53), (48, 52, 55), (45, 50, 53),
           (46, 50, 53), (43, 46, 50), (48, 52, 55), (45, 49, 52))


def render(name, bpm):
    beat = 60/bpm
    out = np.zeros(round(32*beat*RATE))

    def note(start, midi, length, gain, voice):
        n = round(length*beat*RATE)
        t = np.arange(n)/RATE
        phase = 2*np.pi * 440 * 2**((midi-69)/12) * t
        if voice == 'string':
            x = np.sin(phase) + .45*np.sin(phase*1.003) + .16*np.sin(phase*2)
            x *= np.maximum(0, np.sin(np.pi*t/t[-1]))**1.3
        elif voice == 'drum':
            x = np.sin(phase + 10*(1-np.exp(-28*t))) * np.exp(-14*t)
        else:
            x = np.sin(phase) + .32*np.sin(2.006*phase)*np.exp(-4*t)
            x += .12*np.sin(3.014*phase)*np.exp(-10*t)
            x *= np.minimum(t/.009, 1) * np.exp(-5*t/t[-1])
        x *= gain*np.minimum(1, (t[-1]-t)/.035)
        # Wrap ringing tails around the loop boundary.
        i = round(start*beat*RATE) % len(out)
        cut = min(n, len(out)-i)
        out[i:i+cut] += x[:cut]
        out[:n-cut] += x[cut:]

    for bar, (chord, melody) in enumerate(zip(HARMONY, THEME)):
        start = 4*bar
        for pitch in chord:
            note(start-.45, pitch, 5.1, .16, 'string')
        for i, pitch in enumerate(melody):
            if name == 'journey' and bar % 2 == 1:
                continue
            note(start + (0, .75, 1.5, 2.5)[i], pitch, 2.7, .39, 'bell')
        if name != 'home':
            for i, degree in enumerate((0, 2, 1, 2, 0, 1, 2, 1)):
                note(start+i/2, chord[degree]+(12 if i % 2 else 0), 1.25, .16, 'pluck')
        if name == 'battle':
            for i in (0, .75, 1.5, 2, 3, 3.5):
                note(start+i, chord[0]-12, .7, .35, 'pluck')
            for i in (0, 1.5, 2, 3.5):
                note(start+i, 36 if int(i) == i else 42, .75, .58, 'drum')
    out += .18*np.roll(out, round(.75*beat*RATE)) + .09*np.roll(out, round(1.5*beat*RATE))
    out *= min(.87/np.max(np.abs(out)), .15/np.std(out))
    with wave.open(str(OUTPUT / f'score-{name}.wav'), 'wb') as w:
        w.setparams((1, 2, RATE, 0, 'NONE', 'uncompressed'))
        w.writeframes(np.rint(out * 32767).astype('<i2').tobytes())


def interface(name, notes):
    # Short, pitched notes keep rapid menu navigation unobtrusive.
    out = np.zeros(round(.16*RATE))
    for i, hz in enumerate(notes):
        offset = round(i*.045*RATE)
        t = np.arange(len(out)-offset)/RATE
        out[offset:] += .34*np.sin(2*np.pi*hz*t)*np.minimum(t/.003, 1)*np.exp(-47*t)
    with wave.open(str(OUTPUT / f'ui-{name}.wav'), 'wb') as w:
        w.setparams((1, 2, RATE, 0, 'NONE', 'uncompressed'))
        w.writeframes(np.rint(out * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    for track, tempo in [('home', 80), ('journey', 96), ('battle', 132)]:
        render(track, tempo)
    interface('move', (587,))
    interface('confirm', (587, 880))
    interface('back', (440, 294))

