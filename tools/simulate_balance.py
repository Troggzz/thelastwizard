r"""Repeatable, paired encounter model plus a headless probe of real campaign rewards.

Run from the project root with .venv\Scripts\python.exe -X utf8 tools/simulate_balance.py.
The simulation does not write player settings or campaign data.
"""
import argparse
import csv
import itertools
from functools import lru_cache
import os
from pathlib import Path
import random
import sys
from unittest.mock import patch

os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', PYGAME_HIDE_SUPPORT_PROMPT='1')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import main as game
import balance_config as cfg
import journey_spells as spells
from market import Market, BY_ID, ITEMS
from room_book import SPELLS, SCHOOLS
from spell_specs import SWORD_HIT_TIMES, SPELL_COSTS, SPELL_COOLDOWNS

SEED = 731912
SWORD_SCALE = .55  # Game.update_spell_sequences applies ceil(damage * .55) per beat.
PROFILES = ('Yếu', 'Trung bình', 'Giỏi')
BUY = ('Không mua', 'Ngẫu nhiên', 'Dồn trượng')
FIELDS = ('max_hp', 'max_mp', 'power', 'defense', 'speed', 'potions_hp', 'potions_mp')


def measure():
    """Use actual fixed enemy rosters, damage paths, XP, rewards and relics."""
    stages = []
    with patch.object(game, 'SAVE_PATH', ROOT/'review'/'balance-unused.json'), \
            patch.object(game, 'load_json', return_value=None), patch.object(game, 'save_json', return_value=True):
        g = game.Game()
        g.start_new_game()
        assert g.coins == 0
        for stage in range(4):
            g.area_index = stage
            g.make_area()
            g.campaign.begin(stage)
            g.school = spells.SCHOOLS[0]
            p = g.player
            start = g.coins
            waves = []
            for idx in range(0, len(g.enemies), 3):
                group = g.enemies[idx:idx+3]
                waves.append((p.level, sum(e.hp for e in group), np.mean([e.damage for e in group]),
                              np.mean([e.speed for e in group]), len(group)))
                for e in group:
                    g.damage_enemy(e, e.hp, e.x, e.y)
            mobs = g.coins-start
            g.spawn_boss()
            pre_boss = p.level
            boss_start = g.time
            for _ in range(300):
                g.damage_boss(g.boss.max_hp)
                if g.boss.dead:
                    break
                g.time += .1
            assert g.boss.dead and g.quest_completed
            burst_seconds = g.time - boss_start
            assert 7 < burst_seconds < 30, (stage, burst_seconds)
            income = g.coins-start
            assert income == mobs + cfg.BOSS_GOLD[stage] + cfg.CLEAR_GOLD[stage]
            stages.append(dict(waves=waves, level=p.level, boss_level=pre_boss,
                               burst_seconds=burst_seconds, income=income, mobs=mobs,
                               power=p.power, hp=p.max_hp, mp=p.max_mp))
            g.apply_boss_relic(stage, silent=True)
            if stage + 1 < len(game.AREAS):
                p.power += cfg.AREA_POWER[stage + 1]
            if stage == 2:
                g.apply_map4_balance()
            g.state = 'play'
    return stages


def exploits(stages):
    shop, player = Market(), game.Player(level=10)
    for a, stage in enumerate(stages):
        def collect():
            return (sum(shop.reward(a, 'enemy', i) for i in range(cfg.ENEMY_COUNT)) +
                    shop.reward(a, 'boss') + shop.reward(a, 'clear'))
        assert collect() == stage['income'] and collect() == 0
        shop.retry(a)
        stage['replay'] = collect()
        assert 0 < stage['replay'] <= stage['income'] // cfg.REPLAY_DIVISOR
        restored = Market()
        restored.load(shop.save(), player)
        shop = restored
        for _ in range(100):
            shop.retry(a)
            assert collect() == 0
    for i, item in enumerate(ITEMS):
        shop, player = Market(), game.Player(level=10)
        gold = item['price']-1
        assert shop.buy(i, player, gold, 0, 0)[:2] == (gold, False)
        gold, ok, _ = shop.buy(i, player, 1000, 0, 1)
        assert ok and gold == 1000-item['price']
        for dt in (.001, .01, .1):
            assert shop.buy(i, player, gold, 0, 1+dt)[:2] == (gold, False)


def purchases(stages, samples):
    """Replay legal purchases at cleared gates. Histories are shared by schools."""
    result = [[[] for _ in BUY] for _ in stages]
    for strategy in range(3):
        for sample in range(samples):
            rng = random.Random(SEED + sample)
            player, market, cash = game.Player(), Market(), cfg.START_GOLD
            for a, stage in enumerate(stages):
                market.begin(a, player)
                result[a][strategy].append(tuple(market.equipped.values()) +
                    ('hp',) * (player.potions_hp-1) + ('mp',) * (player.potions_mp-1) if a else ())
                # One carried flask per type at later entry, before shop purchases.
                if not a:
                    player.potions_hp = player.potions_mp = 1
                player.level = stage['level']
                cash += stage['income']
                if not strategy or a == 3:
                    continue
                for j in range(2):
                    legal = [i for i, item in enumerate(ITEMS) if item['id'] not in market.owned
                             and not market.blocked(item, player, cash, a)]
                    if not legal:
                        break
                    if strategy == 1:
                        i = rng.choice(legal)
                    else:
                        target = next((k for k in ('sun', 'armor', 'bud') if k not in market.owned), None)
                        if not target or ITEMS.index(BY_ID[target]) not in legal:
                            break
                        i = ITEMS.index(BY_ID[target])
                    cash, ok, _ = market.buy(i, player, cash, a, 10*a+j)
                    assert ok and cash >= 0
    return result


def loadouts(stages, a):
    """All legal one-per-slot outfits, including every affordable potion split."""
    cash = sum(s['income'] + s['replay'] for s in stages[:a])
    level = stages[a-1]['level'] if a else 1
    choices = [[None]+[i for i in ITEMS if i['group'] == group and i['level'] <= level]
               for group in cfg.GROUPS if group != 'potion']
    for outfit in itertools.product(*choices):
        equipment = tuple(i['id'] for i in outfit if i)
        left = cash - sum(BY_ID[k]['price'] for k in equipment)
        for hp in range(min(cfg.POTION_CAP, 1 + left//BY_ID['hp']['price'])):
            remaining = left - hp * BY_ID['hp']['price']
            for mp in range(min(cfg.POTION_CAP, 1 + remaining//BY_ID['mp']['price'])):
                yield equipment + ('hp',)*hp + ('mp',)*mp


def modifiers(keys):
    out = dict.fromkeys(FIELDS, 0)
    bonuses = [1.] * len(spells.SLOTS)
    for key in keys:
        item = BY_ID[key]
        if item['group'] == 'potion':
            out['potions_'+key] += 1
        for name, value in item['stats'].items():
            out[name] += value
        for slot in item['slots']:
            bonuses[slot] += item['bonus']
    return [*out.values(), *bonuses]


@lru_cache(maxsize=1)
def contacts():
    """Sample the actual hit circles on a line of three targets and a single boss."""
    columns = []
    spacing = np.arange(15, 101)[:, None]
    x = np.arange(3) * spacing
    for school in SCHOOLS:
        group = []
        for i in range(len(spells.SLOTS)):
            spell = SPELLS[spells.spell_id(school, i)]
            offsets = np.array(spell.offsets)
            weights = np.array([spell.damage_scale(j) for j in range(len(spell.beats))])
            # The nearest enemy is at 80 px. Distances here are relative to that enemy.
            mob = (np.abs(x[..., None]-offsets) < spell.radius) & (x[..., None]+80 <= game.PLAYER_REACH)
            targets = mob.sum(axis=1).mean(axis=0)
            # In Game.area_damage the boss at y=174 has 12 px extra reach and a 1 px y offset.
            boss = np.hypot(offsets, 1) < spell.radius + 12
            assert len(offsets) == len(weights) and boss.any() and mob[:, 0].any(), (school, i)
            group.append([(np.average(hits, weights=weights), np.average(spell.beats, weights=weights*hits))
                          for hits in (targets, boss)])
        columns.append(group)
    # Common sword rain is fixed at (122, 200). Ordinary targets stand at y=190.
    swords = (np.hypot(x+80-122, 10) < 68) & (x+80 <= game.PLAYER_REACH)
    return np.asarray(columns)[None, :, None, None, :, :, :], (swords.sum(axis=1).mean(), 1.)


def cohort(a, stage, samples, loadout, baseline=False):
    """Dimensions: loadout, school, profile, common sample, optional spell slot."""
    rng = np.random.default_rng(SEED+a)
    shape = (1, 1, 3, samples)
    def profile(*values):
        return np.array(values)[None, None, :, None]
    def noise():
        return rng.random(shape)
    # Correlate aim and avoidance for a player, resample encounter by encounter.
    execution = rng.normal(size=shape)
    accuracy = np.clip(profile(.61, .76, .88)+.105*execution, .35, .99)
    exposure = profile(.56, .39, .24)*np.exp(-.45*execution)
    frequency = profile(1., 1.42, 1.85)
    school = np.arange(len(SCHOOLS))[None, :, None, None]
    impacts, sword_contacts = contacts()
    multiplier = np.array(cfg.SCHOOL_POWER)[school]
    stats = np.array(loadout, dtype=float)[:, None, None, :, :]
    life, mana, power, defense, speed, healing, energy = np.moveaxis(stats[..., :7], -1, 0)
    base_hp = stage['hp'] + life
    max_mp = stage['mp'] + mana
    # Summons strike roughly half the time after crossing the enemy camp.
    side = game.Souls(kills=cfg.ENEMY_COUNT*a, guardians=[area['boss_style'] for area in game.AREAS[:a]])
    count = side.capacity
    base = game.Player()
    heal = healing + (base.potions_hp if a == 0 else 1)
    blue = energy + (base.potions_mp if a == 0 else 1)
    health = base_hp + heal*cfg.POTION_HP * profile(.62, .83, .95)
    magic = max_mp + blue * cfg.POTION_MP * profile(.65, .83, .95)
    clock = np.zeros(shape)
    elapsed = noise()*game.day_cycle.CYCLE_SECONDS if a else np.zeros(shape)
    slots = np.array(cfg.SLOT_LEVELS)
    regen = cfg.MP_REGEN
    # Distribution of casting opportunities from priorities and CD caps.
    def combat(level, boss=False, souls_ready=True):
        nonlocal magic
        points = (level-1)*cfg.POINTS_PER_LEVEL
        armor = np.minimum(2, points)
        strength = stage['power'] + power + (points-armor)*cfg.UPGRADE_POWER
        sec = (base.speed + speed + cfg.UPGRADE_SPEED*armor) / base.speed
        attack = cfg.spell_damage(strength)
        ready = (slots <= level) / np.array(cfg.SLOT_CD)
        weight = ready * np.array(cfg.SLOT_POWER)**.65
        # Shared sword rain has its own cooldown, mana cost and damage independent of school or books.
        sword_ready = 1 / SPELL_COOLDOWNS['SWORDS']
        sword_weight = sword_ready * (SWORD_SCALE * len(SWORD_HIT_TIMES))**.65
        pace = frequency/(weight.sum() + sword_weight)
        rates = np.minimum(ready, pace[..., None]*weight)
        swords = np.minimum(sword_ready, pace*sword_weight)
        spend = (rates*cfg.SLOT_MP).sum(-1) + swords*SPELL_COSTS['SWORDS']
        full = np.rint(attack[..., None]*np.array(cfg.SLOT_POWER)*stats[..., 7:]*multiplier[..., None])
        neighbors = impacts[..., int(boss), 0]
        delay = impacts[..., int(boss), 1]
        sword_damage = np.ceil(attack*SWORD_SCALE)*len(SWORD_HIT_TIMES)*sword_contacts[int(boss)]
        dps = ((rates*full*neighbors).sum(-1) + swords*sword_damage)*accuracy
        lag = ((rates*delay).sum(-1) + swords*np.mean(SWORD_HIT_TIMES))/(rates.sum(-1) + swords)
        staff = cfg.staff_damage(strength)*accuracy/float(game.melee.COOLDOWN)
        ally = (np.ceil(attack/2) + min(3, 1+(level-1)//4))*count/(1.05+.13*(count-1))
        ally = ally*profile(.18, .39, .58)*souls_ready
        def fight(hp, limit):
            # Cast to depletion, then use J with the remaining regenerated spells.
            full_time = magic/np.maximum(spend-regen, .01)
            remaining = np.maximum(0, hp - full_time*(dps+ally))
            sustained = dps*np.minimum(1,regen/spend) + ally + staff*.73
            t = np.minimum(hp/(dps+ally), full_time) + remaining/sustained
            t = lag + np.maximum(t, limit)
            return t
        return fight, spend, armor*cfg.UPGRADE_DEFENSE+defense, sec

    def receive(t, hit, interval, avoid, protection):
        # Fractional last attack is sampled instead of always rounded in the same direction.
        attacks = np.floor(np.maximum(0, t)/interval+noise())
        chance = np.clip(avoid, 0, .99)
        # Shared random rolls preserve matched comparisons between loadouts and schools.
        landed = sum((attacks > n) & (noise() < chance) for n in range(12))
        landed += np.floor(np.maximum(0, attacks-12)*chance + noise()).astype(int)
        return np.maximum(1, np.rint(hit)-cfg.DEFENSE_REDUCTION*protection)*landed

    for i, (level, hp, dmg, speed_e, size) in enumerate(stage['waves']):
        fight, spend, armor, sec = combat(level, souls_ready=(a > 0 or i*3 >= game.SOUL_COST))
        t = fight(hp, 0.) * (.85+.30*noise())
        travel = 195/(base.speed*sec)
        clock = clock+t+travel
        phase = (clock+elapsed)%game.day_cycle.CYCLE_SECONDS/game.day_cycle.CYCLE_SECONDS
        dusk = np.clip((phase-.5)*10, 0., 1.)
        dawn = np.clip((phase-.9)*10, 0., 1.)
        night = dusk*dusk*(3-2*dusk)*(1-dawn*dawn*(3-2*dawn))
        approach = (profile(64., 80., 97.)-27)/(speed_e*1.3*(1+cfg.NIGHT_SPEED_BONUS*night))
        if a == 1:
            approach = np.minimum(approach, .48)
        damage = receive(t-approach, dmg*(1+cfg.NIGHT_DAMAGE_BONUS*night), .94, exposure/sec, armor)
        health = health-damage
        magic = np.clip(magic-(spend-regen)*t+regen*travel, 0, None)
        drops = rng.binomial(size, cfg.DROP_CHANCE, size=shape)
        red = rng.binomial(drops, cfg.HP_SHARE)
        extra = int(i*3 < cfg.QUEST_GOALS[a] <= i*3+size)
        gained = (red+extra*cfg.QUEST_REWARDS[a][2])*cfg.POTION_HP*profile(.62,.83,.95)
        health = np.where(health>0, health+gained, health)
        magic += (drops-red+extra*cfg.QUEST_REWARDS[a][3])*cfg.POTION_MP*profile(.65,.83,.95)
    fight, spend, armor, sec = combat(stage['boss_level'], True)
    boss_time = fight(cfg.BOSS_HP[a], 0 if baseline else 1/cfg.BOSS_DPS_LIMIT-1)
    # Phase two begins at 48% HP. Extra poison and burn ticks are approximated.
    hits = receive(boss_time-.35, cfg.BOSS_DAMAGE[a], (1-cfg.BOSS_PHASE_THRESHOLD)*1.9+cfg.BOSS_PHASE_THRESHOLD*1.3, exposure/sec, armor)
    if a in (1, 3):
        protection = cfg.DEFENSE_REDUCTION * armor
        tick = cfg.POISON_DAMAGE if a == 1 else cfg.BURN_DAMAGE
        landed = np.rint(hits / np.maximum(1, cfg.BOSS_DAMAGE[a] - protection))
        hits += landed * np.maximum(1, tick - protection)
    return health>hits, boss_time

def evaluate(stages, samples, baseline, writer, exhaustive=True):
    plans = purchases(stages, samples)
    result = []
    for a, stage in enumerate(stages):
        cases = [[modifiers(k) for k in plan] for plan in plans[a]]
        win, seconds = cohort(a, stage, samples, cases, baseline)
        rates = win.mean(-1)*100
        gap = np.ptp(rates, axis=1)
        best = (0., (), 0, 0)
        solo = best
        outfit_gap = 0.
        groups = list(loadouts(stages, a)) if exhaustive else [()]
        for b in range(0, len(groups), 16):
            batch = groups[b:b+16]
            outcomes, _ = cohort(a, stage, samples, [[modifiers(keys)] for keys in batch], baseline)
            outfit_rates = outcomes.mean(-1)*100
            outfit_gap = max(outfit_gap, np.ptp(outfit_rates, axis=1).max())
            delta = outfit_rates-rates[0]
            for keys, gains in zip(batch, delta):
                school, profile = np.unravel_index(gains.argmax(), gains.shape)
                entry = (float(gains.max()), keys, int(school), int(profile))
                best = max(best, entry)
                if len(keys) == 1:
                    solo = max(solo, entry)
        for i, strategy in enumerate(BUY):
            for j, school in enumerate(SCHOOLS):
                for k, profile in enumerate(PROFILES):
                    t = seconds[i, j, k]
                    writer.writerow(['before' if baseline else 'after', a+1, school, profile, strategy,
                                     samples, int(win[i,j,k].sum()), round(rates[i,j,k],3),
                                     round(t.min(),2), round(np.median(t),2), round(t.max(),2)])
        result.append(dict(rates=rates, gap=gap.max(), low=seconds.min(), high=seconds.max(),
                           best=best, solo=solo, outfits=len(groups), outfit_gap=outfit_gap))
        print('Before' if baseline else 'After', a+1, f'gap={gap.max():.1f}pp',
              f'outfits={len(groups)} gap={outfit_gap:.1f}pp', f'max={best[0]:.1f}pp', best[1], flush=True)
    return result


def report(stages, samples, before, after):
    names = [school[0] for school in SCHOOLS.values()]
    unlocks = ', '.join(str(level) for level in cfg.SLOT_LEVELS if level > 1)
    initial = cfg.SLOT_LEVELS.count(1)
    count = samples * 8 * 4 * 3 * 3
    total = sum(s['income'] for s in stages)
    rows = [
        '# Cân bằng hành trình nguyên tố', '',
        f'Mỗi hệ có {len(spells.SLOTS)} chiêu riêng và 2 chiêu chung. Cấp 1 có {initial} chiêu hệ, Gọi Hồn (X) và Vạn Kiếm (Y). '
        f'Các cấp {unlocks} mở thêm một chiêu hệ mỗi cấp. '
        'Bot chỉ dùng các chiêu đã mở ở đầu từng nhóm quái và khi gặp boss. Cả hai lần đo đều dùng cùng danh sách chiêu mới.', '',
        f'Mỗi cấu hình có {count:,} lượt mô phỏng. Mỗi ô gồm {samples} lượt cùng hệ, màn, trình độ và cách mua. '
        f'Độ lệch lớn nhất giữa tám hệ sau chỉnh là {max(r["gap"] for r in after):.1f} điểm phần trăm. '
        f'Bộ đồ có lợi nhất tăng {max(r["best"][0] for r in after):.1f} điểm so với không mua trong cùng tình huống.', '',
        'Dữ liệu gốc nằm trong [balance_cells.csv](tools/balance_cells.csv), gồm số trận thắng và thời gian hạ boss ước lượng cho 576 ô trước và sau. '
        'Chạy lại trong thư mục game bằng **.venv\\Scripts\\python.exe -X utf8 tools/simulate_balance.py**. Cần NumPy và môi trường Pygame của dự án. '
        'Thêm **--quick** để chỉ chạy ba cách mua và phép đo thưởng, không ghi đè báo cáo.', '',
        '## Các thay đổi đo được', '',
        'Mốc trước là phương án thử nghiệm với hệ số sát thương bằng 1, chưa giới hạn sát thương lên boss, bình máu 55 xu và bình mana 52 xu. '
        'Mốc sau lấy trực tiếp từ balance_config.py với cùng hạt giống. Các điều kiện khác giữ nguyên. '
        f'Bình máu và mana hiện có giá {BY_ID["hp"]["price"]} và {BY_ID["mp"]["price"]} xu. '
        f'Boss nhận tối đa {cfg.BOSS_DPS_LIMIT*100:.1f}% máu mỗi giây với dự trữ ban đầu bằng một giây.', '',
        '| Màn | Chênh hệ trước → sau (điểm %) | Tăng tối đa của 1 món sau | Tăng tối đa của bộ đồ trước → sau | Bộ đã quét trước → sau | Boss trước (s) | Boss sau (s) |',
        '|---|---:|---:|---:|---:|---:|---:|',
    ]
    for i, (x, y) in enumerate(zip(before, after), 1):
        rows.append(f'| {i} | {x["gap"]:.1f} → {y["gap"]:.1f} | {y["solo"][0]:.1f} | '
                    f'{x["best"][0]:.1f} → {y["best"][0]:.1f} | {x["outfits"]} → {y["outfits"]} | '
                    f'{x["low"]:.2f}–{x["high"]:.2f} | {y["low"]:.2f}–{y["high"]:.2f} |')
    rows.extend(['', f'Khi giữ nguyên từng bộ đồ trong toàn bộ {sum(x["outfits"] for x in after):,} trường hợp sau chỉnh, '
                 f'chênh lệch lớn nhất giữa các hệ là {max(x["outfit_gap"] for x in after):.1f} điểm phần trăm.', '',
                 'Độ chênh trong bảng là giá trị lớn nhất khi giữ nguyên màn, trình độ và chiến lược mua. '
                 'Khoảng thời gian tính cả trường hợp giả định người chơi đánh tiếp sau khi cạn máu để phát hiện boss quá lâu.', '',
                 'Probe không đồ họa gọi cơ chế sát thương boss mỗi 0,1 giây với đòn bằng toàn bộ máu boss để xác nhận chặn sát thương cực đại. '
                 'Bốn mốc thời gian kiểm tra lần lượt là ' + ', '.join(f'{s["burst_seconds"]:.1f}' for s in stages) + ' giây. '
                 'Đây không phải thời gian hạ boss trong một lượt chơi thực tế.', '',
                 '## Tỉ lệ thắng theo hệ (%)', '',
                 'Mỗi ô là trung bình có trọng số bằng nhau của ba trình độ và ba cách mua, theo thứ tự trước → sau.', '',
                 '| Hệ | Hệ số sau | Màn 1 | Màn 2 | Màn 3 | Màn 4 |', '|---|---:|---:|---:|---:|---:|'])
    for j, name in enumerate(names):
        values = [f'{x["rates"][:,j].mean():.1f} → {y["rates"][:,j].mean():.1f}' for x, y in zip(before, after)]
        rows.append(f'| {name} | {cfg.SCHOOL_POWER[j]:g} | '+ ' | '.join(values)+' |')
    rows.extend(['', '## Tỉ lệ thắng theo cách mua (%)', '',
                 'Trung bình tám hệ. Ba cách mua giống hệt nhau ở màn 1 vì quầy chỉ mở sau boss. '
                 'Dồn trượng là dành tiền cho Trượng Nhật Thực, sau đó ưu tiên Áo Vỏ Cây và Nhẫn Mầm Non. '
                 'Ba cách mua đi thẳng qua các màn. Sau hai màn còn thiếu 8 xu để mua trượng. Nếu thắng lại màn đầu, có thể mua sớm hơn một màn.', '',
                 '| Màn | Trình độ | Không mua trước → sau | Ngẫu nhiên trước → sau | Dồn trượng trước → sau |',
                 '|---|---|---:|---:|---:|'])
    for i, (x, y) in enumerate(zip(before, after), 1):
        for k, label in enumerate(PROFILES):
            values = [f'{x["rates"][j,:,k].mean():.1f} → {y["rates"][j,:,k].mean():.1f}' for j in range(3)]
            rows.append(f'| {i} | {label} | '+' | '.join(values)+' |')
    rows.extend(['', '## Thu nhập và bộ đồ mạnh nhất', '',
                 'Đo trực tiếp bằng cách khởi tạo màn và gọi cơ chế hạ từng quái, boss, nhận thưởng và nhặt di vật trong game. '
                 'Phép đo này tách khỏi tệp lưu. Bảng ghi mức dọn sạch, không tính quái hồi sinh.', '',
                 '| Màn | Cấp cuối | Quái | Boss | Hoàn thành | Tổng xu | Quỹ chơi lại | Bộ tăng nhiều nhất so với tay không |',
                 '|---|---:|---:|---:|---:|---:|---:|---|'])
    for a, (stage, data) in enumerate(zip(stages, after)):
        gain, combo, school, profile = data['best']
        nameset = ' + '.join(BY_ID[k]['name'] for k in combo)
        desc = f'{nameset} ({names[school]}, {PROFILES[profile].lower()}, +{gain:.1f} điểm)' if combo else 'Chưa có shop'
        rows.append(f'| {a+1} | {stage["level"]} | {stage["mobs"]} | {cfg.BOSS_GOLD[a]} | {cfg.CLEAR_GOLD[a]} | '
                    f'{stage["income"]} | {stage["replay"]} | {desc} |')
    rows.extend(['', f'Tổng thu {total} xu cho bốn màn, mua mỗi món một lần cần {sum(i["price"] for i in ITEMS)} xu. '
                 'Sau màn 1 có thể mua Bùa Mai Rùa và Mũ Cỏ Lau, hoặc một bình. Quỹ chơi lại được kiểm tra trên sổ thưởng của game. '
                 'Sau khi tiêu hết quỹ và đọc lại dữ liệu, 100 vòng nhận lại mỗi màn đều cho 0 xu. '
                 'Cả 24 món đều từ chối nếu thiếu 1 xu. Ba lần xác nhận lặp sau 1, 10 và 100 ms không trừ tiền lần hai.', '',
                 '## Giả định và giới hạn', '',
                 f'- Hạt giống {SEED}, NumPy {np.__version__}. Mỗi hệ và cách mua dùng cùng bộ lần né, nhịp giao tranh, rơi bình và pha ngày đêm cho từng mẫu. '
                 'Kết quả là xác suất qua từng màn khi đã đến đó, không nhân thành xác suất hoàn thành chiến dịch.',
                 '- Mô phỏng 12 nhóm ba quái với HP, tốc độ, sát thương, cấp mở chiêu và số xu đo trong game. '
                 'Ưu tiên hai điểm phòng thủ đầu, sau đó tăng sức mạnh. Thời gian tung chiêu dựa trên hồi chiêu và trung bình mốc trúng có trọng số sát thương. '
                 f'Khi hết mana, dùng đòn J xen kẽ chiêu nhờ hồi {cfg.MP_REGEN:g} mana/giây.',
                 f'- Gọi Hồn chỉ góp sát thương sau khi thu {game.SOUL_COST} hồn đầu tiên. Sức mạnh và số ô đầu màn quyết định sát thương ước tính. '
                 f'Vạn Kiếm có {len(SWORD_HIT_TIMES)} nhịp, tốn {SPELL_COSTS["SWORDS"]} mana, hồi sau {SPELL_COOLDOWNS["SWORDS"]:g} giây. '
                 'Hệ số nguyên tố và sách chỉ tăng sát thương chiêu riêng.',
                 '- Mỗi nhóm đứng thẳng hàng, quái đầu cách 80 px, khoảng cách giữa hai quái kế tiếp phân bố đều từ 15 đến 100 px. '
                 f'Bot tính số mục tiêu trúng từng nhịp theo độ lệch tâm, bán kính chiêu và tầm đánh {game.PLAYER_REACH:g} px. '
                 'Với boss đứng yên, tâm lệch dọc 1 px và bán kính trúng tăng 12 px. Nhịp nào vượt ra ngoài vùng trúng không đóng góp sát thương. '
                 'Mô hình dùng tỉ trọng sát thương từng nhịp và bỏ qua sai số làm tròn giữa các nhịp.',
                 '- Ba trình độ có độ chính xác cơ sở 61/76/88%, nhịp tung 1/1,42/1,85 chiêu mỗi giây, xác suất trúng đòn cơ sở 56/39/24%. '
                 'Biến thiên kỹ năng chung tác động cả né và ngắm. Hiệu suất dùng bình máu 62/83/95%, mana 65/83/95%. '
                 'Nội suy sát thương theo đêm và hai pha boss, giản lược thiêu đốt, độc, khống chế và vị trí thật của quái.',
                 '- Màn đầu dùng túi khởi điểm. Các màn sau giả định còn một bình mỗi loại trước khi tính bình mua. '
                 'Phép quét thử mọi tổ hợp theo số xu dọn sạch các màn trước, giới hạn cấp, một món mỗi loại và sức chứa còn lại, gồm cả không mua. '
                 'Mỗi tổ hợp được so với không mua ở cùng hệ, màn, trình độ và mẫu. Quét cả ngân sách tối đa khi thắng lại các màn trước. Không tính trang phục hoặc đổi đồ giữa chừng. '
                 'Nhánh ngẫu nhiên mua tối đa hai món hợp lệ mỗi lần ghé quầy.',
                 '- Cần người chơi thử riêng khả năng né đạn ở hầm ngục, hiệu quả đóng băng và hút địch, độ dễ đọc các chiêu nhiều nhịp, '
                 'cảm giác giá bình so với trang bị và các lượt bỏ qua nhiều quái. Mẫu 200 trận có độ phân giải 0,5 điểm phần trăm. '
                 'Mốc 20 điểm là kết quả của mô hình và bộ mẫu trên, chưa phải bảo đảm cho mọi kiểu chơi.', ''])
    (ROOT/'CAN_BANG.md').write_text('\n'.join(row.rstrip() for row in rows), encoding='utf-8', newline='\n')


def main(samples, quick):
    stages = measure()
    exploits(stages)
    print('Income, level, reduced replay', [(s['income'], s['level'], s['replay']) for s in stages], flush=True)
    import io
    output = io.StringIO(newline='')
    writer = csv.writer(output, lineterminator='\n')
    writer.writerow(['version', 'stage', 'school', 'profile', 'strategy', 'samples', 'wins', 'win_pct',
                     'boss_min_s', 'boss_median_s', 'boss_max_s'])
    with patch.object(cfg, 'SCHOOL_POWER', (1.,)*8), patch.dict(BY_ID['hp'], price=55), patch.dict(BY_ID['mp'], price=52):
        before = evaluate(stages, samples, True, writer, not quick)
    after = evaluate(stages, samples, False, writer, not quick)
    if not quick:
        (ROOT/'tools'/'balance_cells.csv').write_text(output.getvalue(), encoding='utf-8', newline='\n')
        report(stages, samples, before, after)
    for data in after:
        assert max(data['gap'], data['outfit_gap']) <= 10+1e-8
        assert data['best'][0] <= 20+1e-8
        assert (data['rates'][1:] - data['rates'][0]).max() <= 20+1e-8
        assert data['rates'][0, :, 1].min() > 0
        assert 7 < data['low'] <= data['high'] < 120
    assert all(d['rates'][0,:,1].mean() < d['rates'][1,:,1].mean() for d in after[1:])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--samples', type=int, default=200)
    parser.add_argument('--quick', action='store_true')
    args = parser.parse_args()
    if args.samples < 200:
        parser.error('at least 200 paired samples are required')
    main(args.samples, args.quick)
