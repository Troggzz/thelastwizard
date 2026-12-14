import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import kit_path
from gesture_kit.records_lab import Store


CARDS = [dict(id='one', group=1, title='Số một'),
         dict(id='L', group=5, mode='letter', title='Chữ L'),
         dict(id='raw', group=8, title='Mẫu', source='mới có mẫu')]
HAND = [(.15, .25)] * 21
FRAMES = [(0, [], None), (.1, [HAND, HAND], False), (.2, [HAND], True)]
PATH = [(.1, .2), (.1, .7), (.4, .7)]


class RecordTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.file = self.folder / 'state.json'
        self.store = Store(self.file, CARDS)

    def test_badges_and_latest_ten(self):
        self.assertEqual(self.store.row('raw')['badge'], 'Chỉ có mẫu')
        self.assertEqual(self.store.row('raw')['source'], 'mới có mẫu')
        self.assertEqual(self.store.row('one')['badge'], 'Chưa thử')
        self.assertEqual(self.store.row('one')['source'], 'test giả lập')
        self.store.disabled.add('raw')
        self.store.save()
        self.store.record('one', ['one'] * 7 + [None, 'L', 'L'])
        old = Store(self.file, CARDS)
        self.assertEqual(old.disabled, {'raw'})
        row = old.row('one')
        self.assertEqual(row['source'], 'webcam thật')
        self.assertEqual(row['badge'], 'Cần chỉnh')
        self.assertEqual((row['correct'], row['wrong'], row['missed']), (7, 2, 1))
        self.assertIn('Chữ L × 2', row['confusions'])
        old.record('one', ['one'] * 8 + [None, None])
        self.assertEqual(old.row('one')['badge'], 'Bắt tốt')
        self.assertEqual(old.row('one')['missed'], 2)
        with self.assertRaises(ValueError):
            old.record('one', ['one'] * 9)
        self.assertEqual(Store(self.file, CARDS).row('one')['correct'], 8)

    def test_filtered_csv_and_false_positives_separate(self):
        self.store.negative('one', 'Yên', 10, ['one', 'L'])
        self.store.negative('one', 'Đi lại', 20, [])
        self.store.negative('one', 'Yên', 30, ['one'])
        result = Store(self.file, CARDS)
        row = result.row('one')
        self.assertEqual((row['false_positives'], row['seconds']), (3, 60))
        self.assertEqual(row['badge'], 'Chưa thử')
        self.assertEqual(result.row('L')['false_positives'], 0)
        path = self.folder / 'kết quả.csv'
        result.export_csv(path, ['one'])
        with path.open(encoding='utf-8-sig', newline='') as stream:
            header, data = list(csv.reader(stream))
        self.assertEqual(len(data), len(header))
        self.assertIn('Số một', data)
        self.assertIn('Yên', str(data))
        self.assertIn('Đi lại', str(data))
        self.assertIn('test giả lập', data)

    def test_sample_roundtrip_does_not_import_badges(self):
        self.assertTrue(self.store.add_sample('L', FRAMES, PATH))
        self.assertFalse(self.store.add_sample('L', FRAMES, PATH))
        self.store.record('L', ['L'] * 10)
        path = self.folder / 'mẫu.json'
        self.store.export_json(path)
        new = Store(self.folder / 'new.json', CARDS)
        self.assertEqual(new.import_json(path), 1)
        self.assertEqual(new.import_json(path), 0)
        self.assertEqual(new.samples, self.store.samples)
        self.assertEqual(new.row('L')['source'], 'test giả lập')
        self.assertEqual(new.row('L')['badge'], 'Chưa thử')
        self.assertEqual(set(new.samples[0]), {'id', 'frames', 'path'})

    def test_bad_import_rejected_whole(self):
        self.store.add_sample('L', FRAMES, PATH)
        path = self.folder / 'samples.json'
        self.store.export_json(path)
        data = json.loads(path.read_text('utf8'))
        good = data['samples'][0]
        for invalid in (dict(id='missing'), dict(frames=[]), dict(frames=[[0, [], False]]),
                        dict(frames=[[0, [HAND[:20]], None]]), dict(frames=[[0, [HAND]*3, None]]),
                        dict(frames=[[0, [HAND], 'True']]), dict(frames=FRAMES[::-1]),
                        dict(path=[[0, 0], [float('nan'), 1]]), dict(image='dummy')):
            with self.subTest(invalid=invalid):
                data['samples'] = [good, dict(good, **invalid)]
                path.write_text(json.dumps(data), 'utf8')
                fresh = Store(self.folder / 'fresh.json', CARDS)
                with self.assertRaises(ValueError):
                    fresh.import_json(path)
                self.assertFalse(fresh.samples)
                self.assertFalse(fresh.path.exists())

    def test_atomic_failure_keeps_state_and_rejects_overwrite(self):
        self.store.save()
        before = self.file.read_bytes()
        with patch('gesture_kit.records_lab.os.replace', side_effect=OSError('full')):
            with self.assertRaises(OSError):
                self.store.record('one', ['one'] * 10)
        self.assertEqual(self.store.row('one')['badge'], 'Chưa thử')
        self.assertEqual(self.file.read_bytes(), before)
        self.assertEqual(list(self.folder.iterdir()), [self.file])
        with self.assertRaises(ValueError):
            self.store.export_json(self.file)
        with self.assertRaises(ValueError):
            self.store.export_csv(self.file)
