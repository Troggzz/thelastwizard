"""Điều khiển bài thử. Chỉ nguồn camera mới được ghi kết quả và mẫu."""
from collections import Counter
from .lab import CARDS, Trial, Reader, title


NEGATIVES = ('Không làm gì', 'Cử động bình thường')


def filtered(store, group=0, badge=None):
    return [k for k, c in CARDS.items() if (not group or c['group'] == group)
            and (not badge or store.row(k)['badge'] == badge)]


class Session:
    def __init__(self, store, simulated):
        self.store = store
        self.simulated = simulated
        self.select('open')

    def select(self, key):
        self.card = CARDS[key]
        self.key = key
        self.start('free', 0)

    def reader_for(self, now):
        return Reader(self.card, now, self.store.disabled, self.store.samples)

    def start(self, task, now):
        if task != 'free' and self.key in self.store.disabled:
            raise ValueError('Bật lại cử chỉ trước khi thử.')
        if task == 'sample' and self.simulated:
            raise ValueError('Chỉ thu mẫu từ webcam.')
        self.task = task
        self.trial = None
        self.begin = now if task == 'free' else now + 3
        self.reader = self.reader_for(self.begin)
        self.frames, self.hits = [], []
        self.message = self.score = ''
        self.release = None
        self.waiting = False
        self.last = None
        if task == 'trial':
            self.trial = Trial(self.card, now, self.store.disabled, self.store.samples)
            self.reader = self.trial.reader
        if task == 'sample':
            self.end = self.begin + (8 * self.reader.sequence.total if self.reader.sequence else 8)
        elif task in NEGATIVES:
            self.end = self.begin + 30

    def status(self, now):
        if self.key in self.store.disabled:
            return 'Đã tắt cử chỉ này'
        if self.task == 'review':
            return 'Xem lại mẫu'
        if self.task == 'done':
            return 'Đã xong' + ('   ·   Giả lập, không lưu' if self.simulated else '')
        if now < self.begin:
            return f'Hạ tay   ·   Chuẩn bị trong {self.begin-now:.1f} s'
        r = self.reader
        labels = []
        if self.trial:
            labels.append(f'Lượt {len(self.trial.answers)+1}/10')
        if r.sequence:
            labels.append(f'Bước {r.sequence.step}/{r.sequence.total}')
        if self.task in NEGATIVES or self.task == 'sample':
            labels.append('Thu mẫu' if self.task == 'sample' else self.task)
            labels.append(f'{max(0,self.end-now):.1f} s')
        elif self.trial or r.sequence:
            labels.append(f'{max(0,r.deadline-now):.1f} s')
        if self.waiting:
            labels.append('Hạ tay ra khỏi ảnh')
        return '   ·   '.join(labels) or 'Thử tự do'

    def finish_sample(self):
        if self.task not in ('sample','review') or self.simulated:
            return
        path = self.reader.path if 'path' in self.card else None
        if 'path' in self.card and (not path or len(path)<8):
            raise ValueError('Cần vẽ và chốt một nét đủ dài trước khi lưu.')
        added = self.store.add_sample(self.key, self.frames, path)
        self.task = 'done'
        self.message = 'Đã lưu mẫu · ' + title(self.key) if added else 'Mẫu đã có'
        self.frames.clear()

    def update(self, hands, now, eyes):
        if self.task in ('done','review') or self.key in self.store.disabled:
            return
        if self.last is None and self.task == 'free':
            self.reader = self.reader_for(now)
        self.last = now
        if self.waiting:
            if hands:
                self.release = None
            elif self.release is None:
                self.release = now
            elif now-self.release >= .15:
                self.waiting = False
        if now < self.begin:
            return
        if self.trial:
            trial = self.trial
            result = trial.update([] if self.waiting else hands, now, eyes)
            if not result:
                return
            self.message = result
            self.reader, self.begin = trial.reader, trial.start
            self.waiting, self.release = bool(hands), None
            right, missed = trial.answers.count(self.key), trial.answers.count(None)
            wrong = Counter(title(a) for a in trial.answers if a and a != self.key)
            self.score = f'Đúng {right}    Sai {sum(wrong.values())}    Bỏ sót {missed}'
            if wrong:
                self.score += '    ·    ' + ', '.join(f'{key} × {n}' for key,n in wrong.items())
            if trial.done:
                self.task = 'done'
                if not self.simulated:
                    self.store.record(self.key, trial.answers)
            return
        if self.task == 'sample':
            self.frames.append((round(now-self.begin, 4), hands, eyes))
            hit = self.reader.update(hands, now, eyes)
            if hit:
                self.message = 'Nhận được · '+title(hit)
            if self.reader.path and 'path' in self.card:
                self.task = 'review'
                self.message = 'Đã chốt · '+(title(hit) if hit else 'Nét chưa rõ')+' · Lưu mẫu hoặc Hủy'
            if now >= self.end:
                self.task = 'review'
                self.message = 'Đã dừng thu · Chọn Lưu mẫu hoặc Hủy'
            return
        if self.task in NEGATIVES and now >= self.end:
            kind, self.task = self.task, 'done'
            self.score = f'{kind}   ·   {len(self.hits)} lần bắt nhầm / 30 s'
            if not self.simulated:
                self.store.negative(self.key, kind, 30, self.hits)
            return
        r = self.reader
        if r.sequence and now >= r.deadline:
            if self.task == 'free':
                self.message = r.sequence.update(now)['message']
            r = self.reader = self.reader_for(now)
        if self.waiting:
            return
        hit = r.update(hands, now, eyes)
        if hit:
            self.message = title(hit)
            if hit in CARDS and self.task in NEGATIVES:
                self.hits.append(hit)
                self.score = f'Bắt nhầm {len(self.hits)} lần   ·   Gần nhất {title(hit)}'
            if r.sequence and (r.sequence.done or hit.startswith('Sai bước 2/2 · Đã thả')):
                self.reader = self.reader_for(now)
                self.waiting, self.release = True, None
