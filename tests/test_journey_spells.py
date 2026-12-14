"""Campaign casts against two stationary enemies straddling the reach limit."""
from copy import deepcopy
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')


class JourneySpellTests(unittest.TestCase):
    def test_all_school_slots_in_campaign(self):
        import main
        import balance_config as cfg
        import journey_spells as journey
        import room_book
        from spell_specs import PLAYER_REACH

        root = Path(__file__).resolve().parents[1]
        folder = self.enterContext(tempfile.TemporaryDirectory(dir=root))
        self.enterContext(patch.object(main, 'SAVE_PATH', Path(folder) / 'save.json'))
        g = main.Game()
        if g.gesture:
            self.addCleanup(g.gesture.stop)
        g.start_new_game()
        g.character_intro = 0.
        g.finish_pages()
        g.choose_element('confirm')
        self.assertFalse(g.training)
        self.assertEqual(g.state, 'play')
        prototype = g.enemies[0]
        p = g.player
        p.x = 480
        seen = set()
        for school in journey.SCHOOLS:
            g.school = school
            for slot, action in enumerate(journey.SLOTS):
                key = f'{school}_{cfg.SLOT_IDS[slot]:02}'
                with self.subTest(school=school, action=action, spell=key):
                    spec = room_book.SPELLS[key]
                    g.spell_sequences.clear()
                    p.spell_cd.clear()
                    p.facing = -1 if slot % 2 else 1
                    # The same blast covers both centers. Only the enemy at the
                    # exact reach limit should take damage, even on later beats.
                    inside, outside = deepcopy(prototype), deepcopy(prototype)
                    for extra, enemy in enumerate((inside, outside)):
                        enemy.x = p.x + 6 + p.facing * (PLAYER_REACH + extra) - enemy.w/2
                        enemy.y = 181
                        enemy.hp = enemy.max_hp = 5000
                    g.enemies = [inside, outside]
                    required = cfg.SLOT_LEVELS[slot]
                    cost = cfg.SLOT_MP[slot]
                    if required > 1:
                        p.level, p.mp = required - 1, p.max_mp
                        g.cast_spell(action)
                        self.assertFalse(g.spell_sequences)
                        self.assertEqual(p.mp, p.max_mp)
                        self.assertFalse(p.spell_cd.get(action))
                    p.level, p.mp = required, cost - 1
                    g.cast_spell(action)
                    self.assertFalse(g.spell_sequences)
                    self.assertEqual(p.mp, cost - 1)
                    self.assertFalse(p.spell_cd.get(action))

                    p.mp = p.max_mp
                    g.cast_spell(action)
                    self.assertEqual([s['key'] for s in g.spell_sequences], [key])
                    self.assertEqual(p.mp, p.max_mp - cost)
                    self.assertAlmostEqual(p.spell_cd[action], cfg.SLOT_CD[slot])
                    g.cast_spell(action)
                    self.assertEqual(len(g.spell_sequences), 1)
                    self.assertEqual(p.mp, p.max_mp - cost)
                    self.assertEqual(inside.hp, inside.max_hp)
                    self.assertEqual(outside.hp, outside.max_hp)

                    # Advance only the sequence clock so AI and knockback don't
                    # move the targets between the authored contact frames.
                    elapsed = 0.
                    for beat in spec.beats:
                        previous = inside.hp
                        g.update_spell_sequences(beat - elapsed - .001)
                        self.assertEqual(inside.hp, previous, f'early damage at {beat}')
                        g.update_spell_sequences(.002)
                        elapsed = beat + .001
                        self.assertLess(inside.hp, previous, f'missing contact at {beat}')
                        self.assertEqual(outside.hp, outside.max_hp)
                    after = inside.hp
                    g.update_spell_sequences(spec.duration - elapsed + .01)
                    self.assertFalse(g.spell_sequences)
                    self.assertEqual(inside.hp, after)
                    self.assertEqual(outside.hp, outside.max_hp)

                    # Check that the actual game clock releases the slot again.
                    g.enemies = []
                    for _ in range(round((cfg.SLOT_CD[slot] + 1) * 30)):
                        g.update(1/30)
                        if not p.spell_cd.get(action):
                            break
                    self.assertFalse(p.spell_cd.get(action))
                    g.cast_spell(action)
                    self.assertEqual([s['key'] for s in g.spell_sequences], [key])
                    seen.add(key)
        self.assertEqual(len(seen), 64)
