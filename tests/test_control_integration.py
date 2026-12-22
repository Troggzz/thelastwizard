"""Exercise the settings UI and input path with temporary preferences and synthetic hands."""
import json
import os
from collections import defaultdict
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import pygame as pg
import main
from control_bindings import Controls, HAND
from tools.play_pointer import Replay, hand, MENU


class ControlIntegration(unittest.TestCase):
    def test_interact_key_confirms_live_stroke_without_opening_the_npc_shop(self):
        game = main.Game(two_hands=True)
        game.state, game.character_intro = 'play', 0
        ctl = game.gesture
        game.campaign.after_boss(0, game.world_w)
        game.player.x = game.campaign.npc_x
        ctl.set_context(True)
        from test_bundle_replay import DATA, hand as sample
        tick = 0
        for i, (x, y) in enumerate(DATA['paths']['O']):
            mark = sample('one', dx=.165*(x-.5), dy=.22*(y-.5))
            for _ in range(12 if i == 0 else 1):
                tick += 1
                ctl.feed_frame([mark], tick/20, 640, 480, handedness=('Right',))
        self.assertTrue(ctl.pen.drawing)
        with patch('gesture_control.time.monotonic', return_value=tick/20):
            game.handle_key(pg.K_f)
        self.assertEqual([(event.action, event.token) for event in ctl.poll()], [('Q', 'draw.O')])
        self.assertFalse(ctl.pen.drawing)
        self.assertFalse(game.campaign.shop_open)
        game.handle_key(pg.K_f)
        self.assertTrue(game.campaign.shop_open)

    def test_drawings_come_before_poses_and_camera_assignments_are_saved(self):
        game = main.Game(two_hands=True)
        game.open_controls()
        rows = game.control_rows
        self.assertEqual(rows[0]['group'], 'Nét vẽ')
        self.assertIn('camera/O', [r['id'] for r in rows if r['group'] == 'Nét vẽ'])
        self.assertIn(('', 'Tắt'), next(r for r in rows if r['id'] == 'camera/rock')['options'])
        game.control_result(('hand', 'camera/rock', 'E'))
        fresh = main.Game(two_hands=True)
        self.assertEqual(fresh.controls.camera_shortcuts['rock'], 'E')

    def test_draw_guide_follows_symbol_after_swapping_spell_slots(self):
        game = main.Game(two_hands=True)
        row = next(r for r in game.controls.rows(game) if r['id'] == 'spell/GRAVITY')
        self.assertEqual(row['selected'], 'draw.V')
        self.assertIn('đáy', row['hint'])
        game.controls.change(row, 'hand', 'draw.Z')
        row = next(r for r in game.controls.rows(game) if r['id'] == 'spell/GRAVITY')
        self.assertEqual(row['selected'], 'draw.Z')
        self.assertIn('chéo', row['hint'])

    def test_camera_arm_delay_is_selectable_saved_and_used_by_game(self):
        game = main.Game(two_hands=True)
        row = next(r for r in game.controls.rows(game) if r['id'] == 'setting/camera_arm_delay')
        self.assertEqual(row['selected'], .5)
        self.assertEqual([value for value, _ in row['options']], [.5, 1.])
        game.open_controls()
        game.control_result(('hand', row['id'], 1.))
        fresh = main.Game(two_hands=True)
        self.assertEqual(fresh.controls.camera_arm_delay, 1.)
        pen = fresh.gesture.pen
        for t in (0., .5, .99):
            pen.update((.4, .3), True, 'one', t, right_only=True, camera_aspect=4/3)
            self.assertFalse(pen.drawing)
        pen.update((.4, .3), True, 'one', 1., right_only=True, camera_aspect=4/3)
        self.assertTrue(pen.drawing)

    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(main, 'SAVE_PATH', root/'save.json'))
        self.path = root/'settings.json'
        self.g = main.Game()
        self.camera = self.g.gesture = Replay()
        self.g.sync_controls()
        self.g.update(.01)
        self.time = 0

    def feed(self, pose, n, x=.25, y=.55):
        for _ in range(n):
            self.time += .05
            self.camera.feed_frame([hand(pose,x,y)] if pose else [],self.time,640,480)
            self.g.update(.05)

    def clip(self, name):
        for n,x,y,pose in MENU['clips'][name]:
            self.feed(pose,n,x,y)

    def play(self):
        g = self.g
        g.start_new_game()
        g.character_intro = 0.
        g.finish_pages()
        g.choose_element('confirm')
        g.update(.01)

    def test_click_swap_key_and_hand_survive_reload_preserving_other_preferences(self):
        g = self.g
        self.path.write_text('{"volume":0.6}')
        g.handle_mouse_click(main.CONTROLS_BUTTON.center)
        g.handle_mouse_click((201,75))
        g.handle_key(pg.K_e)
        g.handle_mouse_click((290,75))
        g.handle_key(pg.K_RIGHT)
        g.handle_key(pg.K_RETURN)
        g.handle_key(pg.K_ESCAPE)
        self.assertIsNone(g.control_view)
        self.assertEqual(json.loads(self.path.read_text())['volume'],.6)
        self.assertFalse(main.SAVE_PATH.exists())
        fresh = main.Game()
        self.assertEqual(fresh.controls.label('q'),'E')
        self.assertEqual(fresh.controls.label('e'),'Q')
        self.assertEqual(fresh.controls.events['hold.three'],'Q')
        self.assertEqual(fresh.controls.events['hold.one'],'E')
        fresh.handle_key(pg.K_p)
        with patch.object(fresh,'cast_spell') as cast:
            fresh.handle_key(pg.K_e)
            cast.assert_called_once_with('Q')
        fresh.handle_key(pg.K_F6)
        fresh.handle_key(pg.K_F5)
        fresh.handle_key(pg.K_RETURN)
        self.assertEqual(main.Game().controls.export(),Controls().export())

    def test_hand_only_settings_and_reassigned_spell(self):
        g = self.g
        self.feed('two',15,.45)
        self.assertEqual(g.menu_scene(),'controls')
        self.clip('confirm')
        self.assertEqual(g.control_view.mode,'picker')
        self.clip('right')
        self.clip('confirm')
        self.assertEqual(g.controls.events['hold.three'],'Q')
        self.clip('back')
        self.assertIsNone(g.control_view)
        self.play()
        with patch.object(g,'cast_spell') as cast:
            self.feed('three',10,.75)
            cast.assert_called_once_with('Q')

    def test_remapped_stick_and_shortcut_block_gameplay_while_browsing(self):
        g = self.g
        g.open_controls()
        g.control_result(('hand','left/fist','two'))
        g.control_result(('close',))
        self.play()
        self.feed('two',7)
        self.feed('two',8,.34)
        self.assertGreater(g.player.vx,0)
        self.feed('rock',15)
        self.assertEqual(g.menu_scene(),'quick')
        x,t = g.player.x,g.time
        self.feed('fist',8,.45)  # Recentring must not advance the menu.
        self.assertEqual((g.player.x,g.time),(x,t))
        self.clip('right')
        self.clip('confirm')
        self.assertEqual(g.state,'upgrade')
        self.clip('back')
        self.assertEqual(g.state,'play')
        self.feed('three',14)
        self.assertEqual(g.state,'pause')
        self.clip('confirm')
        self.assertEqual(g.state,'play')

    def test_remapped_menu_confirm_and_training_pause(self):
        g = self.g
        g.open_controls()
        g.control_result(('hand','menu/one','thumb'))
        g.control_result(('close',))
        g.update(.01)
        for _ in range(2):
            self.feed('fist',9)
            self.feed('thumb',10)
        self.assertEqual(g.state,'lobby')
        g.handle_key(pg.K_ESCAPE)
        g.handle_key(pg.K_p)
        g.update(.01)
        self.feed('three',15)
        self.assertTrue(g.lab.paused)
        self.feed('fist',8)
        self.feed('pinky',18)
        self.assertFalse(g.lab.paused)

    def test_swapped_movement_dash_and_mouse_not_double_mapped(self):
        g = self.g
        g.open_controls()
        g.control_result(('key',f'play:{pg.K_a}',pg.K_d))
        g.control_result(('key','spell/Q',pg.K_e))
        g.control_result(('key',f'global:{pg.K_F7}',pg.K_F8))
        g.control_result(('close',))
        g.handle_mouse_click(main.HAND_FX_BUTTON.center)
        self.assertEqual(g.hand_fx_level,2)
        self.play()
        held = defaultdict(bool, {pg.K_a:True})
        with patch.object(pg.key,'get_pressed',return_value=held):
            g.update(.02)
            self.assertGreater(g.player.vx,0)
            with patch.object(g,'start_dash') as dash:
                g.handle_key(pg.K_LSHIFT)
                dash.assert_called_once_with(1)
        with patch.object(g,'cast_spell') as cast:
            g.handle_mouse_click((23,240))
            cast.assert_called_once_with('Q')

    def test_every_binding_survives_round_trip_and_unsupported_keys_are_rejected(self):
        g = self.g
        g.open_controls()
        ids = [r['id'] for r in g.control_rows]
        self.assertEqual(len(ids),len(set(ids)))
        for row in g.control_rows:
            self.assertNotEqual(row['hand'],'Chưa khả dụng')
            if row['options']:
                group,role = row['id'].split('/')
                for option,_ in row['options']:
                    controls = Controls()
                    controls.change(row,'hand',option)
                    reloaded = Controls(controls.export())
                    if group == 'setting':
                        self.assertEqual(getattr(reloaded, role), option)
                    else:
                        self.assertEqual(reloaded.hands[group][role],option)
            if row['key']:
                controls = Controls()
                controls.change(row,'key',pg.K_F10)
                scope,key = row['binding']
                self.assertEqual(Controls(controls.export()).keys[scope][key],pg.K_F10)
        g.control_result(('key','spell/Q',pg.K_g))
        self.assertEqual(g.controls.label('q'),'Q')
        self.path.write_text('[')
        g.control_result(('key','spell/Q',pg.K_w))
        self.assertEqual(self.path.read_text(),'[')
        self.assertIn('Chỉ phiên này',g.control_view.message)
        self.assertEqual(Controls({'hands':[], 'keys':42}).hands,HAND)

    def test_motion_to_stroke_and_back(self):
        g = self.g
        g.open_controls()
        g.control_result(('hand','spell/heal','draw.DOUBLE_V'))
        g.control_result(('close',))
        # Phép phụ 'heal' hoạt động trong Phòng tập.
        g.handle_key(pg.K_p)
        g.update(.01)
        with patch.object(g,'cast_spell') as cast:
            self.feed('thumb',13,.74)
            cast.assert_called_once_with('SWORDS')
        self.feed(None,10)
        with patch.object(g,'cast_motion',return_value='') as motion:
            for hands in self.camera.draw('SWORDS'):
                self.time += .05
                self.camera.feed_frame(hands,self.time,640,480)
                g.update(.05)
            motion.assert_called_once_with(main.ACTIONS['heal'])
