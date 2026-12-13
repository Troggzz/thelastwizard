"""Capture the actual window for story and matched daylight comparison boards."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import main as m


def board(g, frames, filename):
    target = m.pygame.Surface((1444, 409 * (len(frames) // 2) - 4))
    target.fill((35, 46, 59))
    for index, setup in enumerate(frames):
        setup(g)
        g.render()
        shot = m.pygame.transform.smoothscale(m.WINDOW, (720, 405))
        target.blit(shot, (724 * (index % 2), 409 * (index // 2)))
    path = ROOT / 'review' / filename
    path.parent.mkdir(exist_ok=True)
    m.pygame.image.save(target, str(path))
    print(path, target.get_size())


def region(g, area, clock):
    g.area_index = area
    g.make_area()
    g.campaign.begin(area)
    g.campaign.current = None
    g.campaign.queue.clear()
    g.campaign.intro_time = g.message_timer = g.last_save_notice = 0
    g.character_intro = 0.
    g.day_time = clock
    g.time = 2.4
    g.state = 'play'


def merchant(g):
    region(g, 0, 83)
    g.bosses_defeated = 1
    g.open_rest_area(resumed=True)
    g.interact_npc()


def ending(g, scene):
    g.campaign.shop_open = False
    g.state = 'ending'
    g.ending_time = (scene + .84) * m.ending.SCENE


def capture():
    with TemporaryDirectory() as tmp, patch.object(m, 'SAVE_PATH', Path(tmp) / 'save.json'):
        g = m.Game()
        g.start_new_game()
        frames = [lambda g, scene=i: setattr(g, 'character_intro',
                  m.prologue.DURATION - (scene + .58) * m.prologue.SCENE) for i in (0, 1, 3)]
        board(g, frames + [merchant, lambda g: ending(g, 1), lambda g: ending(g, 2)],
              'chapters-final.png')
        g.start_new_game()
        board(g, [lambda g, i=i, t=t: region(g, i, t) for i in range(4)
                  for t in (45, 135)], 'night-final.png')
        m.pygame.quit()


if __name__ == '__main__':
    capture()
