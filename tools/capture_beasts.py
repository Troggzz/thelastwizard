"""Capture real training summons. Run with --still or --motion to split the work."""
import argparse
import random
import tempfile
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw
from capture_training_gallery import OUT, advance, first_hit, font, m, prepare, total_time, training


SHEETS = {'elemental-beasts': '08', 'elemental-dragons': '20'}
BG = (10, 15, 27)
FPS = 20


def frame(game):
    with patch.object(game, 'draw_hud'):
        game.draw_world(m.CANVAS)
    m.TEXT_QUEUE.clear()
    pixels = m.pygame.image.tobytes(m.CANVAS, 'RGB')
    return Image.frombytes('RGB', (m.BASE_W, m.BASE_H), pixels).crop((100, 0, 480, 214))


def rendered_beast(game):
    # render() composites the damage text after the camera kick and world layers.
    with patch.object(game, 'draw_hud'), patch.object(m.pygame.mouse, 'get_pos', return_value=(0, 0)):
        game.render()
    w, h = m.WINDOW.get_size()
    left = round(100*w/m.BASE_W)
    view = m.WINDOW.subsurface((left, 0, w-left, round(214*h/m.BASE_H)))
    return Image.frombytes('RGB', view.get_size(), m.pygame.image.tobytes(view, 'RGB')).resize(
        (760, 428), Image.Resampling.LANCZOS)


def begin(game, key):
    page = next(i for i, row in enumerate(training.PAGES) if key in row)
    random.seed(81)
    game.time = 0.
    game.presentation.elapsed = 0.
    prepare(game, key, page)
    for enemy in game.enemies:
        enemy.hp = enemy.max_hp = 2500


def board(keys, motion):
    size = 1 if motion else 2
    w, h = 390*size, 246*size
    image = Image.new('RGB', (2*w, 4*h), BG)
    pen = ImageDraw.Draw(image)
    label = font(14*size, True)
    en = font(12*size)
    positions = []
    for i, key in enumerate(keys):
        x, y = (i%2)*w+5*size, (i//2)*h
        ink = training.SPELLS[key][2]
        pen.rectangle((x, y+7*size, x+3*size, y+21*size), fill=ink)
        pen.text((x+10*size, y+5*size), training.NAMES[key], font=label, fill=ink)
        pen.text((x+378*size, y+13*size), training.ENGLISH[key], font=en,
                 fill=(206,218,239), anchor='rm')
        positions.append((x, y+27*size))
    return image, positions


def still(game, name, keys):
    sheet, positions = board(keys, False)
    for key, pos in zip(keys, positions):
        begin(game, key)
        moment = first_hit(key) * (.68 if key.endswith('_08') else .82)
        advance(game, 0., moment)
        sheet.paste(frame(game).resize((760,428), Image.Resampling.NEAREST), pos)
    file = OUT / (name+'.png')
    sheet.save(file)
    print(file, flush=True)


def motion(game, name, keys):
    if len(keys) == 1:
        base, positions = Image.new('RGB', (380,214)), [(0,0)]
    else:
        base, positions = board(keys, True)
    # Keep real hit-stop and recovery, sampling the fixed simulation every third tick.
    frames = [base.copy() for _ in range(round((max(map(total_time, keys))+.22)*FPS))]
    for key, pos in zip(keys, positions):
        begin(game, key)
        individual = []
        for image in frames:
            for _ in range(3):
                game.update(1/60)
            if name == 'elemental-beasts':
                shot = rendered_beast(game)
                individual.append(shot)
                image.paste(shot.resize((380, 214), Image.Resampling.BOX), pos)
            else:
                image.paste(frame(game), pos)
        if individual:
            school = key.rsplit('_', 1)[0].lower()
            save_motion('beast-' + school, individual[:round((total_time(key)+.22)*FPS)])
    if len(keys)==1:
        frames = [im.resize((760,428), Image.Resampling.NEAREST) for im in frames]
    save_motion(name, frames)


def save_motion(name, frames):
    file = OUT / (name+'.gif')
    frames[0].save(file, save_all=True, append_images=frames[1:], loop=0,
                   duration=1000//FPS, optimize=False)
    print(file, flush=True)


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--still', action='store_true')
    mode.add_argument('--motion', action='store_true')
    parser.add_argument('--only', choices=(*SHEETS, 'steam-dragon'))
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    sheets = {name: [school+'_'+suffix for school in training.room_book.SCHOOLS]
              for name, suffix in SHEETS.items() if args.only in (None, name)}
    with tempfile.TemporaryDirectory() as temp, patch.object(m, 'SAVE_PATH', Path(temp)/'save.json'):
        game = m.Game()
        try:
            training.enter(game, m.Player, m.Enemy, m.Campaign)
            if not args.motion:
                for name, keys in sheets.items():
                    still(game, name, keys)
            if not args.still:
                if args.only in (None, 'steam-dragon'):
                    motion(game, 'steam-dragon', ['STEAM_DRAGON'])
                for name, keys in sheets.items():
                    motion(game, name, keys)
        finally:
            if game.gesture:
                game.gesture.stop()
            m.pygame.quit()


if __name__ == '__main__':
    run()
