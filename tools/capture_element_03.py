"""Matched color and monochrome VFX review sheet for skill 03, all eight schools."""
import os
from pathlib import Path
import sys

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pygame
import room_book
import room_vfx


def main():
    pygame.init()
    fonts = pygame.font.match_font('segoeui') or pygame.font.match_font('dejavusans')
    title = pygame.font.Font(fonts, 21)
    label = pygame.font.Font(fonts, 16)
    columns = ('CHUẨN BỊ','NHỊP TRÚNG 1','NHỊP TRÚNG 2','NHỊP TRÚNG 3','BÓNG ĐEN • NHỊP 3')
    cw,ch=300,250
    pad,head=18,54
    board=pygame.Surface((pad*2+cw*len(columns),head+ch*len(room_book.SCHOOLS)),pygame.SRCALPHA)
    board.fill((25,29,39))
    for col,name in enumerate(columns):
        board.blit(title.render(name,True,(242,233,208)),(pad+col*cw+8,15))
    for row,school in enumerate(room_book.SCHOOLS):
        key=f'{school}_03'
        spell=room_book.SPELLS[key]
        times=(spell.beats[0]*.45, *spell.beats, spell.beats[-1])
        for col,age in enumerate(times):
            x=pad+col*cw
            y=head+row*ch
            dark = col==len(columns)-1
            bg=(239,239,232) if dark else (43,47,58)
            pygame.draw.rect(board,bg,(x,y,cw-6,ch-5),border_radius=5)
            frame=pygame.Surface((480,270),pygame.SRCALPHA)
            room_vfx.draw(frame,key,240,200,age,1)
            if dark:
                frame.fill((0,0,0),special_flags=pygame.BLEND_RGB_MULT)
            crop=frame.subsurface(pygame.Rect(100,22,280,210))
            board.blit(crop,(x+7,y+3))
            tag=f'{room_book.SCHOOLS[school][0].upper()}  {key}  •  {age:.2f} s'
            board.blit(label.render(tag,True,(30,30,34) if dark else (248,237,207)),(x+10,y+ch-31))
    out=ROOT/'review'/'element_brief'/'03_phases_and_silhouette.png'
    out.parent.mkdir(parents=True,exist_ok=True)
    pygame.image.save(board,str(out))
    print(f'{out} {board.get_width()}x{board.get_height()}')
    pygame.quit()


if __name__=='__main__':
    main()
