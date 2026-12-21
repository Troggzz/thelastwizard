"""Synthetic clock-controlled tests with no camera, UI, or game imports."""

import unittest

from v41_solo_hand import SoloHand


def hand(pose, dx=0., dy=0., aspect=1., mirror=False):
    """Build poses in pixel-aspect geometry, then encode normalized screen x/y."""
    p = [(0.50, 0.65)] * 21
    p[2], p[3], p[4] = (0.45, 0.62), (0.43, 0.59), (0.46, 0.58)
    for i in range(4):
        x = .45 + .04 * i
        j = 5 + i * 4
        p[j:j + 4] = [(x, .53), (x, .48), (x, .53), (x, .57)]
    count = pose if isinstance(pose, int) else {"pinch": 0, "ok": 4, "thumb": 0}[pose]
    for i in range(min(count, 4)):
        j = 5 + i * 4
        x = p[j][0]
        p[j + 2], p[j + 3] = (x, .43), (x, .38)
    if pose in (5, "thumb"):
        p[4] = (.33, .54)
    if pose in ("pinch", "ok"):
        p[8], p[4] = (.445, .505), (.447, .505)
    return [((1 - x if mirror else x) / aspect + dx / aspect, y + dy) for x, y in p]


class SoloHandTests(unittest.TestCase):
    def setUp(self):
        self.reader = SoloHand()
        self.now = 0.

    def step(self, pose, dt=.04, aspect=1., **kwargs):
        self.now += dt
        points = None if pose is None else hand(pose, aspect=aspect, **kwargs)
        return self.reader.update(points, self.now, aspect)

    def hold(self, pose, frames, **kwargs):
        return [self.step(pose, **kwargs) for _ in range(frames)]

    def spell(self, **kwargs):
        frames = self.hold("pinch", 15, **kwargs)
        self.assertEqual([r["mode"] for r in frames[:-1]], ["move"] * 14)
        self.assertEqual(frames[-1]["mode"], "spell")
        self.assertTrue(all(r["fingers"] is None and r["stroke"] is None for r in frames))
        self.hold(0, 6, **kwargs)

    def test_stick_filters_jitter_and_sustains_both_directions(self):
        for aspect in (1., 16 / 9):
            for side in (-1, 1):
                with self.subTest(aspect=aspect, side=side):
                    self.reader.reset()
                    self.assertEqual(self.step(0, aspect=aspect)["move"], 0)
                    self.assertEqual(self.step(0, aspect=aspect, dx=.15 * side)["move"], 0)
                    frames = self.hold(0, 8, aspect=aspect, dx=.15 * side)
                    self.assertEqual([r["move"] for r in frames[-4:]], [side] * 4)
                    # Hysteresis: a sustained displacement within the band keeps direction.
                    self.assertEqual(self.hold(0, 10, aspect=aspect, dx=.06 * side)[-1]["move"], side)
                    self.assertEqual(self.hold(0, 6, aspect=aspect, dx=.02 * side)[-1]["move"], 0)

    def test_jump_is_upward_and_rearms_near_neutral(self):
        self.step(0)
        self.assertFalse(any(r["jump"] for r in self.hold(0, 8, dy=.16)))
        self.assertEqual(sum(r["jump"] for r in self.hold(0, 12, dy=-.19, dx=.14)), 1)
        self.assertFalse(any(r["jump"] for r in self.hold(0, 8, dy=-.06)))
        self.hold(0, 8)
        self.assertEqual(sum(r["jump"] for r in self.hold(0, 10, dy=-.19)), 1)

    def test_loss_invalid_input_and_frame_gap_reanchor_immediately(self):
        self.step(0)
        self.assertEqual(self.hold(0, 8, dx=.16)[-1]["move"], 1)
        for bad, aspect in [(None, 1.), ([(0., 0.)] * 21, 1.),
                            ([(float("nan"), 0.)] * 21, 1.), (hand(0), 0.)]:
            with self.subTest(bad=bad, aspect=aspect):
                out = self.reader.update(bad, self.now + .01, aspect)
                self.assertEqual((out["move"], out["jump"], out["points"]), (0, False, ()))
                self.assertEqual(self.step(0, dx=-.16, dy=-.2)["move"], 0)
        self.hold(0, 8, dx=.18)
        out = self.step(0, dt=.26, dx=.26, dy=-.2)
        self.assertEqual((out["move"], out["jump"]), (0, False))
        self.assertEqual(self.step(0, aspect=2., dx=.20)["move"], 0)

    def test_pinch_requires_deliberate_hold_and_release_even_after_loss(self):
        self.assertTrue(all(r["mode"] == "move" for r in self.hold("pinch", 12)))
        self.step(0)
        self.assertTrue(all(r["mode"] == "move" for r in self.hold("ok", 18)))
        frames = self.hold("pinch", 30)
        self.assertEqual(frames[-1]["mode"], "spell")
        self.assertEqual(self.step(None)["mode"], "spell")
        self.assertEqual(self.hold("pinch", 20)[-1]["mode"], "spell")
        # A one-frame release is noise; it must not unlock the held pinch.
        self.step(5)
        self.assertEqual(self.hold("pinch", 20)[-1]["mode"], "spell")
        release = self.hold(5, 5)
        self.assertTrue(all(r["fingers"] is None for r in release))
        self.assertEqual([r["fingers"] for r in self.hold(5, 8)].count(5), 1)
        switched = self.hold("pinch", 16)[-1]
        self.assertEqual((switched["mode"], switched["move"], switched["stroke"]), ("move", 0, None))
        self.assertEqual(self.hold(0, 7, dx=.20)[-1]["move"], 0)

    def test_counts_one_to_five_emit_once_and_filter_short_noise(self):
        self.spell(mirror=True, aspect=16 / 9)
        opts = dict(mirror=True, aspect=16 / 9)
        for n in range(1, 6):
            with self.subTest(n=n):
                before = 10 if n == 1 else 4
                self.assertTrue(all(r["fingers"] is None for r in self.hold(n, before, **opts)))
                self.assertEqual([r["fingers"] for r in self.hold(n, 8, **opts)].count(n), 1)
                self.assertIsNone(self.step(0, **opts)["fingers"])
                self.assertIsNone(self.step(4 if n != 4 else 2, **opts)["fingers"])
                self.assertTrue(all(r["fingers"] is None for r in self.hold(n, 14, **opts)))
        self.hold(0, 5, **opts)
        self.assertEqual([r["fingers"] for r in self.hold("thumb", 14, **opts)].count(1), 1)
        self.assertTrue(all(r["points"] == () for r in self.hold("thumb", 5, dx=.20, **opts)))

    def test_one_finger_motion_preempts_basic_and_fist_closes_once(self):
        opts = dict(aspect=16 / 9)
        self.spell(**opts)
        origin = self.step(1, **opts)
        self.assertEqual(origin["points"], ())
        started = self.step(1, dx=.04, **opts)
        self.assertEqual(len(started["points"]), 2)
        self.assertAlmostEqual(started["points"][1][0] - started["points"][0][0], .04 / opts["aspect"])
        self.assertIsNone(self.step(0, **opts)["stroke"])
        self.assertIsNone(self.step(2, **opts)["fingers"])
        preview = self.step(1, dx=.07, dy=-.04, **opts)
        self.assertEqual(len(preview["points"]), 3)
        self.assertTrue(all(r["fingers"] is None for r in self.hold(1, 14, dx=.10, **opts)))
        closed = self.hold(0, 8, **opts)
        strokes = [r["stroke"] for r in closed if r["stroke"] is not None]
        self.assertEqual(len(strokes), 1)
        self.assertEqual(len(strokes[0]), 4)
        self.assertAlmostEqual(strokes[0][1][0] - strokes[0][0][0], .04)
        self.assertEqual(closed[-1]["points"], ())
        self.assertEqual([r["fingers"] for r in self.hold(1, 15, **opts)].count(1), 1)

    def test_drawing_and_count_cancel_on_loss_or_mode_switch(self):
        self.spell()
        self.step(1)
        self.assertTrue(self.step(1, dx=.05)["points"])
        self.assertEqual(self.step(None)["points"], ())
        self.assertTrue(all(r["fingers"] is None for r in self.hold(1, 15, dx=.05)))
        self.assertTrue(all(r["stroke"] is None for r in self.hold(0, 6)))
        self.hold(3, 4)
        self.step(None)
        self.assertTrue(all(r["fingers"] is None for r in self.hold(3, 4)))
        self.assertEqual([r["fingers"] for r in self.hold(3, 8)].count(3), 1)
        self.step(None)
        self.assertTrue(all(r["fingers"] is None for r in self.hold(3, 12)))
        self.step(1)
        self.step(1, dx=.05)
        pinch = self.hold("pinch", 16)
        self.assertEqual(pinch[-1]["mode"], "move")
        self.assertTrue(all(r["stroke"] is None and r["fingers"] is None for r in pinch))

    def test_reset_clears_mode_and_pinch_latch(self):
        self.assertEqual(self.hold("pinch", 16)[-1]["mode"], "spell")
        self.reader.reset()
        out = self.step(5)
        self.assertEqual((out["mode"], out["move"], out["fingers"], out["stroke"]), ("move", 0, None, None))
        self.spell()


if __name__ == "__main__":
    unittest.main()
