"""Record eight spells in the practice arena, using an isolated save and fixed steps."""
import os
from pathlib import Path
import random
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from PIL import Image, ImageDraw, ImageFont
import main as game
import room_book
import training

KEYS = (tuple(f'{school}_03' for school in room_book.SCHOOLS) if '--pilot' in sys.argv else
        ('FIRE_09','ICE_06','STORM_04','WATER_20','WIND_26','EARTH_19','LIGHT_21','DARK_23'))
CROP = (96, 41, 384, 168)
W, H = CROP[2], CROP[3] + 32
GAP = 6
FONT = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 15)
SMALL = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 13)


def frame(g, key):
    game.TEXT_QUEUE.clear()
    with patch.object(g, 'draw_hud'):
        g.draw_world(game.CANVAS)
    crop = game.CANVAS.subsurface(CROP)
    pixels = game.pygame.image.tobytes(crop, 'RGB')
    card = Image.new('RGB', (W, H), '#141d2c')
    card.paste(Image.frombytes('RGB', crop.get_size(), pixels), (0, 32))
    label = ImageDraw.Draw(card)
    color = room_book.SCHOOLS[room_book.SPELLS[key].school][2]
    label.rectangle((0, 0, 3, 31), fill=color)
    label.text((12, 16), training.NAMES[key], font=FONT, fill='#f6f3e9', anchor='lm')
    slot = training.PAGES[g.trial_page].index(key) + 1
    page = room_book.SPELLS[key].tier + 1
    label.text((W-9, 16), f'{key}   /   T{page}   ·   Phím {slot}',
               font=SMALL, fill=color, anchor='rm')
    return card


def record(g, key):
    training.reset(g, game.Enemy)
    g.trial_page = next(i for i, page in enumerate(training.PAGES) if key in page)
    g.time = 1.0
    g.cast_spell(key)
    cast = g.spell_sequences[-1]
    hits = room_book.SPELLS[key].beats
    target = hits[len(hits)//2]
    still, clip = None, []
    for step in range(300):
        if step % 6 == 0:
            clip.append(frame(g, key))
        g.update(1/120)
        if still is None and cast['age'] >= target:
            still = frame(g, key)
    if still is None:
        raise RuntimeError(f'{key} did not reach {target}s')
    return still, clip


def grid(cards):
    sheet = Image.new('RGB', (W*2+GAP*3, (H+GAP)*(len(cards)//2)+GAP), '#080e18')
    for i, card in enumerate(cards):
        sheet.paste(card, (GAP+(W+GAP)*(i%2), GAP+(H+GAP)*(i//2)))
    return sheet


def capture():
    random.seed(136)
    with TemporaryDirectory(dir=ROOT) as tmp, patch.object(game, 'SAVE_PATH', Path(tmp)/'save.json'):
        g = game.Game()
        g.presentation.muted = True
        training.enter(g, game.Player, game.Enemy, game.Campaign)
        stills, clips = zip(*(record(g, key) for key in KEYS))
        game.pygame.quit()
    out = ROOT/'review'
    out.mkdir(exist_ok=True)
    name = 'pilot03' if '--pilot' in sys.argv else 'pack136'
    grid(stills).save(out/(name+'.png'))
    frames = [grid(cards).quantize(256, method=Image.Quantize.FASTOCTREE)
              for i in (0, 4) for cards in zip(*clips[i:i+4])]
    frames[0].save(out/(name+'.gif'), save_all=True, append_images=frames[1:],
                   duration=50, loop=0, optimize=False)
    print(out, KEYS)


if __name__ == '__main__':
    capture()

