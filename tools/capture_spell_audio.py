"""Record training timing, including hit stops. No camera, speaker or player save needed."""
import tempfile, wave, json, os, subprocess
from pathlib import Path
from unittest.mock import patch
import numpy as np
from capture_beasts import m, training, OUT, rendered_beast, font, Image, ImageDraw
from capture_training_gallery import prepare, total_time
import audio_config

SOUND_FILES = audio_config.files(OUT.parent/'assets')
SAMPLES = OUT/'listen'
SAMPLES.mkdir(exist_ok=True)
RATE = 24000
STARS = ['WIND_08','Q','E','R','GRAVITY','SWORDS','METEOR','DRAGON','CHAINS','SOUL',
         'FIRE_08','ICE_08','STORM_08','WATER_08','EARTH_08','LIGHT_08','DARK_08']

def write_wav(path,x):
    with wave.open(str(path),'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','NONE'))
        w.writeframes((np.clip(x,-.99,.99)*32767).astype('<i2').tobytes())

def render_audio(g, events, count):
    out = np.zeros(count*RATE//30)
    for t,name in events:
        snd = g.presentation.sounds[name]
        with wave.open(str(SOUND_FILES[name])) as source:
            x = np.frombuffer(source.readframes(source.getnframes()),'<i2')/32768.
            rate = source.getframerate()
        if rate != RATE:
            x = np.interp(np.arange(round(len(x)*RATE/rate))*rate/RATE, np.arange(len(x)), x)
        if name=='fire-loop':
            stop = next(t for t,n in events if n=='fire-impact')
            x = np.resize(x,round((stop-t)*RATE))
        i=round(t*RATE)
        n=min(len(out)-i,len(x))
        out[i:i+n]+=x[:n]*snd.get_volume()
    return out

def record(g,key,page,record_video):
    events=[]
    def log(name):
        if name not in events_at_tick:
            assert name in SOUND_FILES,(key,name)
            events.append((tick/60,name))
            events_at_tick.add(name)
    tick=0
    frames=[]
    events_at_tick=set()
    with patch.object(g.presentation,'sound',side_effect=log):
        prepare(g,key,page)
        for e in g.enemies:
            e.hp = e.max_hp = 2500
        # Keep a target in the middle of the area for all the multi-hit forms.
        if key not in STARS:
            for e in g.enemies:
                e.w=12
        count=round((total_time(key)+.53)*30)
        for tick in range(1,count*2+1):
            events_at_tick.clear()
            g.update(1/60)
            if key=='E' and tick==1 and g.projectiles:
                log('fire-loop')
            if record_video and tick%2==0:
                frames.append(rendered_beast(g))
    assert events, key
    x=render_audio(g,events,count)
    write_wav(SAMPLES/(key+'.wav'),x)
    return events,frames,x

def eagle(frames):
    board=Image.new('RGB',(1200,1110),(11,19,33))
    pen=ImageDraw.Draw(board)
    labels=['Bổ nhào','Chạm móng','Cuốn lên','Đỉnh lốc','Quật xuống','Tiếp đất']
    for n,i in enumerate([9,12,17,21,26,30]):
        x,y=n%2*600,n//2*370
        pen.text((x+12,y+6),str(n+1)+'    '+labels[n]+'     '+str(round(i/30,2))+' s',font=font(18,True),fill=(127,249,210))
        board.paste(frames[i-1].resize((596,335)),(x,y+32))
    board.save(OUT/'eagle-motion.png')
    for file,ms in [('beast-wind',[30,40,30]),('eagle-slow',[100]*3)]:
        frames[0].save(OUT/(file+'.gif'),save_all=True,append_images=frames[1:],loop=0,duration=(ms*20)[:len(frames)],optimize=False)

def run():
    with tempfile.TemporaryDirectory() as tmp,patch.object(m,'SAVE_PATH',Path(tmp)/'save.json'):
        g=m.Game()
        training.enter(g,m.Player,m.Enemy,m.Campaign)
        keys=list(dict.fromkeys(STARS+[k for row in training.PAGES for k in row]))
        rows=[]
        audio=[]
        encoder=os.environ.get('GAME_FFMPEG')
        if encoder:
            proc=subprocess.Popen([encoder,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','760x428','-r','30','-i','-',
                '-pix_fmt','yuv420p','-c:v','libopenh264','-b:v','3000k',str(Path(tmp)/'picture.mp4')],stdin=subprocess.PIPE)
        for i,key in enumerate(keys):
            page=next(j for j,p in enumerate(training.PAGES) if key in p)
            events,frames,x=record(g,key,page,key in STARS)
            if key in STARS:
                print(key,events,flush=True)
                if key=='WIND_08':eagle(frames)
                audio.append(x)
                if encoder:
                    for frame in frames:
                        pen=ImageDraw.Draw(frame)
                        pen.rounded_rectangle((12,12,295,65),8,fill=(10,17,31))
                        pen.text((25,17),training.NAMES[key],font=font(20,True),fill=(155,251,212))
                        pen.text((25,43),training.ENGLISH[key],font=font(14),fill=(202,218,243))
                        proc.stdin.write(frame.tobytes())
            rows.append([key,training.NAMES[key],training.ENGLISH[key],training.TITLES[page],
                         [[round(t,3),n] for t,n in events]])
        assert len(rows)==len(set(training.STANDARD) | set(training.SPELLS))
        (OUT/'audio-list.js').write_text('const clips = '+json.dumps(rows,ensure_ascii=False),encoding='utf8')
        write_wav(OUT/'spell-demo.wav',np.concatenate(audio))
        if encoder:
            proc.stdin.close()
            assert proc.wait()==0
            subprocess.run([encoder,'-y','-v','error','-i',str(Path(tmp)/'picture.mp4'),'-i',str(OUT/'spell-demo.wav'),
                 '-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(OUT/'spell-demo.mp4')],check=True)
        print(len(rows),'spells recorded',flush=True)
        if g.gesture:g.gesture.stop()
        m.pygame.quit()

if __name__=='__main__':run()
