"""Offline mix. Run from project root after placing the CC0 packs in review/."""
from pathlib import Path
import io, os, sys, wave, zipfile, json
from functools import lru_cache
import numpy as np
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import pygame
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import training, room_audio, room_book
from spell_specs import GRAVITY_IMPACT, SWORD_HIT_TIMES, METEOR_IMPACT

RATE = 24000
SRC = ROOT/'review'
OUT = ROOT/'assets'/'audio'/'mix'
OUT.mkdir(exist_ok=True)
pygame.mixer.init(RATE, -16, 1, allowedchanges=0)
index = {}
for filename in ('150gameeffectsounds.zip','RPGsounds_Kenney.zip','rpg_sound_pack.zip'):
    archive = zipfile.ZipFile(SRC/filename)
    for path in archive.namelist():
        name = Path(path).stem
        if path.lower().endswith(('.ogg','.wav')) and not name.startswith('._'):
            index[name.lower()] = archive, path
for path in SRC.glob('*.ogg'):
    index[path.stem.lower()] = None, path

@lru_cache(None)
def sample(name):
    name = name.lower()
    key = next((s for s in index if s.startswith(name+'_')),name) if name not in index else name
    archive, path = index[key]
    stream = io.BytesIO(archive.read(path)) if archive else str(path)
    buf = pygame.mixer.Sound(file=stream).get_raw()
    x = np.frombuffer(buf,dtype='<i2').astype(float)
    x -= x.mean()
    loud = np.flatnonzero(abs(x) > .045*abs(x).max())
    x = x[max(0,loud[0]-100):loud[-1]+1]
    return x/abs(x).max()

manifest = {}
def mix(name, duration, *layers):
    # Layer tuple: sample, gain, start, speed, reverse, offset into recording.
    out = np.zeros(round(duration*RATE))
    for layer in layers:
        src, gain, start, speed, reverse, offset = layer + (0,1,False,0)[len(layer)-2:]
        x = sample(src)
        if reverse:
            x = x[::-1]
        x = x[int(offset*len(x)):]
        i = round(start*RATE)
        n = min(len(out)-i,int(len(x)/speed))
        if n <= 0:
            raise ValueError((name,layer))
        y = np.interp(np.arange(n)*speed, np.arange(len(x)), x)
        if reverse:
            y *= np.linspace(.07,1,n)**.7
        y *= np.minimum(1,np.arange(n)/40)*np.minimum(1,np.arange(n)[::-1]/min(n*.23,1350))
        out[i:i+n] += y*gain
    if name=='fire-loop':
        k = int(.08*RATE)
        a = np.linspace(0,1,k)
        out[:k] = out[-k:]*(1-a)+out[:k]*a
        out = out[:-k]
    assert np.max(abs(out)) > .001, name
    out = np.tanh(out*min(6,.205/np.std(out)))
    out *= min(.92/abs(out).max(), .20/np.std(out))
    with wave.open(str(OUT/(name+'.wav')),'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','NONE'))
        w.writeframes(np.rint(out*32767).astype('<i2').tobytes())
    manifest[name] = {'length':round(len(out)/RATE,4),'layers':layers}

MATERIAL = dict(FIRE='Fire', ICE='Ice', STORM='Lightning', WATER='Water', WIND='Wind',
                EARTH='Earth', LIGHT='Healing', PLANT='Plant')
def element(school, n):
    if school == 'DARK':
        return ('GravityBomb_01','GravityBomb_02','shade4','GravityBomb_03','shade7')[n%5]
    return f'{MATERIAL[school]} Spell Impact {n%5+1}'

# A separate gesture for each of the 27 silhouettes, plus the element's texture.
FORMS = ('swing2','knifeSlice','swing3','magical_2','metal-small2','bubble3','magical_4',
         'cloth-heavy','knifeSlice2','Wind Spell Impact 3','BreakGlass_02','Wind Spell Impact 1',
         'magical_5','chainmail2','teleport','metal-ringing','bite-small2','shade3',
         'Earth Spell Impact 3','giant4','sword-unsheathe2','Plant Spell Impact 2',
         'GravityBomb_03','magical_7_0','Break_02','healing','explosion_crunch_002')
BEASTS = dict(FIRE='flame_0', ICE='wolfman', STORM='mnstr3', WATER='Water Spell Impact 4',
              WIND='swing3', EARTH='giant3', LIGHT='magical_3', DARK='shade5')
DARK = 'low_frequency_explosion_001'
WIND = 'Wind Spell Impact 3'
ROCK = 'Earth Spell Impact 4'

def rooms():
    for spell in room_book.SPELLS.values():
        i, school, times = spell.variant, spell.school, spell.beats
        form = BEASTS[school] if i==7 else FORMS[i]
        material = element(school,i)
        end = room_audio.cue(spell,True,True)
        rate = (1.15,.99,.82)[spell.tier] * (1+.035*(i%4))
        if school=='WIND' and i==7:
            mix('wind-08-cast',times[0],('cloth-heavy',.45,0,.77),(WIND,.9,0,1.3,True),('swing3',1,.20,1.05))
            mix(end,.525,('impact_punch_heavy_001',1),('knifeSlice2',.7,0,1.15),
                ('Wind Spell Impact 1',.95,.035,.78),('Wind Spell Impact 5',.85,.19,1.28,True))
            mix('beast-wind-slam',.34,('explosion_crunch_000',.94,0,1.2),(DARK,.88,0,1.15),(ROCK,.73,.015,1.25))
            continue
        mix(room_audio.cue(spell),times[0],(form,.77,0,rate),(material,.66,0,rate,True),
            (element(school,i+3),.39,times[0]*.55,rate*1.32))
        if len(times)>1:
            gap = min(b-a for a,b in zip(times,times[1:]))
            mix(room_audio.cue(spell,True),min(.23,gap*.94),(form,.62,0,rate*1.32),(element(school,i+1),1,0,1.3*rate))
        mix(end,spell.duration-times[-1],(element(school,i+2),1,0,rate),
            (form,.65,.01,rate*.91),(DARK if spell.tier==2 or i==7 else 'Impact_02',.52,0,rate))

# Main gesture and material for the 40 experimental spells outside elemental rooms.
PAIR = {
 'KRAKEN':('WATER','giant2'),'SCARAB':('LIGHT','armor-light'),'WOLF':('WIND','wolfman'),
 'BELL':('LIGHT','metal-ringing'),'CLOCK':('ICE','metalClick'),'MIRROR':('ICE','BreakGlass_01'),
 'SERPENT':('PLANT','bite-small3'),'COMET':('FIRE','magical_1_0'),
 'FROST':('ICE','BreakGlass_02'),'THORNS':('PLANT','Break_01'),'TIDAL':('WATER','bubble3'),
 'QUAKE':('EARTH','Earth%20Element%20Magic%20Spell_3'),'PHOENIX':('FIRE','cloth-heavy'),
 'ECLIPSE':('DARK','magical_4'),'TEMPEST':('WIND','swing3'),'LOTUS':('LIGHT','healing'),
 'FIREWAVE':('FIRE','flame_0'),'FROSTLANCE':('ICE','sword-unsheathe'),
 'THUNDERCLAP':('STORM','electricspell2'),'GROUNDBREAK':('EARTH','Break_02'),
 'HOLYSMITE':('LIGHT','magical_3'),'SHADOWRIFT':('DARK','shade2'),
 'BLADESTORM':('WIND','knifeSlice'),'SPIRITBARRAGE':('LIGHT','shade3'),
 'MAGMA_CORE':('FIRE',ROCK),'PERMAFROST':('ICE','BreakGlass_03'),'STORM_CAGE':('STORM','chainmail1'),
 'LEVIATHAN':('WATER','giant3'),'GALE_REAPERS':('WIND','knifeSlice2'),'STONE_TITAN':('EARTH','giant4'),
 'SOLAR_FLARE':('LIGHT','Fire Spell Impact 2'),'UMBRAL_GRASP':('DARK','swing2'),
 'PLASMA_RIFT':('FIRE','electricspell'),'GLACIER_BREAK':('ICE',ROCK),
 'THUNDER_ROOT':('STORM','Plant Spell Impact 3'),'ECLIPSE_DIVE':('DARK','Healing Spell Impact 3'),
 'VOID_TORRENT':('DARK','Water Spell Impact 4'),'ASTRAL_ORBIT':('LIGHT','magical_6_0'),
 'STEAM_DRAGON':('WATER','Fire Spell Impact 3'),'PRISM_CATASTROPHE':('LIGHT','BreakGlass_03')}

def trials():
    assert set(PAIR)==set(training.SPELLS)-set(room_book.SPELLS)
    for i,(key,(school,form)) in enumerate(PAIR.items()):
        stem = key.lower()
        times = training.SPELLS[key][3]
        mix('frost-lab' if key=='FROST' else stem,times[0],(form,.81,0,.91),
            (element(school,i),.88,0,1.15,True))
        if len(times)>1:
            gap = min(b-a for a,b in zip(times,times[1:]))
            mix(stem+'-hit',min(.26,gap*.93),(element(school,i+1),.95),(form,.73,0,1.25))
        mix(stem+('-finish' if len(times)>1 else '-hit'),min(.74,training.duration(key)-times[-1]),
            (element(school,i+2),1),(form,.76,.01,.81),('Impact_01',.39))

def campaign():
    mix('storm',.605,('ElectroZap',1),('electricspell2',.85,.055,1.28),('Lightning Spell Impact 4',.71,.10,.82))
    mix('flame',.38,('swing',.83),('Fire Spell Impact 2',.95,0,1.27))
    mix('fire-loop',.48,('flame_0',.95,0,.8,False,.21),('Fire Spell Impact 4',.32,0,.75,False,.18))
    mix('fire-impact',.54,('Fire Spell Impact 5',1),('explosion_crunch_002',.75),('flame_0',.66,.08))
    mix('void-rupture',1.06,('GravityBomb_03',1),('shade4',.58,.04,.7),(DARK,.77))
    mix('gravity',GRAVITY_IMPACT,('magical_4',.66,0,.68),('GravityBomb_02',.88,.08,.56,True),
        (WIND,.74,.78,.69,True),('shade7',.47,1.18,1.1,True))
    mix('gravity-collapse',.30,('GravityBomb_01',1),(DARK,.72),('impact_punch_heavy_000',.69))
    mix('sword-summon',SWORD_HIT_TIMES[0],('sword-unsheathe3',.96,.05),('metal-ringing',.64,.11,1.49))
    for i in range(4):
        mix('sword-hit' if not i else f'sword-hit-{i+1}',.137,
            (('knifeSlice','knifeSlice2','drawKnife2','drawKnife3')[i],.9,0,1.42+i*.14),
            ('SmallImpact_0'+str(i%3+1),.66,0,1.12),('metal-small'+str(i%3+1),.73,.013,1.5))
    mix('meteor-charge',METEOR_IMPACT,(DARK,.78,0,.81),(WIND,1,.20,.93,True),('flame_0',.87,.33))
    mix('meteor-impact',.55,('explosion_crunch_003',1),(ROCK,.83,0,.92),('Break_01',.57,.06))
    mix('dragon-cast',.65,('giant3',.79,0,.85),('electricspell',.93,.12,.8))
    mix('dragon-hit',.60,('Lightning Spell Impact 5',1),('ElectricExplosion',.74),('giant4',.54))
    mix('chains-cast',.45,('chainmail1',.9),('swing2',.61,.08),('metalLatch',.67,.26))
    mix('chains-hit',.69,('chainmail2',1),('armor-light',.83),('shade5',.43,.1,.83))
    mix('soul',.86,('shade7',.55),('magical_5',.91,0,.74),('healing',.63,.17))
    mix('blink',.39,('teleport',.82,0,1.44),('swing3',.76),('magical_2',.55,.16,1.84))
    mix('swing',.20,('swing2',1,0,1.5),('cloth2',.54))
    mix('hit',.15,('wood-small',1),('impact_punch_medium_002',.67))
    mix('heavy',.19,('impact_punch_heavy_003',.94),('Impact_01',.54))
    mix('open',.4,('bookOpen',1),('beltHandle1',.46))
    mix('purchase',.49,('handleCoins2',.92),('coin2',.75,.11))
    mix('error',.22,('metalLatch',.94,0,.68),('bookClose',.71,.03))

if __name__ == '__main__':
    campaign()
    trials()
    rooms()
    (OUT/'mixes.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=1),encoding='utf8')
    print(len(manifest),'clips')

