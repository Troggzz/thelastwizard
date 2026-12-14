"""Run 'before' at 957a310 then 'after' on the same machine. No live save."""
import os, sys, time, random, tempfile, json, zlib, copy, statistics
from math import ceil
from pathlib import Path
from unittest.mock import patch
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from PIL import Image, ImageDraw, ImageFont
import main as m
import training as tr
pg=m.pygame
KEYS=[f'FIRE_{i:02}' for i in range(1,28)]+['E','METEOR','PHOENIX','FIREWAVE','MAGMA_CORE','PLASMA_RIFT','STEAM_DRAGON']
OUT=ROOT/'review/vfx/hoa/lan2'
CACHE=ROOT/'review/fire_v1'
SIZE=(352,168)
TITLE='HỎA'
SAMPLE_COUNT=8


def sample_frame_indices(frame_count,hits,count=SAMPLE_COUNT):
    """Pick eight ordered, unique frames while keeping hit frames visible."""
    if count < 2 or frame_count < count:
        raise ValueError(f'need at least {count} captured frames, got {frame_count}')
    last=frame_count-1
    impacts=sorted({max(0,min(last,int(i))) for i in hits})
    impact_budget=max(0,count-2)
    if impact_budget==0:
        impacts=[]
    elif len(impacts)>impact_budget:
        positions=[round(i*(len(impacts)-1)/(impact_budget-1))
                   for i in range(impact_budget)] if impact_budget>1 else [len(impacts)//2]
        impacts=[impacts[i] for i in positions]
    selected={0,last,*impacts}
    while len(selected)<count:
        candidates=(i for i in range(frame_count) if i not in selected)
        selected.add(max(candidates,key=lambda i:(min(abs(i-j) for j in selected),-i)))
    return tuple(sorted(selected))


def summarize_update_render(samples,size):
    """Report the measured simulation-plus-render loop, excluding display present."""
    if not samples:
        raise ValueError('at least one update/render sample is required')
    ordered=sorted(samples)
    p95=ordered[min(len(ordered)-1,ceil(.95*len(ordered))-1)]
    return {
        'size':size, 'samples':len(ordered),
        'measurement':'two Game.update(1/120) calls plus Game.render; display present excluded',
        'update_render_fps':round(1/statistics.mean(ordered),2),
        'update_render_p95_ms':round(p95*1000,2),
    }


def require_same_trace(actual,expected,key):
    if actual!=expected:
        raise AssertionError(f'gameplay trace changed for {key}')

def prepare(g,key):
    random.seed(381)
    g.time=g.presentation.elapsed=0.
    tr.reset(g,m.Enemy)
    g.trial_page=next(i for i,page in enumerate(tr.PAGES) if key in page)
    g.player.facing=1
    for i,e in enumerate(g.enemies):
        e.x=g.player.x+58+i*44
        e.hp=e.max_hp=100000
    g.cast_spell(key)

def measure(g):
    times=[]
    for key in (KEYS[2],KEYS[9],KEYS[26],KEYS[7]):
        prepare(g,key)
        g.enemies=[copy.copy(g.enemies[i%4]) for i in range(24)]
        for i,e in enumerate(g.enemies):e.x=22+i*18
        for i in range(120):
            t=time.perf_counter()
            g.update(1/120);g.update(1/120);g.render()
            if i>=10:times.append(time.perf_counter()-t)
    return summarize_update_render(times,m.WINDOW.get_size())

def capture(g,key):
    prepare(g,key)
    frames=[];trace=[];hits=[0] if key in ('Q','R') and any(e.hp<100000 for e in g.enemies) else []
    for tick in range(480):
        hp=[e.hp for e in g.enemies]
        g.update(1/120)
        if hp!=[e.hp for e in g.enemies]:hits.append(tick//4)
        trace.append(([round(e.hp,4) for e in g.enemies],[(s['next_hit'],round(s['age'],6)) for s in g.spell_sequences],g.player.spell_cd.copy()))
        if tick%4==3:
            m.TEXT_QUEUE.clear()
            with patch.object(g, "draw_hud", lambda s: None):g.draw_world(m.CANVAS)
            m.TEXT_QUEUE[:]=[a for a in m.TEXT_QUEUE if a[0].isdigit() and 90<a[2]<200]
            m.flush_ui_text(m.CANVAS)
            x=max(0,min(128,round(g.player.x-g.camera_x)-64))
            frames.append(pg.image.tobytes(m.CANVAS.subsurface((x,41,*SIZE)),'RGB'))
            if not g.spell_sequences and not g.projectiles and hits and len(frames)>hits[-1]+25:break
    if not hits:
        raise AssertionError(f'no confirmed gameplay hit while capturing {key}')
    return frames,hits,json.dumps(trace,sort_keys=True)

def run(mode,keys):
    if mode not in ('before','after'):
        raise ValueError("mode must be 'before' or 'after'")
    OUT.mkdir(parents=True,exist_ok=True)
    if mode=='before':
        CACHE.mkdir(exist_ok=True)
    elif not CACHE.exists():
        raise FileNotFoundError(f'missing comparison baseline directory: {CACHE}')
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp,patch.object(m,'SAVE_PATH',Path(tmp)/'save.json'):
        g=m.Game();g.handle_key(pg.K_p);g.presentation.muted=True
        m.WINDOW=pg.display.set_mode((960,540))
        result=measure(g);print(result,flush=True)
        (OUT/(mode+'.json')).write_text(json.dumps(result))
        for key in keys:
            frames,hits,trace=capture(g,key)
            path=CACHE/key
            if mode=='before':
                path.write_bytes(zlib.compress(b''.join(frames),1));path.with_suffix('.json').write_text(trace)
            else:
                require_same_trace(trace,path.with_suffix('.json').read_text(),key)
                old=zlib.decompress(path.read_bytes());n=SIZE[0]*SIZE[1]*3
                if len(old)!=n*len(frames):
                    raise ValueError(f'baseline frame count changed for {key}')
                export(key,frames,[old[i:i+n] for i in range(0,len(old),n)],hits)
            print(key,len(frames),hits,flush=True)

def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size)


def fitting_font(draw,text,max_width,size=14,minimum=10):
    for current in range(size,minimum-1,-1):
        candidate=font(current)
        if draw.textlength(text,font=candidate)<=max_width:
            return candidate
    return font(minimum)


def export(key,frames,old,hits):
    w,h=SIZE; ink='#ffbf62'; bg='#111421';f=font(15)
    if len(frames)!=len(old):
        raise ValueError('before and after captures must have matching frame counts')
    indices=sample_frame_indices(len(frames),hits)
    # Omit the lab controls on both sides without obscuring the action.
    def clean(raw):
        pic=Image.frombytes('RGB',SIZE,raw)
        return pic
    strip=Image.new('RGB',(SAMPLE_COUNT*(w+3),2*h+82),bg);pen=ImageDraw.Draw(strip)
    pen.text((9,5),key+'    /    '+tr.NAMES[key]+'     •     Hàng trên  CŨ      /      Hàng dưới  MỚI',ink,font(21))
    for j,i in enumerate(indices):
        x=j*(w+3);pen.text((x+9,38),f'Khung {j+1}    {round((i+1)*1000/30)} ms','white',f)
        for row,src in enumerate((old,frames)):
            strip.paste(clean(src[i]),(x,65+row*(h+4)))
    strip.save(OUT/(key+'.png'))
    clip=[]
    base=Image.new('RGB',(2*w+4,h+30),bg);pen=ImageDraw.Draw(base)
    pen.text((8,5),'CŨ    /    '+tr.NAMES[key],'#bdd1e3',f);pen.text((w+12,5),'MỚI    /    '+key,ink,f)
    for l,r in zip(old,frames):
        pair=base.copy();pair.paste(clean(l),(0,30));pair.paste(clean(r),(w+4,30))
        clip.append(pair.quantize(192,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE))
    clip[0].save(OUT/(key+'.gif'),save_all=True,append_images=clip[1:],loop=0,
                 optimize=False,duration=[30]*len(clip))


def board():
    columns,card_w,card_h=4,356,128
    img=Image.new('RGB',(columns*card_w,((len(KEYS)+columns-1)//columns)*card_h+52),'#111421');pen=ImageDraw.Draw(img)
    pen.text((10,8),TITLE+f'     /     {len(KEYS)} CHIÊU     /     8 MỐC THỜI GIAN     •     BẢN MỚI','#ffbe61',font(24))
    for i,key in enumerate(KEYS):
        x=i%columns*card_w;y=i//columns*card_h+52
        name=key+'   '+tr.NAMES[key]
        pen.text((x+7,y+2),name,'#ffe6c6',
                 fitting_font(pen,name,card_w-14,14,10))
        with Image.open(OUT/(key+'.png')) as strip:
            expected=(SAMPLE_COUNT*(SIZE[0]+3),2*SIZE[1]+82)
            if strip.size!=expected:
                raise ValueError(f'{key} review strip has size {strip.size}, expected {expected}')
            for frame in range(SAMPLE_COUNT):
                sx=frame*(SIZE[0]+3)
                sy=65+SIZE[1]+4
                crop=strip.crop((sx,sy,sx+SIZE[0],sy+SIZE[1]))
                crop=crop.resize((84,40),Image.Resampling.LANCZOS)
                tx=x+6+(frame%4)*86;ty=y+21+(frame//4)*51
                img.paste(crop,(tx,ty))
                pen.text((tx+2,ty+1),f'{frame+1:02}',(255,255,255),font(10))
    img.save(OUT/'TONG_HOP.png')
    thumb=img.copy();thumb.thumbnail((1200,1500),Image.Resampling.LANCZOS)
    thumb.save(OUT/'TONG_HOP_thumb.png')

if __name__=='__main__':
    if len(sys.argv)<2:
        raise SystemExit('Usage: python tools/fire_review.py before|after [SPELL ...]')
    mode=sys.argv[1]
    run(mode,sys.argv[2:] or KEYS)
    if mode=='after' and len(sys.argv)==2:
        board()
