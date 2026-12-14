"""Một cửa sổ độc lập. Không ghi hình hoặc gửi ảnh ra ngoài."""
import argparse
from pathlib import Path
from threading import Event
from gesture_kit import Engine, Rule, POSES, HAND_CONNECTIONS


def make_engine():
    return Engine({'close': Rule('open', 'fist'), 'wave': Rule('open', 'wave')},
                  pairs={'together': ('open', 'open')},
                  combos={'sequence': ['together', 'close']},
                  strokes={'line': [(0, 0), (1, 0)]})


def sample(pose, x, y=.65):
    points = [(0, 0)] * 21
    points[2:5] = [(-.3,-.35), (-.4,-.5), (-.4,-.55)]
    if pose == 'thumb': points[4] = (-.45,-1.7)
    if pose == 'open': points[4] = (-1.3,-.8)
    for i, base in enumerate((5,9,13,17)):
        dx = (i-1)*.32
        extended = pose == 'open' or (pose == 'one' and i == 0)
        points[base:base+4] = [(dx,-1), (dx,-1.25), (dx,-1.6 if extended else -.95),
                               (dx,-2 if extended else -.6)]
    return [(x+a*.09, y+b*.12) for a,b in points]


def replay():
    left = sample('open', .23)
    for pose in ['open']*9 + ['fist']*7:
        yield [left, sample(pose, .73)], None
    for method in ('thumb', 'eyes'):
        for _ in range(8): yield [], None
        for i in range(28):
            t = max(0, i-7)/20
            right = sample('one', .63+.24*t, .55+.21*(1-abs(2*t-1)))
            yield [left, right], False
        for _ in range(12):
            yield [left if method == 'eyes' else sample('thumb', .23), right], method == 'eyes'


def check():
    kit = make_engine()
    hits = [e.name for i,(hands,eyes) in enumerate(replay())
            for e in kit.update(hands,i/20,eyes_closed=eyes)]
    print('Giả lập ·', hits)
    if hits.count('V') != 2 or 'sequence' not in hits:
        raise SystemExit('Thiếu sự kiện khi phát lại')


def run(args):
    # Thu hồi cửa sổ Tk trên luồng tạo nó, trước khi MediaPipe mở luồng khác.
    import gc
    try:
        _window(args)
    finally:
        gc.collect()


def _window(args):
    import tkinter as tk
    root = tk.Tk()
    root.title('Gesture Kit   /   Phòng thử độc lập')
    root.configure(bg='#101928', padx=18, pady=14)
    kit, stop = make_engine(), Event()
    def label(row, text, color='#c7d7ed', size=11):
        widget = tk.Label(root, text=text, bg='#101928', fg=color, anchor='w',
                          font=('Segoe UI',size), justify='left', wraplength=840)
        widget.grid(row=row,column=0,columnspan=2,sticky='ew',pady=4)
        return widget
    label(0, 'GESTURE KIT     /     '+('GIẢ LẬP' if args.simulate else 'WEBCAM'), '#69e6ca', 16)
    canvas = tk.Canvas(root,width=560,height=420,bg='#19283a',highlightthickness=0)
    canvas.grid(row=1,column=0)
    log = tk.Listbox(root, width=36, height=21, bg='#162335',fg='#f0f6ff',
                     font=('Segoe UI',10),borderwidth=0,highlightthickness=0)
    log.grid(row=1,column=1,sticky='ns',padx=(12,0))
    state = label(2,'Đang chuẩn bị…','#ffd48b',13)
    prompt = label(3,'Mở cả hai tay rồi nắm tay phải để thử chuỗi. Vẫy ngang để thử chuyển động.')
    label(4,'Vẽ O, Z, V, ∧, W hoặc → bằng trỏ phải khi xòe trái. Chốt bằng cái trái hoặc nhắm cả hai mắt.')
    label(5,'Xòe cả hai rồi nắm phải để thử chuỗi. Hạ tay phải sau mỗi lượt. Esc để thoát.')
    if args.simulate:
        stream = iter(replay())
    else:
        from gesture_kit.camera import Camera, cv2
        camera = Camera(args.camera)
        stream = camera.frames(args.model,stop,watch_eyes=lambda: kit.pen.drawing)

    def schedule(delay, *args):
        nonlocal pending
        pending = root.after(delay, tick, *args)

    def cleanup(event):
        if event.widget is root:
            stop.set()
            root.after_cancel(pending)

    pending = None
    root.bind('<Destroy>', cleanup)
    def tick(i=0):
        nonlocal stream
        try:
            if args.simulate:
                item = next(stream,None)
                if item is None:
                    kit.reset()
                    stream = iter(replay())
                    schedule(900)
                    return
                hands, eyes = item
                rgb, now, w, h = None, i/20, 640, 480
            else:
                _,rgb,raw,now = next(stream)
                if rgb is None:
                    kit.reset()
                    state.config(text='Đang chờ lại tín hiệu camera')
                    schedule(30)
                    return
                h,w = rgb.shape[:2]
                hands = [[(p.x,p.y) for p in hand] for hand in raw]
                eyes = camera.eyes_closed
            events = kit.update(hands,now,w,h,eyes_closed=eyes)
            canvas.delete('all')
            if rgb is not None:
                data = b'P6\n560 420\n255\n'+cv2.resize(rgb,(560,420)).tobytes()
                canvas.photo = tk.PhotoImage(data=data,format='PPM')
                canvas.create_image(0,0,anchor='nw',image=canvas.photo)
            canvas.create_line(280,0,280,420,fill='#879bb4',dash=(4,5))
            for hand in hands:
                for a,b in HAND_CONNECTIONS:
                    canvas.create_line(*[v*s for j in (a,b) for v,s in zip(hand[j],(560,420))],
                                       fill='#69e6ca',width=2)
            if len(kit.pen.points)>1:
                canvas.create_line(*[v*s for p in kit.pen.points for v,s in zip(p,(560,420))],
                                   fill='#ffd48b',width=4)
            for e in events:
                log.insert(0,f'{e.name}   ·   {e.kind}   ·   {e.hand}   {e.confidence:.0%}')
                log.delete(24,'end')
            l,r = [POSES.get(p,'—') for p in kit.poses]
            state.config(text=f'Trái   {l}      /      Phải   {r}      /      '+('Vẽ' if kit.drawing else 'Hành động'))
            hint = kit.pen.message if kit.drawing else kit.motion.hint
            if not args.simulate and camera.eye_error: hint += '   ·   Mắt chưa sẵn sàng, dùng cái trái'
            prompt.config(text=hint)
            schedule(50 if args.simulate else 5,i+1)
        except Exception as exc:
            state.config(text=f'Lỗi · {exc}')
            prompt.config(text='Kiểm tra mô hình và quyền camera hoặc chạy với --simulate.')
    root.bind('<Escape>',lambda _: root.destroy())
    schedule(50)
    try:
        root.mainloop()
    finally:
        stop.set()
        stream.close()
        # Bỏ tham chiếu vòng trên luồng Tk trước khi tạo cửa sổ tiếp theo.
        if hasattr(canvas, 'photo'):
            del canvas.photo


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--simulate',action='store_true')
    parser.add_argument('--camera',type=int,default=0)
    parser.add_argument('--model',type=Path,default=Path(__file__).resolve().parent.parent/'assets'/'hand_landmarker.task')
    args = parser.parse_args()
    if args.check: check()
    else: run(args)
