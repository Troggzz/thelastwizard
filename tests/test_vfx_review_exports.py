import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tools')]

from PIL import Image, ImageDraw
import fire_review as review
import school_review


def make_frames(count, color):
    result = []
    for index in range(count):
        frame = Image.new('RGB', review.SIZE, color)
        pen = ImageDraw.Draw(frame)
        x = 8 + index * 9
        pen.rectangle((x, 45, x + 22, 130), fill=(255, 232, 117))
        pen.ellipse((x + 3, 60, x + 19, 76), fill=(255, 255, 255))
        result.append(frame.tobytes())
    return result


class VfxReviewExports(unittest.TestCase):
    def test_sample_indices_are_eight_ordered_unique_frames_with_hits(self):
        indices = review.sample_frame_indices(36, [4, 10, 17, 23])
        self.assertEqual(len(indices), 8)
        self.assertEqual(indices, tuple(sorted(set(indices))))
        self.assertEqual(indices[0], 0)
        self.assertEqual(indices[-1], 35)
        for hit in (4, 10, 17, 23):
            self.assertIn(hit, indices)
        many_hits = review.sample_frame_indices(60, range(4, 44, 4))
        self.assertEqual(len(many_hits), 8)
        self.assertTrue(all(0 <= index < 60 for index in many_hits))
        with self.assertRaises(ValueError):
            review.sample_frame_indices(7, [2])

    def test_export_writes_eight_timed_comparisons_and_full_animation_gif(self):
        with tempfile.TemporaryDirectory(prefix='vfx-review-') as folder:
            out = Path(folder) / 'after'
            out.mkdir()
            frames = make_frames(24, (32, 24, 50))
            old = make_frames(24, (42, 35, 70))
            with patch.object(review, 'OUT', out):
                review.export('FIRE_01', frames, old, [3, 8, 15])
            strip_path = out / 'FIRE_01.png'
            gif_path = out / 'FIRE_01.gif'
            with Image.open(strip_path) as strip:
                self.assertEqual(strip.size, (8 * (review.SIZE[0] + 3),
                                              2 * review.SIZE[1] + 82))
            with Image.open(gif_path) as gif:
                self.assertEqual(gif.n_frames, len(frames))
                self.assertEqual(gif.info['duration'], 30)

    def test_board_shows_all_eight_samples_without_writing_to_baseline(self):
        with tempfile.TemporaryDirectory(prefix='vfx-review-board-') as folder:
            root = Path(folder)
            out, cache = root / 'after', root / 'baseline'
            out.mkdir()
            frames = make_frames(24, (32, 24, 50))
            old = make_frames(24, (42, 35, 70))
            saved = (review.KEYS, review.TITLE, review.OUT, review.CACHE)
            try:
                review.KEYS = ['FIRE_01']
                review.TITLE = 'HỎA'
                review.OUT, review.CACHE = out, cache
                review.export('FIRE_01', frames, old, [3, 8, 15])
                review.board()
                with Image.open(out / 'TONG_HOP.png') as board:
                    self.assertEqual(board.size, (4 * 356, 52 + 128))
                with Image.open(out / 'TONG_HOP_thumb.png') as thumb:
                    self.assertLessEqual(thumb.width, 1200)
                    self.assertLessEqual(thumb.height, 1500)
                self.assertFalse(cache.exists())
            finally:
                review.KEYS, review.TITLE, review.OUT, review.CACHE = saved

    def test_all_eight_schools_share_one_after_review_pass(self):
        self.assertEqual(school_review.ALL_SCHOOLS,
                         ('FIRE', 'ICE', 'STORM', 'WATER', 'WIND',
                          'EARTH', 'LIGHT', 'DARK'))
        calls, boards = [], []
        saved = (review.KEYS, review.TITLE, review.OUT, review.CACHE)

        def fake_select(school):
            review.KEYS = [f'{school}_01']
            review.TITLE = school
            review.OUT = Path('temp-after') / school
            review.CACHE = Path('temp-baseline') / school

        try:
            with patch.object(review, 'run',
                              side_effect=lambda mode, keys: calls.append((mode, tuple(keys)))), \
                 patch.object(review, 'board', side_effect=lambda: boards.append(review.OUT)), \
                 patch.object(school_review, 'select', side_effect=fake_select):
                school_review.run_all('after')
            self.assertEqual(len(calls), 8)
            self.assertTrue(all(mode == 'after' for mode, _ in calls))
            self.assertEqual(calls[0][1], school_review.FIRE_KEYS)
            self.assertEqual(tuple(keys[0].split('_')[0] for _, keys in calls[1:]),
                             school_review.ALL_SCHOOLS[1:])
            self.assertEqual(len(boards), 8)
        finally:
            review.KEYS, review.TITLE, review.OUT, review.CACHE = saved

    def test_report_names_the_update_and_render_measurement(self):
        summary = review.summarize_update_render([.01, .02, .03], (960, 540))
        self.assertEqual(summary['update_render_fps'], 50.)
        self.assertEqual(summary['update_render_p95_ms'], 30.)
        self.assertIn('Game.update', summary['measurement'])
        self.assertIn('Game.render', summary['measurement'])
        self.assertNotIn('fps', summary)

    def test_gameplay_trace_comparison_is_exact(self):
        review.require_same_trace('{"hp":1}', '{"hp":1}', 'LIGHT_01')
        with self.assertRaisesRegex(AssertionError, 'LIGHT_01'):
            review.require_same_trace('{"hp":1}', '{"hp":2}', 'LIGHT_01')


if __name__ == '__main__':
    unittest.main()
