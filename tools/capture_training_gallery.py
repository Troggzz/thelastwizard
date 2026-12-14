"""Capture every training spell in its cast, first-hit and recovery phases."""
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image, ImageDraw, ImageFont
import main as m
import training


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'review'
FPS = 60
CROP = (62, 0, 480, 209)
THUMB = (240, 120)
CARD_W, CARD_H = 748, 218
BG = (10, 15, 27)


def font(size, bold=False):
    names = ('C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/arial.ttf') if bold else (
        'C:/Windows/Fonts/arial.ttf', 'C:/Windows/Fonts/segoeui.ttf')
    for name in names:
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


def first_hit(key):
    if key in training.SPELLS:
        return training.SPELLS[key][3][0]
    return {'Q': 0., 'E': .56, 'R': 0., 'GRAVITY': 1.65, 'SWORDS': .55,
            'METEOR': .85, 'SOUL': 0., 'DRAGON': .65, 'CHAINS': .45}[key]


def total_time(key):
    if key == 'SOUL':
        return .84
    if key in training.SPELLS:
        return training.duration(key)
    return {'Q': .62, 'E': 1.15, 'R': 1.10, 'GRAVITY': 1.95, 'SWORDS': 1.85,
            'METEOR': 1.40, 'DRAGON': 1.25, 'CHAINS': 1.60}[key]


def beats_text(key):
    if key in training.SPELLS:
        values = training.SPELLS[key][3]
    else:
        values = {'Q': (0.,), 'E': (), 'R': (0.,), 'GRAVITY': (1.65,),
                  'SWORDS': (.55, .69, .83, .97, 1.11, 1.25, 1.39, 1.53),
                  'METEOR': (.85,), 'SOUL': (), 'DRAGON': (.65,), 'CHAINS': (.45,)}[key]
    if not values:
        return 'on projectile contact' if key == 'E' else 'after 3 earned souls'
    return '/'.join(f'{v:.2f}' for v in values) + 's'


def snapshot(game):
    # Leave room for tall ultimates and hide the HUD only in gallery crops.
    with patch.object(game,'draw_hud'):
        game.draw_world(m.CANVAS)
    m.TEXT_QUEUE.clear()
    raw = Image.frombytes('RGB', (m.BASE_W, m.BASE_H), m.pygame.image.tobytes(m.CANVAS, 'RGB'))
    return raw.crop(CROP).resize(THUMB, Image.Resampling.NEAREST)


def advance(game, elapsed, target):
    while elapsed + 1e-8 < target:
        dt = min(1 / FPS, target - elapsed)
        game.update(dt)
        # Freeze frames pause the effect clock. Sample its real age for VFX.
        elapsed = game.spell_sequences[0]['age'] if game.spell_sequences else elapsed + dt
    return elapsed


def prepare(game, key, page_index):
    training.reset(game, m.Enemy)
    game.trial_page = page_index
    game.last_cast_key = ''
    game.souls.ally = None
    game.souls.seal = 0.
    game.souls.charge = 0
    game.souls.imprint = ()
    if key == 'SOUL':
        game.souls.charge = 3
        game.souls.imprint = ('goblin', 42, 8, 55, 14, 18)
        game.cast_spell(key)
    else:
        game.cast_spell(key)


def render_page(game, page_index, keys):
    cols, rows = 3, (len(keys)+2)//3
    board = Image.new('RGB', (cols * CARD_W, 34 + rows * CARD_H), BG)
    draw = ImageDraw.Draw(board)
    title = training.TITLES[page_index].replace('   ', '  ·  ')
    draw.text((16, 7), 'PHÒNG TẬP VFX  /  ' + title, font=font(17, True), fill=(245, 221, 164))

    for n, key in enumerate(keys):
        prepare(game, key, page_index)
        hit = first_hit(key)
        end = total_time(key)
        phases = (max(.01, hit - .20), min(end - .06, hit + .035), max(hit+.05, end - .23))
        images = []
        elapsed = 0.
        for moment in phases:
            elapsed = advance(game, elapsed, moment)
            images.append(snapshot(game))

        col, row = n % cols, n // cols
        x, y = col * CARD_W, 34 + row * CARD_H
        color = training.SPELLS[key][2] if key in training.SPELLS else (247, 217, 156)
        draw.rounded_rectangle((x + 6, y + 4, x + CARD_W - 6, y + CARD_H - 4),
                               radius=7, fill=(16, 26, 42), outline=color, width=1)
        combo = next((f'   ·   {a}+{b}' for (a,b),v in training.COMBO_BINDINGS.items() if v==key),'')
        draw.text((x + 13, y + 8), f'{(n+1)%10} / {training.hotkeys(game)[n]}  {training.NAMES[key]} / {training.ENGLISH[key]}{combo}',
                  font=font(15, True), fill=color)
        desc = training.GUIDE[key]
        draw.text((x + 13, y + 29), desc, font=font(12), fill=(202, 215, 225))
        labels = (f'CAST {phases[0]:.2f}s', f'HIT {beats_text(key)}', f'TAIL {end:.2f}s')
        for stage, (image, label) in enumerate(zip(images, labels)):
            px = x + 12 + stage * THUMB[0]
            draw.text((px + 2, y + 49), label, font=font(10, True), fill=(192, 211, 222))
            board.paste(image, (px, y + 65))
            draw.rectangle((px, y + 65, px + THUMB[0] - 1, y + 65 + THUMB[1] - 1), outline=(72, 89, 109))
        draw.text((x + 13, y + 191), 'SEARCH: ' + training.VFX_SEARCH[key],
                  font=font(12), fill=(188, 168, 222))
    return board


def run():
    OUT.mkdir(exist_ok=True)
    original_save = m.SAVE_PATH
    with tempfile.TemporaryDirectory() as temp:
        m.SAVE_PATH = Path(temp) / 'save.json'
        game = m.Game()
        try:
            training.enter(game, m.Player, m.Enemy, m.Campaign)
            for page_index, page in enumerate(training.PAGES):
                board = render_page(game, page_index, page)
                if page_index < training.GENERAL_COUNT:
                    slug = ('core','elements','mythic','ultimate','elemental','fusions')[page_index]
                else:
                    spell = training.room_book.SPELLS[page[0]]
                    slug = f'{spell.school.lower()}-{spell.tier+1}'
                path = OUT / f'skills-{page_index + 1:02}-{slug}.png'
                board.save(path)
                print(path)
            prepare(game, 'STEAM_DRAGON', 5)
            advance(game, 0., first_hit('STEAM_DRAGON')+.04)
            game.render()
            m.pygame.image.save(m.WINDOW, str(OUT / 'training-fusion.png'))
            prepare(game, 'FIREWAVE', 3)
            hover = (round(26 * m.WINDOW_W / 480), round(238 * m.WINDOW_H / 270))
            with patch('pygame.mouse.get_pos', return_value=hover):
                game.render()
            hover_path = OUT / 'training-ultimate-hover.png'
            m.pygame.image.save(m.WINDOW, str(hover_path))
            print(hover_path)
        finally:
            if game.gesture:
                game.gesture.stop()
            m.SAVE_PATH = original_save
            m.pygame.quit()


if __name__ == '__main__':
    run()
