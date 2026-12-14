import os
import tempfile
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame
import training
import lab_ultimates
try:
    import lab_elements
except ModuleNotFoundError:
    lab_elements = None


class SpellBookTests(unittest.TestCase):
    def setUp(self):
        import main
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(main, 'SAVE_PATH', Path(folder) / 'save.json'))

    def test_room_navigation_single_keys_and_overlapping_numbers(self):
        import main
        g = main.Game()
        g.handle_key(pygame.K_p)
        for index in range(1,9):
            g.handle_mouse_click(training.room_rect(index).center)
            self.assertEqual(training.room_index(g),index)
            start = training.first_page(index)
            page = training.current_page(g)
            self.assertEqual(g.trial_page, start+3)
            self.assertEqual(page[3:5], ('SOUL', 'SWORDS'))
            self.assertEqual(training.hotkeys(g), 'QERXYTCBNZ')
            for pos in range(10):
                g.handle_key(pygame.K_0 + (pos+1)%10)
                g.handle_key_up(pygame.K_0 + (pos+1)%10)
                self.assertEqual(g.lab.key, page[pos])
                g.handle_key(pygame.K_BACKSPACE)
            g.handle_key(pygame.K_TAB)
            reserve = training.reserve_page(g)
            self.assertEqual(training.current_page(g), reserve)
            for pos, key in enumerate(reserve):
                g.handle_mouse_click(training.slot_rect(pos).center)
                self.assertEqual(g.lab.key, key)
            g.handle_key(pygame.K_BACKSPACE)
            g.handle_mouse_click(training.slot_rect(len(reserve)).center)
            self.assertIsNone(g.lab.key)
            g.handle_key(pygame.K_TAB)
            self.assertEqual(training.current_page(g), page)
            g.handle_key(pygame.K_F2)
            for tier in (0,1,2,4):
                page = training.current_page(g)
                self.assertEqual(g.trial_page,start+tier)
                self.assertEqual(training.room_index(g),index)
                g.handle_key(pygame.K_1)
                g.handle_key(pygame.K_2)
                g.update(.01)
                self.assertEqual([s['key'] for s in g.spell_sequences],list(page[:2]))
                g.handle_key(pygame.K_BACKSPACE)
                g.handle_key(pygame.K_TAB)
            self.assertEqual(g.trial_page,start)
            g.handle_key(pygame.K_F2)
            self.assertTrue(training.is_journey(g))
        g.handle_key(pygame.K_RIGHTBRACKET)
        self.assertEqual(g.trial_page,0)
        for _ in range(5):
            g.handle_key(pygame.K_TAB)
        g.handle_key(pygame.K_2)
        g.handle_key(pygame.K_1)
        g.handle_key_up(pygame.K_2)
        g.handle_key_up(pygame.K_1)
        g.update(.12)
        self.assertEqual([s['key'] for s in g.spell_sequences],['STEAM_DRAGON'])
        g.handle_key(pygame.K_4)
        g.handle_key(pygame.K_TAB)
        g.handle_key_up(pygame.K_4)
        self.assertEqual(len(g.spell_sequences),1)
        g.handle_key(pygame.K_ESCAPE)
        g.state='play'
        g.character_intro=0
        with patch.object(g,'use_potion') as potion:
            g.handle_key(pygame.K_1)
            g.handle_key(pygame.K_2)
            self.assertEqual([args.args[0] for args in potion.call_args_list],['hp','mp'])

    def test_room_spells_hit_at_marked_points_and_clear(self):
        import main, room_book, room_audio, room_vfx
        g = main.Game()
        g.handle_key(pygame.K_p)
        self.assertEqual(len(room_book.SPELLS),232)
        for n,key in enumerate(room_book.SPELLS):
            training.reset(g,main.Enemy)
            spell=room_book.SPELLS[key]
            facing=g.player.facing=1 if n%2 else -1
            g.player.x=345
            g.cast_spell(key)
            anchor=g.spell_sequences[0]['x']
            target, outside = g.enemies[:2]
            g.enemies=[target,outside]
            target.hp=50000
            outside.x=0
            start_hp=outside.hp
            elapsed=0
            for i,beat in enumerate(spell.beats):
                before=target.hp
                target.x=anchor+facing*spell.offsets[i]-6
                g.update_spell_sequences(beat-elapsed-.001)
                self.assertEqual(target.hp,before,key)
                g.update_spell_sequences(.002)
                elapsed=beat+.001
                self.assertLess(target.hp,before,key)
                self.assertEqual(outside.hp,start_hp,key)
                frame=pygame.Surface((480,270),pygame.SRCALPHA)
                room_vfx.draw(frame,key,240,200,beat,facing)
                self.assertGreater(frame.get_at((240+facing*spell.offsets[i],188)).a,0,key)
            for hit,final in ((False,False),(True,False),(True,True)):
                stem=room_audio.select(spell.school,spell.variant,hit,final)
                self.assertTrue((Path(main.__file__).parent/'assets'/'audio'/(stem+'.wav')).exists(),key)
            g.update_spell_sequences(spell.duration-elapsed+.01)
            self.assertFalse(g.spell_sequences,key)

    def test_every_training_slot_has_a_name_description_and_search_terms(self):
        self.assertEqual(len(training.PAGES), 6 + 8*5)
        self.assertEqual(len(training.TITLES), len(training.PAGES))
        self.assertTrue(all(len(page) in (2, 9, 10) for page in training.PAGES))
        keys = {key for page in training.PAGES for key in page}
        self.assertEqual(keys - set(training.STANDARD), set(training.SPELLS))
        self.assertTrue(keys <= set(training.NAMES))
        self.assertTrue(keys <= set(training.ENGLISH))
        self.assertTrue(keys <= set(training.GUIDE))
        self.assertTrue(keys <= set(training.VFX_SEARCH))
        for key in keys:
            self.assertTrue(training.NAMES[key], key)
            self.assertTrue(training.ENGLISH[key], key)
            self.assertTrue(training.GUIDE[key], key)
            self.assertTrue(training.VFX_SEARCH[key], key)

    def test_elemental_catalog_is_reusable_and_combos_are_documented(self):
        self.assertEqual(len(getattr(training, 'ELEMENTAL', ())), 16)
        self.assertEqual(len(getattr(training, 'COMBO_BINDINGS', {})), 2)
        keys = set(training.ELEMENTAL)
        self.assertIsNotNone(lab_elements, 'the reusable elemental renderer is missing')
        self.assertEqual(keys, set(lab_elements.BEATS))
        for key in keys:
            self.assertIn(key, training.SPELLS)
            self.assertIn(key, training.NAMES)
            self.assertIn(key, training.ENGLISH)
            self.assertIn(key, training.GUIDE)
            self.assertIn(key, training.VFX_SEARCH)
            self.assertTrue(training.SPELLS[key][3])
            self.assertGreater(training.duration(key), max(training.SPELLS[key][3]))
        for chord, key in training.COMBO_BINDINGS.items():
            self.assertEqual(len(chord), 2)
            self.assertIn(key, keys)

    def test_number_chords_fire_fusions_without_firing_the_pending_single(self):
        import main

        game = main.Game()
        try:
            training.enter(game, main.Player, main.Enemy, main.Campaign)
            game.trial_page = 5
            game.handle_key(main.pygame.K_1)
            game.handle_key(main.pygame.K_2)
            self.assertTrue(game.spell_sequences, 'number chord should cast a fusion spell')
            self.assertEqual(game.spell_sequences[-1]['key'], 'STEAM_DRAGON')
            self.assertFalse(game.training_number_buffer)
            release = getattr(game, 'handle_key_up', None)
            self.assertTrue(callable(release), 'training key release handler is missing')
            release(main.pygame.K_1)
            release(main.pygame.K_2)
            game.spell_sequences.clear()
            game.player.spell_cd.clear()
            game.handle_key(main.pygame.K_3)
            game.handle_key(main.pygame.K_4)
            self.assertEqual(game.spell_sequences[-1]['key'], 'PRISM_CATASTROPHE')
            self.assertFalse(game.training_number_buffer)
        finally:
            if game.gesture:
                game.gesture.stop()

    def test_number_single_cast_waits_briefly_then_uses_current_page_slot(self):
        import main

        game = main.Game()
        try:
            training.enter(game, main.Player, main.Enemy, main.Campaign)
            game.trial_page = 4
            game.handle_key(main.pygame.K_2)
            self.assertFalse(game.spell_sequences)
            release = getattr(game, 'handle_key_up', None)
            self.assertTrue(callable(release), 'training key release handler is missing')
            release(main.pygame.K_2)
            self.assertEqual(game.spell_sequences[-1]['key'], training.PAGES[4][1])
        finally:
            if game.gesture:
                game.gesture.stop()

    def test_elemental_effects_draw_at_windup_contact_and_recovery(self):
        self.assertIsNotNone(lab_elements, 'the reusable elemental renderer is missing')
        for key in training.ELEMENTAL:
            beats = training.SPELLS[key][3]
            for facing in (-1, 1):
                for age in (.12, beats[0], training.duration(key) - .08):
                    surface = pygame.Surface((480, 270), pygame.SRCALPHA)
                    lab_elements.draw(surface, key, 240, 205, age, facing)
                    bounds = surface.get_bounding_rect()
                    self.assertGreater(bounds.width, 0, (key, age, facing))

    def test_hovering_any_page_explains_the_selected_spell(self):
        import main

        game = main.Game()
        try:
            training.enter(game, main.Player, main.Enemy, main.Campaign)
            window = pygame.display.get_surface()
            mouse = (round(26 * window.get_width() / 480), round(238 * window.get_height() / 270))
            surface = pygame.Surface((480, 270))
            for page_index, page in enumerate(training.PAGES):
                game.trial_page = page_index
                captured = []
                with patch('pygame.mouse.get_pos', return_value=mouse):
                    training.tooltip(game, surface,
                                     lambda value, *args, **kwargs: captured.append(str(value)))
                joined = ' '.join(captured)
                key = page[0]
                self.assertIn(training.NAMES[key], joined)
                self.assertIn(training.ENGLISH[key], joined)
                self.assertIn(training.GUIDE[key], joined)
                self.assertIn(training.VFX_SEARCH[key], joined)
        finally:
            if game.gesture:
                game.gesture.stop()

    def test_ultimate_spells_hit_on_their_listed_beats(self):
        import main

        game = main.Game()
        try:
            game.start_new_game()
            game.character_intro = 0.
            game.training = True
            game.trial_page = 3
            game.state = "play"
            game.campaign.intro_safe = False
            player = game.player
            for key in training.ULTIMATE:
                if key == "SOUL":
                    continue
                game.spell_sequences.clear()
                game.presentation.effects.clear()
                game.presentation.numbers.clear()
                player.spell_cd.clear()
                target = game.enemies[0]
                target.x = player.x + 130 - 6
                target.y = 181
                target.dead = False
                target.hp = target.max_hp = 50000
                game.enemies = [target]
                training.cast(game, key)
                self.assertIn(key.lower(), game.presentation.last_sound, key)
                times = training.SPELLS[key][3]
                self.assertEqual(target.hp, 50000, key)
                game.update_spell_sequences(max(0, times[0] - .002))
                self.assertEqual(target.hp, 50000, key)
                game.update_spell_sequences(.003)
                first_hit = 50000 - target.hp
                self.assertGreater(first_hit, 0, key)
                self.assertIn(key.lower() + '-hit', game.presentation.last_sound, key)
                game.update_spell_sequences(1.3)
                self.assertEqual(50000 - target.hp, first_hit * len(times), key)
                self.assertFalse(game.spell_sequences, key)
        finally:
            if game.gesture:
                game.gesture.stop()

    def test_ultimate_effects_draw_in_both_directions_at_each_phase(self):
        phases = (.12, .50, 1.28)
        for key in training.ULTIMATE:
            if key == "SOUL":
                continue
            for facing in (-1, 1):
                for age in phases:
                    surface = pygame.Surface((480, 270), pygame.SRCALPHA)
                    lab_ultimates.draw(surface, key, 240, 205, age, facing)
                    self.assertIsNotNone(surface.get_bounding_rect(), (key, age, facing))
                    self.assertGreater(surface.get_bounding_rect().width, 0, (key, age, facing))


if __name__ == "__main__":
    unittest.main()
