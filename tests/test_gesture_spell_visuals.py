"""Va chạm thật từ lệnh cử chỉ; không cần webcam hoặc lưu tiến độ."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame
import impact_art
import main
from gesture_control import GestureEvent
from hand_actions import ACTIONS


def stamp(key, age, facing):
    surface = pygame.Surface((161, 141), pygame.SRCALPHA)
    impact_art.draw(surface, key, 80, 70, age, facing)
    return surface


def outline_count(surface, left, right):
    return sum(surface.get_at((x, y)) == (25, 16, 45, 255)
               for x in range(left, right) for y in range(59, 82))


class GestureSpellVisualTests(unittest.TestCase):
    def test_fire_rune_shows_contact_on_hit_only_even_with_reduced_motion(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(main, 'SAVE_PATH', Path(tmp) / 'save.json'))
        for facing, hit in ((1, True), (-1, True), (1, False)):
            with self.subTest(facing=facing, hit=hit):
                game = main.Game()
                game.start_new_game()
                game.state, game.character_intro = 'play', 0.
                game.fire.reduced = True
                game.boss = None
                player = game.player
                player.x, player.facing = 240, facing
                target_x = player.x + 60 * facing * (1 if hit else -1)
                target = main.Enemy(target_x, player.y, 'goblin', 500, 500, 0, 0)
                game.enemies = [target]
                mp = player.mp
                game.apply_solo_gesture(GestureEvent('rune:fire', 'solo'))
                self.assertEqual(player.mp, mp - ACTIONS['burst'].mana)
                self.assertEqual(player.spell_cd['hand_E'], ACTIONS['burst'].cooldown)
                self.assertEqual(len(game.projectiles), 1)
                damage = game.projectiles[0].damage
                # Audio is an independent presentation pass, not part of collision.
                with patch.object(game.world_audio, 'update'):
                    game.update(1/60)
                    self.assertEqual(target.hp, 500)
                    self.assertFalse(game.accents)
                    for _ in range(90):
                        game.update(1/60)
                        if not game.projectiles:
                            break
                self.assertFalse(game.projectiles)
                if hit:
                    self.assertEqual(target.hp, 500 - damage - damage // 2)
                    [(key, _, _, age, direction)] = game.accents
                    self.assertEqual((key, age, direction), ('E', 0., facing))
                    image = stamp(key, age, direction)
                    front = (84, 110) if facing > 0 else (51, 77)
                    back = (51, 77) if facing > 0 else (84, 110)
                    self.assertGreater(outline_count(image, *front), 12)
                    self.assertGreater(outline_count(image, *front), outline_count(image, *back))
                else:
                    self.assertEqual(target.hp, 500)
                    self.assertFalse(game.accents)

    def test_staff_contact_is_directional_and_local(self):
        right = stamp('J', 0., 1)
        left = stamp('J', 0., -1)
        self.assertGreater(outline_count(right, 84, 110), 12)
        self.assertEqual(pygame.image.tobytes(left, 'RGBA'),
                         pygame.image.tobytes(pygame.transform.flip(right, True, False), 'RGBA'))
        self.assertEqual(outline_count(stamp('J', .13, 1), 84, 110), 0)
        self.assertFalse(stamp('J', .2, 1).get_bounding_rect())

    def test_enemy_melee_marks_only_a_real_hit_with_effects_enabled(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(main, 'SAVE_PATH', Path(tmp) / 'save.json'))
        game = main.Game()
        game.start_new_game()
        game.state, game.character_intro = 'play', 0.
        game.campaign.intro_safe = False
        player = game.player
        player.x = 240
        enemy = main.Enemy(226, player.y, 'goblin', 500, 500, 0, 3, direction=1)
        game.enemies = [enemy]
        for invuln, reduced in ((.3, False), (0., True), (0., False)):
            with self.subTest(invuln=invuln, reduced=reduced):
                player.invuln = invuln
                enemy.attack_anim = .21
                game.fire.reduced = reduced
                hp = player.hp
                with patch.object(game.world_audio, 'update'):
                    game.update(1/60)
                if invuln:
                    self.assertEqual(player.hp, hp)
                else:
                    self.assertLess(player.hp, hp)
                if invuln or reduced:
                    self.assertFalse(game.accents)
                else:
                    [(key, _, _, age, facing)] = game.accents
                    self.assertEqual((key, age, facing), ('PLAYER_HIT', 0., 1))
                    self.assertTrue(stamp(key, age, facing).get_bounding_rect())
        game.accents.clear()
        player.invuln = 0.
        game.hit_player(main.cfg.POISON_DAMAGE)
        self.assertFalse(game.accents)
