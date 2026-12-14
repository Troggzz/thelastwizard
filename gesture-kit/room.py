"""Phòng thử độc lập. Chạy --simulate để xem mà không cần mở camera."""
import argparse
import gc
from pathlib import Path
from threading import Event
from time import monotonic
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from gesture_kit import HAND_CONNECTIONS
from gesture_kit.lab import CARDS, MODES, rehearsal, title
from gesture_kit.records_lab import Store
from gesture_kit.session_lab import Session, NEGATIVES, filtered

GROUPS = ('Tư thế', 'Hành động', 'Vật thể', 'Hai tay', 'Chữ và số', 'Hình học', 'Ghép nét', 'Hỗn hợp')
BG, PANEL, INK, MUTED = '#101925', '#19283a', '#eff5ff', '#b3c8e1'
MINT, AMBER, GRID = '#68ebcf', '#ffcf84', '#334b64'
FONT = 'Segoe UI'


def label(parent, text='', color=INK, size=10, bold=False, **kw):
    return tk.Label(parent, text=text, font=(FONT, -size-4, 'bold' if bold else 'normal'),
                    anchor='w', justify='left', fg=color, bg=parent['bg'], **kw)


def button(parent, text, command, accent=False):
    return tk.Button(parent, text=text, font=(FONT,-14,'bold' if accent else 'normal'),
                     command=command, fg=BG if accent else INK, bg=MINT if accent else GRID,
                     activeforeground=BG, activebackground=MINT, relief='flat', padx=9, pady=5,
                     borderwidth=0, cursor='hand2', disabledforeground='#879cb5')


def skeleton(view, hands, project):
    for hand in hands:
        pts = [project(*p) for p in hand]
        for a,b in HAND_CONNECTIONS:
            view.create_line(*pts[a], *pts[b], fill=MINT, width=3)
        for i,(x,y) in enumerate(pts):
            color = AMBER if i in (4,8,12,16,20) else INK
            view.create_oval(x-2,y-2,x+2,y+2, fill=color, outline='')


def illustrate(view, part, frame):
    """Góc nhìn cố định suốt động tác để thấy cả di chuyển, đẩy và kéo."""
    view.delete('all')
    w,h = view.winfo_width(), view.winfo_height()
    if min(w,h)<30:
        return
    if 'path' in part:
        path = part['path']
        size = min(w,h)-38
        cx,cy = [sum((min(a),max(a)))/2 for a in zip(*path)]
        points = [(w/2+(x-cx)*size,h/2+(y-cy)*size) for x,y in path]
        n = min(len(path), 3 + frame % (len(path)+14))
        view.create_line(points, fill=GRID, width=4)
        view.create_line(points[:n], fill=MINT, width=4, arrow='last', arrowshape=(11,14,6))
        x,y = points[0]
        view.create_oval(x-5,y-5,x+5,y+5, fill=AMBER, outline=BG)
    else:
        frames = part['frames']
        pts = [(x*4/3,y) for hands in frames for hand in hands for x,y in hand]
        xs,ys = zip(*pts)
        scale = min((w-34)/(max(xs)-min(xs)), (h-34)/(max(ys)-min(ys)))
        def project(x,y):
            return (w/2+(x*4/3-(min(xs)+max(xs))/2)*scale,
                    h/2+(y-(min(ys)+max(ys))/2)*scale)
        index = min(len(frames)-1,frame % (len(frames)+9))
        for i in range(len(frames[0])):
            path = [project(*f[i][8]) for f in frames]
            if len(set(path))>1:
                view.create_line(path, fill=GRID, width=3, arrow='last')
                x,y=path[0]
                view.create_oval(x-4,y-4,x+4,y+4,fill=AMBER,outline='')
        skeleton(view, frames[index], project)


class Room:
    def __init__(self, root, args, store):
        self.root, self.args, self.store = root, args, store
        self.session = Session(store, args.simulate)
        self.stream = self.camera = self.pending = None
        self.stop = Event()
        self.ready = args.simulate
        self.now = 0 if args.simulate else monotonic()
        self.fault = ''
        root.title('Gesture Kit    /    Phòng thử cử chỉ')
        root.configure(bg=BG, padx=14, pady=10)
        root.geometry(f'{min(1210,root.winfo_screenwidth()-34)}x{min(735,root.winfo_screenheight()-88)}')
        root.minsize(985,590)
        root.protocol('WM_DELETE_WINDOW', self.close)
        root.bind('<Escape>', lambda e: self.close())
        top = tk.Frame(root,bg=BG)
        top.pack(fill='x',pady=(0,8))
        label(top, 'GESTURE KIT', MINT, 17, True).pack(side='left')
        label(top, '    /    GIẢ LẬP   ·   Không lưu điểm' if args.simulate else '    /    PHÒNG THỬ WEBCAM', MUTED).pack(side='left')
        for text,fn in [('Tổng hợp  /  CSV',self.summary), ('Xuất mẫu JSON',lambda:self.exchange(False)),
                        ('Nhập mẫu JSON',lambda:self.exchange(True))]:
            button(top,text,fn).pack(side='right',padx=3)
        if not args.simulate:
            self.connect = button(top, 'Bật webcam', self.camera_toggle, True)
            self.connect.pack(side='right',padx=3)
        tabs = tk.Frame(root,bg=BG)
        tabs.pack(fill='x')
        self.tabs = []
        for n,name in enumerate(GROUPS,1):
            tab = button(tabs,f'{n}   {name}',lambda i=n:self.group(i))
            tab.pack(side='left',expand=True,fill='x',padx=2)
            self.tabs.append(tab)
        foot = tk.Frame(root,bg=BG)
        foot.pack(side='bottom',fill='x',pady=(8,0))
        self.buttons = {}
        for task,text in [('trial','Thử 10 lần'),('sample','Thu mẫu'),('save','Lưu mẫu'),
                          *[(k,k+' · 30 s') for k in NEGATIVES],('free','Hủy / Tự do')]:
            b = button(foot,text,lambda k=task:self.start(k),task=='trial')
            b.pack(side='left',padx=3,expand=True,fill='x')
            self.buttons[task] = b
        body = tk.Frame(root,bg=BG)
        body.pack(fill='both',expand=True,pady=(10,0))
        body.rowconfigure(0,weight=1)
        panes = []
        for col,weight in enumerate((23,45,32)):
            body.columnconfigure(col,weight=weight,uniform='cols')
            pane = tk.Frame(body,bg=PANEL,padx=10,pady=9)
            pane.grid(row=0,column=col,sticky='nsew',padx=3)
            pane.grid_propagate(False)
            panes.append(pane)
        nav,live,guide = panes
        self.count = label(nav,color=MINT,bold=True)
        self.count.pack(fill='x',pady=(0,5))
        self.mode = ttk.Combobox(nav,values=('Chữ A–Z','Số 0–9'),state='readonly')
        self.mode.current(0)
        self.mode.bind('<<ComboboxSelected>>', lambda e:self.group(5))
        self.toggle = button(nav,'',self.enable)
        self.toggle.pack(side='bottom',fill='x',pady=(6,0))
        self.listbox = tk.Listbox(nav,font=(FONT,-14),bg=PANEL,fg=INK,highlightthickness=0,
            bd=0,selectbackground=MINT,selectforeground=BG,activestyle='none',exportselection=False,width=1,height=1)
        scroll = ttk.Scrollbar(nav,command=self.listbox.yview)
        scroll.pack(side='right',fill='y')
        self.listbox.config(yscrollcommand=scroll.set)
        self.listbox.pack(fill='both',expand=True)
        self.listbox.bind('<<ListboxSelect>>',lambda e:self.pick())
        self.timer = label(live,color=AMBER,size=15,bold=True)
        self.timer.pack(fill='x',pady=(0,6))
        self.score = label(live,color=INK,bold=True,wraplength=405)
        self.result = label(live,color=MINT,size=13,bold=True,wraplength=405)
        self.hint = label(live,color=MUTED,wraplength=405)
        for l in (self.score,self.result,self.hint):
            l.pack(side='bottom',fill='x',pady=(4,0))
        self.live = tk.Canvas(live,bg=BG,width=1,height=1,highlightthickness=0)
        self.live.pack(fill='both',expand=True)
        self.name = label(guide,color=INK,size=14,bold=True,wraplength=284)
        self.badge = label(guide,color=MINT,wraplength=285)
        self.step = label(guide,color=AMBER,bold=True,wraplength=285)
        for l in (self.name,self.badge,self.step):
            l.pack(fill='x',pady=(0,5))
        self.rule = label(guide,color=MUTED,wraplength=285)
        self.error = label(guide,color=AMBER,wraplength=285)
        self.how = label(guide,wraplength=285)
        for l in (self.rule,self.error,self.how):
            l.pack(side='bottom',fill='x',pady=(6,0))
        guide.bind('<Configure>',lambda e:[l.config(wraplength=max(60,e.width-22)) for l in
                                          (self.name,self.badge,self.step,self.rule,self.error,self.how)])
        self.art = tk.Canvas(guide,bg=BG,width=1,height=1,highlightthickness=0)
        self.art.pack(fill='both',expand=True)
        self.group(1)
        self.pending = root.after(30,self.tick)

    def group(self, n, key=None):
        for i,b in enumerate(self.tabs,1):
            b.config(bg=MINT if n==i else GRID,fg=BG if n==i else INK)
        self.mode.pack_forget()
        self.keys = filtered(self.store,n)
        if n == 5:
            if key:
                self.mode.current(int(CARDS[key]['mode']=='digit'))
            self.mode.pack(before=self.toggle,fill='x',pady=(0,6))
            mode = ('letter','digit')[self.mode.current()]
            self.keys = [k for k in self.keys if CARDS[k]['mode']==mode]
        self.count.config(text=f'{GROUPS[n-1]}    /    {len(self.keys)}')
        self.listbox.delete(0,'end')
        for k in self.keys:
            self.listbox.insert('end', title(k))
            if k in self.store.disabled:
                self.listbox.itemconfig('end',fg='#8291a7')
        idx = self.keys.index(key) if key else 0
        self.listbox.selection_set(idx)
        self.listbox.see(idx)
        self.pick()

    def pick(self):
        if self.listbox.curselection():
            self.session.select(self.keys[self.listbox.curselection()[0]])
            self.start('free')

    def enable(self):
        key = self.session.key
        self.store.disabled.symmetric_difference_update({key})
        try:
            self.store.save()
        except OSError as exc:
            self.store.disabled.symmetric_difference_update({key})
            messagebox.showerror('Không lưu được',str(exc))
        self.group(self.session.card['group'],key)

    def refresh(self):
        s = self.session
        off = s.key in self.store.disabled
        row = self.store.row(s.key)
        self.name.config(text=title(s.key))
        self.badge.config(text=f"{row['badge']}   ·   {row['source']}   ·   {row['samples']} mẫu")
        self.toggle.config(text='Bật cử chỉ' if off else 'Tắt cử chỉ')
        for task,b in self.buttons.items():
            ok = self.ready and not off and s.task in ('free','done')
            if task == 'sample' and s.simulated:
                ok = False
            if task == 'save':
                ok = s.task in ('sample','review')
            b.config(state='normal' if ok or task=='free' else 'disabled')

    def start(self, task):
        s = self.session
        try:
            if task=='save':
                s.finish_sample()
            else:
                s.start(task,self.now)
                self.playback = iter(())
                self.part = None
        except (ValueError,OSError) as exc:
            s.message = str(exc)
        self.refresh()


    def camera_toggle(self):
        if self.stream is not None:
            self.stop.set()
            self.stream.close()
            self.stream = self.camera = None
            self.ready = False
            self.live.delete('all')
            self.live.photo = None
            self.connect.config(text='Bật webcam')
        else:
            from gesture_kit.camera import Camera
            self.stop.clear()
            self.camera = Camera(self.args.camera)
            self.stream = self.camera.frames(self.args.model, self.stop,
                                            watch_eyes=lambda:self.session.reader.pen.drawing)
            self.connect.config(text='Tắt webcam')
        self.fault = ''
        self.start('free')

    def frame(self):
        s = self.session
        if s.simulated:
            now = self.now+.05
            if now<s.begin or s.task in ('done',NEGATIVES[0]):
                self.playback = iter(())
                return None,[],now,None
            item = next(self.playback,None)
            if item is None:
                self.playback = rehearsal(CARDS['open'] if s.task==NEGATIVES[1] else s.card)
                item = next(self.playback)
            return None,item[0],now,item[1]
        if self.stream is None:
            return None,[],monotonic(),None
        try:
            _,rgb,raw,now = next(self.stream)
            if rgb is None:
                raise RuntimeError('Mất tín hiệu webcam. Bật lại để thử tiếp.')
        except Exception as exc:
            self.camera_toggle()
            self.fault = str(exc) or 'Đã mất kết nối'
            return None,[],monotonic(),None
        if not self.ready:
            self.ready = True
            self.refresh()
        return rgb,[[(p.x,p.y) for p in h] for h in raw],now,self.camera.eyes_closed

    def draw(self, rgb, hands):
        s,r = self.session,self.session.reader
        c = self.live
        c.delete('all')
        cw,ch = c.winfo_width(),c.winfo_height()
        w = max(4,min(cw,ch*4//3))
        h = w*3//4
        x,y = (cw-w)//2,(ch-h)//2
        def project(u,v):
            return x+w*u,y+h*v
        if rgb is not None:
            from gesture_kit.camera import cv2
            data = f'P6\n{w} {h}\n255\n'.encode() + cv2.resize(rgb,(w,h)).tobytes()
            c.photo = tk.PhotoImage(data=data,format='PPM',master=c)
            c.create_image(x,y,anchor='nw',image=c.photo)
        if not self.ready:
            c.create_text(cw/2,ch/2,text=self.fault or 'Bật webcam để bắt đầu',fill=MUTED,
                          width=max(30,cw-35),font=(FONT,-16),justify='center')
        else:
            if 'path' in r.part or r.mode=='left':
                c.create_line(cw/2,y,cw/2,y+h,fill=MUTED,dash=(5,5))
            skeleton(c,hands,project)
            if len(r.pen.points)>1:
                c.create_line([project(*p) for p in r.pen.points],fill=AMBER,width=4)
        part, part_mode = r.part, r.mode
        index = r.sequence.step if r.sequence else 1
        if r.sequence and (not self.ready or s.task=='done'):
            index = int(self.now/4) % r.sequence.total + 1
            step = s.card['steps'][index-1]
            part, part_mode = CARDS[step['id']], step['mode']
        if self.part != (part,index):
            self.part = (part,index)
            self.anim = self.now
            mode = MODES.get(part_mode,GROUPS[part['group']-1])
            self.step.config(text=f"{index}/{r.sequence.total}   ·   {mode}   /   {part['title']}" if r.sequence else mode)
            self.how.config(text=part['steps'])
            self.error.config(text='Dễ nhầm   ·   '+part['error'])
            if 'path' in part:
                rule = 'Xòe trái, trỏ phải. Vẽ từ chấm vàng. Nhắm mắt 0,4 s hoặc giơ cái trái 0,15 s. Hạ trỏ sau mỗi nét.'
            elif part_mode=='left':
                rule = 'Giữ tay trái xòe khi vẽ. Chỉ đổi sang cái trái để chốt.'
            else:
                rule = ('Đưa cả hai tay' if part['group']==4 else 'Chỉ đưa một tay')+' vào ảnh. Hạ tay sau mỗi lượt.'
            self.rule.config(text=rule)
        illustrate(self.art,part,int((self.now-self.anim)*20))
        self.timer.config(text=s.status(self.now) if self.ready else 'Xem hướng dẫn',
                          wraplength=max(150,cw-5))
        hint = r.hint if self.ready else 'Ảnh webcam chỉ xử lý tại máy.'
        if self.camera and self.camera.eye_error and 'path' in part:
            hint += '   ·   Mắt chưa sẵn sàng, dùng cái trái.'
        self.hint.config(text=hint or ('Đang thấy %s tay' % len(hands)))
        self.result.config(text=s.message or 'Chưa nhận cử chỉ')
        score = s.score
        if len(score)>104:
            score = score[:100]+'…'
        self.score.config(text=score)

    def tick(self):
        rgb,hands,self.now,eyes = self.frame()
        s = self.session
        if self.ready and s.task not in ('done','review'):
            try:
                s.update(hands,self.now,eyes)
            except (OSError,ValueError) as exc:
                s.task,s.message = 'done','Không lưu được · '+str(exc)
            if s.task in ('done','review'):
                self.refresh()
        self.draw(rgb,hands)
        self.pending = self.root.after(5 if self.stream else 50,self.tick)

    def exchange(self, importing):
        if self.session.task not in ('free','done'):
            messagebox.showinfo('Đang thử','Hãy kết thúc bài trước khi nhập hoặc xuất.')
            return
        dialog = filedialog.askopenfilename if importing else filedialog.asksaveasfilename
        path = dialog(defaultextension='.json',filetypes=[('Mẫu Gesture Kit','*.json')])
        if path:
            try:
                if importing:
                    count = self.store.import_json(path)
                    self.start('free')
                    self.session.message = f'Đã nhập {count} mẫu mới'
                else:
                    self.store.export_json(path)
                    self.session.message = f'Đã xuất {len(self.store.samples)} mẫu'
            except (ValueError,OSError) as exc:
                messagebox.showerror('Mẫu JSON',str(exc))

    def summary(self):
        if self.session.task not in ('free','done'):
            messagebox.showinfo('Đang thử','Hãy kết thúc bài trước khi xem bảng.')
            return
        win = tk.Toplevel(self.root,bg=BG,padx=12,pady=12)
        win.title('Kết quả webcam · Nhấp đúp để xem thẻ')
        win.geometry(f'{min(1150,self.root.winfo_screenwidth()-40)}x515')
        win.transient(self.root)
        win.grab_set()
        top = tk.Frame(win,bg=BG)
        top.pack(fill='x',pady=(0,10))
        def combo(values):
            box = ttk.Combobox(top,values=values,state='readonly')
            box.current(0)
            box.pack(side='left',padx=4)
            box.bind('<<ComboboxSelected>>',lambda e:refresh())
            return box
        group = combo(('Tất cả nhóm',*GROUPS))
        badge = combo(('Mọi huy hiệu','Chưa thử','Bắt tốt','Cần chỉnh','Chỉ có mẫu'))
        count = label(top,color=MINT)
        count.pack(side='left',padx=10)
        cols = ('Nhóm','Cử chỉ','Huy hiệu','Nguồn kiểm chứng','Đúng','Sai','Bỏ sót','Mẫu','Bắt nhầm / giây')
        info = label(win,color=AMBER,wraplength=940)
        info.pack(side='bottom',fill='x',pady=(8,0))
        table = ttk.Treeview(win,columns=cols,show='headings',selectmode='browse')
        scroll = ttk.Scrollbar(win,command=table.yview)
        scroll.pack(side='right',fill='y')
        table.configure(yscrollcommand=scroll.set)
        table.pack(fill='both',expand=True)
        for col,width in zip(cols,(100,224,97,135,55,45,63,44,125)):
            table.heading(col,text=col)
            table.column(col,width=width)
        def refresh():
            table.delete(*table.get_children())
            keys = filtered(self.store,group.current(),badge.get() if badge.current() else None)
            for key in keys:
                row = self.store.row(key)
                stats = [row[f] for f in ('correct','wrong','missed')] if row['source']=='webcam thật' else ['—']*3
                neg = f"{row['false_positives']} / {row['seconds']:g} s" if row['seconds'] else '—'
                table.insert('','end',iid=key,values=(GROUPS[CARDS[key]['group']-1], title(key),row['badge'],
                                                     row['source'],*stats,row['samples'],neg))
            count.config(text=f'{len(keys)} thẻ')
            info.config(text='Chọn một hàng để xem các lần nhầm. Nhấp đúp để mở thẻ.')
        def detail(event):
            if table.selection():
                row = self.store.row(table.selection()[0])
                info.config(text='Nhầm thành   ·   '+(row['confusions'] or '—')+'     /     '+(row['negatives'] or 'Chưa thử âm tính'))
        def jump(event):
            if table.selection():
                key = table.selection()[0]
                win.destroy()
                self.group(CARDS[key]['group'],key)
        def export():
            dest = filedialog.asksaveasfilename(parent=win,defaultextension='.csv',filetypes=[('CSV','*.csv')])
            if dest:
                try:
                    self.store.export_csv(dest, table.get_children())
                    info.config(text='Đã xuất các hàng đang hiển thị.')
                except (ValueError,OSError) as exc:
                    messagebox.showerror('Xuất CSV',str(exc),parent=win)
        table.bind('<<TreeviewSelect>>',detail)
        table.bind('<Double-1>',jump)
        button(top,'Xuất CSV theo bộ lọc',export,True).pack(side='right')
        refresh()
        return win,table,group,badge

    def close(self):
        if self.pending:
            self.root.after_cancel(self.pending)
        self.stop.set()
        if self.stream:
            self.stream.close()
        self.live.photo = None
        self.root.destroy()


def check():
    from gesture_kit.lab import Reader
    for key, card in CARDS.items():
        reader = Reader(card,0)
        for i,(hands,eyes) in enumerate(rehearsal(card)):
            hit = reader.update(hands,i*.05,eyes)
            if hit:
                break
        if hit!=key:
            raise SystemExit(f'{key} → {hit} · {reader.hint}')
    print(f'Đã phát lại {len(CARDS)} thẻ bằng mốc giả lập. Chưa đo webcam.')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--simulate',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--camera',type=int,default=0)
    parser.add_argument('--model',type=Path,default=Path(__file__).resolve().parents[1]/'assets'/'hand_landmarker.task')
    args = parser.parse_args()
    if args.check:
        return check()
    path = Path.home()/'.gesture-kit'/'lab.json'
    try:
        store = Store(path,list(CARDS.values()))
    except (OSError,ValueError) as exc:
        messagebox.showerror('Không đọc được kết quả',f'{path}\n{exc}\nĐã giữ nguyên tệp.')
        return
    root = tk.Tk()
    Room(root,args,store)
    root.mainloop()


if __name__=='__main__':
    try:
        main()
    finally:
        gc.collect()
