"""Purchases, equipment and bounded campaign rewards. No rendering or file I/O."""
from time import monotonic

import balance_config as cfg

ITEMS = cfg.ITEMS
BY_ID = {item['id']: item for item in ITEMS}
EQUIPMENT = set(cfg.GROUPS) - {'potion', 'charm'}


def grant_potions(player, hp=0, mp=0):
    for kind, count in (('hp', hp), ('mp', mp)):
        key = 'potions_' + kind
        setattr(player, key, min(cfg.POTION_CAP, max(0, getattr(player, key, 0) + count)))


def _difference(new, old):
    return {k: new.get(k, 0) - old.get(k, 0) for k in sorted(new.keys() | old.keys())
            if new.get(k, 0) != old.get(k, 0)}


def _apply(player, changes):
    for key, delta in changes.items():
        setattr(player, key, getattr(player, key) + delta)
    for kind in ('hp', 'mp'):
        if hasattr(player, kind):
            setattr(player, kind, min(getattr(player, kind), getattr(player, 'max_' + kind)))


class Market:
    def __init__(self):
        self.owned = set()
        self.equipped = {}
        self.pending = None
        self.active_area = None
        self.claims = set()
        self.replays = set()
        self.last_buy = float('-inf')
        self.reaction = (False, '', self.last_buy)

    def modifier(self, key):
        return sum(BY_ID[item]['stats'].get(key, 0) for item in self.equipped.values())

    def spell_bonus(self, slot):
        book = BY_ID.get(self.equipped.get('book'))
        return 1 + book['bonus'] if book and slot in book['slots'] else 1.

    def compare(self, item):
        old = BY_ID.get(self.equipped.get(item['group']))
        return _difference(item['stats'], old['stats'] if old else {})

    def begin(self, area, player):
        # A checkpoint reload must neither renew nor consume the charm.
        if self.active_area == area:
            return
        old = self.equipped.pop('charm', None)
        if old:
            _apply(player, _difference({}, BY_ID[old]['stats']))
        self.active_area = area
        if self.pending:
            if player.level >= BY_ID[self.pending]['level']:
                self.equipped['charm'] = self.pending
                _apply(player, BY_ID[self.pending]['stats'])
            self.pending = None

    def blocked(self, item, player, gold, area):
        key, group = item['id'], item['group']
        if getattr(player, 'level', 1) < item['level']:
            return f"Đạt cấp {item['level']} rồi quay lại nhé."
        if group == 'charm':
            if area == len(cfg.BOSS_HP) - 1:
                return 'Hết hành trình rồi, hãy giữ lấy xu.'
            if self.pending:
                return 'Cậu đã có bùa cho màn sau.'
        if group == 'potion' and getattr(player, 'potions_' + key) >= cfg.POTION_CAP:
            return 'Túi đầy rồi. Dùng bớt bình nhé.'
        if group in EQUIPMENT and self.equipped.get(group) == key:
            return 'Cậu đang dùng món này rồi.'
        if key not in self.owned and gold < item['price']:
            return f"Cậu còn thiếu {item['price'] - gold} xu."
        return ''

    def buy(self, index, player, gold, area, now=None):
        now = monotonic() if now is None else now
        if index not in range(len(ITEMS)) or now - self.last_buy < cfg.BUY_DELAY:
            return gold, False, ''
        item = ITEMS[index]
        reason = self.blocked(item, player, gold, area)
        if reason:
            self.reaction = False, reason, now
            return gold, False, reason
        key, group = item['id'], item['group']
        price = 0 if key in self.owned else item['price']
        if group == 'potion':
            grant_potions(player, **{key: 1})
        elif group == 'charm':
            self.pending = key
            self.active_area = area
        else:
            _apply(player, self.compare(item))
            self.equipped[group] = key
            self.owned.add(key)
        self.last_buy = now
        message = 'Bùa sẽ sáng khi qua cổng.' if group == 'charm' else (
            'Của cậu đây. ' if price else 'Đã đổi sang ') + item['name'] + '!'
        self.reaction = True, message, now
        return gold - price, True, message

    def retry(self, area):
        if (area, 0, 'clear', 0) in self.claims:
            self.replays.add(area)

    def reward(self, area, kind, spawn_id=0):
        if area not in range(len(cfg.BOSS_HP)):
            return 0
        replay = int(area in self.replays)
        if kind == 'enemy':
            if spawn_id not in range(cfg.ENEMY_COUNT):
                return 0
            value = cfg.ENEMY_GOLD[area]
        elif kind in ('boss', 'clear'):
            spawn_id = 0
            value = (cfg.BOSS_GOLD if kind == 'boss' else cfg.CLEAR_GOLD)[area]
        else:
            return 0
        key = (area, replay, kind, spawn_id)
        if key in self.claims:
            return 0
        self.claims.add(key)
        if replay:
            # Fractional coins are carried across kills, including through saves.
            n = sum(c[:3] == key[:3] for c in self.claims)
            return n * value // cfg.REPLAY_DIVISOR - (n - 1) * value // cfg.REPLAY_DIVISOR
        return value

    def save(self):
        return {'owned': sorted(self.owned), 'equipped': dict(self.equipped),
                'pending': self.pending, 'active_area': self.active_area,
                'claims': sorted(self.claims), 'replays': sorted(self.replays)}

    def load(self, data, player, legacy_owned=()):
        # Base game saves already include the modifiers in player stats.
        self.owned.clear()
        self.equipped.clear()
        self.claims.clear()
        self.replays.clear()
        self.pending = self.active_area = None
        grant_potions(player)
        if not isinstance(data, dict):
            for key, stat, old_bonus in (('focus', 'power', 1), ('armor', 'defense', 2)):
                if key in legacy_owned:
                    item = BY_ID[key]
                    self.owned.add(key)
                    self.equipped[item['group']] = key
                    _apply(player, _difference(item['stats'], {stat: min(old_bonus, getattr(player, stat))}))
            return
        self.owned.update(k for k in data.get('owned', ()) if k in BY_ID and BY_ID[k]['group'] in EQUIPMENT)
        for group, key in data.get('equipped', {}).items():
            item = BY_ID.get(key)
            if not item or item['group'] != group or group == 'potion':
                continue
            if (group != 'charm' and key not in self.owned) or player.level < item['level']:
                _apply(player, _difference({}, item['stats']))
                continue
            self.equipped[group] = key
        pending = data.get('pending')
        if pending in BY_ID and BY_ID[pending]['group'] == 'charm':
            self.pending = pending
        self.active_area = data.get('active_area')
        self.claims.update(tuple(c) for c in data.get('claims', ()) if isinstance(c, (tuple, list)) and len(c) == 4)
        self.replays.update(area for area in data.get('replays', ()) if area in range(len(cfg.BOSS_HP)))
