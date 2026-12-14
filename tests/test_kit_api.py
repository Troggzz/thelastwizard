import unittest
import kit_path
from gesture_kit import Engine, Hold, Rule
from test_phase1_hand import hand


class ApiTests(unittest.TestCase):
    def test_hold_rearms_only_after_release(self):
        e = Engine(holds={'one': Hold(.15)})
        poses = ['one']*22 + [None]*5 + ['one']*15
        hits = [v for i,p in enumerate(poses) for v in e.update([hand(p)] if p else [], i*.05) if v.kind=='hold']
        self.assertEqual([(v.name,v.hand) for v in hits],[('one','right')]*2)

    def test_disabled_motion_cannot_lock_next_action(self):
        e = Engine({'close':Rule('open','fist'),'release':Rule('fist','open')}, enabled={'release'})
        poses = ['open']*8+['fist']*8+['open']*8
        self.assertEqual([v.name for i,p in enumerate(poses) for v in e.update([hand(p)],i*.05)],['release'])
        e.set_enabled([])
        self.assertFalse(e.motion.locked)
        self.assertEqual(e.update([hand('thumb')],2),[])

    def test_combo_timeout_and_reset(self):
        e = Engine(combos={'turn':['O','V']},enabled={'turn'})
        e.emit('O','drawing','both',0,.92)
        self.assertFalse(e.emit('V','drawing','both',2,.8))
        e.emit('O','drawing','both',3,.95)
        e.emit('one','pose','right',3.1,.7)
        hit, = e.emit('V','drawing','both',3.4,.88)
        self.assertEqual((hit.name,hit.confidence,hit.timestamp),('turn',.88,3.4))
        e.reset()
        self.assertFalse(e.emit('V','drawing','both',4,.9))

    def test_pair_only_does_not_start_pen(self):
        kit = Engine(pairs={'ready':('open','one')},enabled=['ready'])
        events = [e.name for i in range(9) for e in kit.update([hand('open',x=.2),hand('one')],i*.05)]
        self.assertEqual(events,['ready'])
        self.assertFalse(kit.pen.busy)

    def test_custom_polygon_overrides_negative_template(self):
        from gesture_kit.strokes import recognize, resample
        square = [(0,0),(1,0),(1,1),(0,1),(0,0)]
        kit = Engine(strokes={'square':square})
        self.assertEqual(recognize(resample(square),kit.pen.templates),'square')
