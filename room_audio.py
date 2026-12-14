"""Run room_audio.py to rebuild the 72 shared sounds and eight beast impacts.

Only the generator requires NumPy. Gameplay uses select() and preloaded clips.
"""
SCHOOLS = ('FIRE', 'ICE', 'STORM', 'WATER', 'WIND', 'EARTH', 'LIGHT', 'DARK')
LENGTHS = {'cast': (.31, .46, .59), 'hit': (.115, .135, .15), 'finish': (.48, .57, .66)}


def _stem(school, phase, voice):
    return f'room-{school.lower()}-{phase}-{voice+1}'


def select(school, variant, hit=False, final=False):
    """Choose a deterministic, distinct cast/hit/finish triplet for each pattern."""
    if school not in SCHOOLS or not 0 <= variant < 29:
        raise ValueError((school, variant))
    if variant == 7 and final:
        return 'beast-' + school.lower() + '-impact'
    # Page determines the charge length. Adjacent slots rotate strike and finisher.
    cast, slot = divmod(variant, 9)
    if variant >= 27:
        # Alternate the two longer school voices for the campaign finishers.
        cast = 1 + slot
    contact = (slot // 3 + slot + cast) % 3
    finish = (slot + cast) % 3
    if final:
        return _stem(school, 'finish', finish)
    return _stem(school, 'hit', contact) if hit else _stem(school, 'cast', cast)


def cue(spell, hit=False, final=False):
    if spell.variant >= 27 or (final and spell.variant == 7):
        return select(spell.school, spell.variant, hit, final)
    phase = 'finish' if final else 'hit' if hit else 'cast'
    return f'{spell.school.lower()}-{spell.variant+1:02}-{phase}'


def _material(s, school, phase, voice, length):
    """Shape the material layer independently of the attack and body."""
    import numpy as np
    cast = phase == 'cast'
    rate = (1.24, 1., .78)[voice]
    count = int(length * (21, 27, 36)[voice])
    edge = .45 * length if cast else .001
    decay = .84 if cast else 3.6
    delays = s.rng.uniform(0, .8*length, count)
    if school == 'FIRE':
        s.noise(0, length, .49, 312*rate, 1.25, attack=edge, decay=decay)
        s.noise(0, length, .18, 1050*rate, .78, attack=edge, decay=decay)
        for t in delays:
            s.noise(t, .033, .39, s.rng.uniform(1680, 4150), .77, attack=.0004)
            s.note(t, .049, .23, 280*rate, 78*rate)
    elif school == 'ICE':
        s.noise(0, .83*length, .26, 3980*rate, .61, attack=edge, decay=decay)
        for i, t in enumerate(sorted(delays)):
            hz = 804*rate*(1, 1.49, 2.043, 2.78, 1.26)[i%5]
            s.ring(t, .22, .34, hz, (1, 1.62, 3.17))
        s.ring(0, length, .56, 685*rate, (1, 1.515, 3.89))
    elif school == 'STORM':
        s.add(0, length, .38, lambda t: np.sin(6.283*rate*173*t + 4*np.sin(6.283*83*t)),
              attack=edge, decay=decay)
        for t in delays:
            s.noise(t, .021, .47, 2400*rate, 1.04, attack=.0003)
            s.note(t, .029, .46, 2180*rate, 136)
        s.noise(0, length, .48, 128*rate, .72, attack=edge, decay=decay)
    elif school == 'WATER':
        s.noise(0, length, .35, 384*rate, 1.14, attack=edge, decay=decay)
        s.noise(.09*length, .91*length, .23, 2170*rate, .99, attack=.15*length, decay=2.8)
        for t in delays:
            freq = rate*s.rng.uniform(167, 896)
            s.note(t, .068, .38, freq, freq*1.85)
    elif school == 'WIND':
        for i in range(5):
            start = i*length*.139
            hz = 435*rate*(1.54**(i if cast else 4-i))
            s.noise(start, .44*length, .46, hz, .46, attack=.116*length, decay=1.58)
        s.note(0, length, .15, 480*rate, (1250 if cast else 234)*rate, attack=edge, decay=decay)
    elif school == 'EARTH':
        s.noise(0, length, .51, 119*rate, .84, attack=edge, decay=decay)
        for t in delays:
            hz = s.rng.uniform(98, 256)*rate
            s.ring(t, .094, .54, hz, (1, 2.935, 4.86))
            s.noise(t, .048, .38, hz*4.15, .69)
    elif school == 'LIGHT':
        for i, hz in enumerate((329.63, 493.88, 659.25, 830.61, 987.77, 1318.51)):
            t = length*i*(.125 if cast else .045)
            s.ring(t, length-t, .36, hz*rate, (1, 2.005, 3.03))
            s.note(t, length-t, .17, hz*rate*1.014, hz*rate, attack=edge, decay=decay)
        s.noise(0, length, .14, 2180, .76, attack=edge, decay=decay)
    else:
        for f in (78, 83, 117):
            s.add(0, length, .36, lambda t: np.sin(6.283*f*rate*t + 1.43*np.sin(6.283*19*t)),
                  attack=edge, decay=decay)
        for i in range(3):
            s.noise(.16*i*length, .68*length, .27, 912*rate/(i+1), .5,
                    attack=length*(.57 if cast else .075), decay=decay)


def render_beasts():
    """One keyed impact per summon. Total durations include the material tail."""
    from tools.render_spell_audio import Sound
    import numpy as np
    for school, length in zip(SCHOOLS, (.71, .58, .65, .79, .52, .64, .88, .73)):
        s = Sound(select(school, 7, hit=True, final=True), length)
        if school == 'FIRE':  # Phoenix: two wing beats ignite a broad flame front.
            s.note(0, .47, 1.6, 395, 53, attack=.0004)
            for t, f in ((0, 460), (.085, 970)):
                s.noise(t, .47, .83, f, 1.1, attack=.003)
            for i in range(20):
                s.noise(.014 + i*.029, .027, .35, s.rng.uniform(2100, 4800), .72)
            s.note(.03, .45, .31, 1580, 735, decay=2.9)
        elif school == 'ICE':  # Wolf: a hard bite followed by splintering ice.
            s.note(0, .25, 1.5, 740, 91, attack=.0005)
            for t in (0, .042):
                s.noise(t, .072, .98, 3540, .81, attack=.0003)
            for i in range(16):
                s.ring(.013 + .0017*i*i, .28, .42, s.rng.uniform(810, 3000), (1, 1.47, 2.69))
        elif school == 'STORM':  # Tiger: staggered lightning snaps and a low growl.
            for t in (0, .036, .09, .12):
                s.note(t, .053, 1.23, 3480, 121, attack=.0003)
                s.noise(t, .065, .74, 1460, 1.24, attack=.0004)
            s.add(.009, .63, .96, lambda t: np.sin(6.283*83*t + 3*np.sin(6.283*37*t)), decay=3.7)
            s.noise(.025, .58, .96, 110, .69)
        elif school == 'WATER':  # Whale: displaced water, then a curtain of droplets.
            s.note(0, .65, 1.65, 202, 39, attack=.001)
            s.noise(0, .44, .85, 198, .95, attack=.0006)
            s.noise(.021, .74, .62, 1770, 1.31, attack=.088, decay=3.5)
            for i in range(29):
                hz = s.rng.uniform(160, 655)
                s.note(.022*i, .104, .44, hz, hz*2.54)
        elif school == 'WIND':  # Eagle: feather cuts and a descending whistle.
            s.note(0, .21, .85, 475, 91, attack=.0007)
            for i in range(6):
                s.noise(i*.033, .28, .95, 4800*.61**i, .33, attack=.008, decay=3.6)
            s.note(.003, .47, .42, 2054, 402, decay=3.7)
        elif school == 'EARTH':  # Rhino: horn, body weight and rolling rubble.
            for t, pitch in ((0, 176), (.068, 96), (.149, 74)):
                s.ring(t, .39, 1.1, pitch, (1, 2.87, 5.74))
                s.noise(t, .28, .95, pitch*1.64, 1.17, attack=.0003)
            for i in range(12):
                s.ring(.041*i, .092, .47, s.rng.uniform(311, 545))
        elif school == 'LIGHT':  # Stag: rising antler harmonics over a bell strike.
            s.note(0, .41, 1.5, 592, 89, attack=.0006)
            s.noise(0, .056, .62, 2250, 1.24)
            for i, hz in enumerate((293.66, 440, 587.33, 739.99, 880, 1174.66)):
                s.ring(.035*i, length-.035*i, .55, hz, (1, 2.003, 3.014))
        else:  # Raven: a double caw collapses into a reversed, muffled tail.
            s.note(0, .61, 1.45, 270, 42, attack=.0009)
            for t, f in ((0, 313), (.131, 210)):
                s.add(t, .34, .57, lambda u: np.sin(6.283*f*u + 2.7*np.sin(6.283*86*u)))
                s.noise(t, .25, .61, f*3, .8, attack=.0006)
            s.noise(.06, .47, .33, 380, .58, attack=.38, decay=.68)
            s.note(.44, .24, .74, 108, 32)
        s.write()


def render():
    render_beasts()
    from tools.render_spell_audio import Sound
    for school in SCHOOLS:
        for phase, lengths in LENGTHS.items():
            for voice, length in enumerate(lengths):
                clip = Sound(_stem(school, phase, voice), length)
                _material(clip, school, phase, voice, length)
                if phase == 'cast':
                    # Breath and rising resonance ahead of the first contact.
                    clip.note(0, length, .21, 78, (308, 211, 134)[voice],
                              attack=length*.73, decay=.24)
                    clip.noise(.25*length, .75*length, .16, 515, .94,
                               attack=length*.65, decay=.27)
                elif phase == 'hit':
                    clip.note(0, length, .64, (424, 301, 217)[voice], (131, 108, 77)[voice])
                    clip.noise(0, .038, .27, (2640, 1790, 940)[voice], .82, attack=.0005)
                else:
                    # The low tail, upper harmonic and initial crack read on different speakers.
                    bass = (68, 54, 43)[voice]
                    clip.note(0, length*.85, .94, (315, 228, 171)[voice], bass, decay=3.4)
                    clip.note(.014, length*.79, .41, 273, bass*2, decay=4.3)
                    clip.noise(0, .073, .46, (2050, 1340, 985)[voice], 1.12, attack=.0006)
                    clip.noise(.021, length*.91, .34, bass*2.3, .86, attack=.009, decay=3.6)
                clip.write()


if __name__ == '__main__':
    render()
