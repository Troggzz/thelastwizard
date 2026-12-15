import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame as pg
import control_view as ui


def rows():
    return [dict(id=str(i), group='Di chuyển' if i<8 else 'Tương tác',
                 label='Di chuyển sang trái' if i==0 else f'Thao tác {i}',
                 key='A' if i!=1 else '', hand='Nắm bàn tay',
                 selected='fist', options=[('one','Ngón trỏ'), ('fist','Nắm bàn tay')] if i!=1 else [],
                 hint='Giữ tay ở giữa để đứng yên.') for i in range(10)]


class ControlTable(unittest.TestCase):
    def setUp(self):
        self.view, self.rows = ui.ControlView(), rows()

    def test_capture_and_cancel(self):
        v,r = self.view,self.rows
        v.click((180,76),r)
        self.assertTrue(v.capture)
        v.wheel(1,r)
        self.assertIsNone(v.gesture('menu_confirm',r))
        self.assertEqual(v.key(pg.K_RIGHT,r),('key','0',pg.K_RIGHT))
        v.key(pg.K_RETURN,r)
        self.assertIsNone(v.key(pg.K_ESCAPE,r))
        self.assertFalse(v.capture)
        self.assertEqual(v.key(pg.K_ESCAPE,r),('close',))

    def test_mouse_pages_and_hand_picker(self):
        v,r = self.view,self.rows
        v.click(ui.NEXT.center,r)
        v.click((389,77),r)
        v.click(ui.MORE.center,r)
        self.assertEqual(v.click(ui.APPLY.center,r),('hand','7','one'))
        v.click(ui._tab(1,2).center,r)
        v.click((180,76),r)
        self.assertEqual(v.key(pg.K_j,r),('key','8',pg.K_j))

    def test_gestures_change_groups_pick_and_exit(self):
        def hand(action):
            return self.view.gesture('menu_'+action,self.rows)
        for action in ('left','right','confirm','select','confirm','left'):
            self.assertIsNone(hand(action))
        self.assertEqual(hand('confirm'),('hand','8','one'))
        hand('confirm')
        self.assertIsNone(hand('back'))
        self.assertEqual(hand('back'),('close',))

    def test_read_only_and_reset_confirmation(self):
        v,r = self.view,self.rows
        v.wheel(-1,r)
        v.key(pg.K_RETURN,r)
        self.assertFalse(v.capture)
        v.key(pg.K_RIGHT,r)
        v.key(pg.K_RETURN,r)
        self.assertEqual(v.mode,'browse')
        self.assertIsNone(v.click(ui.RESET.center,r))
        self.assertIsNone(v.click(ui.RESET.center,r))
        self.assertIsNone(v.key(pg.K_F5,r))
        self.assertEqual(v.key(pg.K_RETURN,r),('reset',))

    def test_gesture_overlay_is_clear(self):
        import main as m
        # No Game construction or persistence. Use the game's native text queue.
        game = object.__new__(m.Game)
        game.gesture = SimpleNamespace(enabled=True)
        with patch.object(m,'TEXT_QUEUE',[]):
            self.view.message = 'Đã lưu thay đổi'
            self.view.draw(game,self.rows,pg.Surface((480,270)))
            self.assertIn(self.view.message,[r[0] for r in m.TEXT_QUEUE])
            for value,x,y,_,height,center,_ in m.TEXT_QUEUE:
                w,h = ui._font(height).size(value)
                left = x-w/8 if center else x
                self.assertGreaterEqual(left,0,msg=value)
                self.assertLessEqual(left+w/4,480,msg=value)
                self.assertLessEqual(y+h/(8 if center else 4),248,msg=value)
