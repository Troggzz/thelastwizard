"""Campaign soul parties, using the real X binding and an isolated save file."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import main as m


class SoulParty(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = cls.enterClassContext(tempfile.TemporaryDirectory(dir=ROOT))
        cls.enterClassContext(patch.object(m, 'SAVE_PATH', Path(folder) / 'soul-save.json'))
        cls.game = m.Game()

    def setUp(self):
        self.game.start_new_game()
        self.game.character_intro = 0.

    def defeat_boss(self):
        g = self.game
        g.spawn_boss()
        g.player.x = g.boss.x - 60
        g.damage_boss(g.boss.hp)
        g.update(g.boss.finish_duration + .01)
        self.assertEqual(g.state, 'play')
        self.assertEqual(g.souls.guardian, g.area['boss_style'])
        self.assertEqual(g.souls.charge, 3)

    def test_summoned_ally_survives_more_damage_and_hits_harder(self):
        g = self.game
        g.souls.imprint = ('goblin', 80, 12, 40, 16, 18)
        g.souls.charge = 3
        g.handle_key(m.pygame.K_x)
        ally = g.souls.ally
        self.assertEqual((ally.max_hp, ally.damage), (70, 11))
        g.souls.seal = 0
        g.souls.hurt(g, 50)
        self.assertIs(g.souls.ally, ally)
        self.assertEqual(ally.hp, 20)

    def test_first_three_kills_summon_only_the_last_monster(self):
        g = self.game
        self.assertEqual(g.souls.guardian, '')
        for i, enemy in enumerate(g.enemies[:3], 1):
            g.damage_enemy(enemy, enemy.hp, enemy.x, enemy.y)
            self.assertEqual(g.souls.charge, i)
            g.handle_key(m.pygame.K_x)
            if i < 3:
                self.assertFalse(g.souls.allies)
        self.assertEqual([a.kind for a in g.souls.allies], [enemy.kind])
        self.assertEqual(g.souls.charge, 0)
        original = g.souls.allies[0]
        g.handle_key(m.pygame.K_x)
        self.assertIs(g.souls.allies[0], original)

    def test_boss_alone_unlocks_and_autosaves_latest_guardian(self):
        g = self.game
        for index, area in enumerate(m.AREAS):
            with self.subTest(area=index):
                g.area_index = index
                g.make_area()
                self.defeat_boss()
                # Read the disk copy before any explicit save or portal crossing.
                saved = m.Souls.load(m.load_json()['souls'])
                self.assertEqual(saved.guardians, [a['boss_style'] for a in m.AREAS[:index+1]])
                self.assertEqual(saved.guardian, area['boss_style'])
                self.assertEqual(saved.charge, 3)
                g.souls = saved
                g.handle_key(m.pygame.K_x)
                self.assertEqual([a.boss_style for a in g.souls.allies], [area['boss_style']])
                self.assertEqual(g.souls.charge, 0)
                g.update(.45)
                g.render()
                g.souls.tick(g, 12.)

    def test_only_personal_kills_gain_soul_xp_and_unlock_slots(self):
        g = self.game
        other = g.enemies[3]
        g.damage_enemy(other, other.hp, other.x, other.y, allied=True)
        self.assertEqual((g.souls.kills, g.souls.charge), (0, 0))
        g.player.level = 99
        self.assertEqual((g.souls.level, g.souls.capacity), (1, 1))
        for kills, level, slots in ((32, 5, 2), (72, 10, 3), (108, 15, 4), (114, 16, 5)):
            with self.subTest(kills=kills):
                g.make_area()
                g.souls.kills = kills - 1
                self.assertEqual(g.souls.capacity, slots - 1)
                enemy = g.enemies[0]
                g.damage_enemy(enemy, enemy.hp, enemy.x, enemy.y)
                self.assertEqual((g.souls.kills, g.souls.level, g.souls.capacity), (kills, level, slots))

    def test_five_slots_preserve_three_bosses_and_two_latest_kills(self):
        g = self.game
        defeated = g.enemies[:3]
        for enemy in defeated:
            g.damage_enemy(enemy, enemy.hp, enemy.x, enemy.y)
        g.souls.kills = 114
        for index in range(3):
            g.area_index = index
            g.make_area()
            self.defeat_boss()
        g.souls = m.Souls.load(m.load_json()['souls'])
        g.handle_key(m.pygame.K_x)
        party = list(g.souls.allies)
        self.assertEqual(len(party), 5)
        self.assertEqual(g.souls.charge, 0)
        guardians = [a.boss_style for a in party if getattr(a, 'boss_style', '')]
        self.assertCountEqual(guardians, [area['boss_style'] for area in m.AREAS[:3]])
        ordinary = [a.kind for a in party if not getattr(a, 'boss_style', '')]
        self.assertCountEqual(ordinary, [e.kind for e in defeated[-2:]])
        self.assertCountEqual([a.sprite_prefix for a in party if not getattr(a, 'boss_style', '')],
                              [e.sprite_prefix for e in defeated[-2:]])
        g.update(.45)
        g.render()
        for i in (3, 1, 4, 0, 2):
            target = party[i]
            survivors = {id(a): a.hp for a in g.souls.allies if a is not target}
            g.souls.hurt(g, target.hp, target)
            self.assertEqual({id(a): a.hp for a in g.souls.allies}, survivors)

    def test_cooldown_persists_through_boss_and_save_then_allows_recast(self):
        g = self.game
        for enemy in g.enemies[:3]:
            g.damage_enemy(enemy, enemy.hp, enemy.x, enemy.y)
        g.handle_key(m.pygame.K_x)
        self.assertAlmostEqual(g.souls.cooldown, 12.)
        g.souls.tick(g, 2.25)
        self.defeat_boss()
        saved = m.Souls.load(m.load_json()['souls'])
        self.assertAlmostEqual(saved.cooldown, 9.75)
        g.souls = saved
        g.souls.tick(g, 9.74)
        g.handle_key(m.pygame.K_x)
        self.assertEqual(g.souls.charge, 3)
        g.souls.tick(g, .02)
        g.handle_key(m.pygame.K_x)
        self.assertEqual(g.souls.charge, 0)
        self.assertEqual(g.souls.allies[0].boss_style, g.area['boss_style'])

    def test_training_can_recast_without_changing_campaign(self):
        g = self.game
        self.defeat_boss()
        g.handle_key(m.pygame.K_x)
        campaign = g.souls
        g.state = 'menu'
        g.handle_key(m.pygame.K_p)
        try:
            self.assertTrue(g.training)
            g.handle_key(m.pygame.K_x)
            first = g.souls.allies[0]
            g.handle_key(m.pygame.K_x)
            self.assertIsNot(g.souls.allies[0], first)
        finally:
            g.handle_key(m.pygame.K_ESCAPE)
        self.assertIs(g.souls, campaign)
        self.assertAlmostEqual(g.souls.cooldown, 12.)

    def test_old_single_guardian_and_monster_only_saves(self):
        previous = dict(kills=32, charge=3, imprint=['slime', 24, 7, 26, 11, 10])
        old = m.Souls.load(previous)
        self.assertEqual((old.kills, old.charge, old.cooldown, old.guardians), (32, 3, 0, []))
        self.assertEqual(old.imprint[0], 'slime')
        saved = m.Souls.load(dict(previous, guardian='ice'))
        self.assertEqual(saved.guardians, ['ice'])
        self.assertEqual(saved.guardian, 'ice')
        self.assertEqual((saved.level, saved.capacity), (5, 2))
        # Before boss imprints existed, only the cleared-gate count survived.
        self.assertTrue(m.save_json(dict(area=3, bosses_defeated=3, souls=previous)))
        self.game.load_progress()
        self.assertEqual(self.game.souls.guardians, ['roots', 'poison', 'ice'])
        self.assertEqual(self.game.souls.kills, 32)

    def test_campaign_patrols_have_two_enemies_per_encounter_in_each_map(self):
        g = self.game
        for area in range(4):
            with self.subTest(area=area):
                g.area_index = area
                g.make_area()
                self.assertEqual(len(g.enemies), 24)
                self.assertEqual({e.spawn_id for e in g.enemies},
                                 {i for i in range(36) if i % 3 != 2})

    def test_respawn_waits_for_both_distance_and_camera_clearance(self):
        g = self.game
        enemy = g.enemies[12]
        g.damage_enemy(enemy, enemy.hp, enemy.x, enemy.y)
        spawn = g.respawn_templates[enemy.spawn_id].x
        g.player.x = spawn + 145
        g.camera_x = spawn + 70
        m.enemy_respawn.tick(g, 25.1, view_width=m.BASE_W)
        self.assertFalse(any(e.spawn_id == enemy.spawn_id and not e.dead for e in g.enemies))
        self.assertEqual(g.respawns[enemy.spawn_id], 0.)

        g.player.x = spawn - 350
        g.camera_x = spawn - 440
        m.enemy_respawn.tick(g, .1, view_width=m.BASE_W)
        self.assertIn(enemy.spawn_id, g.respawns)

        g.camera_x = spawn - 550
        m.enemy_respawn.tick(g, .1, view_width=m.BASE_W)
        returned = [e for e in g.enemies if e.spawn_id == enemy.spawn_id and not e.dead]
        self.assertEqual(len(returned), 1)
        self.assertTrue(returned[0].respawned)

    def test_respawn_resumes_once_and_is_cancelled_by_boss(self):
        g = self.game
        g.campaign.intro_safe = False
        enemy = g.enemies[-1]
        g.damage_enemy(enemy, enemy.hp, enemy.x, enemy.y)
        g.presentation.freeze = 0.
        g.update(4.)
        g.save_progress()
        resumed = m.Game()
        resumed.lobby_selection = 1
        resumed.start_lobby_choice()
        resumed.campaign.intro_safe = False
        self.assertAlmostEqual(resumed.respawns[enemy.spawn_id], 21.)
        resumed.update(20.95)
        self.assertFalse(any(e.spawn_id == enemy.spawn_id for e in resumed.enemies))
        resumed.update(.1)
        returned = [e for e in resumed.enemies if e.spawn_id == enemy.spawn_id]
        self.assertEqual(len(returned), 1)
        self.assertTrue(returned[0].respawned)
        self.assertEqual(returned[0].sprite_prefix, enemy.sprite_prefix)
        resumed.damage_enemy(returned[0], 999, enemy.x, enemy.y, allied=True)
        self.assertIn(enemy.spawn_id, resumed.respawns)
        resumed.spawn_boss()
        resumed.damage_boss(resumed.boss.hp)
        self.assertFalse(resumed.respawns)
        resumed.update(3.)
        resumed.update(30.)
        self.assertEqual(resumed.enemies, [])
