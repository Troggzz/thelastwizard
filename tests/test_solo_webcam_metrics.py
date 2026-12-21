import csv
from pathlib import Path
import tempfile
import unittest

from tools.measure_solo_webcam import groups, write_report


class WebcamMetricsTests(unittest.TestCase):
    def test_separate_idle_and_stroke_frames(self):
        stroke = [(1_000_000_000, .25, "fire")]
        frames = [
            (300_000_000, "spell", False, 3., 16.),
            (400_000_000, "move", False, 3., 99.),
            (700_000_000, "spell", True, 3., 98.),
            (980_000_000, "spell", True, 4., 17.),
            (1_080_000_000, "spell", False, 5., 19.),
            (1_600_000_000, "spell", False, 3., 16.),
        ]
        self.assertEqual(groups(frames, stroke), ([17., 19.], [16., 16.]))
        self.assertEqual(groups(frames, []), ([], []))
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            lines = write_report(out, frames, stroke, [(400_000_000, "jump")], 0)
            self.assertIn("p95=19.00 ms", lines[5])
            self.assertEqual({path.name for path in out.iterdir()},
                             {"summary.txt", "strokes.csv", "frames.csv", "actions.csv"})
            with (out / "strokes.csv").open(encoding="utf-8") as file:
                self.assertEqual(list(csv.DictReader(file))[0]["label"], "fire")
