"""Capture actual game motion, without fabricated impacts or the real save."""
import os
import sys
import tempfile
from pathlib import Path
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image, ImageDraw, ImageFont
import main as m

OUT=Path(__file__).resolve().parents[1]/'review'
SPELLS=(('Q','CHAIN LIGHTNING'),('E','FIREBALL'),
        ('R','VOID NOVA'),('DASH','ARCANE DASH'),('J','STAFF STRIKE'),
        ('GRAVITY','GRAVITY WELL'),('SWORDS','THOUSAND SWORDS'),('METEOR','METEOR STRIKE'),
        ('DRAGON','THUNDER DRAGON'),('CHAINS','SOUL CHAINS'))
FPS=16
CROP=(60,15,440,215)

def prepare(g,key):
    g.start_new_game()
    g.character_intro=0.
    g.campaign.current=None
    g.campaign.queue.clear()
    g.campaign.intro_time=0.
    g.campaign.intro_safe=False
    for name in ('magic_active','effects','numbers','sequences','legacy_active'):
        values=getattr(g.presentation,name,None)
        if values is not None:values.clear()
    g.presentation.freeze=0.
    g.presentation.last_sound.clear()
    g.spell_sequences.clear()
    g.lightning_arcs.clear()
    g.spell_effects.clear()
    g.particles.clear()
    g.player.x=400
    g.player.y=178
    g.player.facing=1
    g.player.mp=240
    g.player.hp=g.player.max_hp
    g.player.invuln=0.
    # Export a clean world view; keep gameplay and all combat rendering intact.
    g.draw_hud=lambda surface:None
    g.camera_x=g.player.x-m.BASE_W*.42
    g.enemies=g.enemies[:3]
    offset={'J':30,'R':65,'E':85,'Q':100,
            'GRAVITY':145,'SWORDS':125,'METEOR':145,'DASH':190,'DRAGON':180,'CHAINS':120}[key]
    for i,e in enumerate(g.enemies):
        e.x=g.player.x+offset+i*22
        e.y=181
        e.hp=e.max_hp=2000
        e.dead=False
        e.speed=0.
        e.damage=0
        e.attack_cooldown=100.
    if key=='J':g.use_attack()
    elif key=='DASH':g.start_dash(1)
    else:g.cast_spell(key)

def snapshot(g):
    g.render()
    raw=Image.frombytes('RGB',(m.BASE_W,m.BASE_H),m.pygame.image.tobytes(m.CANVAS,'RGB'))
    return raw.crop(CROP).resize((760,400),Image.Resampling.NEAREST)

def font(size):
    for path in ('C:/Windows/Fonts/consolab.ttf','C:/Windows/Fonts/arialbd.ttf'):
        if Path(path).exists():return ImageFont.truetype(path,size)
    return ImageFont.load_default()

def label(image,title,seconds):
    card=Image.new('RGB',(image.width,image.height+34),(9,13,28))
    card.paste(image,(0,34))
    ImageDraw.Draw(card).text((12,5),title+'   '+format(seconds,'.2f')+'s',font=font(21),fill=(226,234,255))
    return card

def record_spell(g,key,title,duration):
    prepare(g,key)
    frames=[]
    age=0.
    for index in range(round(duration*FPS)+1):
        target=index/FPS
        while age+1e-8<target:
            dt=min(1/60,target-age)
            g.update(dt)
            age+=dt
        frames.append(label(snapshot(g),key+' / '+title,target))
    return frames

def save_gif(frames,path):
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=round(1000/FPS),loop=0,optimize=False,disposal=2)

def board_frame(collection,index,keys,columns=2):
    width,height=380,217
    rows=(len(keys)+columns-1)//columns
    result=Image.new('RGB',(columns*width,rows*height),(8,11,23))
    for n,key in enumerate(keys):
        frames=collection[key]
        image=frames[min(index,len(frames)-1)].resize((width,height),Image.Resampling.NEAREST)
        result.paste(image,((n%columns)*width,(n//columns)*height))
    return result

def run():
    OUT.mkdir(exist_ok=True)
    original_save=m.SAVE_PATH
    with tempfile.TemporaryDirectory() as tmp:
        m.SAVE_PATH=Path(tmp)/'save.json'
        g=m.Game()
        collection={}
        try:
            for key,title in SPELLS:
                frames=record_spell(g,key,title,2.2 if key in ('GRAVITY','SWORDS','METEOR') else 1.5)
                collection[key]=frames
                save_gif(frames,OUT/('motion-'+key+'.gif'))
            old=[key for key,_ in SPELLS[:5]]
            save_gif([board_frame(collection,i,old) for i in range(25)],OUT/'preview-old-spells.gif')
            keys=[key for key,_ in SPELLS]
            save_gif([board_frame(collection,i,keys,3) for i in range(36)],OUT/'preview-all-spells.gif')
            moments={'Q':(.06,.18,.55),'E':(.06,.55,1.1),
                     'R':(.06,.22,.85),'DASH':(.06,.20,.55),'J':(.0,.12,.30)}
            contact=Image.new('RGB',(1140,217*len(old)),(8,11,23))
            for row,key in enumerate(old):
                for col,seconds in enumerate(moments[key]):
                    frame=collection[key][round(seconds*FPS)].resize((380,217),Image.Resampling.NEAREST)
                    contact.paste(frame,(col*380,row*217))
            contact.save(OUT/'contact-old-spells.png')
        finally:
            if g.gesture:g.gesture.stop()
            m.SAVE_PATH=original_save
            m.pygame.quit()
    print('Saved 10 motion GIFs, 2 animated boards and contact-old-spells.png to',OUT)

if __name__=='__main__':run()
