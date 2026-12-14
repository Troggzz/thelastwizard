"""Story triggers, presentation and clock integration with an isolated save."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import campaign
import main as game


class StoryTests(unittest.TestCase):
    def test_story_beats_stay_brief_and_the_last_gate_answers_the_boss(self):
        self.assertLess(game.prologue.SCENE,3)
        self.assertLess(game.ending.SCENE,3)
        c=campaign.Campaign()
        for area in range(4):
            c.begin(area)
            c.on_progress(area,1500,2800)
            while c.current:
                self.assertLess(c.remaining,3)
                c.tick(c.remaining+.01)
            c.on_progress(area,2400,2800,True)
            self.assertLess(c.remaining,3)
            c.after_boss(area,2800)
            speakers=[]
            while c.current:
                self.assertLess(c.remaining,3)
                speakers.append(c.current['anchor'])
                c.tick(c.remaining+.01)
            self.assertEqual(speakers,['boss','player','npc'] if area==3 else ['boss','npc'])
            self.assertTrue(c.toggle_shop(c.npc_x))
            self.assertLess(c.remaining,3)

    def test_opening_plays_once_with_frozen_world_and_can_be_skipped(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(game,'SAVE_PATH',Path(tmp)/'save.json'):
            g=game.Game()
            g.start_new_game()
            start=(g.player.x, g.player.hp, g.campaign.remaining, g.day_time)
            for caption in ('Varkhan phá cả bốn phong ấn.', '“Khi con về, nhớ thắp đèn.”',
                            '“Giá mà con ở lại cùng thầy…”', 'ELANDOR'):
                with patch.object(game, 'draw_text', wraps=game.draw_text) as paint:
                    g.render()
                self.assertIn(caption, [call.args[1] for call in paint.call_args_list])
                for _ in range(300):
                    g.update(1/120)
                self.assertEqual((g.player.x, g.player.hp, g.campaign.remaining, g.day_time), start)
            self.assertEqual(g.character_intro, 0.)
            self.assertEqual(g.state, 'elements')
            g.render()
            g.handle_key(game.pygame.K_RETURN)
            self.assertEqual((g.state, g.school), ('play', 'FIRE'))
            g.update(.01)
            self.assertGreater(g.day_time, 0.)
            self.assertLess(g.campaign.remaining, start[2])
            g.save_progress()
            resumed=game.Game()
            resumed.lobby_selection=1
            resumed.start_lobby_choice()
            self.assertEqual((resumed.state, resumed.character_intro), ('play', 0.))
            self.assertEqual(resumed.school, g.school)
            for elapsed in (0., 2.5, 5., 7.5):
                g.start_new_game()
                g.update(elapsed)
                g.handle_mouse_click((120,95))
                remaining = game.prologue.DURATION - elapsed - game.prologue.SCENE
                self.assertEqual(g.character_intro, remaining)
                if remaining:
                    self.assertEqual(g.state, 'play')
                    g.handle_key(game.pygame.K_ESCAPE)
                    g.update(.95)
                    self.assertGreater(g.character_intro, 0.)
                    g.update(.06)
                    g.handle_key_up(game.pygame.K_ESCAPE)
                self.assertEqual(g.state, 'elements')
                g.handle_key(game.pygame.K_RETURN)
                self.assertEqual((g.state, g.character_intro), ('play', 0.))

    def test_midpoint_encounter_and_return_to_gate(self):
        c=campaign.Campaign()
        for area in range(4):
            c.begin(area)
            while c.current:
                c.tick(c.remaining+.01)
            c.on_progress(area,1500,2800)
            self.assertEqual(c.current['text'],campaign.MIDPOINTS[area])
            c.on_progress(area,100,2800)
            c.on_progress(area,1600,2800)
            self.assertFalse(c.queue)
            c.on_progress(area,2400,2800,True)
            self.assertEqual(c.current['anchor'],'boss')
            c.tick(c.remaining+.01)
            c.on_progress(area,2400,2800,True)
            self.assertIsNone(c.current)
            c.after_boss(area,2800)
            self.assertEqual(c.current['speaker'],campaign.EPILOGUES[area][0])
            c.after_boss(area,2800,resumed=True)
            self.assertEqual(c.current['speaker'],campaign.NPCS[area])
            self.assertFalse(c.queue)
            self.assertTrue(c.toggle_shop(c.npc_x))
            self.assertEqual(c.current['text'],campaign.SHOP_LINES[area])

    def test_campaign_clock_roundtrip_and_ending(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(game,'SAVE_PATH',Path(tmp)/'save.json'):
            g=game.Game()
            g.start_new_game()
            g.update(.05)
            self.assertEqual(g.day_time,0.)
            g.character_intro=0.
            g.day_time=179.99
            g.update(.03)
            self.assertAlmostEqual(g.day_time,.02)
            g.state='pause'
            g.update(.03)
            g.state='play'
            g.campaign.shop_open=True
            g.update(.03)
            self.assertAlmostEqual(g.day_time,.02)
            g.campaign.shop_open=False
            g.save_progress()
            restored=game.Game()
            self.assertAlmostEqual(restored.day_time,.02)
            restored.state='ending'
            self.assertEqual(game.ending.DURATION, 7.5)
            for i in range(3):
                restored.ending_time=game.ending.SCENE*(i+.5)
                restored.render()
            restored.handle_key(game.pygame.K_RETURN)
            self.assertEqual(restored.state,'victory')
