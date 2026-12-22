"""Per-player input layout. Only physical events are translated, once at the boundary."""
import pygame as pg
import journey_spells as spells
import training
from hand_actions import (ACTIONS, CAMERA_SHORTCUT_LABELS, CAMERA_SPELL_KEYS, CONFIG, HINTS,
                          POSES, PRESETS, PRESET_LABELS, camera_shortcuts, compile_bindings)


LEFT = {'fist':'fist', 'one':'one', 'two':'two', 'open':'open', 'thumb':'thumb',
        'pinky':'pinky', 'cmd_pause':'three', 'cmd_quick':'rock'}
MENU = {'one':'one', 'open':'open', 'fist':'fist', 'back':'pinky', 'cmd_settings':'two',
        'cmd_try':'three', 'cmd_save':'four', 'cmd_alt':'thumb', 'cmd_quit':'rock'}
STROKE_DELAY_OPTIONS = [(0.0, '0,0 giây'), (0.4, '0,4 giây'), (0.8, '0,8 giây'),
                        (1.5, '1,5 giây'), (3.0, '3,0 giây')]
AUTO_ATTACK_OPTIONS = [(True, 'Bật'), (False, 'Tắt')]
CAMERA_ARM_OPTIONS = [(0.5, '0,5 giây'), (1.0, '1 giây')]
DRAW_GUIDES = {
    'draw.V': 'Trên trái → đáy → trên phải. F hoặc nắm tay để chốt.',
    'draw.Z': 'Ngang sang phải → chéo xuống trái → ngang sang phải.',
    'draw.CARET': 'Dưới trái → đỉnh → dưới phải. Không vẽ thành V.',
    'draw.DOUBLE_V': 'Trên trái → đáy → đỉnh giữa → đáy → trên phải.',
    'draw.L': 'Kéo thẳng xuống, rồi rẽ ngang sang phải.',
    'draw.C': 'Từ góc trên phải, vòng sang trái rồi về góc dưới phải. Để hở.',
    'draw.star': 'Vẽ sao 5 cánh một nét, kết thúc tại điểm bắt đầu.',
    'draw.infinity': 'Vẽ số 8 nằm ngang, hai vòng gặp nhau tại tâm.',
}


def _spell_inputs_for(preset):
    out = {}
    if not CONFIG.get('slots'):
        return out
    holds, strokes, _, _ = compile_bindings(CONFIG, preset)
    action_to_token = {}
    for name, binding in holds.items():
        action_to_token[binding.action] = 'hold.' + name
    for name, action in strokes.items():
        action_to_token[action] = 'draw.' + name
    # Giữ đúng thứ tự 10 ô chiêu trước, rồi đến bình và phép phụ.
    for slot in CONFIG['slots']:
        act = slot['action']
        if act in action_to_token:
            out[act] = action_to_token[act]
    for act, token in action_to_token.items():
        out.setdefault(act, token)
    out.update({name: 'motion.' + name for name in ACTIONS})
    return out


# Separate slots even for secondary strokes so that moving one never changes another.
SPELL_INPUTS = _spell_inputs_for(CONFIG.get('default_preset', 'easy'))
HAND = {'left':LEFT, 'menu':MENU, 'spell':SPELL_INPUTS}

LAB = [(pg.K_LEFTBRACKET,'Phòng trước'),(pg.K_RIGHTBRACKET,'Phòng sau'),
       (pg.K_TAB,'Đổi bộ chiêu'),(pg.K_F2,'Mở kho chiêu'),(pg.K_BACKSPACE,'Đặt lại sân'),
       (pg.K_p,'Dừng / chạy tiếp'),(pg.K_PERIOD,'Từng khung hình'),(pg.K_k,'Đổi tốc độ'),
       (pg.K_l,'Lặp chiêu'),(pg.K_i,'Vùng trúng'),(pg.K_o,'Số bia'),(pg.K_v,'So sánh hệ')]
SYSTEM = [(pg.K_g,'Bật / tắt camera'),(pg.K_h,'Ẩn / hiện khung hình'),(pg.K_F7,'Hiệu ứng tay'),
          (pg.K_F8,'Giảm rung và chớp'),(pg.K_m,'Bật / tắt tiếng'),(pg.K_MINUS,'Giảm âm lượng'),
          (pg.K_EQUALS,'Tăng âm lượng'),(pg.K_F11,'Toàn màn hình')]
AUX = [(pg.K_RETURN,'Nói chuyện / qua lời'),(pg.K_u,'Nâng cấp'),(pg.K_F5,'Lưu tiến trình')]
# Use non-SDL IDs for the six extra spells. They start with no keyboard shortcut.
MOTIONS = {-i:name for i,name in enumerate(ACTIONS, 1)}
PLAY = [ord(k.lower()) for k in spells.HOTKEYS] + list(MOTIONS) + [
    pg.K_a, pg.K_d, pg.K_SPACE, pg.K_LSHIFT, pg.K_f, pg.K_j, pg.K_1, pg.K_2,
    pg.K_ESCAPE, pg.K_F4] + [k for k,_ in AUX+LAB]
MENUS = [pg.K_LEFT,pg.K_RIGHT,pg.K_RETURN,pg.K_ESCAPE,pg.K_p,pg.K_t,pg.K_s,
         pg.K_q,pg.K_r,pg.K_b,pg.K_n,pg.K_c]
DEFAULTS = {'play': PLAY, 'menu': MENUS, 'global':[k for k,_ in SYSTEM] + [pg.K_F6]}
SPECIAL = {pg.K_ESCAPE:'Esc',pg.K_RETURN:'Enter',pg.K_LSHIFT:'Shift',pg.K_RSHIFT:'RShft',
           pg.K_BACKSPACE:'Xóa',pg.K_SPACE:'Space',pg.K_LEFT:'←',pg.K_RIGHT:'→',
           pg.K_UP:'↑',pg.K_DOWN:'↓',pg.K_TAB:'Tab',pg.K_KP_ENTER:'Num↵',
           pg.K_LCTRL:'LCtrl',pg.K_RCTRL:'RCtrl',pg.K_PAGEUP:'PgUp',pg.K_PAGEDOWN:'PgDn',
           pg.K_PRINTSCREEN:'PrtSc',pg.K_CAPSLOCK:'Caps',pg.K_SCROLLOCK:'ScrLk',pg.K_NUMLOCK:'Num'}


def key_name(key):
    if key < 0:
        return 'Chưa gán'
    return SPECIAL.get(key, pg.key.name(key).upper())


def key_label(g, keycode, scope='play'):
    code = ord(keycode.lower()) if isinstance(keycode,str) else keycode
    return g.controls.label(code,scope) if hasattr(g,'controls') else key_name(code)


def valid_key(code):
    return (type(code) is int and 0 < code < 2**31 and bool(pg.key.name(code))
            and code not in (pg.K_UNKNOWN, pg.K_LALT, pg.K_RALT, pg.K_LGUI, pg.K_RGUI))


def inverse(d):
    return {value:key for key,value in d.items()}


class Controls:
    def __init__(self, saved=None):
        self.reset()
        if isinstance(saved, dict):
            try:
                preset = saved.get('gesture_preset', CONFIG.get('default_preset', 'easy'))
                if preset in PRESETS:
                    self.preset = preset
                    self.hands['spell'] = _spell_inputs_for(self.preset)
                delay = saved.get('stroke_delay', CONFIG.get('stroke_delay', 0.4))
                if isinstance(delay, (int, float)) and 0.0 <= float(delay) <= 3.0:
                    self.stroke_delay = float(delay)
                arm_delay = saved.get('camera_arm_delay')
                if type(arm_delay) in (int, float) and arm_delay in dict(CAMERA_ARM_OPTIONS):
                    self.camera_arm_delay = float(arm_delay)
                self.camera_shortcuts = camera_shortcuts(saved.get('camera_shortcuts'))
                if isinstance(saved.get('auto_attack'), bool):
                    self.auto_attack = saved['auto_attack']
                for scope, layout in self.keys.items():
                    settings = saved['keys'][scope]
                    for key in layout:
                        code = settings.get(str(key),key)
                        if type(code) is not int or (code != key and (not valid_key(code) or code == pg.K_ESCAPE)):
                            raise ValueError
                        if pg.K_0 <= code <= pg.K_9 and code != key:
                            raise ValueError
                        layout[key] = code
                for scope in ('menu','play'):
                    codes = list(self.keys[scope].values()) + list(self.keys['global'].values())
                    if len(set(codes)) != len(codes):
                        raise ValueError
                for group, defaults in HAND.items():
                    expected = _spell_inputs_for(self.preset) if group == 'spell' else defaults
                    assignments = saved['hands'][group]
                    if not isinstance(assignments,dict) or set(assignments) != set(expected) or sorted(
                            assignments.values()) != sorted(expected.values()):
                        raise ValueError
                    self.hands[group] = dict(assignments)
            except (ValueError, TypeError, KeyError, AttributeError):
                self.reset()
        self.refresh()

    def reset(self):
        self.preset = CONFIG.get('default_preset', 'easy')
        self.stroke_delay = float(CONFIG.get('stroke_delay', 0.4))
        self.camera_arm_delay = CAMERA_ARM_OPTIONS[0][0]
        self.camera_shortcuts = camera_shortcuts()
        self.auto_attack = True
        self.keys = {scope:{k:k for k in codes} for scope,codes in DEFAULTS.items()}
        self.hands = {group:dict(_spell_inputs_for(self.preset) if group == 'spell' else values)
                      for group,values in HAND.items()}
        self.refresh()

    def export(self):
        return {'keys':{scope:{str(k):v for k,v in layout.items() if v != k}
                        for scope,layout in self.keys.items()},
                'hands':self.hands,
                'gesture_preset': self.preset,
                'stroke_delay': self.stroke_delay,
                'camera_arm_delay': self.camera_arm_delay,
                'camera_shortcuts': dict(self.camera_shortcuts),
                'auto_attack': self.auto_attack}

    def refresh(self):
        self.events = inverse(self.hands['spell'])
        self.left = inverse(self.hands['left'])
        self.menu = inverse(self.hands['menu'])
        self.physical = {s:inverse({**self.keys[s],**self.keys['global']}) for s in ('menu','play')}

    def label(self, keycode, scope='play'):
        key = ord(keycode.lower()) if isinstance(keycode,str) else keycode
        return key_name(self.keys['global'].get(key,self.keys[scope].get(key,key)))

    def translate(self, key, scope):
        if key == pg.K_ESCAPE:
            return key
        if key in self.physical[scope]:
            return self.physical[scope][key]
        if key in self.keys[scope] or key in self.keys['global']:
            return None
        return key

    def direction(self, held):
        def pressed(primary, alias):
            return held[self.keys['play'][primary]] or (alias not in self.physical['play'] and held[alias])
        return int(pressed(pg.K_d,pg.K_RIGHT)) - int(pressed(pg.K_a,pg.K_LEFT))

    def change(self, row, column, value):
        # A swap never leaves a required command unbound. Escape remains a recovery path.
        if column == 'hand':
            category,role = row['id'].split('/',1)
            if category == 'camera':
                if role not in CAMERA_SHORTCUT_LABELS or value not in ('', *CAMERA_SPELL_KEYS):
                    raise ValueError('Chọn một ô phép hoặc Tắt.')
                self.camera_shortcuts[role] = value
                return None
            if category == 'setting':
                if role == 'preset' and value in PRESETS:
                    self.preset = value
                    self.hands['spell'] = _spell_inputs_for(self.preset)
                elif role == 'stroke_delay':
                    self.stroke_delay = max(0.0, min(3.0, float(value)))
                elif role == 'camera_arm_delay' and type(value) in (int, float) and value in dict(CAMERA_ARM_OPTIONS):
                    self.camera_arm_delay = float(value)
                elif role == 'auto_attack':
                    self.auto_attack = bool(value)
                self.refresh()
                return None
            layout = self.hands[category]
            other = inverse(layout)[value]
            layout[other],layout[role] = layout[role],value
        else:
            scope,role = row['binding']
            layout = self.keys[scope]
            if not valid_key(value) or value == pg.K_ESCAPE:
                raise ValueError('Phím dành cho hệ thống. Chọn phím khác.')
            if pg.K_0 <= value <= pg.K_9 and value != role:
                raise ValueError('Phím số dùng để chọn trực tiếp trong phòng tập và menu.')
            if scope == 'global' and any(value in self.physical[s] and value not in layout.values()
                                         for s in ('menu','play')):
                raise ValueError('Trùng phím trong trận hoặc menu. Hãy đổi phím đó trước.')
            if scope != 'global' and value in self.keys['global'].values():
                raise ValueError('Phím này thuộc nhóm Hệ thống. Hãy chọn phím khác.')
            other = inverse(layout).get(value)
            if other is not None and layout[role] in MOTIONS:
                raise ValueError('Hãy chọn một phím trống cho phép bổ sung.')
            if other is not None and pg.K_0 <= layout[role] <= pg.K_9:
                raise ValueError('Chọn phím trống cho bình thuốc để giữ các phím số trong phòng tập.')
            if other is not None and layout[role] == pg.K_ESCAPE:
                raise ValueError('Chọn phím trống. Esc luôn dùng để thoát.')
            if other is not None:
                layout[other] = layout[role]
            layout[role] = value
        self.refresh()
        return other if other != role else None

    def token_label(self, token, *, reserve_index=False):
        if token in POSES:
            return POSES[token]
        kind,name = token.split('.')
        right = POSES.get(name, name)
        if reserve_index:
            right = {'one': '1 ngón khác trỏ', 'two': '2 ngón khác trỏ',
                     'three': '3 ngón khác trỏ', 'four': '4 ngón khác trỏ',
                     'rock': 'OK'}.get(name, right)
        if kind == 'hold':
            return 'Phải · ' + right
        if kind == 'pair':
            return 'Trái ' + POSES[self.hands['left']['two']].lower() + ' + phải ' + right.lower()
        if kind == 'motion':
            return 'Phải · ' + ACTIONS[name].guide
        return HINTS[token]

    def rows(self, g):
        result = []
        reserve_index = getattr(getattr(g, 'gesture', None), 'reserve_index', False)
        right_draw_only = getattr(getattr(g, 'gesture', None), 'right_draw_only', False)
        names = {}
        def inactive_spell(token):
            return (token.startswith(('pair.', 'motion.')) or token in ('hold.thumb', 'hold.ok', 'hold.rock')
                    or right_draw_only and token.startswith('hold.'))

        options = {category:[(t,self.token_label(t, reserve_index=reserve_index)) for t in (self.hands['spell'].values() if category=='spell' else defaults.values())]
                   for category,defaults in HAND.items()}
        if reserve_index:
            options['spell'] = [(token, label) for token, label in options['spell'] if not inactive_spell(token)]
        def row(group, name, key=None, hand='', hint='', scope='play'):
            if right_draw_only and (hand.startswith('left/') or
                                    group == 'Di chuyển' and key is not None):
                if key is None:
                    return
                hand, hint = 'Bàn phím', 'Dùng phím; webcam chỉ nhận nét vẽ.'
            if reserve_index and (group in ('Menu', 'Phép phụ', 'Phòng tập')
                                  or hand in ('left/pinky', 'left/thumb', 'spell/potion_hp',
                                              'spell/potion_mp', 'left/cmd_quick', 'menu/cmd_settings')
                                  or hand.startswith('Lệnh nhanh →')):
                if key is None:
                    return
                hand, hint = 'Bàn phím', 'Dùng phím hoặc chuột; không gán cử chỉ.'
            if reserve_index and group == 'Chiêu' and hand.startswith('spell/'):
                token = self.hands['spell'].get(hand.partition('/')[2], '')
                if inactive_spell(token):
                    hand = 'Bàn phím' if key is not None else ''
                    if key is None:
                        return
            group_id,_,role = hand.partition('/')
            if group_id == 'camera':
                selected = self.camera_shortcuts[role]
                choices = [('', 'Tắt')] + [
                    (action, f'{letter} · {names.get(action, action)}') for action, letter in CAMERA_SPELL_KEYS.items()
                ]
                display, ident = (CAMERA_SPELL_KEYS[selected] if selected else 'Tắt'), hand
            elif group_id == 'setting':
                if role == 'preset':
                    selected = self.preset
                    choices = [(p, PRESET_LABELS[p]) for p in PRESETS]
                    display = PRESET_LABELS[self.preset]
                elif role == 'stroke_delay':
                    selected = self.stroke_delay
                    choices = STROKE_DELAY_OPTIONS
                    display = f'{self.stroke_delay:.1f}'.replace('.', ',') + ' giây'
                elif role == 'camera_arm_delay':
                    selected = self.camera_arm_delay
                    choices = CAMERA_ARM_OPTIONS
                    display = dict(choices)[selected]
                else:
                    selected = self.auto_attack
                    choices = AUTO_ATTACK_OPTIONS
                    display = 'Bật' if self.auto_attack else 'Tắt'
                ident = hand
            elif group_id in HAND and role in self.hands[group_id]:
                selected = self.hands[group_id][role]
                choices = options[group_id]
                display = self.token_label(selected, reserve_index=reserve_index and group_id == 'spell')
                ident = hand
            else:
                selected,choices,display = '',[],hand if group_id not in HAND else 'Chưa khả dụng'
                ident = f'{scope}:{key}' if key is not None else name
            result.append(dict(id=ident, group=group, label=name, options=choices, selected=selected,
                               hint=hint or 'Chọn phím hoặc cử chỉ đang dùng để hoán đổi hai lệnh.',
                               hand=display, key=self.label(key,scope) if key is not None else '',
                               binding=(scope,key)))

        index = g.element_index
        if g.training and training.room_index(g):
            index = training.room_index(g)-1
        elif g.school in spells.SCHOOLS and g.state != 'elements':
            index = spells.SCHOOLS.index(g.school)
        school = training.ROOMS[index+1]
        spell_rows = list(zip(spells.ACTIONS, spells.rows(g,index)))
        names.update((action, name) for action, (_, name, _) in spell_rows)
        if right_draw_only:
            order = ('draw.V', 'draw.Z', 'draw.CARET', 'draw.DOUBLE_V',
                     'draw.L', 'draw.C', 'draw.star', 'draw.infinity')
            draw_rows = [item for item in spell_rows if self.hands['spell'].get(item[0]) in order]
            draw_rows.sort(key=lambda item: order.index(self.hands['spell'][item[0]]))
            for i, (action, (letter, name, _)) in enumerate(draw_rows):
                if i == 3:
                    row('Nét vẽ', 'Nét O', None, 'camera/O', 'Vẽ một vòng kín. Chọn ô phép hoặc Tắt.')
                token = self.hands['spell'][action]
                row('Nét vẽ', name, ord(letter.lower()), 'spell/'+action,
                    DRAW_GUIDES[token])
            if len(draw_rows) <= 3:
                row('Nét vẽ', 'Nét O', None, 'camera/O', 'Vẽ một vòng kín. Chọn ô phép hoặc Tắt.')
            spell_rows = [item for item in spell_rows if item not in draw_rows]
            for pose in ('thumb', 'open', 'two', 'three', 'pinky', 'four', 'rock', 'ok'):
                row('Thế tay', CAMERA_SHORTCUT_LABELS[pose], None, 'camera/'+pose,
                    'Giữ thế tay phải để gọi chiêu; nếu giữ tiếp, tự nạp lại sau 0,5 giây. Có thể chọn Tắt.')
        for action,(letter,name,level) in spell_rows:
            source = 'Chung' if action in ('SOUL','SWORDS') else school
            row('Chiêu', name, ord(letter.lower()), 'spell/'+action,
                f'{source}  ·  Cấp {level}  ·  Gán theo ô cho cả 8 hệ. Chọn cử chỉ đã dùng để đổi chỗ.')
        for action in self.hands['spell']:
            if '.' in action:
                row('Chiêu',names[action.split('.')[0]]+' · phụ',None,'spell/'+action,
                    'Lối tắt thứ hai của cùng ô chiêu. Đổi riêng từng cử chỉ.')
        for key,action in MOTIONS.items():
            spec = ACTIONS[action]
            row('Phép phụ',spec.name,key,'spell/'+action,
                f'Phép chung  ·  {spec.mana} MP  ·  Hồi {spec.cooldown:g} giây')
        row('Di chuyển','Cầm cần trái',None,'left/fist','Đặt tay ở nửa trái ảnh, giữ yên để lấy tâm rồi kéo theo hướng muốn đi.')
        row('Di chuyển','Đi trái',pg.K_a,'Kéo cần sang trái','Thả tay hoặc về tâm để dừng. Chạm vật phẩm để nhặt.')
        row('Di chuyển','Đi phải',pg.K_d,'Kéo cần sang phải','Đi đến cổng đã mở để qua màn.')
        row('Di chuyển','Nhảy',pg.K_SPACE,'Nâng cần lên','Hạ về tâm trước khi nhảy tiếp.')
        row('Di chuyển','Lướt / dịch chuyển',pg.K_LSHIFT,'Giữ hết cần ngang 0,18 giây',
            'Phím lướt theo hướng đi. Tay dịch chuyển tức thì. Trả cần về tâm để dùng lại.')
        if reserve_index:
            row('Di chuyển','Bắt đầu vẽ',None,'Trỏ phải',
                'Giữ riêng trỏ phải, đợi báo Đang vẽ rồi mới vẽ.' if right_draw_only
                else 'Giữ riêng trỏ phải một nhịp, rồi vẽ.')
            row('Di chuyển','Chốt nét',None,f"{self.label('f')} / Nắm tay phải",
                'Khi đang vẽ, phím tương tác chốt nét thay vì mở NPC/cổng. Esc hủy nét.')
        else:
            row('Di chuyển','Ghép hai tay',None,'left/two','Giữ tay trái, chọn tư thế tay phải. Hạ tay phải để dùng lại.')
            row('Di chuyển','Bắt đầu vẽ',None,'left/open','Giữ tư thế tay trái và dùng ngón trỏ phải để vẽ.')
            row('Di chuyển','Chốt nét',None,'1 ngón trái bất kỳ / nhắm mắt','Giữ riêng một ngón tay trái 0,15 giây hoặc nhắm hai mắt 0,4 giây khi vẽ xong.')
        row('Tương tác','NPC / nhặt đồ',pg.K_f,'left/one','Giữ trỏ trái 0,7 giây gần mục tiêu. Trong phòng tập, phím này đổi chế độ bia.')
        row('Tương tác','Nâng cấp',pg.K_u,'left/pinky','Giữ riêng ngón út trái 0,7 giây (thu ngón cái).')
        row('Tương tác','Đánh thường',pg.K_j,'Tự đánh trong tầm','Bật/tắt tự đánh ở tab Hệ thống. Tự dừng khi vẽ hoặc mở menu.')
        row('Tương tác','Bình máu',pg.K_1,'Bàn phím','Không dùng cử chỉ cho bình máu.')
        row('Tương tác','Bình năng lượng',pg.K_2,'spell/potion_mp')
        row('Tương tác','Tạm dừng',pg.K_ESCAPE,'left/thumb','Giữ ngón cái trái 0,7 giây tại tâm, ngoài chế độ vẽ.')
        row('Tương tác','Lệnh nhanh',pg.K_F4,'left/cmd_quick','Giữ tay trái để mở danh sách lệnh, lướt và xác nhận như menu.')
        for key,label in AUX:
            if key == pg.K_u:
                continue
            row('Tương tác',label,key,'Lệnh nhanh → '+label,'Mở Lệnh nhanh bằng tay trái, rồi chọn lệnh.')
        def menu(name,key,hand,hint=''):
            row('Menu',name,key,hand,hint,'menu')
        menu('Chọn / mua / mặc',pg.K_RETURN,'menu/one','Giữ, nắm nghỉ rồi lặp lại trong 3 giây. Trong truyện chỉ cần một lần.')
        menu('Hủy / quay lại',pg.K_ESCAPE,'menu/back','Giữ riêng ngón út trái 0,7 giây để đóng quầy hoặc quay lại.')
        menu('Nghỉ / nhả lựa chọn',None,'menu/fist','Giữ 0,12 giây giữa hai lần chọn.')
        menu('Mục trước',pg.K_LEFT,'Lướt trái','Xòe tay trái, lướt trái. Trả tay về không đổi ngược lại.')
        menu('Mục sau',pg.K_RIGHT,'Lướt phải','Xòe tay trái, lướt phải để chọn hệ, món hàng hoặc màn chơi.')
        menu('Nhóm hàng trước / sau',None,'Lướt lên / xuống','Trong shop, xòe tay trái lướt lên hoặc xuống để đổi nhóm hàng.')
        menu('Thử chiêu / tập',pg.K_p,'menu/cmd_try','Giữ 0,55 giây ở menu chính hoặc khi chọn hệ.')
        menu('Lưu khi tạm dừng',pg.K_s,'menu/cmd_save','Ở menu chính cùng phím mở trang phục.')
        menu('Lưu và về menu',pg.K_q,'menu/cmd_quit','Giữ khi tạm dừng. Trong màn thử, chọn quay lại.')
        menu('Thử màn',pg.K_t,'menu/cmd_alt','Giữ ở menu chính. Ở màn thử, cử chỉ này chọn gặp NPC.')
        menu('Đến gặp NPC',pg.K_n, self.token_label(self.hands['menu']['cmd_alt']),'Dùng khi chọn màn thử. Đổi cử chỉ ở dòng Thử màn.')
        menu('Thử đánh trùm',pg.K_b,self.token_label(self.hands['menu']['cmd_try']),'Dùng khi chọn màn thử. Đổi cử chỉ ở dòng Thử chiêu.')
        menu('Chơi lại / xem kết',pg.K_r,self.token_label(self.hands['menu']['cmd_save']),'Dùng khi chọn màn thử hoặc thắng. Đổi ở dòng Lưu khi tạm dừng.')
        menu('Tiếp tục hành trình',pg.K_c,'Chọn mục Tiếp tục','Dùng ở sảnh khi có tiến trình đã lưu.')
        for key,label in LAB:
            row('Phòng tập',label,key,'Lệnh nhanh → '+label,'Mở Lệnh nhanh khi đang tập. Các phím số vẫn chọn trực tiếp chiêu.')
        row('Hệ thống','Bộ cử chỉ',None,'setting/preset',
            'Chọn nét L/C hoặc sao/vô cực.' if reserve_index else
            'Chọn Bản dễ dùng (OK, L, C) hoặc Bản gốc (Rock, sao 5 cánh, vô cực).','global')
        row('Hệ thống','Nghỉ giữa hai nét',None,'setting/stroke_delay','Thời gian nghỉ giữa hai nét vẽ (0 đến 3 giây, mặc định 0,4 giây).','global')
        if right_draw_only:
            row('Hệ thống','Giữ trỏ trước khi vẽ',None,'setting/camera_arm_delay',
                'Chọn 0,5 hoặc 1 giây trước khi camera bắt đầu ghi nét.','global')
        row('Hệ thống','Tự đánh trong tầm',None,'setting/auto_attack','Tự đánh thường khi quái trong tầm. Tự dừng khi vẽ, mở menu hoặc xem truyện.','global')
        row('Hệ thống','Bảng điều khiển',pg.K_F6,'menu/cmd_settings','Giữ trong menu. Trong trận, chọn qua Lệnh nhanh.','global')
        for key,label in SYSTEM:
            row('Hệ thống',label,key,'Lệnh nhanh → '+label,
                'Bấm nút camera ở menu hoặc dùng phím để bật lại khi camera đang tắt.' if key==pg.K_g
                else 'Dùng Lệnh nhanh trong trận hoặc phòng tập.','global')
        return result

    def quick_items(self,g):
        rows = LAB + [(pg.K_f,'Đổi chế độ bia'),(pg.K_ESCAPE,'Rời phòng tập')] if g.training else [
            *AUX,(pg.K_f,'Mở quầy'),(pg.K_ESCAPE,'Tạm dừng / rời màn thử')]
        return [(key,title,self.label(key)) for key,title in rows + [(pg.K_F6,'Bảng điều khiển')] + SYSTEM]
