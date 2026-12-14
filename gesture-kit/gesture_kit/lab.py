"""Luồng nhận và chấm điểm độc lập với camera và giao diện."""
from . import Tracker, AirDrawing
from .hands_lab import Detector, hand
from .paths_lab import match
from .sequence_lab import BASE, COMBOS, SequenceSession

CARDS = {**BASE, **{c['id']:c for c in COMBOS}}
MODES = dict(letter='Chữ', digit='Số', shape='Hình', pose='Tư thế', action='Động tác', left='Tay trái')


def title(key):
    return CARDS[key]['title'] if key in CARDS else key or 'Bỏ sót'


def rehearsal(card):
    """Phát lại hướng dẫn bằng mốc 21 điểm, không gửi nhãn cho bộ nhận."""
    if card['group'] >= 7:
        for step in card['steps']:
            if step['mode']=='left':
                for _ in range(14): yield [hand('open',.22)],False
            else:
                yield from rehearsal(BASE[step['id']])
        return
    if 'frames' in card:
        for frame in card['frames']: yield frame,None
    else:
        path=card['path']
        for x,y in [path[0]]*7 + list(path):
            right=hand('one',.63+.25*x,.45+.25*y)
            yield [hand('open',.22),right],False
        for _ in range(6): yield [hand('thumb',.22),right],False
    for _ in range(6): yield [],None


class Pen(AirDrawing):
    def finish(self):
        path=self.points
        self.reset()
        self.wait_release=True
        self.message='Hạ tay phải'
        return path


class Reader:
    def __init__(self, card, now, disabled=(), samples=()):
        self.card=card
        self.enabled=CARDS.keys()-set(disabled)
        self.templates={}
        for sample in samples:
            if sample['path']:
                self.templates.setdefault(sample['id'],[]).append(sample['path'])
        self.pen=Pen()
        self.tracker=Tracker()
        self.hint=''
        self.path=None
        self.sequence=None
        self.deadline=now+8
        self.last=None
        self.lost=None
        if card['group']>=7:
            self.sequence=SequenceSession()
            self.sequence.start(card,now)
        self.prepare()

    def prepare(self):
        if self.sequence:
            step=self.card['steps'][self.sequence.step-1]
            self.mode=step['mode']
            self.part=BASE[step['id']]
            self.deadline=self.sequence.deadline
        else:
            self.part=self.card
            self.mode=self.card.get('mode')
        group=self.part['group']
        self.detector=Detector(group,None if self.sequence else self.enabled) if group<=4 else None

    def update(self,hands,now,eyes=None):
        if self.card['id'] not in self.enabled: return
        if self.last is not None and not 0<=now-self.last<=.3:
            self.pen.reset()
            self.tracker.previous.clear()
        self.last=now
        if self.sequence:
            state=self.sequence.update(now)
            self.hint=state['message']+' · '+MODES[self.mode]+' · '+self.part['title']
            if self.sequence.done: return
        if self.detector:
            if self.mode=='left': hands=[h for h in hands if h[0][0]<.48]
            hit=self.detector.update(hands,now)
        else:
            data=self.tracker.update(hands,640,480)
            left=[s for s in data if s[0][0][0]<.48]
            right=[s for s in data if s[0][0][0]>.52]
            ctrl=left[0][1].gesture if len(left)==1 else None
            tip=right[0][0][8] if len(right)==1 else None
            pen=tip is not None and right[0][1].gesture in ('one','gun')
            if self.card['id']=='left_hold_right_draw':
                if ctrl=='open' or (self.pen.drawing and ctrl=='thumb'):
                    self.lost=None
                elif self.lost is None: self.lost=now
                elif now-self.lost>.25: return 'Sai bước 2/2 · Đã thả tay trái'
            path=self.pen.update(tip,pen,ctrl,now,eyes)
            self.hint=(self.hint+' · ' if self.sequence else '')+self.pen.message
            if not path: return
            self.path=path
            hit=match(path,self.mode,self.templates,None if self.sequence else self.enabled)
            if not hit:
                self.hint='Nét chưa rõ · '+self.hint
                return
        if not hit or not self.sequence: return hit
        step=self.sequence.step
        state=self.sequence.feed(hit,self.mode,now)
        self.hint=state['message']
        if self.sequence.done: return state.get('id')
        if step==self.sequence.step: return self.hint+' · '+title(hit)
        self.prepare()


class Trial:
    """Chấm sự kiện đầu tiên mỗi lượt. Không sử dụng nhãn đích để lọc ứng viên."""
    def __init__(self,card,now,disabled=(),samples=()):
        self.card=card
        self.options=(disabled,samples)
        self.answers=[]
        self.done=False
        self.feedback=''
        self.begin(now+3)

    def begin(self,start):
        self.start=start
        self.reader=Reader(self.card,start,*self.options)

    def update(self,hands,now,eyes):
        if self.done or now<self.start: return
        hit=self.reader.update(hands,now,eyes) if now<self.reader.deadline else None
        if not hit and now<self.reader.deadline: return
        self.answers.append(hit)
        self.feedback='Đúng' if hit==self.card['id'] else 'Sai · '+title(hit) if hit else 'Bỏ sót'
        if not hit and self.reader.sequence:
            self.feedback+=f' bước {self.reader.sequence.step}/2'
        self.done=len(self.answers)==10
        if not self.done: self.begin(now+2)
        return self.feedback
