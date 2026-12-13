"""Dựng cảnh QA có kiểm soát; lưu game thử vào thư mục tạm."""
import os
import sys
import tempfile
from pathlib import Path
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import main as m
out=Path(__file__).resolve().parents[1]/'review'
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    m.SAVE_PATH=Path(tmp)/'save.json'
    g=m.Game()
    g.start_new_game()
    g.character_intro=7.5
    g.render()
    m.pygame.image.save(m.WINDOW,str(out/'01-intro.png'))
    g.character_intro=0.
    g.campaign.current=None
    g.campaign.queue.clear()
    g.campaign.intro_time=0
    g.player.x=400
    g.camera_x=220
    g.enemies[0].x=455
    g.enemies[1].x=500
    g.cast_spell('Q')
    g.presentation.tick(.16)
    g.damage_enemy(g.enemies[0],22,460,180)
    g.render()
    m.pygame.image.save(m.WINDOW,str(out/'02-combat.png'))
    for name in ('E','GRAVITY','SWORDS','METEOR','DASH','R'):
        g.presentation.magic_active.clear()
        g.presentation.sequences.clear()
        g.spell_sequences.clear()
        g.presentation.effects.clear()
        g.presentation.numbers.clear()
        g.lightning_arcs.clear()
        g.message_timer=0
        g.player.x=400
        g.player.mp=240
        g.player.spell_cd[name]=0
        for i,enemy in enumerate(g.enemies[:4]):
            enemy.x=470+i*25
            enemy.dead=False
            enemy.hp=enemy.max_hp=2000
        if name=='DASH':g.start_dash(1)
        else:g.cast_spell(name)
        if name in ('GRAVITY','SWORDS','METEOR'):
            moments={'GRAVITY':(.40,1.10,1.69),
                     'SWORDS':(.30,.61,1.13),
                     'METEOR':(.40,.75,.90)}[name]
            previous=0.
            for number,moment in enumerate(moments,1):
                dt=moment-previous
                g.update_spell_sequences(dt)
                g.presentation.tick(dt)
                g.render()
                m.pygame.image.save(m.WINDOW,str(out/('spell-'+name+'-'+str(number)+'.png')))
                previous=moment
        else:
            if name=='E':
                g.projectiles[-1].x+=50
                g.presentation.animate('small-explosion',g.player.x+100,190,.55)
            g.presentation.tick(.22)
            g.render()
        m.pygame.image.save(m.WINDOW,str(out/('spell-'+name+'.png')))
        g.projectiles.clear()
    g.spawn_boss()
    g.boss.dead=True
    g.open_rest_area()
    g.player.x=g.campaign.npc_x-40
    g.camera_x=g.world_w-m.BASE_W
    g.interact_npc()
    g.render()
    m.pygame.image.save(m.WINDOW,str(out/'03-merchant.png'))
    g.campaign.shop_open=False
    g.campaign.speak('Ánh sáng đã trở lại. Ta sẽ mang mảnh phong ấn đến vùng đất tiếp theo.',replace=True)
    g.render()
    m.pygame.image.save(m.WINDOW,str(out/'04-rest.png'))
    m.pygame.quit()
print(out)
