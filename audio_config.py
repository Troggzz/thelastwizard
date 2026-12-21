"""Sound bank paths relative to assets/. Later folders override earlier ones."""
from dataclasses import dataclass
from campaign import GATE_LINES, GATE_TALKS, NPCS, SHOP_LINES

BANK = 'audio'
MIX = 'audio/mix'
VOICES = 'audio/voices'
# Only the merchant's middle line in each exchange is a recorded reply.
GATE_VOICES = {
    (area, npc, text): f'gate-{area+1:02}-{kind}'
    for area, npc in enumerate(NPCS)
    for kind, text in (('greeting', GATE_LINES[area]), ('reply', GATE_TALKS[area][1]),
                       ('shop', SHOP_LINES[area]))
}
# Set a cue to an alternative file under assets/ without editing game logic.
OVERRIDES = {}  # e.g. {'storm': 'audio/my-lightning.wav'}
UI = {'move': 'ui-move', 'confirm': 'ui-confirm', 'back': 'ui-back', 'error': 'error'}
SCORE = {'home': 'score-home', 'journey': 'score-journey', 'battle': 'score-battle',
         'boss': 'score-boss'}
SCORE_CHANNELS = (4, 6)  # Leave ambience (1/2), fireball (3) and UI (5) alone.
# Sound-bank gain and master volume are applied separately by Presentation.
SCORE_VOLUME = .72
SCORE_FADE = .48
SCORE_VOICE_DUCK = .42
SCORE_DUCK_ATTACK, SCORE_DUCK_RELEASE = .08, .32
SCORE_COMBAT_ENTER, SCORE_COMBAT_EXIT = 128, 192
SCORE_COMBAT_RELEASE = 2.0
BEDS = (('day','night'), ('vault','depth'), ('frost','depth'), ('ash','depth'))
CASTS = {'Q':'storm', 'E':'flame', 'R':'void-rupture', 'GRAVITY':'gravity',
         'SWORDS':'sword-summon', 'METEOR':'meteor-charge', 'DRAGON':'dragon-cast',
         'CHAINS':'chains-cast', 'SOUL':'soul'}


@dataclass
class Levels:
    # Shallow copies of Presentation in the practice room share these settings.
    volume: float = .8
    muted: bool = False


def files(assets):
    paths = {}
    for directory in (BANK, MIX):
        for pattern in ('*.ogg', '*.wav'):
            paths.update((p.stem, p) for p in (assets/directory).glob(pattern))
    for name, rel in OVERRIDES.items():
        if (assets/rel).is_file():
            paths[name] = assets/rel
    return paths


def gain(name, mixed):
    if name.startswith('score-'):
        return .82 if name == 'score-home' else .84 if name == 'score-boss' else .80
    if name.startswith('beast-'):
        return .66 if mixed else .72
    if mixed:
        if name in ('hit','heavy','fire-loop'):
            return .22
        return .36 if name.endswith('-cast') else .50
    return .26 if name == 'cast' else .40

