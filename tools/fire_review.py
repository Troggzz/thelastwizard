"""Run 'before' at 957a310 then 'after' on the same machine. No live save."""
import os, sys, time, random, tempfile, json, zlib, copy, statistics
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
    return dict(size=m.WINDOW.get_size(),frames=len(times),fps=round(1/statistics.mean(times),2),p95_ms=round(sorted(times)[int(.95*len(times))]*1000,2))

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
    assert hits,key
    return frames,hits,json.dumps(trace,sort_keys=True)

def run(mode,keys):
    OUT.mkdir(parents=True,exist_ok=True);CACHE.mkdir(exist_ok=True)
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
                assert trace==path.with_suffix('.json').read_text(),key
                old=zlib.decompress(path.read_bytes());n=SIZE[0]*SIZE[1]*3
                assert len(old)==n*len(frames)
                export(key,frames,[old[i:i+n] for i in range(0,len(old),n)],hits)
            print(key,len(frames),hits,flush=True)

def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size)


def export(key,frames,old,hits):
    w,h=SIZE; ink='#ffbf62'; bg='#111421';f=font(15)
    a,b=hits[0],hits[-1]
    indices=[min(2,a),max(0,a-3),a,b if b>a else b+2,b+5,b+10,b+17] if a else [0,1,2,4,7,12,19]
    # Omit the lab controls on both sides without obscuring the action.
    def clean(raw):
        pic=Image.frombytes('RGB',SIZE,raw)
        return pic
    strip=Image.new('RGB',(7*(w+3),2*h+82),bg);pen=ImageDraw.Draw(strip)
    pen.text((9,5),key+'    /    '+tr.NAMES[key]+'     •     Hàng trên  CŨ      /      Hàng dưới  MỚI',ink,font(21))
    labels=('Vận','Tung','Trúng','Dồn lực','Bật lùi','Dư âm','Tan') if a else ('Trúng ngay','Ngưng','Bật lùi','Tỏa','Rơi','Dư âm','Tan')
    for j,(label,i) in enumerate(zip(labels,indices)):
        x=j*(w+3);pen.text((x+9,38),f'{label}    {round((i+1)*1000/30)} ms','white',f)
        for row,src in enumerate((old,frames)):
            strip.paste(clean(src[i]),(x,65+row*(h+4)))
    strip.save(OUT/(key+'.png'))
    clip=[]
    base=Image.new('RGB',(2*w+4,h+30),bg);pen=ImageDraw.Draw(base)
    pen.text((8,5),'CŨ    /    '+tr.NAMES[key],'#bdd1e3',f);pen.text((w+12,5),'MỚI    /    '+key,ink,f)
    for l,r in zip(old,frames):
        pair=base.copy();pair.paste(clean(l),(0,30));pair.paste(clean(r),(w+4,30))
        clip.append(pair.quantize(192,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE))
    clip[0].save(OUT/(key+'.gif'),save_all=True,append_images=clip[1:],loop=0,optimize=False,duration=[30,30,40]*(len(clip)//3+1))


def board():
    img=Image.new('RGB',(4*356,((len(KEYS)+3)//4)*201+52),'#111421');pen=ImageDraw.Draw(img)
    pen.text((10,8),''+TITLE+f'     /     {len(KEYS)} CHIÊU                                         KHUNG VA CHẠM     •     BẢN MỚI','#ffbe61',font(24))
    for i,key in enumerate(KEYS):
        x=i%4*356;y=i//4*201+52
        pen.text((x+7,y),key+'   '+tr.NAMES[key],'#ffe6c6',font(15))
        with Image.open(OUT/(key+'.png')) as strip:img.paste(strip.crop((710,237,1062,405)),(x,y+24))
    img.save(OUT/'TONG_HOP.png')
    img.thumbnail((950,1260));img.save(CACHE/'thumb.png')

if __name__=='__main__':run(sys.argv[1],sys.argv[2:] or KEYS)
if __name__=="__main__" and sys.argv[1]=="after" and len(sys.argv)==2:board()
