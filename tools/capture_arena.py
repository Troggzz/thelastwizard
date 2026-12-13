"""Record real combat with a disposable profile and the usual fixed simulation step."""
from capture_spell_motion import m, OUT, Image, ImageDraw, font, tempfile, Path, save_gif


def frame(g):
    g.render()
    return Image.frombytes('RGB',m.WINDOW.get_size(),m.pygame.image.tobytes(m.WINDOW,'RGB')).resize((960,540),Image.Resampling.LANCZOS)


def montage(cards, name):
    board=Image.new('RGB',(960,222*((len(cards)+1)//2)),(8,15,26))
    for i,(title,img) in enumerate(cards):
        x,y=(i%2)*480,(i//2)*222
        board.paste(img.crop((0,0,960,430)).resize((478,194),Image.Resampling.LANCZOS),(x,y+26))
        ImageDraw.Draw(board).text((x+12,y+3),title,font=font(17),fill=(240,218,167))
    board.save(OUT/name)


def advance(g,seconds):
    for _ in range(round(seconds*120)):
        g.update(1/120)


with tempfile.TemporaryDirectory() as tmp:
    m.SAVE_PATH=Path(tmp)/'save.json'
    g=m.Game()
    OUT.mkdir(exist_ok=True)
    frame(g).save(OUT/'new-menu.png')
    g.handle_key(m.pygame.K_p)
    g.handle_key(m.pygame.K_TAB)
    frame(g).save(OUT/'training.png')
    for page,filename in ((1,'trial'),(2,'myth'),(0,'standard')):
        g.trial_page=page
        cards=[]
        for code,key in zip(m.training.HOTKEYS,m.training.PAGES[page]):
            if key=='SOUL':continue
            g.handle_key(m.pygame.K_BACKSPACE)
            g.souls=m.Souls()
            for e in g.enemies:e.hp=e.max_hp=1000
            g.handle_key(ord(code.lower()))
            if page:
                assert ('frost-lab' if key=='FROST' else key.lower()) in g.presentation.sounds
            seconds={'KRAKEN':.66,'SCARAB':.69,'WOLF':.45,'BELL':.70,'CLOCK':.66,'MIRROR':.55,'SERPENT':.61,'COMET':.73,'Q':.08,'E':.28,'R':.14,'GRAVITY':1.18,'SWORDS':.79,'METEOR':.94,'DRAGON':.54,'CHAINS':.53,'PHOENIX':.49,'TIDAL':.5,'LOTUS':.72,'ECLIPSE':.62,'THORNS':.68,'FROST':.69,'QUAKE':.62,'TEMPEST':.68}.get(key,.62)
            advance(g,seconds)
            img=frame(g)
            cards.append((code+'   /   '+key,img))
            img.save(OUT/('arena-'+key+'.png'))
        montage(cards,filename+'.png')
    g.souls=m.Souls()
    g.handle_key(m.pygame.K_BACKSPACE)
    g.handle_key(m.pygame.K_c)
    advance(g,1.4)
    g.handle_key(m.pygame.K_y)
    advance(g,2.15)
    assert g.souls.charge==3
    g.handle_key(m.pygame.K_x)
    assert g.souls.ally
    frames=[]
    for i in range(34):
        if i==6:frame(g).save(OUT/'summon.png')
        frames.append(frame(g).crop((120,120,900,430)))
        advance(g,1/16)
    save_gif(frames,OUT/'summon.gif')
    g.handle_key(m.pygame.K_ESCAPE)
    g.start_new_game()
    g.character_intro=0
    g.campaign.current=None
    g.campaign.queue.clear()
    g.campaign.intro_time=0
    g.campaign.intro_safe=False
    cards=[]
    for area in range(4):
        g.area_index=area
        g.make_area()
        for hour in (0,90):
            g.time=hour
            img=frame(g)
            img.save(OUT/f'area-{area+1}-{hour}.png')
            cards.append((str(area+1)+('   /   DAY' if not hour else '   /   NIGHT'),img))
    montage(cards,'world-play.png')
    g.start_dash(1)
    frames=[]
    for i in range(18):
        frames.append(frame(g).crop((120,140,900,430)))
        advance(g,1/16)
    save_gif(frames,OUT/'dash-stick.gif')
    m.pygame.quit()
