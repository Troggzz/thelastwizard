"""Campaign loadouts reuse the library's animation clock, contact and sound."""
import balance_config as cfg
import room_book
import training
from spell_specs import PLAYER_REACH

SCHOOLS = tuple(room_book.SCHOOLS)
SLOTS = ('Q', 'E', 'R', 'GRAVITY', 'METEOR', 'DRAGON', 'CHAINS', 'SLOT9')
SLOT_KEYS = 'QERTCBNZ'
ACTIONS = SLOTS[:3] + ('SOUL', 'SWORDS') + SLOTS[3:]
HOTKEYS = SLOT_KEYS[:3] + 'XY' + SLOT_KEYS[3:]


def spell_id(school, slot):
    return f'{school}_{cfg.SLOT_IDS[school][slot]:02}'


def rows(g, index):
    rows = [(SLOT_KEYS[slot], training.NAMES[spell_id(SCHOOLS[index], slot)], level)
            for slot, level in enumerate(cfg.SLOT_LEVELS)]
    rows[3:3] = [('X', training.NAMES['SOUL'], 1), ('Y', training.NAMES['SWORDS'], 1)]
    return rows


def cast(g, action):
    p = g.player
    slot = SLOTS.index(action)
    key = spell_id(g.school, slot)
    spec = room_book.SPELLS[key]
    if p.level < cfg.SLOT_LEVELS[slot]:
        g.say(f'Mở {training.NAMES[key]} ở cấp {cfg.SLOT_LEVELS[slot]}', 1.3)
        return
    if p.spell_cd.get(action, 0) > 0:
        return
    if p.mp < cfg.SLOT_MP[slot]:
        g.say('Không đủ năng lượng', 1.)
        return
    p.mp -= cfg.SLOT_MP[slot]
    p.spell_cd[action] = cfg.SLOT_CD[slot]
    g.campaign.intro_safe = False
    origin = p.x + 6
    targets = [e.x + e.w/2 for e in g.enemies if not e.dead]
    if g.boss and not g.boss.dead:
        targets.append(g.boss.x + 21)
    front = [(x-origin)*p.facing for x in targets if 0 <= (x-origin)*p.facing <= PLAYER_REACH]
    center = origin + p.facing*min(front, default=123)
    total = round(cfg.spell_damage(p.power) * cfg.SLOT_POWER[slot] * cfg.SCHOOL_POWER[SCHOOLS.index(g.school)]
                  * g.market.spell_bonus(slot))
    weights = [spec.damage_scale(i) for i in range(len(spec.beats))]
    # Round cumulative totals so multi-hit casts keep precisely their budget.
    edges = [round(total*sum(weights[:i])/sum(weights)) for i in range(len(weights)+1)]
    training.cast(g, key)
    g.spell_sequences[-1].update(x=max(0, min(g.world_w, center)), origin=origin,
                                 hits=tuple(b-a for a,b in zip(edges, edges[1:])))
