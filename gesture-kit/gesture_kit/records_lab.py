"""Kết quả phòng thử và mẫu mốc cục bộ. JSON trao đổi chỉ chứa mẫu."""
from collections import Counter
from contextlib import contextmanager
import csv
import json
import math
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


@contextmanager
def _atomic(path, encoding='utf8'):
    """Chỉ thay tệp cũ sau khi ghi hết tệp tạm cùng thư mục."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = NamedTemporaryFile('w', dir=path.parent, encoding=encoding, newline='', delete=False)
    try:
        with temp:
            yield temp
            temp.flush()
            os.fsync(temp.fileno())
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def _check(condition, message='Dữ liệu phòng thử không hợp lệ'):
    if not condition:
        raise ValueError(message)


def _number(x):
    return type(x) in (int, float) and -1e12 < x < 1e12 and math.isfinite(x)


def _array(value, size=None):
    return isinstance(value, (list, tuple)) and (size is None or len(value) == size)


def _point(p):
    # MediaPipe có thể dự đoán mốc hơi ngoài mép hình. Giữ nguyên, không cắt.
    _check(_array(p, 2) and all(_number(x) and -1 <= x <= 2 for x in p), 'Sai tọa độ ảnh gương')
    return [float(x) for x in p]


def _label(name):
    return isinstance(name, str) and bool(name.strip()) and len(name) <= 200


def _read(path, schema):
    with Path(path).open(encoding='utf-8-sig') as stream:
        data = json.load(stream)
    _check(isinstance(data, dict) and data.get('schema') == schema, 'Sai định dạng hoặc phiên bản JSON')
    return data


class Store:
    """Một tệp trạng thái riêng cho mỗi người dùng. Không nhận huy hiệu từ tệp mẫu."""
    STATE = 'gesture-kit.lab.v1'
    EXCHANGE = 'gesture-kit.samples.v1'

    def __init__(self, path, cards):
        self.path = Path(path)
        self.cards = {card['id']: card for card in cards}
        _check(len(self.cards) == len(cards), 'Trùng mã cử chỉ')
        self.disabled = set()
        self.samples = []
        self.trials = []
        self.controls = []
        if self.path.exists():
            data = _read(self.path, self.STATE)
            fields = ('disabled', 'samples', 'trials', 'controls')
            _check(all(isinstance(data.get(key), list) for key in fields))
            _check(all(_label(k) for k in data['disabled']))
            self.disabled = set(data['disabled'])
            self.samples = [self._sample(item) for item in data['samples']]
            self.trials = [self._trial(item) for item in data['trials']]
            self.controls = [self._control(item) for item in data['controls']]

    def _known(self, name):
        _check(_label(name) and name in self.cards, 'Không tìm thấy mã cử chỉ trong danh sách')

    def _sample(self, item):
        _check(isinstance(item, dict) and set(item) == {'id', 'frames', 'path'}, 'Sai trường mẫu')
        self._known(item['id'])
        _check(_array(item['frames']) and item['frames'], 'Thiếu chuỗi mốc tay')
        frames = []
        last = 0
        for frame in item['frames']:
            _check(_array(frame, 3), 'Khung hình cần thời gian, tay và trạng thái mắt')
            t, hands, eyes = frame
            _check(_number(t) and t >= last, 'Thời gian mẫu phải tăng dần')
            _check(eyes is None or type(eyes) is bool, 'Sai tín hiệu mắt')
            _check(_array(hands) and len(hands) <= 2 and all(_array(h, 21) for h in hands),
                   'Mỗi tay phải đủ 21 mốc, tối đa hai tay')
            frames.append([float(t), [[_point(p) for p in h] for h in hands], eyes])
            last = t
        _check(any(hands for _, hands, _ in frames), 'Không có tay trong mẫu')
        path = item['path']
        if path is not None:
            _check(_array(path) and len(path) >= 2, 'Nét cần ít nhất hai điểm')
            path = [_point(p) for p in path]
            _check(any(p != path[0] for p in path), 'Nét không di chuyển')
        return dict(id=item['id'], frames=frames, path=path)

    def _trial(self, item):
        _check(isinstance(item, dict) and set(item) == {'id', 'answers'})
        self._known(item['id'])
        answers = item['answers']
        _check(_array(answers, 10) and all(x is None or _label(x) for x in answers),
               'Chỉ tính huy hiệu sau đủ 10 lượt')
        return dict(id=item['id'], answers=list(answers))

    def _control(self, item):
        _check(isinstance(item, dict) and set(item) == {'id', 'kind', 'seconds', 'hits'})
        self._known(item['id'])
        _check(_label(item['kind']) and _number(item['seconds']) and item['seconds'] > 0)
        _check(_array(item['hits']) and all(_label(x) for x in item['hits']))
        return dict(item, hits=list(item['hits']))

    def save(self):
        with _atomic(self.path) as stream:
            json.dump(dict(schema=self.STATE, disabled=sorted(self.disabled), samples=self.samples,
                           trials=self.trials, controls=self.controls), stream,
                      ensure_ascii=False, allow_nan=False, separators=(',', ':'))

    def _append(self, collection, items):
        start = len(collection)
        collection.extend(items)
        try:
            self.save()
        except Exception:
            del collection[start:]
            raise

    def record(self, id, answers):
        """Ghi một bài webcam đủ 10 lượt. None là bỏ sót."""
        self._append(self.trials, [self._trial(dict(id=id, answers=answers))])

    def negative(self, id, kind, seconds, hits):
        control = self._control(dict(id=id, kind=kind, seconds=seconds, hits=hits))
        self._append(self.controls, [control])

    def add_sample(self, id, frames, path=None):
        item = self._sample(dict(id=id, frames=frames, path=path))
        if item in self.samples:
            return False
        self._append(self.samples, [item])
        return True

    def import_json(self, path):
        data = _read(path, self.EXCHANGE)
        _check(set(data) == {'schema', 'samples'} and isinstance(data['samples'], list))
        pending = []
        for raw in data['samples']:
            item = self._sample(raw)
            if item not in self.samples and item not in pending:
                pending.append(item)
        if pending:
            self._append(self.samples, pending)
        return len(pending)

    def _destination(self, path):
        target = Path(path)
        _check(target.resolve() != self.path.resolve(), 'Hãy chọn tệp khác tệp trạng thái')
        return target

    def export_json(self, path):
        with _atomic(self._destination(path)) as stream:
            json.dump(dict(schema=self.EXCHANGE, samples=self.samples), stream,
                      ensure_ascii=False, allow_nan=False, separators=(',', ':'))

    def _counts(self, names):
        counts = Counter(self.cards.get(n, {}).get('title', n) for n in names)
        return ' · '.join(f'{name} × {count}' for name, count in counts.most_common())

    def row(self, id):
        """Lấy bài 10 lượt gần nhất. Đếm nhầm theo thời gian riêng cho từng bài âm tính."""
        card = self.cards[id]
        answers = next((t['answers'] for t in reversed(self.trials) if t['id'] == id), [])
        correct = answers.count(id)
        wrong = [n for n in answers if n is not None and n != id]
        source = card.get('source', 'test giả lập')
        badge = 'Chỉ có mẫu' if source == 'mới có mẫu' else 'Chưa thử'
        if answers:
            source = 'webcam thật'
            badge = 'Bắt tốt' if correct >= 8 else 'Cần chỉnh'
        controls = [c for c in self.controls if c['id'] == id]
        details = []
        for kind in dict.fromkeys(c['kind'] for c in controls):
            subset = [c for c in controls if c['kind'] == kind]
            duration = sum(c['seconds'] for c in subset)
            hits = [n for c in subset for n in c['hits']]
            details.append(f'{kind} · {len(hits)} lần / {duration:g} s · {self._counts(hits) or "—"}')
        return dict(badge=badge, source=source, correct=correct, wrong=len(wrong),
                    missed=answers.count(None), confusions=self._counts(wrong),
                    false_positives=sum(len(c['hits']) for c in controls),
                    seconds=sum(c['seconds'] for c in controls), negatives=' | '.join(details),
                    samples=sum(s['id'] == id for s in self.samples))

    def export_csv(self, path, ids=None):
        with _atomic(self._destination(path), 'utf-8-sig') as stream:
            writer = csv.writer(stream)
            writer.writerow(['Mã', 'Nhóm', 'Cử chỉ', 'Đang bật', 'Huy hiệu', 'Nguồn kiểm chứng',
                             'Đúng', 'Sai', 'Bỏ sót', 'Nhầm thành', 'Lần bắt nhầm', 'Tổng giây',
                             'Chi tiết thử âm tính', 'Số mẫu'])
            for key in self.cards if ids is None else ids:
                card = self.cards[key]
                r = self.row(key)
                counts = [r['correct'], r['wrong'], r['missed']] if r['source'] == 'webcam thật' else ['', '', '']
                writer.writerow([key, card['group'], card['title'], 'Không' if key in self.disabled else 'Có',
                                 r['badge'], r['source'], *counts, r['confusions'], r['false_positives'],
                                 r['seconds'], r['negatives'], r['samples']])
