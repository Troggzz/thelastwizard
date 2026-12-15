"""Campaign school picker, drawn on the same logical canvas as the world."""
from functools import lru_cache
from pathlib import Path
from math import sin
import sys

import pygame as pg
from control_bindings import key_label
from room_book import SCHOOLS


ORDER = tuple(SCHOOLS)
BACK = pg.Rect(388, 7, 79, 18)
TRY = pg.Rect(17, 221, 158, 25)
CONFIRM = pg.Rect(185, 221, 278, 25)
PREV = pg.Rect(5, 47, 25, 48)
NEXT = pg.Rect(450, 47, 25, 48)
NIGHT = (13, 16, 34)
CREAM = (255, 243, 207)
QUIET = (177, 186, 215)
PROFILES = {
    'FIRE': ('Nổ hất văng cả nhóm', 'Dễ đẩy địch khỏi tầm'),
    'ICE': ('Đóng băng mục tiêu', 'Vùng băng hẹp'),
    'STORM': ('Giật tê, ra chiêu nhanh', 'Cần căn nhịp liên tục'),
    'WATER': ('Đẩy lùi trên diện rộng', 'Triều lên chậm'),
    'WIND': ('Gom địch trên diện rộng', 'Phải căn tâm lốc'),
    'EARTH': ('Làm choáng, chặn áp sát', 'Mất thời gian vận phép'),
    'LIGHT': ('Phá giáp đối thủ', 'Cần giữ địch trong vùng sáng'),
    'DARK': ('Hút và khóa mục tiêu', 'Phạm vi hút hẹp'),
}


def _blend(a, b, k):
    return tuple(round(x + (y-x)*k) for x, y in zip(a,b))


@lru_cache(maxsize=8)
def _portrait(school):
    sheet = pg.image.load(str(Path(__file__).parent/'assets'/'familiars'/(school.lower()+'.png')))
    w, h = sheet.get_width()//4, sheet.get_height()//3
    cell = sheet.subsurface((0, h*2, w, h))
    return cell.subsurface(cell.get_bounding_rect(min_alpha=24)).copy()


def _motion(g):
    t = min(1., max(0., (g.time-getattr(g,'_element_change',-1.))/.23))
    return getattr(g,'_element_shift',0.) * (1.-t)**3


def select(g, index):
    old = g.element_index
    index %= len(ORDER)
    if index != old:
        delta = (index-old+4)%8-4
        g._element_shift = _motion(g) + delta
        g._element_change = g.time
        g.element_index = index


def cards(g):
    offset = _motion(g)
    for i in range(len(ORDER)):
        d = (i-g.element_index+offset+4)%8-4
        if abs(d) > 2.35:
            continue
        focus = max(0., 1.-abs(d))
        x = round(240 + 78*d + 13*min(1.,max(-1.,d)))
        box = pg.Rect(0,0,70+round(25*focus),62+round(15*focus))
        box.center = (x, 73-round(6*focus))
        yield i, box, focus


def click(g, position):
    for rect, action in ((TRY,'try'), (CONFIRM,'confirm'), (BACK,'back')):
        if rect.collidepoint(position):
            return action
    for rect, delta in ((PREV,-1), (NEXT,1)):
        if rect.collidepoint(position):
            select(g, g.element_index + delta)
            return 'move'
    for i, rect, _ in cards(g):
        if rect.collidepoint(position):
            select(g, i)
            return 'move'
    return None


def _illustrate(s, g, m, i, r, focus):
    name, _, ink, *_ = SCHOOLS[ORDER[i]]
    edge = _blend((57,65,98),ink,.28+.72*focus)
    pg.draw.rect(s, (6,7,21), r.move(0,3), border_radius=5)
    pg.draw.rect(s, _blend(NIGHT, ink, .10+.09*focus), r, border_radius=5)
    pg.draw.rect(s, edge, r, 1, border_radius=5)
    cx,cy = r.centerx,r.centery-6
    pg.draw.circle(s, _blend(NIGHT,ink,.24+.14*focus), (cx,cy), r.h//3, 1)
    tile = _portrait(ORDER[i])
    size = r.h-19
    scale = size/max(tile.get_size())
    pic = pg.transform.scale(tile, (round(tile.get_width()*scale),round(tile.get_height()*scale)))
    if focus < 1.:
        pic.fill((_blend((175,167,199),(255,255,255),focus)), special_flags=pg.BLEND_RGB_MULT)
    s.blit(pic, pic.get_rect(center=(cx,cy+round(1.4*focus*sin(3*g.time)))))
    if focus > .6:
        pg.draw.line(s, ink, (r.x+8,r.y+1),(r.right-9,r.y+1))
        pg.draw.polygon(s, ink, ((cx-4,r.bottom-1),(cx+4,r.bottom-1),(cx,r.bottom+3)))
    if 45 <= cx <= 435:
        m.draw_text(s,name.upper(),cx,r.bottom-9,CREAM if focus>.5 else ink,m.FONT_SMALL,True)


def _lock(s, x, y):
    ink = (236, 174, 108)
    pg.draw.circle(s,ink,(x+3,y+2),3,1)
    pg.draw.rect(s,ink,(x-1,y+2,9,6),border_radius=1)
    s.fill(NIGHT,(x+3,y+4,1,2))


def draw(g, s):
    from journey_spells import rows, SLOT_KEYS
    m = sys.modules[type(g).__module__]
    text = m.draw_text
    school = ORDER[g.element_index]
    name, _, ink, *_ = SCHOOLS[school]
    s.fill(NIGHT)
    s.fill((20,25,49),(0,0,480,27))
    text(s,'CHỌN NGUYÊN TỐ',15,5,CREAM,m.FONT_MED)
    text(s,f'Màn {g.area_index+1}    ·    Cấp {g.player.level}    ·    {g.coins} xu', 255,14,QUIET,m.FONT_TINY,True)
    pg.draw.rect(s,(75,85,111),BACK,1,border_radius=4)
    text(s,f"{key_label(g,pg.K_ESCAPE,'menu')}   Quay lại",*BACK.center,QUIET,m.FONT_SMALL,True)
    for i,r,focus in cards(g):
        _illustrate(s,g,m,i,r,focus)
    for arrow,d in ((PREV,-1),(NEXT,1)):
        x,y = arrow.center
        pg.draw.rect(s,NIGHT,arrow)
        pg.draw.lines(s,ink,False,[(x-d*3,y-7),(x+d*4,y),(x-d*3,y+7)],3)
    good,bad = PROFILES[school]
    text(s,'Mạnh   '+good,125,119,(146,238,201),m.FONT_TINY,True)
    text(s,'Yếu   '+bad,355,119,(255,190,155),m.FONT_TINY,True)
    for i,(key,label,level) in enumerate(rows(g,g.element_index)):
        x,y = 16+(i//5)*229,129+(i%5)*18
        unlocked = g.player.level >= level
        shared = key not in SLOT_KEYS
        accent = (110,241,201) if shared else ink
        pg.draw.rect(s, (27,35,59) if unlocked else (23,26,47),(x,y,219,16),border_radius=3)
        binding = key_label(g,key)
        width = 19 if len(binding)<5 else 26
        pg.draw.rect(s, _blend(NIGHT,accent,.3 if unlocked else .10),(x+2,y+1,width,14),border_radius=2)
        font = m.FONT_SMALL if len(binding)==1 else m.FONT_TINY if len(binding)==2 else m.FONT_HUD
        text(s,binding,x+2+width//2,y+8,accent if unlocked else QUIET,font,True)
        text(s,label,x+8+width,y+2,CREAM if unlocked else QUIET,m.FONT_TINY)
        if shared:
            text(s,'Chung',x+153,y+8,accent,m.FONT_TINY,True)
        elif not unlocked:
            _lock(s,x+168,y+5)
        text(s,f'Cấp {level}',x+196,y+8,(160,231,201) if unlocked else (240,189,138),m.FONT_TINY,True)
    pg.draw.rect(s,(33,45,74),TRY,border_radius=4)
    pg.draw.rect(s,(92,110,143),TRY,1,border_radius=4)
    text(s,f"{key_label(g,pg.K_p,'menu')}    Thử trong phòng tập",*TRY.center,CREAM,m.FONT_SMALL,True)
    pg.draw.rect(s,ink,CONFIRM,border_radius=4)
    text(s,f"{key_label(g,pg.K_RETURN,'menu')}    Chọn hệ {name}",*CONFIRM.center,NIGHT,m.FONT,True,False)
    left, right = (key_label(g,k,'menu') for k in (pg.K_LEFT,pg.K_RIGHT))
    text(s,f'{left}  {right}   Đổi hệ      ·      Cấp 1 có 3 phép riêng và 2 phép chung',240,257,QUIET,m.FONT_TINY,True)
