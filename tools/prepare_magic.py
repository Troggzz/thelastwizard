"""Prepare portable PixelFX animations and original deterministic spell audio."""
from pathlib import Path
import math, random, shutil, struct, wave
ROOT=Path(__file__).resolve().parents[1]/'assets'
LIB=Path('E:/AI-Tools/Repos/pixelfx')
OUT=ROOT/'magic'
OUT.mkdir(exist_ok=True)
effects=['fire/fireball','lightning/lightning-strike','arcane/magic-circle-cast',
         'shadow/black-hole','arcane/blink-in','explosions/small-explosion',
         'fire/meteor','shadow/dark-explosion','melee/sword-slash']
for effect in effects:
    name=effect.split('/')[-1]
    for ext in ('png','json'):
        shutil.copy2(LIB/'records'/effect/(name+'.'+ext),OUT/(name+'.'+ext))
shutil.copy2(LIB/'LICENSE',OUT/'PixelFX-LICENSE.txt')
sound_designs=[('storm',.65),('flame',.8),('void',1.05),('blink',.45),
               ('gravity',1.65),('gravity-collapse',.55),('sword-summon',.48),
               ('sword-hit',.22),('meteor-charge',.85),('meteor-impact',.9),
               ('void-rupture',1.1),('fire-impact',.55)]
for name,duration in sound_designs:
    rng=random.Random(name)
    rate,filtered,samples=22050,0.,[]
    for i in range(int(duration*rate)):
        t=i/rate; u=t/duration; noise=rng.uniform(-1,1)
        filtered=filtered*.86+noise*.14
        env=min(1,t/.012)*(1-u)**1.7
        if name=='storm':value=.8*filtered+.25*noise*math.exp(-t*14)+.32*math.sin(2*math.pi*55*t)*math.exp(-t*7)
        elif name=='flame':value=.95*filtered+.13*noise*math.sin(t*120)**14+.15*math.sin(2*math.pi*72*t)
        elif name=='void':value=.24*math.sin(2*math.pi*(95*t-24*t*t))+.22*math.sin(2*math.pi*49*t)+filtered*.4
        elif name=='gravity':
            env=min(1,t/.12)*(.3+.7*u)*min(1,(1-u)/.06)
            value=.22*math.sin(2*math.pi*(68*t-13*t*t))+.18*math.sin(2*math.pi*109*t)*( .55+.45*math.sin(t*28))+filtered*.34
        elif name=='gravity-collapse':value=.44*math.sin(2*math.pi*(100*t-62*t*t))+.6*filtered+.16*noise*math.exp(-t*45)
        elif name=='sword-summon':value=sum(math.sin(2*math.pi*f*t)*math.exp(-t*(4+j*2)) for j,f in enumerate((880,1322,2117)))*.13+filtered*.1
        elif name=='sword-hit':value=.28*noise*math.exp(-t*24)+.4*filtered+.16*math.sin(2*math.pi*(1750*t-2300*t*t))*math.exp(-t*18)
        elif name=='meteor-charge':
            env=min(1,t/.06)*(.25+.75*u)*min(1,(1-u)/.045)
            value=.65*filtered+.15*math.sin(2*math.pi*(70*t+80*t*t))
        elif name=='meteor-impact':value=.55*filtered+.3*math.sin(2*math.pi*(74*t-25*t*t))*math.exp(-t*3)+.32*noise*math.exp(-t*24)
        elif name=='void-rupture':value=.36*math.sin(2*math.pi*(52*t-12*t*t))+.17*math.sin(2*math.pi*81*t)+filtered*.42*(.5+.5*math.sin(t*24)**2)+noise*.12*math.exp(-t*50)
        elif name=='fire-impact':value=.7*filtered+.3*noise*math.exp(-t*35)+.2*math.sin(2*math.pi*105*t)*math.exp(-t*8)
        else:value=filtered*.55+math.sin(2*math.pi*(320*t+850*t*t))*.14
        samples.append(int(max(-1,min(1,value*env))*27000))
    with wave.open(str(ROOT/'audio'/(name+'.wav')),'wb') as wav:
        wav.setparams((1,2,rate,0,'NONE','not compressed'))
        wav.writeframes(struct.pack('<'+'h'*len(samples),*samples))
print('Prepared',len(effects),'effects and',len(sound_designs),'spell sound designs')
