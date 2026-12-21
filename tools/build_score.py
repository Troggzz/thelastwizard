"""Xuất bốn vòng nhạc nền nguyên bản. Chỉ khi tái tạo mới cần NumPy."""
import argparse
from pathlib import Path
import wave
import numpy as np

RATE = 22050
OUTPUT = Path(__file__).resolve().parents[1] / 'assets' / 'audio'
THEME = ((69, 74, 76, 77), (72, 69, 65), (67, 69, 72, 76), (74, 69),
         (69, 74, 76, 81), (79, 77, 72), (76, 72, 69, 67), (64, 69, 73))
HARMONY = ((50, 53, 57), (46, 50, 53), (48, 52, 55), (45, 50, 53),
           (46, 50, 53), (43, 46, 50), (48, 52, 55), (45, 49, 52))
TEMPOS = {'home': 110, 'journey': 124, 'battle': 148, 'boss': 168}
HARMONIES = {
    'journey': HARMONY,
    'battle': ((50, 53, 57), (50, 53, 58), (48, 52, 55), (45, 49, 55),
               (50, 53, 57), (46, 50, 57), (48, 53, 55), (45, 49, 52)),
    'boss': ((50, 53, 57), (51, 55, 58), (50, 53, 57), (44, 50, 56),
             (46, 50, 53), (43, 46, 55), (51, 54, 57), (45, 49, 55)),
}
HOOKS = {
    'journey': ((69, 74, 77), (77, 74, 69), (67, 72, 76), (74, 72, 69),
                (69, 74, 81), (77, 74, 70), (72, 76, 79), (76, 73, 69)),
    'battle': ((69, 74, 77), (74, 77, 82), (79, 76, 72), (76, 73, 69),
               (69, 74, 81), (82, 77, 74), (72, 77, 79), (81, 76, 73)),
    'boss': ((62, 65, 69), (63, 67, 70), (62, 69, 74), (68, 74, 68),
             (70, 74, 77), (67, 70, 79), (75, 78, 81), (76, 73, 69)),
}


def arrange_action(name, note):
    travel, boss = name == 'journey', name == 'boss'
    for bar, (chord, hook) in enumerate(zip(HARMONIES[name], HOOKS[name])):
        start = 4*bar
        root, third, top = chord
        # Trống dồn nhịp: luôn có kick/snare rõ, tránh khoảng trống ru ngủ.
        note(start, 36, .40, .72, 'kick')
        for at in ((2, 3.5) if travel else (1.5, 2.5, 3.5)):
            note(start+at, 36, .34, .52 if travel else .62, 'kick')
        for at in ((1, 3) if not boss else (1, 2, 3)):
            note(start+at, 48, .24, .40 if travel else .56, 'snare')
        for i in range(8):
            note(start+i/2, 75, .09, .14 if i % 2 else .07, 'hat')
        if not travel:
            # Ghost snare/hat cho cảm giác chạy, không để ô nhịp trống.
            for at in (.75, 2.75):
                note(start+at, 48, .16, .22, 'snare')
            for at in (.25, 1.25, 2.25, 3.25):
                note(start+at, 75, .07, .05, 'hat')

        # Bass staccato bám nhịp, không kéo dài.
        bass_steps = ((0, .5, 1.5, 2, 2.5, 3, 3.5) if travel
                      else (0, .5, .75, 1.25, 1.5, 2, 2.5, 2.75, 3, 3.5))
        for i, at in enumerate(bass_steps):
            pitch = (top if i % 4 == 3 else root) - 12
            note(start+at, pitch, .18, .34 if travel else .42, 'bass')
        # Đệm ngắn, sắc, dứt khoát.
        stab_at = (.5, 1.5, 2.5, 3.5) if travel else (0, .5, 1.5, 2, 2.5, 3.5)
        for at in stab_at:
            for pitch in ((root, top) if travel else chord):
                note(start+at, pitch+12, .14 if travel else .16,
                     .16 if travel else .14, 'marcato' if travel else 'brass')
        if not travel:
            pitches = (root+12, top+12, third+12, top+12)
            for i in range(16):
                if boss or i % 2 == 0:
                    note(start+i*.25, pitches[i % 4], .11, .12 if i % 4 else .20, 'marcato')

        # Hook ngắn, dễ nhớ; boss đáp bằng quãng tám thấp và accent mạnh.
        rhythm = ((0, .75, 2.5) if travel else (0, .5, 1.25) if not boss else (0, 1.5, 2.75))
        if bar % 2:
            rhythm = (0, 1.5, 2.75) if travel else (0, 1, 2.5)
        for i, (at, pitch) in enumerate(zip(rhythm, hook)):
            length = (.22 if i < 2 else .34) if travel else (.20 if i < 2 else .30)
            voice = 'marcato' if travel else 'brass'
            note(start+at, pitch, length, .40 if travel else .46, voice)
            if boss:
                note(start+at, pitch-12, length, .22, 'brass')
                note(start+at, pitch-24, .12, .16, 'bass')
        if boss:
            # Boss: riff thấp liên tục + tom accent, gần như không khoảng nghỉ.
            for i, at in enumerate((0, .5, 1, 1.5, 2, 2.5, 3, 3.5)):
                low = (root-24) if i % 2 == 0 else (top-24)
                note(start+at, low, .12, .22 if i % 2 == 0 else .16, 'bass')
            if bar % 2 == 0:
                note(start, 40, .55, .54, 'tom')
                note(start+.04, 72, .60, .14, 'cymbal')
            for i, at in enumerate((2.5, 3., 3.5) if bar % 2 == 0 else (1.75, 2.5, 3.25, 3.75)):
                note(start+at, 45-i, .22, .34 + i*.04, 'tom')
        elif not travel and bar in (3, 7):
            for at in (3.25, 3.5, 3.75):
                note(start+at, 48, .14, .38, 'snare')


def render(name, bpm):
    beat = 60/bpm
    out = np.zeros(round(32*beat*RATE))
    rng = np.random.default_rng(240 + list(TEMPOS).index(name))

    def note(start, midi, length, gain, voice):
        n = round(length*beat*RATE)
        t = np.arange(n)/RATE
        phase = 2*np.pi * 440 * 2**((midi-69)/12) * t
        if voice == 'kick':
            x = np.sin(2*np.pi*(52*t + 1.1*(1-np.exp(-72*t)))) * np.exp(-22*t)
        elif voice in ('snare', 'hat', 'cymbal'):
            noise = rng.standard_normal(n)
            bright = np.diff(noise, prepend=0.) * .7
            x = (bright*np.exp(-90*t) if voice == 'hat' else
                 bright*np.exp(-11*t) if voice == 'cymbal' else
                 (.68*noise + .42*np.sin(2*np.pi*185*t))*np.exp(-32*t))
        elif voice == 'tom':
            hz = 440 * 2**((midi-69)/12)
            bend = 2*np.pi*(hz*t + .9*(1-np.exp(-42*t)))
            x = (.86*np.sin(bend) + .18*np.sin(1.83*bend)*np.exp(-14*t)) * np.exp(-14*t)
        elif voice == 'bass':
            x = (.82*np.sin(phase) + .40*np.sin(2*phase) + .16*np.sin(3*phase)) * np.exp(-5.8*t/t[-1])
        elif voice == 'stab':
            x = sum(gain_ * np.sin(order*phase) for order, gain_ in ((1, .74), (2, .34), (3, .16), (4, .07)))
            x *= np.exp(-4.2*t/t[-1])
        elif voice == 'marcato':
            x = (.68*np.sin(phase) + .30*np.sin(2*phase) + .18*np.sin(3*phase)
                 + .12*np.sin(5*phase)*np.exp(-26*t))
            x *= np.exp(-5.4*t/t[-1])
        elif voice == 'brass':
            x = (.76*np.sin(phase) + .44*np.sin(2*phase) + .26*np.sin(3*phase)
                 + .18*np.sin(4*phase) + .10*np.sin(6*phase)*np.exp(-22*t))
            x *= (1 - .22*np.exp(-44*t)) * np.exp(-3.4*t/t[-1])
        else:
            # Pluck ngắn, rõ nốt, không ngân dài như ru ngủ.
            x = np.sin(phase) + .42*np.sin(2.004*phase)*np.exp(-14*t) + .18*np.sin(3.01*phase)*np.exp(-30*t)
            x *= np.exp(-8.5*t/t[-1])
        x *= gain*np.minimum(1, t/.004)*np.minimum(1, (t[-1]-t)/.014)
        # Wrap ringing tails around the loop boundary.
        i = round(start*beat*RATE) % len(out)
        cut = min(n, len(out)-i)
        out[i:i+cut] += x[:cut]
        out[:n-cut] += x[cut:]

    if name == 'home':
        for bar, (chord, melody) in enumerate(zip(HARMONY, THEME)):
            start = 4*bar
            # Đệm ngắn, sáng.
            for at in (.5, 1.5, 2.5, 3.5):
                for pitch in chord:
                    note(start+at, pitch+12, .18, .13, 'stab')
            # Bass chạy 8 nốt để có nhịp, không lững lờ.
            for i, at in enumerate((0, .5, 1, 1.5, 2, 2.5, 3, 3.5)):
                p = chord[0]-12 + (7 if i % 4 == 3 else 0)
                note(start+at, p, .18, .32 if i % 2 == 0 else .24, 'bass')
            for at in (0, 2):
                note(start+at, 36, .38, .34, 'kick')
            for at in (1, 3):
                note(start+at, 48, .24, .20, 'snare')
            for i in range(8):
                note(start+i/2, 75, .10, .12 if i%2 else .06, 'hat')
            # Hook pluck ngắn hơn, dễ nghe.
            for at, pitch in zip((0, .75, 1.75, 2.75), melody):
                note(start+at, pitch, .30, .36, 'pluck')
        # Không thêm delay dài; chỉ một phản xạ rất ngắn để sáng.
        out += .03*np.roll(out, round(.25*beat*RATE))
    else:
        arrange_action(name, note)
    out *= min(.89/np.max(np.abs(out)), .182/np.std(out))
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--music-only', action='store_true')
    parser.add_argument('--tracks', nargs='+', choices=TEMPOS, help='render selected music loops only')
    args = parser.parse_args()
    for track in args.tracks or TEMPOS:
        render(track, TEMPOS[track])
    if not args.music_only and not args.tracks:
        interface('move', (587,))
        interface('confirm', (587, 880))
        interface('back', (440, 294))

