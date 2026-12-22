"""Campaign enemies return to their original patrol after the respawn delay."""
from copy import copy


DELAY = 25.
PLAYER_CLEARANCE = 320
VIEW_MARGIN = 32


def reset(g):
    # Both chapter preview and training preserve the previous run by shallow
    # snapshot. Always allocate new containers before changing chapter state.
    g.respawns = {}
    g.respawn_templates = {e.spawn_id: copy(e) for e in g.enemies
                           if not g.training and e.spawn_id >= 0}


def clear(g):
    g.respawns = {}
    g.respawn_templates = {}


def _cleared(g):
    return (g.campaign.merchant_ready or g.bosses_defeated > g.area_index
            or (g.boss is not None and g.boss.dead))


def schedule(g, enemy):
    """Called when either the player or an ally kills a campaign enemy."""
    if g.training or enemy.spawn_id not in g.respawn_templates or _cleared(g):
        return
    g.respawns.setdefault(enemy.spawn_id, DELAY)


def _occupied(g, slot, view_width):
    x = slot.x + slot.w/2
    # A returning patrol should not draw the party back into a cleared camp.
    if abs(g.player.x+6-x) < PLAYER_CLEARANCE:
        return True
    if g.camera_x - VIEW_MARGIN <= x <= g.camera_x + view_width + VIEW_MARGIN:
        return True
    if g.boss and abs(g.boss.x+21-x) < 70:
        return True
    if any(abs(a.x+a.w/2-x) < 70 for a in g.souls.allies):
        return True
    return any(not e.dead and abs(e.x+e.w/2-x) < 31 for e in g.enemies)


def tick(g, dt, *, view_width):
    if g.training or not g.respawns:
        return
    if _cleared(g):
        clear(g)
        return
    if g.state != 'play' or g.campaign.shop_open or dt <= 0:
        return
    for slot, remaining in tuple(g.respawns.items()):
        remaining -= dt
        if remaining > 1e-9:
            g.respawns[slot] = remaining
            continue
        if any(e.spawn_id == slot and not e.dead for e in g.enemies):
            del g.respawns[slot]
            continue
        template = g.respawn_templates[slot]
        if _occupied(g, template, view_width):
            # Don't push a waiting spawn into the next group or the player.
            g.respawns[slot] = 0.
            continue
        enemy = copy(template)
        enemy.respawned = True
        # A large simulation step may still have the old fade-out in the list.
        for index, old in enumerate(g.enemies):
            if old.spawn_id == slot:
                g.enemies[index] = enemy
                break
        else:
            g.enemies.append(enemy)
        del g.respawns[slot]


def save(g):
    """Persist timers and the reward status of living replacements."""
    return {'waiting': {str(i): t for i, t in g.respawns.items()},
            'returned': [e.spawn_id for e in g.enemies
                         if not e.dead and getattr(e, 'respawned', False)]}


def restore(g, data):
    """Call after restoring living enemies. Old checkpoints lack the timers."""
    g.respawns = {}
    if g.training or _cleared(g):
        return
    if not isinstance(data, dict):
        data = {}
    waiting = data.get('waiting')
    returned = data.get('returned')
    if not isinstance(waiting, dict):
        waiting = {}
    if not isinstance(returned, list):
        returned = []
    living = {e.spawn_id: e for e in g.enemies if not e.dead}
    for slot in g.respawn_templates:
        if slot in living:
            living[slot].respawned = slot in returned
            continue
        seconds = waiting.get(str(slot), DELAY)
        if type(seconds) not in (int, float) or not 0 <= seconds <= DELAY:
            seconds = DELAY
        g.respawns[slot] = seconds
