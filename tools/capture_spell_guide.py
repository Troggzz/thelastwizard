"""Capture stills from actual spell simulation, with a temporary save."""
import tempfile
from pathlib import Path
from capture_spell_motion import m, OUT, SPELLS, prepare

OUT.mkdir(exist_ok=True)
original_save=m.SAVE_PATH
with tempfile.TemporaryDirectory() as tmp:
    m.SAVE_PATH=Path(tmp)/'save.json'
    g=m.Game()
    try:
        ages={'Q':.08,'E':.35,'R':.18,'GRAVITY':1.1,
              'SWORDS':.61,'METEOR':.87,'DASH':.12,'J':.08,'DRAGON':.50,'CHAINS':.60}
        for key,_ in SPELLS:
            prepare(g,key)
            age=0.
            while age<ages[key]-1e-8:
                dt=min(1/60,ages[key]-age)
                g.update(dt)
                age+=dt
            g.render()
            m.pygame.image.save(m.WINDOW,str(OUT/('guide-'+key+'.png')))
    finally:
        if g.gesture:g.gesture.stop()
        m.SAVE_PATH=original_save
        m.pygame.quit()
print('Captured 10 individual spell images from actual simulation')
