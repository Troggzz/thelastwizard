"""Check the actual high-resolution text layout and the original click targets."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import main as m


class CompactHud(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(m, 'SAVE_PATH', Path(folder) / 'player.json'))
        self.enterContext(patch.object(m, 'TEXT_QUEUE', []))
        self.game = m.Game()
        self.game.start_new_game()
        self.game.character_intro = 0
        self.game.finish_pages()
        self.game.choose_element('confirm')
        self.surface = m.pygame.Surface((480,270), m.pygame.SRCALPHA)

    def draw(self):
        self.surface.fill((0,0,0,0))
        m.TEXT_QUEUE.clear()
        self.game.draw_hud(self.surface)
        return [row[0] for row in m.TEXT_QUEUE]

    def test_panels_and_dialogue(self):
        g = self.game
        g.day_time = 135
        g.message_timer, g.message = 1., 'Thông báo thử'
        g.campaign.current = {'text':'Lời thoại'}
        labels = self.draw()
        self.assertNotIn(g.message, labels)
        self.assertIn('Quái mạnh hơn', labels)
        self.assertIn(f'{int(g.player.hp)}/{g.player.max_hp}', labels)
        self.assertIn(f'{int(g.player.mp)}/{g.player.max_mp}', labels)
        left = self.surface.subsurface((0,0,165,80)).get_bounding_rect()
        right = self.surface.subsurface((311,0,169,70)).get_bounding_rect()
        self.assertLessEqual(left.w * left.h, 157 * 72 * .76)
        self.assertLessEqual(right.bottom, 41)
        self.assertEqual(self.surface.get_at((240,229)).a, 0)
        self.assertEqual(self.surface.get_at((240,230)).a, 255)

    def test_spell_text_fits_all_schools_and_training_pages(self):
        g = self.game
        for school in m.journey_spells.SCHOOLS:
            g.school = school
            g.player.spell_cd['Q'] = 1.25
            labels = self.draw()
            self.assertIn('1.2s', labels)
            self.assertIn('Khóa C7', labels)
            self.check_slots(len(m.journey_spells.ACTIONS))
        m.training.enter(g,m.Player,m.Enemy,m.Campaign)
        for page, spells in enumerate(m.training.PAGES):
            g.trial_page = page
            self.draw()
            self.check_slots(len(spells))

    def check_slots(self,count):
        for i in range(count):
            slot = m.training.slot_rect(i)
            self.assertEqual(self.surface.get_at((slot.x,slot.bottom-1))[:3], (66,87,98))
            self.assertEqual(self.surface.get_at((slot.x,slot.bottom))[:3], (9,16,23))
            labels = [item for item in m.TEXT_QUEUE if slot.collidepoint(item[1:3])]
            self.assertGreaterEqual(len(labels),2)
            for text,x,y,_,height,center,_ in labels:
                self.assertEqual(height, m.FONT_HUD.get_height())
                width = m.hud_art._measure_font(height).size(text)[0]/4
                left = x-width/2 if center else x
                self.assertGreaterEqual(left,slot.left,msg=text)
                self.assertLessEqual(left+width,slot.right,msg=text)
                line_height = m.hud_art._measure_font(height).get_height()/4
                top = y-line_height/2 if center else y
                self.assertGreaterEqual(top,slot.top,msg=text)
                self.assertLessEqual(top+line_height,slot.bottom,msg=text)

    def test_camera_and_exposed_playfield_do_not_cast(self):
        g = self.game
        with patch.object(g, 'cast_spell') as cast:
            g._preview_rect = m.pygame.Rect(373, 46, 100, 75)
            g.walk_target = None
            g.handle_mouse_click(g._preview_rect.center)
            self.assertIsNone(g.walk_target)
            g.handle_mouse_click((120, 229))
            self.assertIsNotNone(g.walk_target)
            cast.assert_not_called()

    def test_click_edges_preserved(self):
        g = self.game
        with patch.object(g,'cast_spell') as cast:
            for i,action in enumerate(m.journey_spells.ACTIONS):
                for y in (230,256):
                    g.handle_mouse_click((m.training.slot_rect(i).centerx,y))
                    cast.assert_called_once_with(action)
                    cast.reset_mock()
            m.training.enter(g,m.Player,m.Enemy,m.Campaign)
            for i,action in enumerate(m.training.current_page(g)):
                for y in (228,253):
                    g.handle_mouse_click((m.training.slot_rect(i).centerx,y))
                    cast.assert_called_once_with(action)
                    cast.reset_mock()
