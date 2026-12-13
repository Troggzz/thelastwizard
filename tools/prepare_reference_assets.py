"""Chép tài nguyên tham khảo sang bản Pygame, không sửa nguồn."""
import json
import os
import re
import shutil
from pathlib import Path
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
import pygame
pygame.init()
pygame.display.set_mode((1,1))
root = Path(__file__).resolve().parents[1] / 'assets'
source = Path('E:/CodeGame/the-last-wizard/web/src/game')
out = root/'reference'
out.mkdir(exist_ok=True)
manifest = {}
for name, atlas in [('forest-frames.js','forest-motion.png'),('campaign-motion-frames.js','campaign-motion.png'),('ruins-frames.js','ruins-motion.png')]:
    raw = (source/name).read_text(encoding='utf8')
    payload = re.search(r'export const \w*FRAMES\s*=\s*(\{.*?\});',raw,re.S).group(1)
    frames = json.loads(payload)
    image = pygame.image.load(str(source/atlas)).convert_alpha()
    for key, frame in frames.items():
        if not isinstance(frame,dict) or 'x' not in frame:
            continue
        target = image.subsurface((frame['x'],frame['y'],frame['w'],frame['h'])).copy()
        pygame.image.save(target,str(out/(key+'.png')))
        manifest[key] = {k:frame[k] for k in ('ax','ay','refHeight') if k in frame}
(out/'frames.json').write_text(json.dumps(manifest),encoding='utf8')
packs = Path('E:/AI-Tools/Skills-Install-Audit-20261208/gameanything/harness/skills/ga-audio/packs/assets')
audio = root/'audio'
audio.mkdir(exist_ok=True)
sounds = {
 'hit':('impact-sounds','impactGeneric_light_001.ogg'),
 'heavy':('impact-sounds','impactWood_heavy_000.ogg'),
 'ice':('impact-sounds','impactGlass_light_002.ogg'),
 'cast':('sci-fi-sounds','laserRetro_002.ogg'),
 'purchase':('interface-sounds','confirmation_002.ogg'),
 'error':('interface-sounds','error_003.ogg'),
 'open':('rpg-audio','bookClose.ogg'),
 'swing':('rpg-audio','drawKnife2.ogg'),
}
for key,(pack,name) in sounds.items():
    shutil.copy2(packs/pack/'Audio'/name,audio/(key+'.ogg'))
    shutil.copy2(packs/pack/'License.txt',audio/(pack+'-License.txt'))
(root/'REFERENCE_SOURCES.md').write_text('Enemy frames copied from E:/CodeGame/the-last-wizard/web/src/game, user-provided reference artwork. Source images unchanged. Audio: Kenney Impact Sounds, Sci-Fi Sounds, Interface Sounds and RPG Audio, CC0; original licenses included in audio/. No zombie story or voices copied. Spell layers generated locally; no external service.\n',encoding='utf8')
print('Prepared',len(manifest),'animation frames and',len(sounds),'audio clips')
