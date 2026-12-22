"""Khai báo chung cho nhận diện, hướng dẫn và phép cố định."""
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Optional
from spell_specs import MANA_COSTS, SPELL_COOLDOWNS

import kit_path
from gesture_kit import POSES, SIGNS as FINGERS


@dataclass(frozen=True)
class Action:
    start: str
    motion: str
    guide: str
    key: str
    name: str
    mana: int
    cooldown: float

ACTIONS = {
    'absorb': Action('open','fist','Xòe rồi nắm','GRAVITY','Trọng lực',MANA_COSTS['GRAVITY'],SPELL_COOLDOWNS['GRAVITY']),
    'burst': Action('fist','open','Nắm rồi xòe','E','Cầu lửa',MANA_COSTS['E'],1.7),
    'shoot': Action('gun','up','Tay súng nhấc lên','STORM_SPEAR','Thương sét',12,1.5),
    'push': Action('open','push','Xòe đẩy tới','WIND_02','Gió',16,2.6),
    'slash': Action('open','wave','Vẫy ngang qua lại','SWORDS','Mưa kiếm',MANA_COSTS['SWORDS'],SPELL_COOLDOWNS['SWORDS']),
    'heal': Action('thumb','hold','Giơ ngón cái','RESTORE','Hồi máu',20,5),
}


@dataclass(frozen=True)
class Binding:
    action: str                 # attack | Q | E | R | SOUL | potion_hp | potion_mp
    label: str                  # tên hiển thị trong game
    hold: float                 # thời gian giữ ổn định trước khi kích hoạt (giây)
    repeat: Optional[float]     # nếu giữ tiếp, lặp lại sau bao lâu (None = một lần)


HINTS = {
    'hold.one': 'Trỏ phải', 'hold.two': '2 ngón phải', 'hold.three': '3 ngón phải',
    'hold.four': '4 ngón phải', 'hold.thumb': 'Ngón cái phải', 'hold.ok': 'OK phải',
    'hold.rock': 'Rock phải', 'draw.O': 'Vẽ O', 'draw.Z': 'Vẽ Z', 'draw.V': 'Vẽ V',
    'draw.CARET': 'Mái ∧', 'draw.DOUBLE_V': 'Vẽ W', 'draw.L': 'Vẽ L', 'draw.C': 'Vẽ C',
    'draw.star': 'Sao 5 cánh', 'draw.infinity': 'Vô cực ∞',
    'pair.one': '2T + 1P', 'pair.two': '2T + 2P', 'pair.three': '2T + 3P',
    'pair.four': '2T + 4P', 'pair.rock': '2T + trỏ út',
}

PRESETS = ('easy', 'original')
PRESET_LABELS = {
    'easy': 'Bản dễ dùng (OK, L, C)',
    'original': 'Bản gốc (Rock, sao, vô cực)',
}


def compile_bindings(config, preset=None):
    """Validate the complete table before exposing any controls to the game."""
    slots = config['slots']
    if ([s['key'] for s in slots] != list('QERXYTCBNZ') or
            [s['action'] for s in slots] != ['Q','E','R','SOUL','SWORDS','GRAVITY','METEOR','DRAGON','CHAINS','SLOT9']):
        raise ValueError('gesture-bindings.json: cần đủ 10 ô theo đúng thứ tự')
    if (config['pair']['left'] != 'two' or type(config['window']) is not int or
            type(config['hold_votes']) is not int or not 1 <= config['hold_votes'] <= config['window'] <= 60):
        raise ValueError('gesture-bindings.json: kiểm tra tư thế ghép và số phiếu')
    hold_keys = tuple(config['hold_seconds'].keys())
    for required in ('one', 'two', 'three', 'four', 'rock'):
        if required not in config['hold_seconds'] or required not in config['repeat_seconds']:
            raise ValueError(f'Thiếu khóa {required} trong hold_seconds/repeat_seconds')
    for section, fields in [('pair', ('hold', 'release')), ('navigation', ('hold', 'deadzone')),
                            ('burst', ('min_seconds','max_seconds','max_drift')),
                            ('menu', ('POINT','RELEASE','BACK','CONFIRM','GAP','COOLDOWN','SWIPE','RETURN')),
                            ('hold_seconds', hold_keys),
                            ('repeat_seconds', hold_keys)]:
        for key in fields:
            value = config[section][key]
            if section == 'repeat_seconds' and value is None:
                continue
            if type(value) not in (int, float) or not 0 < value <= 60:
                raise ValueError(f'Ngưỡng sai {section}.{key}')
    if (config['navigation']['deadzone'] >= .16 or
            config['burst']['min_seconds'] > config['burst']['max_seconds']):
        raise ValueError('Kiểm tra vùng di chuyển và thời gian nắm tay')
    if config['fixed_motions'] != {name: spec.key for name, spec in ACTIONS.items()}:
        raise ValueError('gesture-bindings.json: các động tác cố định không đổi theo hệ')

    presets = config.get('presets') or {}
    active_preset = preset or config.get('default_preset')
    preset_cfg = presets.get(active_preset) if active_preset else None
    if active_preset and presets and preset_cfg is None:
        raise ValueError(f'Không tìm thấy cấu hình cử chỉ {active_preset}')

    routes = dict(config['auxiliary'])
    if preset_cfg and 'energy' in preset_cfg:
        routes = {k: v for k, v in routes.items() if v != 'potion_mp'}
        routes[preset_cfg['energy']] = 'potion_mp'

    labels = {'SOUL':'Gọi Hồn', 'SWORDS':'Vạn Kiếm', 'potion_mp':'Bình năng lượng',
              'potion_hp':'Bình máu', 'attack':'Đánh thường'}
    hints = {}
    for slot in slots:
        key, action = slot['key'], slot['action']
        inputs = list(slot['inputs'])
        if preset_cfg and action in preset_cfg.get('strokes', {}):
            inputs = [preset_cfg['strokes'][action]]
        if not inputs or (key == 'X' and (action, inputs) != ('SOUL', ['hold.two'])) or (
                key == 'Y' and (action, inputs) != ('SWORDS', ['draw.DOUBLE_V'])):
            raise ValueError(f'Ô trống hoặc thay đổi ô chung {key}')
        for route in inputs:
            if route in routes:
                raise ValueError(f'Cử chỉ bị trùng {route}')
            routes[route] = action
        labels.setdefault(action, f'Phép {key}')
        hints[key] = HINTS[inputs[0]]

    holds, strokes, pairs = {}, {}, {}
    for route, action in routes.items():
        if route not in HINTS:
            raise ValueError(f'Cử chỉ chưa được hỗ trợ {route}')
        kind, name = route.split('.')
        if kind == 'hold':
            holds[name] = Binding(action, f'{HINTS[route]} · {labels[action]}',
                                  config['hold_seconds'][name], config['repeat_seconds'][name])
        elif kind == 'draw':
            strokes[name] = action
        else:
            pairs[name] = Binding(action, labels[action], config['pair']['hold'], None)

    for route, action in config.get('training_pairs', {}).items():
        if route not in HINTS or not route.startswith('pair.'):
            raise ValueError(f'Tổ hợp phòng tập chưa hỗ trợ {route}')
        name = route.split('.', 1)[1]
        pairs.setdefault(name, Binding(action, labels.get(action, f'Phép {action}'),
                                       config['pair']['hold'], None))
    return holds, strokes, pairs, hints


def load_config(path):
    try:
        config = json.loads(path.read_text(encoding='utf-8-sig'))
        return config, compile_bindings(config), ''
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        # Keep keyboard and mouse usable if a manual edit breaks the bindings.
        return ({'window':6, 'hold_votes':4, 'menu':{}, 'navigation':{'hold':.12, 'deadzone':.045}},
                ({}, {}, {}, {}), f'Lỗi gesture-bindings.json · {exc}')


CONFIG, (BINDINGS, STROKES, PAIRS, SLOT_HINTS), CONFIG_ERROR = load_config(
    Path(__file__).with_name('gesture-bindings.json'))
CAMERA_SHORTCUT_LABELS = {'thumb': 'Like (ngón cái)', 'open': 'Hi (xòe tay)',
                          'rock': 'Rock (trỏ + út)', 'pinky': '1 ngón (giữa / áp út / út)',
                          'two': '2 ngón (trỏ + giữa)', 'three': '3 ngón (trỏ + giữa + áp út)',
                          'four': '4 ngón (khép ngón cái)', 'ok': 'Dấu OK', 'O': 'Nét O'}
CAMERA_SPELL_KEYS = {slot['action']: slot['key'] for slot in CONFIG.get('slots', ())}


def camera_shortcuts(saved=None):
    """Chỉ nhận nhãn đã biết và ô phép hợp lệ; chuỗi rỗng là tắt."""
    result = {}
    defaults = CONFIG.get('camera_shortcuts', {})
    for name in CAMERA_SHORTCUT_LABELS:
        value = saved.get(name) if isinstance(saved, dict) and name in saved else defaults.get(name)
        result[name] = value if isinstance(value, str) and value in CAMERA_SPELL_KEYS else ''
    return result
