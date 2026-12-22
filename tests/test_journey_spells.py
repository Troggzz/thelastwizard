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
    def test_key_order_practice_pages_and_book_coverage(self):
        import balance_config as cfg
        import journey_spells as journey
        import market
        import room_book
        import training

        self.assertEqual(journey.HOTKEYS, 'QERXYTCBNZ')
        self.assertEqual(journey.SLOT_KEYS, 'QERTCBNZ')
        self.assertEqual(journey.ACTIONS, journey.SLOTS[:3] + ('SOUL', 'SWORDS') + journey.SLOTS[3:])
        self.assertEqual(len(set(journey.ACTIONS)), 10)
        self.assertEqual(journey.ACTIONS[3:5], ('SOUL', 'SWORDS'))
        self.assertEqual(journey.SLOTS, ('Q', 'E', 'R', 'GRAVITY', 'METEOR', 'DRAGON', 'CHAINS', 'SLOT9'))
        self.assertEqual(cfg.SLOT_LEVELS, (1, 1, 1, 2, 3, 4, 5, 7))
        for values in cfg.SLOT_MP, cfg.SLOT_CD, cfg.SLOT_POWER:
            self.assertEqual(len(values), 8)
            self.assertTrue(all(v>0 for v in values))
        all_active = set()
        for index,school in enumerate(journey.SCHOOLS):
            active = cfg.SLOT_IDS[school]
            all_ids = active + cfg.RESERVE_IDS[school]
            self.assertEqual(len(active), 8)
            self.assertEqual(len(set(all_ids)), len(all_ids))
            self.assertTrue(all(f'{school}_{n:02}' in room_book.SPELLS for n in all_ids))
            all_active.update(f'{school}_{n:02}' for n in active)
            keys = tuple(f'{school}_{n:02}' for n in active)
            start = index * len(room_book.PAGE_TITLES)
            keys = keys[:3] + ('SOUL', 'SWORDS') + keys[3:]
            campaign_page = start + room_book.PAGE_TITLES.index('Hành trình')
            special_page = start + room_book.PAGE_TITLES.index('Chiêu đặc biệt')
            self.assertEqual(room_book.PAGES[campaign_page], keys)
            self.assertEqual(room_book.PAGES[special_page], (f'{school}_28', f'{school}_29'))
            self.assertEqual(journey.rows(None, index), list(zip(
                journey.HOTKEYS, [training.NAMES[key] for key in keys], (1, 1, 1, 1, 1, 2, 3, 4, 5, 7),
                strict=True)))
        shop = market.Market()
        covered = []
        for book in (item for item in cfg.ITEMS if item['group']=='book'):
            shop.equipped['book'] = book['id']
            covered.extend(i for i in range(8) if shop.spell_bonus(i)>1)
        self.assertEqual(sorted(covered), list(range(8)))
        self.assertEqual(len(all_active), 64)
        self.assertNotIn(29, cfg.RESERVE_IDS['ICE'])

    def test_campaign_page_indices_and_unlock_levels(self):
        import balance_config as cfg
        import journey_spells as journey
        import room_book

        shared_starting_levels = (1, 1, 1, 1, 1)
        elemental_unlock_levels = cfg.SLOT_LEVELS[3:]
        expected_unlock_levels = shared_starting_levels + elemental_unlock_levels
        self.assertEqual(elemental_unlock_levels, (2, 3, 4, 5, 7))

        for index, school in enumerate(journey.SCHOOLS):
            with self.subTest(school=school):
                active = tuple(f'{school}_{spell_id:02}'
                               for spell_id in cfg.SLOT_IDS[school])
                expected_page = active[:3] + ('SOUL', 'SWORDS') + active[3:]
                page_index = (index * len(room_book.PAGE_TITLES)
                              + room_book.PAGE_TITLES.index('Hành trình'))
                self.assertEqual(room_book.PAGES[page_index], expected_page)

                rows = journey.rows(None, index)
                self.assertEqual(tuple(level for _, _, level in rows),
                                 expected_unlock_levels)
                self.assertEqual(tuple(level for _, _, level in rows[:5]),
                                 shared_starting_levels)
                self.assertEqual(tuple(level for _, _, level in rows[5:]),
                                 elemental_unlock_levels)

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
                key = f'{school}_{cfg.SLOT_IDS[school][slot]:02}'
                with self.subTest(school=school, action=action, spell=key):
                    spec = room_book.SPELLS[key]
                    g.spell_sequences.clear()
                    p.spell_cd.clear()
                    p.facing = -1 if slot % 2 else 1
                    # The outer enemy must remain unharmed even if a sweeping
                    # attack moves its impact center beyond the reach limit.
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
                    hits = g.spell_sequences[0]['hits']
                    self.assertEqual(len(hits),len(spec.beats))
                    self.assertTrue(all(damage > 0 for damage in hits))
                    if school == 'FIRE' and action == 'Q':
                        self.assertEqual(sum(hits), 21)
                    self.assertEqual(sum(hits),round(cfg.spell_damage(p.power) * cfg.SLOT_POWER[slot]
                                                      * cfg.SCHOOL_POWER[journey.SCHOOLS.index(school)]))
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
                    for beat, dx in zip(spec.beats,spec.offsets,strict=True):
                        previous = inside.hp
                        g.update_spell_sequences(beat - elapsed - .001)
                        self.assertEqual(inside.hp, previous, f'early damage at {beat}')
                        g.update_spell_sequences(.002)
                        elapsed = beat + .001
                        if abs(dx) < spec.radius:
                            self.assertLess(inside.hp, previous, f'missing contact at {beat}')
                        else:
                            self.assertEqual(inside.hp, previous, f'outside sweep at {beat}')
                        self.assertEqual(outside.hp, outside.max_hp)
                    after = inside.hp
                    self.assertLess(after, inside.max_hp)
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
