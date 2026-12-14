"""Illustrated chapter bridges, continuity captions and isolated continue saves."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import chapter_story
import main as m
from campaign import Campaign, CLUES, ENDING, MIDPOINTS


class ChapterStoryTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory(dir=ROOT))
        self.enterContext(patch.object(m, 'SAVE_PATH', Path(folder) / 'save.json'))
        self.g = m.Game()
        self.g.start_new_game()
        self.g.area_index = self.g.bosses_defeated = 1
        self.g.make_area()
        self.g.campaign.begin(1)
        self.g.character_intro = chapter_story.DURATION

    def test_every_new_chapter_has_four_short_linked_scenes(self):
        self.assertEqual(chapter_story.DURATION, 10.)
        self.assertEqual(tuple(chapter_story.BRIDGES), (1, 2, 3))
        self.assertTrue(all(len(lines) == 4 for _, lines in chapter_story.BRIDGES.values()))
        self.assertTrue(all(chapter_story.SCENE < 3 for _, lines in chapter_story.BRIDGES.values()
                            for _ in lines))
        self.assertIn('lá chắn', ENDING[0][2].lower())
        g = self.g
        before = (g.player.x, g.player.hp, g.day_time, g.campaign.remaining,
                  g.souls.cooldown)
        expected = chapter_story.BRIDGES[1][1]
        for index, caption in enumerate(expected):
            with patch.object(m, 'draw_text', wraps=m.draw_text) as paint:
                g.render()
            self.assertIn(caption, [call.args[1] for call in paint.call_args_list])
            if index < 3:
                g.update(.35)
                g.handle_key(m.pygame.K_RETURN)
                g.handle_key_up(m.pygame.K_RETURN)
            expected_remaining = (chapter_story.DURATION-(index+1)*chapter_story.SCENE
                                  if index < 3 else chapter_story.SCENE)
            self.assertEqual(g.character_intro, expected_remaining)
        for _ in range(42):
            g.update(1/120)
        self.assertEqual((g.player.x, g.player.hp, g.day_time, g.campaign.remaining,
                          g.souls.cooldown), before)
        g.handle_key(m.pygame.K_RETURN)
        self.assertEqual(g.character_intro, 0.)
        self.assertEqual(g.state, 'elements')

    def test_space_and_mouse_advance_one_scene_and_play_three_knocks(self):
        g = self.g
        with patch.object(g.world_audio, 'cue') as cue:
            for _ in range(44):
                g.update(.125)
        self.assertEqual(cue.call_args_list, [unittest.mock.call('knock')]*3)
        g.handle_key(m.pygame.K_SPACE)
        self.assertEqual(g.character_intro, chapter_story.SCENE)
        g.handle_mouse_click((15, 15))
        self.assertEqual(g.character_intro, chapter_story.SCENE)
        g.handle_key_up(m.pygame.K_SPACE)
        g.update(.35)
        g.handle_mouse_click((15, 15))
        self.assertEqual(g.character_intro, 0.)
        self.assertEqual(g.state, 'elements')

    def test_current_checkpoint_resumes_at_the_same_chapter_caption(self):
        g = self.g
        g.handle_key(m.pygame.K_RETURN)
        self.assertEqual(chapter_story.beat_at(g.character_intro), 1)
        g.save_progress()
        resumed = m.Game()
        self.assertEqual(resumed.area_index, 1)
        self.assertEqual(resumed.state, 'menu')
        resumed.lobby_selection = 1
        resumed.start_lobby_choice()
        self.assertEqual(chapter_story.beat_at(resumed.character_intro), 1)
        with patch.object(m, 'draw_text', wraps=m.draw_text) as paint:
            resumed.render()
        self.assertIn(chapter_story.BRIDGES[1][1][1],
                      [call.args[1] for call in paint.call_args_list])

    def test_campaign_clues_set_up_each_midpoint(self):
        c = Campaign()
        for area, clue in enumerate(CLUES):
            c.begin(area)
            c.on_progress(area, 800, 2800)
            self.assertTrue(any(line['text'] == clue for line in c.queue))
            c.on_progress(area, 800, 2800)
            self.assertEqual(sum(line['text'] == clue for line in c.queue), 1)
            c.on_progress(area, 1500, 2800)
            self.assertEqual(sum(line['text'] == MIDPOINTS[area] for line in c.queue), 1)
