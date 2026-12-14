import unittest
import gc
from types import SimpleNamespace
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import kit_path
import room
from gesture_kit.lab import CARDS, Reader, rehearsal
from gesture_kit.session_lab import Session, NEGATIVES, filtered
from gesture_kit.records_lab import Store


class SessionTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.file = Path(temp.name)/'lab.json'
        self.store = Store(self.file, list(CARDS.values()))

    def test_three_strokes_need_third_and_must_be_unique(self):
        groups = [tuple(p['id'] for p in c['steps']) for c in CARDS.values() if c['group']==7]
        self.assertEqual((len(set(groups)),sum(len(g)==3 for g in groups)),(43,12))
        r = Reader(CARDS['pair_O_star_triangle'],0)
        for i,(hands,eyes) in enumerate(rehearsal(CARDS['O'])):
            self.assertIsNone(r.update(hands,i*.05,eyes))
        for i,(hands,eyes) in enumerate(rehearsal(CARDS['star'])):
            self.assertIsNone(r.update(hands,5+i*.05,eyes))
        self.assertEqual(r.sequence.step,3)
        self.assertEqual(r.sequence.update(20)['message'],'Hết giờ bước 3/3')

    def test_every_lesson_ten_times_no_record_in_simulator(self):
        s = Session(self.store, True)
        for key,c in CARDS.items():
            s.select(key)
            s.start('trial',0)
            for attempt in range(10):
                start = s.begin
                for i,(h,e) in enumerate(rehearsal(c)):
                    s.update(h,start+i*.05,e)
                self.assertEqual(s.trial.answers,[key]*(attempt+1),key)
            self.assertEqual(s.task,'done')
        self.assertFalse(self.file.exists())
        with self.assertRaises(ValueError):
            s.start('sample',0)

    def test_controls_and_capture(self):
        s = Session(self.store,False)
        for kind in NEGATIVES:
            s.start(kind,0)
            for i in range(661):
                hands = CARDS['fist']['frames'][0] if i>80 and kind==NEGATIVES[1] else []
                s.update(hands,i*.05,None)
            self.assertEqual(s.task,'done')
        self.assertEqual([c['hits'] for c in self.store.controls],[[],['fist']])
        self.assertEqual(self.store.row('open')['seconds'],60)
        s.select('Z')
        s.start('sample',0)
        for i,(hands,eyes) in enumerate(rehearsal(CARDS['Z'])):
            s.update(hands,3+i*.05,eyes)
        s.finish_sample()
        saved = Store(self.file,list(CARDS.values()))
        self.assertTrue(saved.samples[0]['path'])
        self.assertEqual(len(saved.samples[0]['frames'][0][1][0]),21)
        self.assertEqual(filtered(saved,5,'Bắt tốt'),[])
        s.select('wave')
        s.start('sample',0)
        s.update(CARDS['open']['frames'][0],3,None)
        s.finish_sample()
        self.assertEqual(self.store.samples[-1]['id'],'wave')

    def test_tk_tabs_animation_filter_and_camera_disconnect(self):
        import tkinter as tk
        import numpy as np
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(str(exc))
        root.withdraw()
        args = SimpleNamespace(simulate=False, camera=0, model='unused')
        gui = room.Room(root,args,self.store)
        try:
            root.after_cancel(gui.pending)
            gui.pending = None
            gui.art.winfo_width = lambda: 320
            gui.art.winfo_height = lambda: 180
            for k,c in CARDS.items():
                gui.group(c['group'],k)
                self.assertEqual(gui.session.key,k)
                gui.draw(None,[])
                self.assertTrue(gui.art.find_all())
                self.assertTrue(gui.error['text'])
            gui.group(5,'0')
            self.assertNotIn('O',gui.keys)
            gui.enable()
            self.assertIn('0',self.store.disabled)
            win,table,group,badge = gui.summary()
            self.assertEqual(len(table.get_children()),158)
            group.current(6)
            group.event_generate('<<ComboboxSelected>>')
            self.assertEqual(len(table.get_children()),23)
            badge.current(2)
            badge.event_generate('<<ComboboxSelected>>')
            self.assertEqual(len(table.get_children()),0)
            win.destroy()
            def blank(*args,**kwargs):
                yield 0,np.zeros((480,640,3),dtype='uint8'),[],1.
                yield 0,None,[],2.
            with patch('gesture_kit.camera.Camera.frames',blank):
                gui.camera_toggle()
                rgb,hands,now,eyes = gui.frame()
                gui.draw(rgb,hands)
                self.assertTrue(gui.ready)
                gui.group(1)
                gui.start('trial')
                gui.frame()
                self.assertFalse(gui.ready)
                self.assertFalse(self.store.trials)
        finally:
            gui.close()
            del gui,root
            gc.collect()

    def test_eyes_and_fist_do_not_cut_the_path(self):
        from gesture_kit.hands_lab import hand
        r = Reader(CARDS['L'],0)
        frames = list(rehearsal(CARDS['L']))[:-12]
        right = frames[-1][0][1]
        for i,(hands,eyes) in enumerate(frames):
            self.assertIsNone(r.update(hands,i*.05,eyes))
        old = list(r.pen.points)
        for j in range(9):
            self.assertIsNone(r.update([hand('fist',.22),right],(i+j+1)*.05,False))
        self.assertEqual(r.pen.points,old)
        hits = [r.update([hand('open',.22),right],(i+10+n)*.05,True) for n in range(17)]
        self.assertEqual([h for h in hits if h],['L'])

    def test_release_latch_and_missed_trial(self):
        s = Session(self.store,False)
        s.start('trial',0)
        for i in range(280):
            s.update(CARDS['open']['frames'][0],i*.05,None)
        self.assertEqual(s.trial.answers,['open',None])
        s.start('free',14)
        self.assertFalse(self.file.exists())

    def test_ten_turns_and_cancelled_capture(self):
        s = Session(self.store,False)
        s.select('wave')
        s.start('trial',0)
        for key in ['wave']*8+['swipe_up','turn']:
            begin=s.begin
            for i,(hands,eyes) in enumerate(rehearsal(CARDS[key])):
                s.update(hands,begin+i*.05,eyes)
        saved = Store(self.file,list(CARDS.values()))
        self.assertEqual(filtered(saved,2,'Bắt tốt'),['wave'])
        self.assertEqual(saved.row('wave')['wrong'],2)
        s.start('sample',0)
        s.update(CARDS['open']['frames'][0],3,None)
        s.update([],11,None)
        self.assertEqual(s.task,'review')
        s.start('free',12)
        self.assertEqual(self.store.samples,[])

    def test_reusable_events_and_filter(self):
        from gesture_kit.lab import Events
        for key in CARDS:
            c = CARDS[key]
            engine = Events(key, enabled=[key])
            found = [e for i,(hands,eyes) in enumerate(rehearsal(c))
                     for e in engine.update(hands, i*.05, eyes)]
            self.assertEqual([e.name for e in found],[key],key)
            self.assertTrue(0<found[0].confidence<=1)
            self.assertIn(found[0].hand, ('left','right','both'))
            self.assertGreater(found[0].timestamp,0)
            engine.set_enabled([])
            self.assertFalse(any(engine.update(h,i*.05,e) for i,(h,e) in enumerate(rehearsal(c))))
