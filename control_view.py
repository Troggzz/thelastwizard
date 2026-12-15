"""In-game controls table. The host validates and persists returned changes."""
from functools import lru_cache
import sys

import pygame as pg


INK = (12, 16, 34)
PANEL = (24, 31, 54)
EDGE = (60, 75, 104)
WHITE = (247, 243, 230)
MUTED = (173, 190, 218)
MINT = (113, 231, 200)
GOLD = (255, 210, 128)
PAGE = 7
BACK = pg.Rect(391, 6, 76, 19)
RESET = pg.Rect(13, 222, 101, 21)
PREV = pg.Rect(337, 222, 35, 21)
NEXT = pg.Rect(432, 222, 35, 21)
APPLY = pg.Rect(368, 222, 99, 21)
LESS = pg.Rect(122, 222, 23, 21)
MORE = pg.Rect(337, 222, 23, 21)
ACCEPT = (pg.K_RETURN, pg.K_KP_ENTER, pg.K_SPACE)


def _groups(rows):
    return list(dict.fromkeys(row['group'] for row in rows))


def _tab(i, count):
    return pg.Rect(13+i*454//count, 32, 454//count-2, 18)


def _line(i):
    return pg.Rect(13, 70+i*18, 454, 17)


@lru_cache(maxsize=8)
def _font(height):
    font = pg.font.Font(pg.font.match_font('segoeui') or pg.font.match_font('arial'), height*4)
    font.set_bold(True)
    return font


@lru_cache(maxsize=512)
def _fit(text, width, height):
    font = _font(height)
    if font.size(text)[0] <= 4*width:
        return text
    while text and font.size(text+'…')[0] > 4*width:
        text = text[:-1]
    return text.rstrip()+'…'


class ControlView:
    def __init__(self):
        self.group = self.index = self.choice = 0
        self.column = 'key'
        self.focus = 'row'
        self.mode = 'browse'
        self.message = ''

    @property
    def capture(self):
        return self.mode == 'capture'

    def _items(self, rows):
        groups = _groups(rows)
        if not groups:
            return []
        self.group %= len(groups)
        items = [r for r in rows if r['group'] == groups[self.group]]
        self.index %= len(items)
        return items

    def _change_group(self, delta, rows):
        self.group = (self.group+delta) % max(1, len(_groups(rows)))
        self.index = 0
        self.message = ''

    def _page(self, delta, rows):
        count = len(self._items(rows))
        self.index = ((self.index//PAGE+delta) % max(1,(count+PAGE-1)//PAGE))*PAGE
        self.focus = 'row'
        self.message = ''

    def _step(self, delta, rows):
        items = self._items(rows)
        if not items:
            return
        self.message = ''
        if self.mode == 'picker':
            self.choice = (self.choice+delta) % len(items[self.index]['options'])
        elif self.mode == 'browse':
            if self.focus == 'tabs':
                self._change_group(delta,rows)
            else:
                self.focus = 'row'
                self.index = (self.index+delta) % len(items)

    def wheel(self, delta, rows):
        if delta and self.mode in ('browse','picker'):
            self._step(-1 if delta>0 else 1,rows)

    def _back(self):
        self.message = ''
        if self.mode != 'browse':
            self.mode = 'browse'
        else:
            return ('close',)

    def _activate(self, rows):
        self.message = ''
        if self.mode == 'reset':
            self.mode, self.focus = 'browse', 'row'
            return ('reset',)
        if self.capture:
            return
        if self.focus == 'tabs':
            self.focus = 'row'
            return
        if self.focus == 'reset':
            self.mode = 'reset'
            return
        items = self._items(rows)
        if not items:
            return
        row = items[self.index]
        options = row['options']
        if self.mode == 'picker':
            self.mode = 'browse'
            return ('hand',row['id'],options[self.choice][0])
        if self.column == 'key' and row['key']:
            self.mode = 'capture'
        elif self.column == 'hand' and options:
            self.choice = next((i for i,(token,_) in enumerate(options) if token == row['selected']),0)
            self.mode = 'picker'
        else:
            self.message = 'Ô này chỉ để xem. Chọn ô khác để thay đổi.'

    def key(self, key, rows):
        if key == pg.K_ESCAPE:
            return self._back()
        if self.capture:
            self.mode = 'browse'
            return ('key',self._items(rows)[self.index]['id'],key)
        if key in ACCEPT:
            return self._activate(rows)
        if self.mode == 'reset':
            return
        if key in (pg.K_UP,pg.K_DOWN,pg.K_LEFT,pg.K_RIGHT):
            delta = -1 if key in (pg.K_UP,pg.K_LEFT) else 1
            if self.mode == 'picker' or key in (pg.K_UP,pg.K_DOWN):
                self._step(delta,rows)
            else:
                self.column = 'key' if delta < 0 else 'hand'
                self.focus, self.message = 'row', ''
        elif self.mode == 'browse':
            if key == pg.K_TAB:
                self._change_group(1,rows)
                self.focus = 'row'
            elif key in (pg.K_PAGEUP,pg.K_PAGEDOWN):
                self._page(-1 if key==pg.K_PAGEUP else 1,rows)
            elif key == pg.K_F5:
                self.mode, self.message = 'reset', ''

    def gesture(self, action, rows):
        if action == 'menu_back':
            return self._back()
        if self.capture:
            return
        self.column = 'hand'
        if action == 'menu_confirm':
            return self._activate(rows)
        if action not in ('menu_left','menu_right') or self.mode == 'reset':
            return
        delta = -1 if action == 'menu_left' else 1
        items = self._items(rows)
        # Swiping up the table reaches tabs, swiping past the last row reaches reset.
        if self.mode == 'browse' and self.focus == 'reset':
            self.focus = 'tabs' if delta>0 else 'row'
        elif self.mode == 'browse' and self.focus == 'row' and not 0 <= self.index+delta < len(items):
            self.focus = 'tabs' if delta<0 else 'reset'
            self.message = ''
        else:
            self._step(delta,rows)

    def click(self, pos, rows):
        if BACK.collidepoint(pos):
            return self._back()
        if self.mode != 'browse':
            if RESET.collidepoint(pos):
                return self._back()
            if self.mode == 'picker':
                if LESS.collidepoint(pos):
                    self._step(-1,rows)
                elif MORE.collidepoint(pos):
                    self._step(1,rows)
            if APPLY.collidepoint(pos):
                return self._activate(rows)
            return
        self.message = ''
        if RESET.collidepoint(pos):
            self.mode = 'reset'
            return
        groups = _groups(rows)
        for i in range(len(groups)):
            if _tab(i,len(groups)).collidepoint(pos):
                self.group, self.index, self.focus = i, 0, 'row'
                return
        for button,delta in ((PREV,-1),(NEXT,1)):
            if button.collidepoint(pos):
                self._page(delta,rows)
                return
        items = self._items(rows)
        start = self.index//PAGE*PAGE
        for i,row in enumerate(items[start:start+PAGE]):
            if _line(i).collidepoint(pos):
                self.index, self.focus = i+start, 'row'
                if pos[0] >= 167:
                    self.column = 'key' if pos[0]<252 else 'hand'
                    return self._activate(rows)
                return

    def draw(self, game, rows, surface=None):
        ui = sys.modules[type(game).__module__]
        s = surface if surface is not None else ui.CANVAS
        items = self._items(rows)
        groups = _groups(rows)
        start = self.index//PAGE*PAGE
        tracking = bool(game.gesture and game.gesture.enabled)

        def label(value,x,y,width,ink=WHITE,font=ui.FONT_TINY,center=False):
            value = _fit(value,width,font.get_height())
            ui.draw_text(s,value,x,y,ink,font,center,False)

        def button(box,name,active=False,accent=MINT):
            pg.draw.rect(s,accent if active else PANEL,box,border_radius=4)
            if not active:
                pg.draw.rect(s,EDGE,box,1,border_radius=4)
            label(name,*box.center,box.width-6,INK if active else WHITE,center=True)

        s.fill(INK)
        s.fill((21,27,48),(0,0,480,29))
        label('ĐIỀU KHIỂN',14,5,145,GOLD,ui.FONT_MED)
        label('Chọn một ô để đổi phím hoặc cử chỉ',267,15,225,MUTED,center=True)
        button(BACK,'Esc   Trở lại' if self.mode=='browse' else 'Esc   Hủy')
        for i,group in enumerate(groups):
            button(_tab(i,len(groups)),group,i==self.group,GOLD if self.focus=='tabs' else MINT)

        label('HÀNH ĐỘNG',22,55,140,MUTED,ui.FONT_HUD)
        label('BÀN PHÍM',209,60,81,MUTED,ui.FONT_HUD,True)
        label('CỬ CHỈ',262,55,190,MUTED,ui.FONT_HUD)
        s.fill(EDGE,(13,67,454,1))
        for i,row in enumerate(items[start:start+PAGE]):
            rect = _line(i)
            active = i+start==self.index and self.focus=='row' and self.mode!='reset'
            bg = (29,61,74) if active else PANEL if i%2==0 else (19,25,45)
            pg.draw.rect(s,bg,rect,border_radius=2)
            if active:
                s.fill(MINT,(13,rect.y+2,2,13))
            label(row['label'],22,rect.y+3,139,WHITE if active else MUTED)
            for col,x,w in (('key',167,85),('hand',252,215)):
                box = pg.Rect(x+1,rect.y+1,w-2,15)
                editable = bool(row['key'] if col=='key' else row['options'])
                selected = active and self.column==col
                value = row[col] or '—'
                if selected and self.capture:
                    value = 'Nhấn phím…'
                if selected and self.mode=='picker':
                    value = row['options'][self.choice][1]
                if selected or editable:
                    pg.draw.rect(s,(42,53,80) if not selected else (20,38,55),box,border_radius=3)
                if selected:
                    pg.draw.rect(s,GOLD if self.mode!='browse' else MINT,box,1,border_radius=3)
                if col=='key':
                    label(value,*box.center,w-8,WHITE if editable else MUTED,center=True)
                else:
                    label(value,262,rect.y+3,w-24,WHITE if editable else MUTED)
                    if editable:
                        label('›',457,rect.centery,9,MINT,ui.FONT_SMALL,True)

        hint = items[self.index]['hint'] if items else 'Chưa có thao tác'
        if self.focus=='tabs':
            hint = 'Lướt để chọn nhóm, xác nhận để xem các thao tác.'
        if self.focus=='reset':
            hint = 'Xác nhận để mở bước khôi phục mặc định.'
        if self.capture:
            hint = 'Nhấn phím mới trên bàn phím. Nhấn Esc để giữ nguyên.'
        elif self.mode=='picker':
            hint = 'Lướt hoặc nhấn ← → để chọn cử chỉ, sau đó xác nhận.'
        elif self.mode=='reset':
            hint = 'Khôi phục toàn bộ phím và cử chỉ mặc định? Các thay đổi sẽ bị xóa.'
        s.fill((20,29,48),(13,199,454,18))
        label(self.message or hint,22,202,434,GOLD if self.message or self.mode!='browse' else MUTED)
        if self.mode=='browse':
            button(RESET,'F5   Mặc định',self.focus=='reset',GOLD)
            if tracking:
                label('Lướt trái từ dòng đầu để đổi nhóm',224,232,210,MUTED,center=True)
            else:
                label('Tab  Đổi nhóm     ·     Enter  Chọn',224,232,210,MUTED,center=True)
            pages = max(1,(len(items)+PAGE-1)//PAGE)
            if pages>1:
                button(PREV,'←')
                button(NEXT,'→')
            label(f'{start//PAGE+1} / {pages}',402,232,55,center=True)
        else:
            button(RESET,'Hủy')
            if self.mode=='picker':
                button(LESS,'‹')
                button(MORE,'›')
                options = items[self.index]['options']
                label(f'{self.choice+1}/{len(options)}    {options[self.choice][1]}',241,232,185,center=True)
                button(APPLY,'Xác nhận',True)
            elif self.mode=='reset':
                button(APPLY,'Khôi phục',True,GOLD)
        if not tracking:
            label('↑ ↓  Chọn dòng     ·     ← →  Chọn cột     ·     PgUp / PgDn  Đổi trang',240,258,452,MUTED,center=True)
