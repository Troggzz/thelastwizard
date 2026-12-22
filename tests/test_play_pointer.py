import unittest

from tools.play_pointer import DT, Replay, hand
from test_gesture_handoff import make_hand


class ReplayCombatTests(unittest.TestCase):
    def test_ok_hold_uses_energy_potion_once_and_requires_release(self):
        replay = Replay()
        replay.set_context(True)

        for frame in range(12):
            replay.feed_frame([make_hand('ok')], frame * DT, 640, 480)
        events = replay.poll()
        self.assertEqual([(event.action, event.gesture) for event in events],
                         [('potion_mp', 'ok')])

        for frame in range(12, 20):
            replay.feed_frame([make_hand('ok')], frame * DT, 640, 480)
        self.assertEqual(replay.poll(), [])

        for frame in range(20, 27):
            replay.combat('rest', 'rest', frame * DT)
        for frame in range(27, 39):
            replay.feed_frame([make_hand('ok')], frame * DT, 640, 480)
        events = replay.poll()
        self.assertEqual([(event.action, event.gesture) for event in events],
                         [('potion_mp', 'ok')])

    def test_drawings(self):
        for spell in ('SWORDS', 'GRAVITY', 'METEOR'):
            with self.subTest(spell=spell):
                replay = Replay()
                replay.set_context(True)
                for frame, samples in enumerate(replay.draw(spell)):
                    replay.feed_frame(samples, frame*DT, 640, 480)
                self.assertEqual([e.action for e in replay.poll()], [spell])

    def test_training_pairs_do_not_fire_in_combat(self):
        # Cấu hình v3 chỉ giữ tổ hợp hai tay trong Phòng tập; ngoài trận không bắn pair.
        for spell in ('hp', 'attack'):
            with self.subTest(spell=spell):
                replay = Replay()
                replay.set_context(True)
                for frame in range(12):
                    replay.combat('rest', spell, frame * DT)
                self.assertNotIn('pair', [e.gesture for e in replay.poll()])

    def test_jump_dash(self):
        replay = Replay()
        replay.set_context(True)
        for frame, direction in enumerate(['rest']*5 + ['jump']*4 + ['dash']*8):
            replay.combat(direction, 'rest', frame * DT)
        self.assertEqual([e.action for e in replay.poll()], ['jump', 'dash_right'])


if __name__ == '__main__':
    unittest.main()
