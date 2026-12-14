"""Capture complete 960x540 practice windows at matching simulation ticks."""
import hashlib
import importlib.abc
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
BASE = '6fc6f7a'
DIRS = dict(FIRE='hoa/lan2', ICE='bang', STORM='loi', WATER='thuy', WIND='phong',
            EARTH='tho', LIGHT='quang', DARK='am')


class Baseline(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Read previous modules directly, preserving asset locations."""
    def git_bytes(self, *args):
        return subprocess.check_output(['git', '-c', f'safe.directory={ROOT.as_posix()}', *args], cwd=ROOT)

    def __init__(self):
        self.files = set(self.git_bytes('ls-tree', '--name-only', BASE).decode().splitlines())

    def find_spec(self, fullname, path, target=None):
        file = fullname + '.py'
        if path is None and file in self.files:
            return importlib.util.spec_from_file_location(fullname, ROOT/file, loader=self)

    def exec_module(self, module):
        code = self.git_bytes('show', f'{BASE}:{module.__name__}.py')
        exec(compile(code, module.__file__, 'exec'), module.__dict__)


def capture(mode):
    os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
    sys.path.insert(0, str(ROOT))
    if mode == 'before':
        sys.meta_path.insert(0, Baseline())
    import main as m
    import training as tr
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp, patch.object(m, 'SAVE_PATH', Path(tmp)/'save.json'):
        g = m.Game()
        g.handle_key(m.pygame.K_p)
        g.presentation.muted = True
        m.WINDOW = m.pygame.display.set_mode((960, 540))
        for room, school in enumerate(tr.room_book.SCHOOLS, 1):
            out = ROOT/'review/vfx'/DIRS[school]/'window'
            out.mkdir(parents=True, exist_ok=True)
            tr.switch_room(g, room, m.Enemy)
            records = {}
            for reserve in (False, True):
                g.reserve_open = reserve
                for key in tr.current_page(g):
                    random.seed(381)
                    g.time = g.presentation.elapsed = 0.
                    tr.reset(g, m.Enemy)
                    for i, enemy in enumerate(g.enemies):
                        enemy.x = g.player.x + 58 + i*44
                        enemy.hp = enemy.max_hp = 100000
                    g.cast_spell(key)
                    trace = []
                    last = None
                    frames = []
                    for tick in range(360):
                        hp = [e.hp for e in g.enemies]
                        g.update(1/120)
                        if hp != [e.hp for e in g.enemies]:
                            last = tick
                        trace.append(([round(e.hp, 4) for e in g.enemies], g.player.spell_cd.copy(),
                                      [(s['next_hit'], round(s['age'], 6)) for s in g.spell_sequences]))
                        if tick % 4 == 3:
                            g.render()
                            frames.append(m.WINDOW.copy())
                        if tick >= 117 and not g.spell_sequences and last is not None and tick-last > 36:
                            break
                    if key == 'SOUL':
                        last = 36
                    if last is None:
                        raise ValueError(key)
                    index = min(len(frames)-1, (last+6)//4)
                    records[key] = [index, hashlib.sha256(json.dumps(trace, sort_keys=True).encode()).hexdigest()]
                    m.pygame.image.save(frames[index], str(out/f'{key}_{mode}.png'))
                    if key in ('SOUL','SWORDS'):
                        strip = m.pygame.Surface((480*8, 270))
                        for j in range(8):
                            img = frames[round((len(frames)-1)*j/7)]
                            strip.blit(m.pygame.transform.scale(img, (480, 270)), (j*480, 0))
                        m.pygame.image.save(strip, str(out/f'{key}_8_{mode}.png'))
                    frames.clear()
            if mode == 'after' and json.loads((out/'before.json').read_text()) != records:
                raise AssertionError(f'{school} timing or damage changed')
            (out/(mode+'.json')).write_text(json.dumps(records, indent=2))
            print(mode, school, len(records), flush=True)


if __name__ == '__main__':
    if sys.argv[1:] not in (['before'], ['after']):
        raise SystemExit('Usage: python tools/window_review.py before|after')
    capture(sys.argv[1])
