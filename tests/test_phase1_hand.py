import os, unittest, tempfile
from pathlib import Path
from unittest.mock import patch
os.environ['SDL_VIDEODRIVER'] = os.environ['SDL_AUDIODRIVER'] = 'dummy'
import main
from gesture_control import GestureController


def hand(pose, x=.73, y=.55, size=.15):
    pts = [(0, 0)] * 21
    pts[2], pts[3], pts[4] = (-.3,-.35), (-.4,-.5), (-.4,-.55)
    if pose == 'thumb': pts[4] = (-.45,-1.7)
    if pose in ('open','gun'): pts[4] = (-1.3,-.8)
    for i, base in enumerate((5,9,13,17)):
        dx = (i-1)*.32
        pts[base], pts[base+1] = (dx,-1), (dx,-1.25)
        pts[base+3] = (dx,-2 if pose=='open' or (pose in ('gun','one') and i==0) else -.6)
    return [(x+dx*size*.75,y+dy*size) for dx,dy in pts]


class PhaseOne(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        save = patch.object(main,'SAVE_PATH',Path(tmp.name)/'save.json')
        save.start()
        self.addCleanup(save.stop)
        self.c = GestureController()
        self.c.set_context(True)
        self.t = 0

    def feed(self, *hands, count=7):
        for _ in range(count):
            self.t += .05
            self.c.feed_frame(hands, self.t, 640, 480)

    def test_actual_effects(self):
        for practice in (False, True):
            g = main.Game()
            if practice:
                g.handle_key(main.pygame.K_p)
                g.handle_key(main.pygame.K_TAB)
            else:
                g.start_new_game()
                g.character_intro = 0
                g.school = 'ICE'
            for first, second, expected in [('open',hand('fist'),'GRAVITY'),('fist',hand('open'),'E'),
                    ('gun',hand('gun',y=.38),'STORM_SPEAR'),('open',hand('open',size=.20),'WIND_02'),
                    ('open',hand('open',x=.68),'SWORDS'),('thumb',hand('thumb'),'RESTORE')]:
                with self.subTest(practice=practice, spell=expected):
                    g.player.hp, g.player.mp = 10, 100
                    self.feed()
                    self.feed(hand(first))
                    if expected=='SWORDS': self.feed(hand('open',x=.87),count=3)
                    self.feed(second,count=15)
                    events = self.c.poll()
                    self.assertEqual(len(events),1)
                    g.apply_gesture(events[0])
                    self.assertEqual(g.last_cast_key,expected)
                    if expected=='RESTORE': self.assertGreater(g.player.hp,10)
                    elif expected=='E': self.assertEqual(g.projectiles[-1].effect,'fire')
                    elif expected=='STORM_SPEAR': self.assertTrue(g.lightning_arcs)
                    else: self.assertEqual(g.spell_sequences[-1]['key'],expected)
                    g.render()
                    if not practice:
                        mp = g.player.mp
                        g.apply_gesture(events[0])
                        self.assertEqual(g.player.mp,mp)
                        self.assertIn('hồi',g.hand_result[2])

    def test_priority(self):
        self.feed(hand('fist',x=.22),hand('open'))
        self.feed(hand('fist',x=.34),hand('fist'))
        self.assertGreater(self.c.snapshot()['navigation']['move'],0)
        self.assertFalse(self.c.poll())
        self.feed(hand('open',x=.21),hand('one'))
        self.assertEqual(self.c.snapshot()['mode'],'Vẽ')
        self.feed(hand('fist',x=.21),hand('one'),count=1)
        self.assertFalse(self.c.poll())
        self.feed(hand('gun'),count=25)
        self.assertFalse(self.c.poll())
        self.c.set_context(False,menu='pause')
        self.feed(hand('thumb'),count=16)
        self.assertEqual(self.c.snapshot()['mode'],'Menu')
        self.assertFalse(self.c.poll())
