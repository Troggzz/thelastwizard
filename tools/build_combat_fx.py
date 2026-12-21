"""Tái tạo ba tiếng va chạm/phép nguyên bản, không cần mẫu âm thanh ngoài."""
from pathlib import Path
import wave

import numpy as np


RATE = 24000
OUTPUT = Path(__file__).resolve().parents[1] / 'assets' / 'audio' / 'mix'
LENGTHS = {'hit': .15, 'heavy': .19, 'storm': .605}


def render(cue, duration):
    rng = np.random.default_rng(971 + list(LENGTHS).index(cue))
    t = np.arange(round(RATE * duration)) / RATE
    frequencies = np.fft.rfftfreq(len(t), 1/RATE)

    def tone(hz, bend, decay, at=0.):
        s = np.maximum(0., t-at)
        phase = 2*np.pi*(hz*s + bend*(-np.expm1(-60*s))/60)
        return np.sin(phase) * np.minimum(1., s/.002) * np.exp(-decay*s)

    def noise(lo, hi, decay, at=0.):
        raw = np.fft.rfft(rng.standard_normal(len(t)))
        # Roll off both ends rather than adding broadband hiss over enemy telegraphs.
        band = np.fft.irfft(raw * (frequencies**2/(frequencies**2+lo**2))
                           / (1+(frequencies/hi)**4), n=len(t))
        s = np.maximum(0., t-at)
        return band / np.std(band) * np.minimum(1., s/.001) * np.exp(-decay*s)

    if cue == 'hit':
        # Một tiếng gõ khô, kèm lực chạm ngắn ở tần số thân.
        out = .85*tone(138, 88, 46) + .37*tone(311, 64, 48)
        out += .24*noise(940, 4200, 165) + .13*noise(180, 880, 57)
    elif cue == 'heavy':
        out = 1.04*tone(82, 80, 29) + .30*tone(176, 43, 36)
        out += .16*noise(720, 2800, 142) + .23*tone(97, 33, 47, .029)
        out += .22*noise(390, 1600, 44, .033) + .26*tone(393, 44, 40, .007)
    else:
        # Tia sét sáng ngay lúc ra phép; phần sấm xuống thấp rồi tan, không kéo dài cue.
        out = .58*noise(1700, 6600, 103) + .35*noise(700, 3900, 62, .018)
        out += .78*tone(78, 91, 13) + .22*tone(143, 66, 18, .017)
        out += .33*tone(63, 28, 11, .078) + .20*noise(190, 1600, 15, .080)
        out += .37*noise(1100, 4000, 18, .118) + .33*noise(320, 1600, 21, .012)

    out *= np.minimum(1., (t[-1]-t)/.012)
    # Round off sharp crest peaks while matching the perceived body at a lower RMS.
    target_rms = .176 if cue == 'hit' else .185
    low, high = 0., 4.
    for _ in range(16):
        drive = (low+high)/2
        limited = .89*np.tanh(out*drive/.89)
        if np.sqrt(np.mean(limited**2)) > target_rms:
            high = drive
        else:
            low = drive
    out = .89*np.tanh(out*low/.89)
    with wave.open(str(OUTPUT / f'{cue}.wav'), 'wb') as clip:
        clip.setparams((1, 2, RATE, 0, 'NONE', 'uncompressed'))
        clip.writeframes(np.rint(out*32767).astype('<i2').tobytes())


if __name__ == '__main__':
    for cue, duration in LENGTHS.items():
        render(cue, duration)
