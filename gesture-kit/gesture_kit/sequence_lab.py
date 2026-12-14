"""Danh sách cặp đã đối chiếu với rune_library.js. Tách chế độ theo từng bước."""
from .paths_lab import CARDS as PATHS
from .hands_lab import CARDS as HANDS

BASE = {c['id']:c for c in HANDS + PATHS}
LEGACY_COMBOS = [["O","Z"],["V","W"],["triangle","O"],["diamond","star"],["W","Z"],["heart","up"],["square","V"],["S","O"],["star","Z"],["infinity","O"],["spiral","W"],["M","star"],["C","V"],["Z","N"],["line","line"],["P","R"],["U","heart"],["wave","V"],["slash","backslash"],["left","right"],["vertical","line"],["G","W"],["J","L"],["check","star"],["triangle","line"],["V","O"],["O","star"],["V","diamond"],["line","Z"],["W","triangle"],["S","V"],["C","O"],["spiral","triangle"],["heart","V"],["M","V"],["G","Z"],["N","diamond"],["U","W"]]
LEGACY_STROKES = {x for pair in LEGACY_COMBOS for x in pair}
ALIASES = {'up':'CARET','wave':'shape_wave','slash':'diagonal'}


def chain(key, a, b, group=7, modes=None):
    parts = [BASE[a], BASE[b]]
    modes = modes or [p['mode'] for p in parts]
    return dict(id=key, group=group, title=' → '.join(p['title'] for p in parts),
                steps=[dict(id=p['id'], mode=m) for p,m in zip(parts,modes)],
                error='Chốt riêng từng nét. Hạ tay phải giữa hai bước.' if group==7 else
                      'Làm đúng thứ tự và chờ thông báo chuyển bước.')


COMBOS = [chain('pair_'+a+'_'+b, ALIASES.get(a,a), 'circle' if (a,b)==('triangle','O') else ALIASES.get(b,b)) for a,b in LEGACY_COMBOS]
COMBOS.extend([
    chain('letters_LC','L','C'), chain('letters_SZ','S','Z'),
    chain('round_triangle','circle','triangle'), chain('box_line','square','line'),
    chain('letter_L_shape_triangle','L','triangle'),
])


from .mixed_lab import create
COMBOS.extend(create(chain))


class SequenceSession:
    def __init__(self, timeout=8):
        self.timeout = timeout

    def start(self, item, now):
        self.item, self.step, self.deadline = item, 1, now+self.timeout
        self.done = False

    def update(self, now):
        if self.done:
            return self.result
        if now >= self.deadline:
            self.done = True
            self.result = dict(step=self.step,message=f'Hết giờ bước {self.step}/2')
            return self.result
        return dict(step=self.step,message=f'Bước {self.step}/2 · {self.deadline-now:.1f} s')

    def feed(self, key, mode, now):
        result = self.update(now)
        if self.done:
            return result
        if self.item['steps'][self.step-1] != dict(id=key,mode=mode):
            return dict(step=self.step,message=f'Sai bước {self.step}/2')
        if self.step == 1:
            self.step, self.deadline = 2, now+self.timeout
            return dict(step=2,message=f'Đúng bước 1/2 · còn {self.timeout:.1f} giây'.replace('.',','))
        self.done = True
        self.result = dict(step=2,message='Đúng cả hai bước',id=self.item['id'])
        return self.result
