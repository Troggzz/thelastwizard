"""Per-player input layout. Only physical events are translated, once at the boundary."""
import pygame as pg
import journey_spells as spells
import training
from hand_actions import ACTIONS, CONFIG, HINTS, POSES


LEFT = {'fist':'fist', 'one':'one', 'two':'two', 'open':'open', 'thumb':'thumb',
        'cmd_pause':'three', 'cmd_quick':'rock'}
MENU = {'one':'one', 'open':'open', 'fist':'fist', 'cmd_settings':'two',
        'cmd_try':'three', 'cmd_save':'four', 'cmd_alt':'thumb', 'cmd_quit':'rock'}
# Separate slots even for secondary strokes so that moving one never changes another.
SPELL_INPUTS = {}
for slot in CONFIG.get('slots', ()):
    for i, token in enumerate(slot['inputs']):
        SPELL_INPUTS[slot['action'] + (f'.{i}' if i else '')] = token
SPELL_INPUTS.update({v:k for k,v in CONFIG.get('auxiliary', {}).items()})
SPELL_INPUTS.update({name:'motion.'+name for name in ACTIONS})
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
                    assignments = saved['hands'][group]
                    if not isinstance(assignments,dict) or set(assignments) != set(defaults) or sorted(
                            assignments.values()) != sorted(defaults.values()):
                        raise ValueError
                    self.hands[group] = dict(assignments)
            except (ValueError, TypeError, KeyError, AttributeError):
                self.reset()
        self.refresh()

    def reset(self):
        self.keys = {scope:{k:k for k in codes} for scope,codes in DEFAULTS.items()}
        self.hands = {group:dict(values) for group,values in HAND.items()}
        self.refresh()

    def export(self):
        return {'keys':{scope:{str(k):v for k,v in layout.items() if v != k}
                        for scope,layout in self.keys.items()}, 'hands':self.hands}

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

    def token_label(self, token):
        if token in POSES:
            return POSES[token]
        kind,name = token.split('.')
        if kind == 'hold':
            return 'Phải · ' + POSES[name]
        if kind == 'pair':
            return 'Trái ' + POSES[self.hands['left']['two']].lower() + ' + phải ' + POSES[name].lower()
        if kind == 'motion':
            return 'Phải · ' + ACTIONS[name].guide
        return HINTS[token]

    def rows(self, g):
        result = []
        options = {category:[(t,self.token_label(t)) for t in defaults.values()]
                   for category,defaults in HAND.items()}
        def row(group, name, key=None, hand='', hint='', scope='play'):
            group_id,_,role = hand.partition('/')
            if group_id in HAND and role in self.hands[group_id]:
                selected = self.hands[group_id][role]
                choices = options[group_id]
                display = self.token_label(selected)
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
        names = {}
        for action,(letter,name,level) in zip(spells.ACTIONS,spells.rows(g,index)):
            names[action] = name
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
        row('Di chuyển','Ghép hai tay',None,'left/two','Giữ tay trái, chọn tư thế tay phải. Hạ tay phải để dùng lại.')
        row('Di chuyển','Bắt đầu vẽ',None,'left/open','Giữ tư thế tay trái và dùng ngón trỏ phải để vẽ.')
        row('Di chuyển','Chốt nét',None,'left/thumb','Đổi tư thế tay trái khi vẽ xong.')
        row('Tương tác','NPC / rời phòng tập',pg.K_f,'left/one','Giữ tay trái 0,7 giây. Trong phòng tập, phím này đổi chế độ bia.')
        row('Tương tác','Đánh thường',pg.K_j,'spell/attack')
        row('Tương tác','Bình máu',pg.K_1,'spell/potion_hp')
        row('Tương tác','Bình năng lượng',pg.K_2,'spell/potion_mp')
        row('Tương tác','Tạm dừng',pg.K_ESCAPE,'left/cmd_pause','Giữ tay trái. Trong phòng tập, dừng hoặc chạy tiếp.')
        row('Tương tác','Lệnh nhanh',pg.K_F4,'left/cmd_quick','Giữ tay trái để mở danh sách lệnh, lướt và xác nhận như menu.')
        for key,label in AUX:
            row('Tương tác',label,key,'Lệnh nhanh → '+label,'Mở Lệnh nhanh bằng tay trái, rồi chọn lệnh.')
        def menu(name,key,hand,hint=''):
            row('Menu',name,key,hand,hint,'menu')
        menu('Chọn / mua / mặc',pg.K_RETURN,'menu/one','Giữ, về tư thế nghỉ rồi lặp lại trong 3 giây. Trong truyện chỉ cần một lần.')
        menu('Hủy / quay lại',pg.K_ESCAPE,'menu/open','Giữ 1 giây để quay lại. Trong truyện chỉ giữ Esc mới bỏ qua.')
        menu('Nghỉ / nhả lựa chọn',None,'menu/fist','Giữ 0,12 giây giữa hai lần chọn.')
        menu('Mục trước',pg.K_LEFT,'Lướt trái','Lướt rồi đưa tay về giữa để chuẩn bị lần tiếp.')
        menu('Mục sau',pg.K_RIGHT,'Lướt phải','Dùng để chọn hệ, món hàng, nâng cấp hoặc màn chơi.')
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
