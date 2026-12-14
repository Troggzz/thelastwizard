import unittest
from test_phase1_hand import hand
from gesture_control import GestureController
from gesture_kit.camera import blink_state
from types import SimpleNamespace


class ConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.ctrl = GestureController()
        self.ctrl.set_context(True)
        self.t = 0
        for _ in range(7): self.frame('open', False, .64,.45)
        for a,b in [((.64,.45),(.75,.67)),((.75,.67),(.86,.45))]:
            for i in range(1,14):
                self.frame('open',False,*[x+(y-x)*i/13 for x,y in zip(a,b)])
        self.assertTrue(self.ctrl.pen.drawing)

    def frame(self, left, eyes, x=.86, y=.45):
        self.t += .05
        hands = [hand('one',x=x+.036,y=y+.30)]
        if left: hands.append(hand(left,x=.2))
        self.ctrl.feed_frame(hands,self.t,640,480,eyes_closed=eyes)

    def check_once(self):
        self.assertEqual([(e.gesture,e.action) for e in self.ctrl.poll()],[('drawing','GRAVITY')])
        self.assertFalse(self.ctrl.pen.drawing)

    def test_thumb_after_transition(self):
        points = self.ctrl.pen.points.copy()
        for pose in ['fist',None,'fist','thumb']:
            self.frame(pose,False,.7,.6)
        self.assertEqual(self.ctrl.pen.points,points)
        self.assertEqual(self.ctrl.poll(),[])
        for _ in range(20): self.frame('thumb',None)
        self.check_once()

    def test_blink_missing_face_and_long_close(self):
        for eyes in [True]*4+[None]+[True]*5+[False]: self.frame('open',eyes)
        self.assertFalse(self.ctrl.poll())
        for _ in range(20): self.frame('open',True)
        self.check_once()

    def test_fist_alone_never_confirms(self):
        for _ in range(12): self.frame('fist',False)
        self.assertFalse(self.ctrl.poll())
        self.assertTrue(self.ctrl.pen.drawing)

    def test_face_scores(self):
        def result(l,r):
            return SimpleNamespace(face_blendshapes=[[SimpleNamespace(category_name='eyeBlink'+s,score=v)
                for s,v in [('Left',l),('Right',r)]]])
        self.assertIsNone(blink_state(SimpleNamespace(face_blendshapes=[])))
        self.assertIsNone(blink_state(result(.92,.1)))
        self.assertIs(blink_state(result(.1,.1)),False)
        self.assertIs(blink_state(result(.9,.85)),True)

    def test_uncertain_right_pose_preserves_points(self):
        points = self.ctrl.pen.points.copy()
        right = hand('fist')
        right[12] = (.73,.22)  # Chỉ ngón giữa duỗi, vẫn đủ 21 mốc.
        for _ in range(9):
            self.t += .05
            self.ctrl.feed_frame([hand('open',x=.2),right],self.t,640,480)
        self.assertEqual(self.ctrl.pen.points,points)
        for _ in range(6): self.frame('thumb',False)
        self.check_once()
