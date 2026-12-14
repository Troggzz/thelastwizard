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
SCORE = {'home': 'score-home', 'journey': 'score-journey', 'battle': 'score-battle'}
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
        return .78 if name == 'score-home' else .75
    if name.startswith('beast-'):
        return .61 if mixed else .67
    if mixed:
        if name in ('hit','heavy','fire-loop'):
            return .17
        return .31 if name.endswith('-cast') else .44
    return .22 if name == 'cast' else .35

