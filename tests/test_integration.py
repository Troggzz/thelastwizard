import os
import sys
import tempfile
import unittest
from pathlib import Path
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import main as game
from market import ITEMS, BY_ID
from gesture_control import GestureEvent

class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original_save = game.SAVE_PATH
        game.SAVE_PATH = Path(self.tmp.name)/'save.json'
        self.g = game.Game()

    def tearDown(self):
        if self.g.gesture:
            self.g.gesture.stop()
        game.SAVE_PATH = self.original_save
        self.tmp.cleanup()

    def test_room_keeps_campaign_and_times_each_experimental_hit(self):
        g=self.g
        g.save_progress()
        original=game.SAVE_PATH.read_bytes()
        hero, enemies=g.player,g.enemies
        g.handle_key(game.pygame.K_p)
        self.assertTrue(g.training)
        g.handle_key(game.pygame.K_TAB)
        for key,name in zip(game.training.HOTKEYS,game.training.TRIAL):
            if name=='SOUL':continue
            g.handle_key(game.pygame.K_BACKSPACE)
            victim=g.enemies[2]
            victim.hp=victim.max_hp=5000
            g.handle_key(ord(key.lower()))
            self.assertEqual(g.spell_sequences[0]['key'],name)
            g.update_spell_sequences(.54)
            self.assertEqual(victim.hp,5000)
            g.update_spell_sequences(.02)
            g.render()
            strike=5000-victim.hp
            self.assertGreater(strike,0)
            g.update_spell_sequences(1.)
            self.assertEqual(5000-victim.hp,strike*len(game.training.SPELLS[name][3]))
            self.assertFalse(g.spell_sequences)
        g.player.x=690
        g.update(.1)
        self.assertFalse(g.boss_spawned)
        self.assertEqual(g.player.hp,g.player.max_hp)
        self.assertFalse(g.loot_drops)
        self.assertEqual(g.coins,0)
        g.save_progress()
        self.assertEqual(game.SAVE_PATH.read_bytes(),original)
        g.handle_key(game.pygame.K_ESCAPE)
        self.assertIs(g.player,hero)
        self.assertIs(g.enemies,enemies)
        self.assertEqual(g.state,'menu')
        self.assertFalse(g.training)

    def test_soul_recruitment_combat_and_growth(self):
        g=self.g
        g.start_new_game()
        g.character_intro=0
        g.cast_spell('SOUL')
        self.assertIsNone(g.souls.ally)
        for foe in g.enemies[:3]:
            g.damage_enemy(foe,999,foe.x,180)
            g.damage_enemy(foe,999,foe.x,180)
        self.assertEqual(g.souls.kills,3)
        g.save_progress()
        reloaded=game.Game()
        self.assertEqual(reloaded.souls.save(),g.souls.save())
        g.apply_gesture(GestureEvent('SOUL','two'))
        ally=g.souls.ally
        self.assertEqual((ally.kind,ally.hp,ally.damage),(foe.kind,(foe.max_hp+1)//2,(foe.damage+1)//2))
        self.assertEqual(g.souls.charge,0)
        victim=g.enemies[3]
        victim.x=ally.x+12
        victim.hp=1
        g.souls.tick(g,.55)
        g.souls.tick(g,.16)
        self.assertTrue(victim.dead)
        self.assertEqual(g.souls.kills,3)
        self.assertEqual(g.souls.charge,0)
        for e in g.enemies[4:9]:g.damage_enemy(e,999,e.x,180)
        self.assertEqual(g.souls.percent,60)
        self.assertGreater(ally.max_hp,foe.max_hp//2)
        g.souls.hurt(g,1)
        self.assertEqual(ally.hp,ally.max_hp-1)
        g.souls.hurt(g,999)
        self.assertIsNone(g.souls.ally)

    def test_intro_shop_gesture_save_and_portal(self):
        g = self.g
        g.start_new_game()
        self.assertEqual(g.state,'play')
        self.assertIsNotNone(g.campaign.current)
        g.handle_key(game.pygame.K_ESCAPE)
        g.update(1.01)
        g.handle_key_up(game.pygame.K_ESCAPE)
        self.assertEqual(g.state,'elements')
        g.handle_key(game.pygame.K_RETURN)
        self.assertEqual(g.school,'FIRE')
        g.open_rest_area()
        self.assertEqual(g.state,'play')
        g.player.x = g.campaign.npc_x
        g.apply_gesture(GestureEvent('interact','navigation'))
        self.assertTrue(g.campaign.shop_open)
        mana = g.player.mp
        g.apply_gesture(GestureEvent('Q','one'))
        self.assertEqual(g.player.mp,mana)
        armor = BY_ID['armor']
        gold = g.coins = armor['price'] + 3
        g.market_index = ITEMS.index(armor)
        g.apply_gesture(GestureEvent('menu_confirm','menu'))
        self.assertEqual(g.coins,gold-armor['price'])
        self.assertEqual(g.player.defense,armor['stats']['defense'])
        g.save_progress()
        reloaded = game.Game()
        self.assertIn('armor',reloaded.campaign.owned)
        self.assertEqual(reloaded.player.defense,armor['stats']['defense'])
        self.assertEqual(reloaded.player.power,g.player.power)
        self.assertEqual(reloaded.player.hp,g.player.hp)
        g.apply_gesture(GestureEvent('menu_back','menu'))
        self.assertFalse(g.campaign.shop_open)
        g.player.x = g.portal_x
        g.update(.016)
        self.assertEqual(g.area_index,1)
        self.assertEqual(g.state,'play')
        self.assertFalse(g.campaign.merchant_ready)

    def test_all_chapters_render_and_spells_feedback(self):
        g = self.g
        g.start_new_game()
        for area in range(4):
            g.area_index = area
            g.make_area()
            g.campaign.begin(area)
            g.render()
            for spell in ('Q','E','R'):
                g.player.spell_cd[spell]=0
                g.player.mp=240
                g.cast_spell(spell)
            self.assertGreater(len(g.presentation.effects),0)
            g.open_rest_area()
            g.player.x=g.campaign.npc_x-30
            g.camera_x=g.world_w-game.BASE_W
            g.interact_npc()
            g.render()
        self.assertTrue({'storm','flame','void','blink','void-rupture','fire-impact','gravity','gravity-collapse','sword-summon','sword-hit','meteor-charge','meteor-impact'} <= set(g.presentation.sounds))

    def test_pause_stops_thoughts_and_boss_reload_restores_merchant(self):
        g=self.g
        g.start_new_game()
        g.state='pause'
        remaining=g.campaign.remaining
        g.update(1)
        self.assertEqual(g.campaign.remaining,remaining)
        g.state='play'
        g.bosses_defeated=1
        g.open_rest_area()
        g.save_progress()
        reloaded=game.Game()
        self.assertEqual(reloaded.state,'menu')
        self.assertTrue(reloaded.campaign.merchant_ready)
        self.assertIsNotNone(reloaded.portal_x)

    def test_reading_opening_does_not_get_player_killed(self):
        g=self.g
        g.start_new_game()
        hp=g.player.hp
        for i in range(500):
            g.update(.02)
        self.assertEqual(g.player.hp,hp)

    def test_analog_joystick_keeps_full_spell_direction(self):
        class FakeHand:
            def set_context(self,active,*,menu=None): self.context = active,menu
            def poll(self): return []
            def snapshot(self): return {'move':.2}
            def stop(self): pass
        g=self.g
        g.start_new_game()
        g.gesture=FakeHand()
        g.character_intro=0.
        g.update(.016)
        self.assertEqual(g.gesture.context,(True,None))
        self.assertEqual(g.player.facing,1)
        g.cast_spell('E')
        self.assertEqual(g.projectiles[-1].vx,145)

    def prepare_spell_target(self, offset):
        g=self.g
        g.start_new_game()
        g.character_intro=0.
        g.campaign.intro_safe=False
        g.player.mp=240
        target=g.enemies[0]
        g.enemies=[target]
        target.x=g.player.x+offset-6
        target.y=181
        target.hp=target.max_hp=2000
        return g,target

    def test_gravity_pulls_then_implodes_and_skips_dead(self):
        import copy
        g,target=self.prepare_spell_target(185)
        dead=copy.copy(target)
        dead.dead=True
        dead.x+=10
        g.enemies.append(dead)
        original_dead=(dead.x,dead.hp)
        g.cast_spell('GRAVITY')
        center=g.spell_sequences[-1]['x']
        distance=abs(target.x+6-center)
        hp=target.hp
        mana=g.player.mp
        g.cast_spell('GRAVITY')
        self.assertEqual(g.player.mp,mana)
        self.assertEqual(len(g.spell_sequences),1)
        g.update_spell_sequences(.40)
        self.assertLess(abs(target.x+6-center),distance)
        self.assertEqual(target.hp,hp)
        self.assertEqual((dead.x,dead.hp),original_dead)
        g.update_spell_sequences(1.26)
        self.assertLess(target.hp,hp)
        hp=target.hp
        g.update_spell_sequences(.5)
        self.assertEqual(target.hp,hp)
        self.assertFalse(g.spell_sequences)

    def test_sword_waves_hit_only_on_visible_impact_times(self):
        g,target=self.prepare_spell_target(125)
        hp=target.hp
        g.cast_spell('SWORDS')
        self.assertEqual(target.hp,hp)
        g.update_spell_sequences(.54)
        self.assertEqual(target.hp,hp)
        g.update_spell_sequences(.02)
        first_damage=hp-target.hp
        self.assertGreater(first_damage,0)
        g.update_spell_sequences(.10)
        self.assertEqual(hp-target.hp,first_damage)
        g.update_spell_sequences(1.0)
        self.assertEqual(hp-target.hp,first_damage*8)
        g.update_spell_sequences(1.)
        self.assertEqual(hp-target.hp,first_damage*8)
        self.assertFalse(g.spell_sequences)

    def test_meteor_has_telegraph_before_damage_and_hits_boss(self):
        g,target=self.prepare_spell_target(145)
        g.spawn_boss()
        g.boss.x=g.player.x+145-15
        g.boss.hp=g.boss.max_hp=2000
        hp=target.hp
        boss_hp=g.boss.hp
        g.cast_spell('METEOR')
        mana=g.player.mp
        g.cast_spell('METEOR')
        self.assertEqual(g.player.mp,mana)
        g.update_spell_sequences(.84)
        self.assertEqual(target.hp,hp)
        self.assertEqual(g.boss.hp,boss_hp)
        g.update_spell_sequences(.02)
        self.assertLess(target.hp,hp)
        self.assertLess(g.boss.hp,boss_hp)
        hp=target.hp
        g.update_spell_sequences(1.)
        self.assertEqual(target.hp,hp)

    def test_removed_spells_stay_unavailable_and_stick_blinks_instantly(self):
        g,target=self.prepare_spell_target(100)
        g.player.hp=10
        mp=g.player.mp
        for key in ('ICE','WIND','HEAL','BLINK'):
            g.cast_spell(key)
        self.assertEqual(g.player.mp,mp)
        self.assertEqual(g.player.hp,10)
        self.assertFalse(g.spell_sequences)
        x=g.player.x
        g.handle_key(game.pygame.K_v)
        self.assertEqual(g.player.dash_time,0)
        g.apply_gesture(GestureEvent('dash_right','navigation'))
        self.assertEqual(g.player.mp,mp)
        self.assertEqual(g.player.x,x+110)
        self.assertEqual(g.player.dash_time, 0)
        self.assertGreater(g.player.dash_cd, 0)
        g.apply_gesture(GestureEvent('dash_left','navigation'))
        g.update_dash(.24)
        self.assertEqual(g.player.x,x+110)
        self.assertGreater(g.player.invuln,0)
        g.render()

    def test_dash_locks_direction_clamps_and_cannot_repeat_on_cooldown(self):
        g,target=self.prepare_spell_target(180)
        x=g.player.x
        g.start_dash(1)
        mana=g.player.mp
        g.start_dash(-1)
        self.assertEqual(g.player.mp,mana)
        g.player.facing=-1
        g.update_dash(.12)
        self.assertGreater(g.player.x,x)
        g.update_dash(.5)
        self.assertEqual(g.player.x,x+110)
        g.player.dash_cd=0
        g.player.x=3
        g.player.facing=-1
        g.start_dash(-1)
        g.update_dash(.5)
        self.assertEqual(g.player.x,0)

    def test_dragon_waits_for_strike_and_hits_once(self):
        g,target=self.prepare_spell_target(180)
        hp=target.hp
        mana=g.player.mp
        g.cast_spell('DRAGON')
        self.assertEqual(g.player.mp,mana-36)
        self.assertEqual(target.hp,hp)
        mana=g.player.mp
        g.cast_spell('DRAGON')
        self.assertEqual(g.player.mp,mana)
        g.update_spell_sequences(.649)
        self.assertEqual(target.hp,hp)
        g.update_spell_sequences(.002)
        self.assertLess(target.hp,hp)
        after=target.hp
        g.update_spell_sequences(1.)
        self.assertEqual(target.hp,after)
        self.assertFalse(g.spell_sequences)

    def test_chains_root_living_mobs_on_contact_and_skip_dead(self):
        import copy
        g,target=self.prepare_spell_target(120)
        dead=copy.copy(target)
        dead.dead=True
        dead.hp=0
        g.enemies.append(dead)
        hp=target.hp
        g.cast_spell('CHAINS')
        g.update_spell_sequences(.449)
        self.assertEqual(target.hp,hp)
        self.assertEqual(target.frozen,0)
        g.update_spell_sequences(.002)
        self.assertLess(target.hp,hp)
        self.assertGreaterEqual(target.frozen,1.)
        self.assertEqual(dead.hp,0)
        self.assertEqual(dead.frozen,0)
        after=target.hp
        g.update_spell_sequences(1.2)
        self.assertEqual(target.hp,after)
        self.assertFalse(g.spell_sequences)

    def test_spell_and_visual_clocks_pause_together_and_clear_on_area(self):
        g,target=self.prepare_spell_target(145)
        g.cast_spell('METEOR')
        def ages():
            return (g.spell_sequences[0]['age'],g.presentation.sequences[0]['age'])
        self.assertEqual(ages(),(0.,0.))
        g.state='pause'
        g.update(.10)
        self.assertEqual(ages(),(0.,0.))
        g.state='play'
        g.campaign.shop_open=True
        g.update(.10)
        self.assertEqual(ages(),(0.,0.))
        g.campaign.shop_open=False
        g.presentation.freeze=.20
        g.update(.01)
        self.assertEqual(ages(),(0.,0.))
        g.campaign.shop_open=False
        g.presentation.freeze=0.
        g.update(.05)
        self.assertAlmostEqual(ages()[0],.05)
        self.assertEqual(ages()[0],ages()[1])
        g.make_area()
        self.assertFalse(g.spell_sequences)
        self.assertFalse(g.presentation.sequences)

    def test_storm_hits_forward_target_without_bullet(self):
        g=self.g
        g.start_new_game()
        target=g.enemies[0]
        target.x=g.player.x+100
        hp=target.hp
        g.cast_spell('Q')
        self.assertLess(target.hp,hp)
        self.assertEqual(len(g.projectiles),0)
        self.assertTrue(any(e[0]=='lightning-strike' for e in g.presentation.magic_active))

    def test_legacy_effect_ages_and_clears_between_areas(self):
        g,target=self.prepare_spell_target(30)
        g.cast_spell('Q')
        self.assertTrue(any(e['key']=='Q' for e in g.presentation.legacy_active))
        g.presentation.tick(.30)
        self.assertAlmostEqual(g.presentation.legacy_active[0]['age'],.30)
        g.presentation.tick(.51)
        self.assertFalse(g.presentation.legacy_active)
        g.player.spell_cd['Q']=0
        g.cast_spell('Q')
        g.make_area()
        self.assertFalse(g.presentation.legacy_active)

    def test_fireball_real_collision_has_impact_and_expiry_does_not(self):
        g,target=self.prepare_spell_target(85)
        target.speed=0.
        target.attack_cooldown=100.
        g.cast_spell('E')
        hp=target.hp
        self.assertFalse(any(e['key']=='FIRE_HIT' for e in g.presentation.legacy_active))
        for i in range(50):
            g.update(.01)
            if any(e['key']=='FIRE_HIT' for e in g.presentation.legacy_active):break
        self.assertLess(target.hp,hp)
        self.assertTrue(any(e['key']=='FIRE_HIT' for e in g.presentation.legacy_active))
        g.presentation.legacy_active.clear()
        g.presentation.freeze=0.
        g.enemies.clear()
        g.projectiles.clear()
        g.player.spell_cd['E']=0
        g.player.mp=240
        g.cast_spell('E')
        g.projectiles[-1].life=.005
        g.update(.01)
        self.assertFalse(g.projectiles)
        self.assertFalse(any(e['key']=='FIRE_HIT' for e in g.presentation.legacy_active))

    def test_staff_damage_waits_for_contact_and_occurs_once(self):
        from melee_animation import CONTACT, DURATION
        g,target=self.prepare_spell_target(35)
        hp=target.hp
        g.use_attack()
        self.assertEqual(target.hp,hp)
        self.assertFalse(g.presentation.numbers)
        g.update_melee(CONTACT-.001)
        self.assertEqual(target.hp,hp)
        g.update_melee(.002)
        self.assertLess(target.hp,hp)
        after=target.hp
        self.assertEqual(len(g.presentation.numbers),1)
        g.update_melee(DURATION)
        self.assertEqual(target.hp,after)
        self.assertEqual(len(g.presentation.numbers),1)

    def test_staff_locks_direction_until_contact(self):
        import copy
        from melee_animation import CONTACT
        g,front=self.prepare_spell_target(35)
        behind=copy.copy(front)
        behind.x=g.player.x-35-6
        g.enemies.append(behind)
        front_hp,behind_hp=front.hp,behind.hp
        g.player.facing=1
        g.use_attack()
        self.assertEqual(g.player.attack_facing,1)
        g.player.facing=-1
        g.update_melee(CONTACT+.001)
        self.assertLess(front.hp,front_hp)
        self.assertEqual(behind.hp,behind_hp)
        self.assertEqual(g.player.attack_facing,1)

    def test_staff_whiff_has_no_impact(self):
        from melee_animation import DURATION
        g,target=self.prepare_spell_target(180)
        hp=target.hp
        g.use_attack()
        g.update_melee(DURATION)
        self.assertEqual(target.hp,hp)
        self.assertFalse(g.presentation.numbers)
        self.assertFalse(any(effect[5]=='hit' for effect in g.presentation.effects))
        self.assertNotIn('hit',g.presentation.last_sound)
        self.assertNotIn('heavy',g.presentation.last_sound)

    def test_character_reveal_freezes_world_then_dismisses(self):
        g=self.g
        g.start_new_game()
        x=g.player.x
        remaining=g.campaign.remaining
        g.update(2.)
        self.assertEqual(g.player.x,x)
        self.assertEqual(g.campaign.remaining,remaining)
        self.assertEqual(g.character_intro,8.)
        g.render()
        g.handle_key(game.pygame.K_RETURN)
        self.assertEqual(g.character_intro,7.5)
        g.handle_key_up(game.pygame.K_RETURN)
        g.handle_key(game.pygame.K_ESCAPE)
        g.update(1.01)
        g.handle_key_up(game.pygame.K_ESCAPE)
        self.assertEqual(g.character_intro,0.)
        self.assertEqual(g.state,'elements')
        g.handle_key(game.pygame.K_RETURN)
        self.assertEqual(g.state,'play')
        self.assertEqual(g.player.x,x)

    def test_offscreen_epilogue_waits_and_final_continue_keeps_shop(self):
        g=self.g
        g.start_new_game()
        g.area_index=3
        g.bosses_defeated=4
        g.needs_element=False
        g.school='FIRE'
        g.open_rest_area()
        remaining=g.campaign.remaining
        g.update(1)
        self.assertEqual(g.campaign.remaining,remaining)
        g.save_progress()
        reloaded=game.Game()
        reloaded.lobby_selection=1
        reloaded.start_lobby_choice()
        self.assertEqual(reloaded.state,'play')
        self.assertTrue(reloaded.campaign.merchant_ready)

if __name__=='__main__':
    unittest.main()
