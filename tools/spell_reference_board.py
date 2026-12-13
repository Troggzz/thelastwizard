"""Generate an honest illustrated spell reference for the twelve experimental arena effects."""
import os
import sys
from pathlib import Path
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame
import training,lab_nature,lab_celestial,lab_myth,lab_arcane
pygame.init();pygame.display.set_mode((1,1))
out=Path(__file__).resolve().parents[1]/'review';out.mkdir(exist_ok=True)
all_keys=training.TRIAL+training.MYTH[:-2]+training.MYTH[-1:]
W,H=960,740
s=pygame.Surface((W,H));s.fill((13,18,34))
font=pygame.font.SysFont('segoeui',14,bold=True);small=pygame.font.SysFont('segoeui',9)
titles=training.NAMES.copy()
for i,key in enumerate(all_keys):
    col=i%4;row=i//4;x=col*240;y=8+row*240
    art=lab_nature if key in training.TRIAL[:4] else lab_celestial if key in training.TRIAL[4:] else lab_myth if key in training.MYTH[:4] else lab_arcane
    duration=training.duration(key);hits=training.SPELLS[key][3]
    pygame.draw.rect(s,(20,29,49),(x+5,y+4,230,228),border_radius=4)
    pygame.draw.rect(s,training.SPELLS[key][2],(x+5,y+4,230,228),1,border_radius=4)
    s.blit(font.render(titles[key],True,training.SPELLS[key][2]),(x+13,y+10))
    s.blit(small.render(key+'  /  '+training.SPELLS[key][1],True,(212,222,235)),(x+13,y+31))
    surface=pygame.Surface((230,112),pygame.SRCALPHA);t=hits[0]
    art.draw(surface,key,115,106,t,-1)
    s.blit(surface,(x+5,y+48))
    cue=','.join(str(round(v,2)).replace('.',',') for v in hits)
    s.blit(small.render(f'{len(hits)} lan · va chạm {cue}s · R78',True,(235,235,231)),(x+12,y+166))
    s.blit(small.render('Hạ địch   /   xem ô chiêu để biết hiệu ứng',True,(158,179,196)),(x+12,y+183))
pygame.image.save(pygame.transform.scale(s,(1920,1480)),out/'spell-reference.png')
print(out/'spell-reference.png',len(all_keys),'spells')
pygame.quit()
