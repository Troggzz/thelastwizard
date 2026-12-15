"""Isolated training arena and experimental spell book."""
import copy
import fire_vfx
import math
import random
import pygame
from soul_magic import Souls
from lab_playback import Playback
from spell_specs import PLAYER_REACH
import lab_myth, lab_arcane, lab_ultimates, lab_elements, lab_nature, lab_celestial
from elemental_book import BOOK
import room_book, room_audio
import balance_config as cfg
from room_quick_names import NAMES as QUICK_NAMES
from room_control_names import NAMES as CONTROL_NAMES
from room_ultimates_names import NAMES as ULTIMATE_NAMES

HOTKEYS = 'QERTYCXBN'
STANDARD = ('Q','E','R','GRAVITY','SWORDS','METEOR','SOUL','DRAGON','CHAINS')
TRIAL = ('FROST','THORNS','TIDAL','QUAKE','PHOENIX','ECLIPSE','SOUL','TEMPEST','LOTUS')
MYTH = ('KRAKEN','SCARAB','WOLF','BELL','CLOCK','MIRROR','SOUL','SERPENT','COMET')
ULTIMATE = ('FIREWAVE','FROSTLANCE','THUNDERCLAP','GROUNDBREAK','HOLYSMITE',
            'SHADOWRIFT','BLADESTORM','SPIRITBARRAGE','SOUL')
ELEMENTAL = tuple(BOOK)
ELEMENTS = ELEMENTAL[:8] + ('SOUL',)
FUSIONS = ELEMENTAL[8:] + ('SOUL',)
PAGES = (STANDARD, TRIAL, MYTH, ULTIMATE, ELEMENTS, FUSIONS)
TITLES = ('01   CƠ BẢN','02   NGUYÊN TỐ','03   THẦN THOẠI','04   TUYỆT KỸ',
          '05   NGUYÊN LỰC','06   HỢP THỂ')
COMBO_BINDINGS = {(1, 2): 'STEAM_DRAGON', (3, 4): 'PRISM_CATASTROPHE'}
NUMBER_WINDOW = .09
GENERAL_COUNT = len(PAGES)
PAGES += tuple(room_book.PAGES)
ROOM_PAGE_COUNT = len(room_book.PAGE_TITLES)
JOURNEY = len(room_book.TIERS)
ARCHIVE = tuple(i for i in range(ROOM_PAGE_COUNT) if i != JOURNEY)
TITLES += tuple(f'{v[0].upper()}  /  {title}' for v in room_book.SCHOOLS.values() for title in room_book.PAGE_TITLES)
ROOMS = ('Chung',) + tuple(v[0] for v in room_book.SCHOOLS.values())
# Caption, affinity, ink, times, damage multiplier per contact
SPELLS = {
    'KRAKEN': ('HẢI QUÁI','THỦY',(73,227,203),(.60,.96),2),
    'SCARAB': ('KIM GIÁP','QUANG',(255,219,104),(.76,),5),
    'WOLF': ('LANG HỒN','LINH',(133,203,255),(.48,.81),2),
    'BELL': ('ĐẠI CHUNG','KIM',(253,187,97),(.65,.98,1.31),2),
    'CLOCK': ('THỜI GIỚI','THỜI',(255,211,121),(.74,),3),
    'MIRROR': ('KÍNH VỠ','ẢO',(179,184,255),(.50,.73,.96),2),
    'SERPENT': ('LINH XÀ','MỘC',(138,249,127),(.62,),4),
    'COMET': ('SAO BĂNG','TINH',(214,149,255),(.44,.60,.76,.92,1.08),1),
    'FROST': ('BĂNG TRỤ','BĂNG',(124,222,255),(.55,),3),
    'THORNS': ('DÂY LEO','MỘC',(142,238,113),(.55,),2),
    'TIDAL': ('SÓNG THẦN','THỦY',(91,188,248),(.55,.85),2),
    'QUAKE': ('ĐỊA QUYỀN','THỔ',(243,177,104),(.55,),4),
    'PHOENIX': ('PHƯỢNG','HỎA',(255,132,78),(.55,),4),
    'ECLIPSE': ('NHẬT THỰC','ÁM',(255,101,136),(.55,),5),
    'TEMPEST': ('LỐC XOÁY','PHONG',(102,237,213),(.55,.72,.89,1.06),1),
    'LOTUS': ('LIÊN HOA','QUANG',(255,167,223),(.55,),3),
    'FIREWAVE': ('HỎA TRIỀU','HỎA',(255,148,49),(.48,.68,.88),2),
    'FROSTLANCE': ('BĂNG THƯƠNG','BĂNG',(126,224,255),(.74,),5),
    'THUNDERCLAP': ('LÔI VỰC','LÔI',(105,197,255),(.54,.78,1.02),2),
    'GROUNDBREAK': ('ĐỊA LIỆT','THỔ',(235,167,92),(.44,.62,.80,.98),1),
    'HOLYSMITE': ('THIÊN QUANG','QUANG',(255,221,118),(.72,),5),
    'SHADOWRIFT': ('ẢNH LIỆT','ÁM',(203,108,255),(.50,.80),3),
    'BLADESTORM': ('KIẾM VŨ','KIM',(124,207,255),(.48,.66,.84,1.02),2),
    'SPIRITBARRAGE': ('HỒN KÍCH','LINH',(123,247,210),(.40,.58,.76,.94,1.12),1),
}


NAMES = dict(zip(STANDARD, ('Sét Liên Hoàn','Cầu Lửa','Bùng Nổ Hư Không','Hắc Động','Vạn Kiếm','Thiên Thạch','Gọi Hồn','Lôi Long','Xiềng Hồn')))
NAMES.update(zip(TRIAL, ('Băng Trụ','Dây Leo Ăn Thịt','Sóng Thần','Địa Quyền','Phượng Hoàng','Nhật Thực','Gọi Hồn','Bão Lốc','Liên Hoa')))
NAMES.update(zip(MYTH, ('Xúc Tu Biển Sâu','Bọ Hung Mặt Trời','Song Lang','Đại Hồng Chung','Vỡ Thời Gian','Vạn Kính','Gọi Hồn','Linh Xà','Mưa Sao Băng')))
NAMES.update(zip(ULTIMATE, ('Hỏa Triều','Băng Thương','Lôi Vực','Địa Liệt','Thiên Quang','Ảnh Liệt','Kiếm Vũ','Linh Hồn Kích','Gọi Hồn')))
ENGLISH = dict(zip(STANDARD, ('Chain Lightning','Fireball','Void Nova','Gravity Well','Thousand Swords','Meteor Strike','Soul Summon','Thunder Dragon','Arcane Chains')))
ENGLISH.update(zip(TRIAL, ('Frost Pillar','Devouring Vines','Tidal Breaker','Earth Fist','Phoenix Dive','Eclipse Beam','Soul Summon','Tempest Cyclone','Lotus Bloom')))
ENGLISH.update(zip(MYTH, ('Abyssal Kraken','Solar Scarab','Twin Spirit Wolves','Resonant Bell','Time Shatter','Mirror Fracture','Soul Summon','Verdant Serpent','Comet Barrage')))
ENGLISH.update(zip(ULTIMATE, ('Inferno Wave','Glacial Lance','Thunderclap Storm','Groundbreak Fissure','Holy Smite','Shadow Rift','Blade Storm','Spectral Barrage','Soul Summon')))
GUIDE = {
    'Q':f'Sét lan trong tầm {PLAYER_REACH} từ chỗ niệm', 'E':f'Bay tối đa {PLAYER_REACH}, nổ bán kính 38 khi trúng',
    'R':'Nổ ngay phía trước, bán kính 70', 'GRAVITY':'Hút trong tầm 145 rồi nổ ở 1,65 giây',
    'SWORDS':'8 đợt xuyên trong bán kính 68 từ 0,55 giây', 'METEOR':'Rơi sau 0,85 giây, bán kính 90',
    'DRAGON':'Lôi long lao tới 125, trúng sau 0,65 giây', 'CHAINS':'Trói 1 giây trong bán kính 65',
    'SOUL':'Chiến dịch: 3 hồn, hồi 12s. Cấp 5/10/15/16 mở thêm ô.',
    'KRAKEN':'2 cú đập xúc tu tại 0,60 và 0,96 giây',
    'SCARAB':'Bọ thần bung cánh, đòn xuyên giáp ở 0,76 giây',
    'WOLF':'Linh lang lao vồ hai nhịp tại 0,48 và 0,81 giây',
    'BELL':'Đại hồng chung dội sóng 3 lần, khóa quái 1,8 giây',
    'CLOCK':'Đóng băng thời gian 1,8 giây rồi vỡ mặt đồng hồ',
    'MIRROR':'Gương vỡ quét 3 lát cắt tại 0,50/0,73/0,96 giây',
    'SERPENT':'Linh xà ngoạm mục tiêu lớn ở 0,62 giây',
    'COMET':'Mưa sao rơi dồn dập 5 lần từ 0,44 tới 1,08 giây',
    'FROST':'Trụ băng dựng tại 0,55s · khóa chân 1,10s',
    'THORNS':'Rễ cắn tại 0,55s · trói 1,45s',
    'TIDAL':'Sóng ép tới rồi vỡ tại 0,55/0,85s',
    'QUAKE':'Nắm đấm đá nện tại 0,55s · hất lùi mạnh',
    'PHOENIX':'Phượng lao xuống tại 0,55s · nổ lửa rộng',
    'ECLIPSE':'Tia nhật thực xuyên xuống tại 0,55s',
    'TEMPEST':'Lốc cắt trúng 4 nhịp từ 0,55 tới 1,06s',
    'LOTUS':'Sen tinh thể bung tại 0,55s · lan vòng',
    'FIREWAVE':'3 đợt lửa quét ngang, hất địch lùi',
    'FROSTLANCE':'Thương băng xuyên tới đích, vỡ thành mảnh',
    'THUNDERCLAP':'3 tia sét giáng lệch nhịp quanh tâm',
    'GROUNDBREAK':'Khe nứt chạy ngang, đá nhọn trồi liên tiếp',
    'HOLYSMITE':'Thiên quang giáng thẳng, nổ vòng vàng',
    'SHADOWRIFT':'Hai khe tối xé chéo qua vùng địch',
    'BLADESTORM':'12 kiếm xoay rồi bung vòng chém bốn nhịp',
    'SPIRITBARRAGE':'5 linh thể lao nối tiếp từ hai phía',
}
VFX_SEARCH = {
    'Q':'chain lightning, electric arc, zap impact',
    'E':'fireball throw, flame trail, fire impact',
    'R':'void nova, dark explosion, rift burst',
    'GRAVITY':'black hole suction, vortex pull, implosion',
    'SWORDS':'spectral sword summon, sword barrage, stab hit',
    'METEOR':'meteor call, falling meteor, crater impact',
    'SOUL':'soul summon, spirit portal, ghost creature',
    'DRAGON':'lightning dragon, thunder serpent, dragon strike',
    'CHAINS':'arcane chains, chain bind, chain snap',
    'FROST':'frost spikes, ice pillar, crystal shatter',
    'THORNS':'devouring vines, thorn snare, root impact',
    'TIDAL':'tidal wave, water wall, wave crash',
    'QUAKE':'earth fist, stone hammer, ground impact',
    'PHOENIX':'phoenix dive, fire bird, ember impact',
    'ECLIPSE':'eclipse beam, dark sun, shadow ray',
    'TEMPEST':'wind vortex, cyclone, cutting wind',
    'LOTUS':'arcane lotus, crystal bloom, petal burst',
    'KRAKEN':'abyssal tentacle, kraken slam, suction ring',
    'SCARAB':'solar scarab, golden beetle, wing burst',
    'WOLF':'spirit wolf, spectral pounce, ghost trail',
    'BELL':'magic bell, resonant shockwave, sonic ring',
    'CLOCK':'time stop, clock face fracture, temporal burst',
    'MIRROR':'mirror portal, glass shards, reflection slash',
    'SERPENT':'verdant serpent, vine dragon, nature bite',
    'COMET':'comet rain, starfall barrage, astral impact',
    'FIREWAVE':'wide fire wave, flame ribbon, ground sweep',
    'FROSTLANCE':'ice lance throw, crystal spear, ice shatter',
    'THUNDERCLAP':'thunderclap, lightning call, branching bolts',
    'GROUNDBREAK':'ground fissure, earth spikes, rock burst',
    'HOLYSMITE':'holy smite, divine pillar, radiant shockwave',
    'SHADOWRIFT':'shadow rift, dark slash, dimensional tear',
    'BLADESTORM':'blade storm, orbiting swords, circular slash',
    'SPIRITBARRAGE':'spectral barrage, ghost charge, spirit impact',
}


for _key, (_label, _school, _ink, _power, _name, _en, _guide, _search) in BOOK.items():
    SPELLS[_key] = (_label, _school, _ink, lab_elements.BEATS[_key], _power)
    NAMES[_key], ENGLISH[_key], GUIDE[_key], VFX_SEARCH[_key] = _name, _en, _guide, _search


for _key, _spell in room_book.SPELLS.items():
    _vn, _en, _color, _, _, _effect = room_book.SCHOOLS[_spell.school]
    if _spell.variant == 7:
        _label, _name, _animal, _motion, _cue = room_book.BEASTS[_spell.school]
        SPELLS[_key] = (_label, _vn.upper(), _color, _spell.beats, _spell.power)
        NAMES[_key], ENGLISH[_key] = _name, _animal
        GUIDE[_key] = f'{_motion} · {_effect.lower()}'
        VFX_SEARCH[_key] = f'{_animal}, {_cue}, pixel art'
        continue
    _catalog = room_book.SIGNATURE_NAMES if _key in room_book.SIGNATURE_NAMES else (QUICK_NAMES, CONTROL_NAMES, ULTIMATE_NAMES)[_spell.tier]
    _form, _name, _search, _motion = _catalog[_key]
    SPELLS[_key] = (_form.upper(), _vn.upper(), _color, _spell.beats, _spell.power)
    NAMES[_key], ENGLISH[_key] = _name, _search
    GUIDE[_key] = f'{_motion} · {_effect.lower()}'
    VFX_SEARCH[_key] = f'{_search}, {_en.lower()} impact, pixel art'


def room_index(g):
    return 0 if g.trial_page < GENERAL_COUNT else (g.trial_page-GENERAL_COUNT)//ROOM_PAGE_COUNT+1


def first_page(index):
    return GENERAL_COUNT+(index-1)*ROOM_PAGE_COUNT if index else 0


def room_rect(i):
    return pygame.Rect(7+i*43,211,41,13)


def reserve_page(g):
    room = room_index(g)
    if not room:
        return ()
    school = tuple(room_book.SCHOOLS)[room-1]
    return tuple(f'{school}_{n:02}' for n in cfg.RESERVE_IDS[school])


def current_page(g):
    return reserve_page(g) if getattr(g, 'reserve_open', False) else PAGES[g.trial_page]


def is_journey(g):
    room = room_index(g)
    return bool(room and g.trial_page == first_page(room)+JOURNEY and not getattr(g, 'reserve_open', False))


def hotkeys(g):
    import journey_spells
    return journey_spells.HOTKEYS if is_journey(g) else HOTKEYS[:len(current_page(g))]


def comparison_keys(g, key):
    if is_journey(g):
        pos = current_page(g).index(key)
        return tuple(PAGES[first_page(i)+JOURNEY][pos] for i in range(1, len(ROOMS)))
    return tuple(school + key[-3:] for school in room_book.SCHOOLS)


def switch_room(g,index,enemy_type):
    g.reserve_open = g.archive_open = False
    index %= len(ROOMS)
    g.trial_page = first_page(index)+JOURNEY if index else 0
    if not index:
        g.lab.compare = False
    reset(g,enemy_type)


def next_page(g):
    g.reset_hand_input()
    clear_numbers(g)
    g.lab.reset()
    room = room_index(g)
    if not room:
        g.trial_page = (g.trial_page+1) % GENERAL_COUNT
    elif g.archive_open:
        base = first_page(room)
        offset = ARCHIVE.index(g.trial_page-base)
        g.trial_page = base+ARCHIVE[(offset+1) % len(ARCHIVE)]
    elif reserve_page(g):
        g.lab.compare = False
        g.reserve_open = not g.reserve_open


def lab_command(g, key, enemy_type):
    if not g.training:
        return False
    lab = g.lab
    if key == pygame.K_p:
        lab.paused = not lab.paused
        lab.step = False
    elif key == pygame.K_PERIOD:
        lab.paused = lab.step = True
    elif key == pygame.K_k:
        lab.speed = {1.: .5, .5: .25, .25: 1.}[lab.speed]
    elif key == pygame.K_l:
        lab.loop = not lab.loop
    elif key == pygame.K_i:
        lab.boxes = not lab.boxes
    elif key == pygame.K_o:
        lab.single = not lab.single
        reset(g, enemy_type)
    elif key == pygame.K_f:
        g.sparring = not g.sparring
        reset(g, enemy_type)
    elif key == pygame.K_F2 and room_index(g):
        g.reserve_open = lab.compare = False
        g.archive_open = not g.archive_open
        g.trial_page = first_page(room_index(g)) + (ARCHIVE[0] if g.archive_open else JOURNEY)
        reset(g, enemy_type)
    elif key == pygame.K_v:
        if is_journey(g) and g.lab.key in ('SOUL', 'SWORDS'):
            g.say('Đây là chiêu chung cho mọi hệ', 1.5)
            return True
        if g.reserve_open:
            g.say('Nhấn Tab về Hành trình để so sánh', 1.5)
            return True
        lab.compare = not lab.compare
        if lab.compare:
            if not room_index(g):
                switch_room(g, 1, enemy_type)
            page = current_page(g)
            g.cast_spell(lab.key if lab.key in page and lab.key in room_book.SPELLS else page[0])
    else:
        return False
    return True


def duration(key):
    if key in room_book.SPELLS:
        return room_book.SPELLS[key].duration
    if key in ELEMENTAL:
        return lab_elements.DURATION
    if key in ULTIMATE:
        return lab_ultimates.DURATION
    return 1.75 if key in MYTH else 1.40


def slot_rect(i):
    return pygame.Rect(7+i*47, 228, 45, 26)


def slot_at(pos, count):
    for i in range(count):
        if slot_rect(i).collidepoint(pos):
            return i
    return None


def clear_numbers(g):
    g.training_number_buffer = {}
    g.training_held = set()


def number_down(g, number):
    if not 1 <= number <= len(current_page(g)) or number in g.training_held:
        return
    g.training_held.add(number)
    page = current_page(g)
    if number > 4:
        g.cast_spell(page[number-1])
        return
    # Resolve singles on the next simulation tick. Only the last page waits
    # for overlap, and key-up always resolves a tap immediately.
    wait = 0.
    if page == FUSIONS:
        wait = NUMBER_WINDOW
        for other in g.training_number_buffer:
            combo = COMBO_BINDINGS.get(tuple(sorted((other, number))))
            if combo:
                del g.training_number_buffer[other]
                g.cast_spell(combo)
                return
    g.training_number_buffer[number] = (page[number-1], g.time + wait)


def number_up(g, number):
    g.training_held.discard(number)
    pending = g.training_number_buffer.pop(number, None)
    if pending:
        g.cast_spell(pending[0])


def tick_numbers(g):
    for number, (key, deadline) in list(g.training_number_buffer.items()):
        if g.time >= deadline:
            del g.training_number_buffer[number]
            g.cast_spell(key)


def tooltip(g,s,text):
    from control_bindings import key_label
    if g.spell_sequences or g.cast_pose > 0 or g.player.attack_anim > 0 or g.projectiles:
        return
    window=pygame.display.get_surface()
    mx,my=pygame.mouse.get_pos()
    slot=slot_at((mx*480/window.get_width(),my*270/window.get_height()),len(current_page(g)))
    if slot is None:
        return
    page=current_page(g)
    key=page[slot]
    color=SPELLS[key][2] if key in SPELLS else (247,217,156)
    if key in SPELLS:
        beats=' / '.join(format(value,'.2f').replace('.',',') for value in SPELLS[key][3])
        timing=f'Trúng {beats}s  ·  hết {duration(key):.2f}s'.replace('.',',')
    else:
        timing={
            'Q':'Trúng ngay · hiệu ứng 0,62s', 'E':'Trúng khi đạn chạm · đuôi nổ 0,55s',
            'R':'Trúng ngay · hiệu ứng 1,10s', 'GRAVITY':'Co sập 1,65s · hết 1,95s',
            'SWORDS':'8 nhịp 0,55–1,53s · hết 1,85s', 'METEOR':'Va chạm 0,85s · hết 1,40s',
            'SOUL':'Gọi ngay trong phòng tập · không cần tích hồn',
            'DRAGON':'Đâm trúng 0,65s · hết 1,25s', 'CHAINS':'Trói 0,45s · hết 1,60s',
        }.get(key,GUIDE[key])
    pygame.draw.rect(s,(9,18,33),(96,64,288,73),border_radius=4)
    pygame.draw.rect(s,color,(96,64,288,73),1,border_radius=4)
    affinity = SPELLS[key][1]+'   ·   ' if key in SPELLS else ''
    text(f'{(slot+1)%10} / {key_label(g,hotkeys(g)[slot])}  {affinity}{NAMES[key]}',104,67,color)
    text(ENGLISH[key],104,80,(180,207,221),True)
    text(GUIDE[key],104,92,(231,237,241),True)
    text(timing,104,103,(190,211,221),True)
    text('TÌM VFX: '+VFX_SEARCH[key],104,115,(201,184,232),True)


def enter(g, player_type, enemy_type, campaign_type):
    if g.training:
        return
    g._campaign_state = (g.__dict__.copy(),random.getstate())
    g.lab = Playback()
    g.reserve_open = g.archive_open = False
    g.training, g.trial_page, g.sparring = True, 0, False
    g.player, g.campaign, g.souls = player_type(), campaign_type(), Souls()
    g.fire = fire_vfx.FireFX()
    g.fire.reduced = g._campaign_state[0]["fire"].reduced
    g.presentation = copy.copy(g.presentation)
    for name in ('effects','numbers','magic_active','sequences','legacy_active'):
        setattr(g.presentation,name,[])
    g.presentation.last_sound = {}
    for name in ('enemies','projectiles','particles','lightning_arcs','spell_effects',
                 'spell_sequences','boss_hazards','loot_drops','accents'):
        setattr(g,name,[])
    g.completed_quests, g.boss_relics_collected = set(), set()
    g.area_index, g.state, g.character_intro = 0, 'play', 0
    g.campaign.intro_safe = False
    g.campaign.current = None
    g.campaign.queue.clear()
    g.campaign.intro_time = 0
    g.make_area()
    g.world_w = 760
    reset(g, enemy_type)
    g.world_audio.update(g)


def exit_room(g):
    g.presentation.fire_loop(False)
    state, rng = g._campaign_state
    state['fire'].reduced = g.fire.reduced
    state['running'] = g.running
    state['fullscreen'] = g.fullscreen
    state['preview_visible'] = g.preview_visible
    state['hand_fx_level'] = g.hand_fx_level
    state['presentation'].muted = g.presentation.muted
    g.__dict__.clear()
    g.__dict__.update(state)
    random.setstate(rng)


def targets(g, enemy_type):
    p = g.player
    direction = 1 if p.x < g.world_w/2 else -1
    p.facing = direction
    g.enemies = []
    for i,(kind,hp,damage) in enumerate([('goblin',38,10),('skeleton',48,12),('ice',58,14),('demon',68,16)]):
        x = p.x+direction*(99 if g.lab.single else 50+52*i)
        a = enemy_type(x,182,kind,hp,hp,32 if g.sparring else 0,damage,14,18,-direction)
        a.patrol_origin, a.attack_cooldown = x, .65 if g.sparring else 99999
        g.enemies.append(a)
        if g.lab.single:
            break
    g.respawn = 1.


def reset(g, enemy_type):
    g.reset_hand_input()
    g.presentation.fire_loop(False)
    g.fire.clear()
    g.lab.reset()
    clear_numbers(g)
    p = g.player
    p.x, p.y, p.vx, p.vy, p.facing, p.on_ground = 204,178,0,0,1,True
    p.dash_time = p.dash_echo = p.dash_cd = p.attack_anim = p.attack_cd = 0.
    p.attack_pending = False
    p.mp, p.hp = p.max_mp, p.max_hp
    p.spell_cd.clear()
    g.camera_x, g.cast_pose, g.shake, g.message_timer = 0,0,0,0
    g.presentation.freeze = 0
    g.presentation.beast_kick = None
    for name in ('effects','numbers','magic_active','sequences','legacy_active'):
        getattr(g.presentation,name).clear()
    for group in (g.projectiles,g.particles,g.spell_sequences,g.spell_effects,g.lightning_arcs,g.accents):
        group.clear()
    g.souls.ally = None
    g.souls.seal = 0.
    targets(g,enemy_type)


def cast(g,key):
    p = g.player
    p.attack_pending, p.attack_anim = False, 0
    g.cast_pose, g.last_cast_key = SPELLS[key][3][0], key
    cx = max(24,min(g.world_w-24,p.x+130*p.facing))
    g.spell_sequences.append(dict(key=key,x=cx,y=200,age=0.,next_hit=0,
                                  damage=8+p.power*3,facing=p.facing))
    if fire_vfx.active(key):
        g.spell_sequences[-1].update(fire_source=p.x+6,fire_beats=SPELLS[key][3])
    if key in room_book.SPELLS:
        spell = room_book.SPELLS[key]
        g.presentation.sound(room_audio.cue(spell))
    elif key in ULTIMATE or key in ELEMENTAL:
        g.presentation.training_sound(key)
    else:
        g.presentation.sound('frost-lab' if key=='FROST' else key.lower())


def elemental_reaction(enemy, key, cx, facing, final):
    if key in ('PERMAFROST','STORM_CAGE','THUNDER_ROOT') or (key=='GLACIER_BREAK' and not final):
        hold = {'PERMAFROST':1.6, 'STORM_CAGE':.30, 'THUNDER_ROOT':.55, 'GLACIER_BREAK':.37}
        enemy.frozen = max(enemy.frozen, hold[key])
        enemy.knockback = 0.
    elif key in ('UMBRAL_GRASP','VOID_TORRENT'):
        enemy.knockback_vx = (cx-enemy.x-6)*5.5
    elif key=='LEVIATHAN' or (final and key in ('MAGMA_CORE','GLACIER_BREAK','STEAM_DRAGON')):
        enemy.knockback_vx = facing * (245 if final else 115)
    elif key in ('STONE_TITAN','PLASMA_RIFT','ECLIPSE_DIVE') or (final and key=='PRISM_CATASTROPHE'):
        enemy.stagger = max(enemy.stagger, .75 if final else .22)
        enemy.knockback = 0.
    elif key=='SOLAR_FLARE' or (final and key=='ASTRAL_ORBIT'):
        enemy.armor_broken = max(enemy.armor_broken, 1.)


# Horizontal throw, lift, initial compression, camera kick, hit stop.
# These are visual offsets only. Damage, status effects and positions stay physical.
BEAST_REACTION = {
    'FIRE':  (13, 25, .32, 5, .072),
    'ICE':   ( 2,  2, .28, 3, .063),
    'STORM': (18,  9, .43, 7, .082),
    'WATER': (10, 20, .40, 6, .091),
    'WIND':  ( 0,  0, .38, 6, .087),  # The updraft moves the actual target.
    'EARTH': (17, 12, .44, 8, .110),
    'LIGHT': ( 0, 17, .22, 4, .061),
    'DARK':  ( 4,  5, .36, 5, .078),
}


# Visual impulse only. Match the school without moving the combat collider.
# Forward throw, lift, compression, camera kick. Negative throw pulls inward.
ELEMENT_IMPULSE = {
    'FIRE':  (10, 13, .23, 3), 'ICE':   (0, 0, .12, 2),
    'STORM': (3,  5, .17, 4), 'WATER': (11, 6, .15, 3),
    'WIND':  (-5, 17, .15, 2), 'EARTH': (3,  7, .32, 5),
    'LIGHT': (2, 10, .18, 3), 'DARK':  (-10, 4, .27, 4),
}


def room_hit(g,s,spell,i):
    last = i==len(spell.beats)-1
    school = spell.school
    cx = s['x']+s['facing']*spell.offsets[i]
    power = spell.damage_scale(i)
    origin = s.get('origin')
    struck = []
    for e in g.enemies:
        x = e.x + (6 if origin is None else e.w/2)
        if not e.dead and g.within_cast(x, origin) and math.hypot(x-cx,e.y+7-188)<spell.radius:
            struck.append(e)
    beast = spell.variant == 7
    damage = s['hits'][i] if 'hits' in s else s['damage']*power
    first = len(g.presentation.numbers)
    s['confirmed'] = g.area_damage(cx,188,spell.radius,damage,beast=beast,origin=origin)
    if beast:
        push, lift, squash, kick, stop = BEAST_REACTION[school]
    for index, e in enumerate(struck):
        if beast:
            direction = s['facing']
            if school in ('WIND','DARK','FIRE'):
                direction = (1 if e.x + 6 >= cx else -1) * (1 if school == 'FIRE' else -1)
            e.recoil = (g.presentation.elapsed, direction * push, lift, squash, SPELLS[s['key']][2])
            e.summon_contact = (school, direction)
            if school == 'WIND':
                e.airborne_ground = e.y
                e.knockback = e.knockback_vx = e.attack_anim = 0.
                e.stagger = max(e.stagger, .58)
                s.setdefault('carried', []).append((e, e.x, index * math.tau / len(struck)))
                continue
        if e.dead:
            continue
        if beast and school == 'EARTH':
            e.knockback, e.knockback_vx = .20, s['facing']*335
            e.stagger = max(e.stagger,.78)
        elif beast and school == 'DARK':
            e.knockback, e.knockback_vx = .23, (cx-e.x-6)*8.2
            e.stagger = max(e.stagger,.85)
        elif beast and school == 'LIGHT':
            e.knockback = 0
            e.armor_broken = max(e.armor_broken,2.0)
        elif beast and school == 'WATER':
            e.knockback, e.knockback_vx = .26, s['facing']*380
        elif school in ('WIND','DARK') or (spell.variant in (9,14) and not last):
            e.knockback_vx = (s['x']-e.x-6)*(7 if school=='DARK' else 5)
            if school=='DARK' and last:
                e.stagger = max(e.stagger,.38)
        elif school in ('STORM','EARTH','ICE'):
            e.knockback = 0
            if school=='ICE':
                e.frozen = max(e.frozen,1.55 if beast else 1.1 if last else .38)
            else:
                e.stagger = max(e.stagger,.65 if school=='EARTH' else .48 if beast else .29)
        elif school=='LIGHT':
            e.armor_broken = max(e.armor_broken,1.2)
        elif school=='WATER':
            e.knockback_vx = s['facing']*(260 if last else 155)
        elif last:
            e.knockback_vx = (1 if e.x+6>=cx else -1)*(180+60*spell.tier)
        if spell.variant in (10,13,16) and not last:
            e.frozen = max(e.frozen,spell.beats[i+1]-spell.beats[i])
    if s['confirmed']:
        if last and not beast:
            push, lift, squash, kick = ELEMENT_IMPULSE[school]
            weight = (.70, .85, 1.)[spell.tier]
            g.presentation.beast_kick = (g.presentation.elapsed, kick * weight * s['facing'])
            for e in struck:
                if e.airborne_ground is not None:
                    continue
                direction = s['facing'] if school == 'WATER' else (1 if e.x+6 >= cx else -1)
                e.recoil = (g.presentation.elapsed, direction*push*weight, lift*weight,
                            squash*weight, tuple(int(v*.60) for v in SPELLS[s['key']][2]))
                e.summon_contact = None
        g.presentation.freeze = max(g.presentation.freeze,(.045,.055,.082)[spell.tier] if last else .025)
        g.shake = max(g.shake,(.14,.18,.24)[spell.tier] if last else .085)
        g.burst(cx,188,SPELLS[s['key']][2],12+5*spell.tier if last else 6)
        g.presentation.sound(room_audio.cue(spell,hit=True,final=last))
        if beast:
            g.presentation.beast_kick = (g.presentation.elapsed, kick * s['facing'])
            g.presentation.freeze = max(g.presentation.freeze, stop)
            s['beast_hit'] = True
        if fire_vfx.active(s['key']):
            g.fire.hit(g,s['key'],cx,s['facing'],first,last)


def eagle_flight(g, s, age, color):
    # Use the spell clock, so impact freeze also suspends the flight and funnel.
    rise = min(1., max(0., (age-.025)/.195))
    fall = min(1., max(0., (age-.245)/.205))
    lift = math.sin(rise*math.pi/2) * (1-fall**2.6)
    for e, start, phase in s['carried']:
        offset = start + e.w/2 - s['x']
        angle = phase + (age-.22)*17
        orbit = s['facing'] * (8 + 42*math.sin(angle))
        dx = offset * (1-.44*rise) * (1-lift) + orbit*lift
        e.x = max(0., min(g.world_w-e.w, s['x'] + dx - e.w/2))
        e.y = e.airborne_ground - (88 + 16*math.cos(angle))*lift
        if age >= .45:
            e.airborne_ground = None
            e.knockback = e.knockback_vx = 0.
            g.burst(e.x+e.w/2, e.y+e.h-2, color, 6)
    if age >= .45:
        del s['carried']
        g.presentation.beast_kick = (g.presentation.elapsed, -5*s['facing'])
        g.presentation.freeze = max(g.presentation.freeze, .058)
        g.presentation.sound('beast-wind-slam')


def tick_spell(g,s):
    key, cx = s['key'], s['x']
    _,_,color,times,power = SPELLS[key]
    while s['next_hit'] < len(times) and s['age'] >= times[s['next_hit']]:
        s['next_hit'] += 1
        if key in room_book.SPELLS:
            room_hit(g,s,room_book.SPELLS[key],s['next_hit']-1)
            continue
        first = len(g.presentation.numbers)
        landed = g.area_damage(cx,188,78,s['damage']*power)
        if landed and fire_vfx.active(key):
            g.fire.hit(g,key,cx,s['facing'],first,s['next_hit']==len(times))
        for e in g.enemies:
            if e.dead or math.hypot(e.x+6-cx,e.y+7-188)>=78:
                continue
            if key in ELEMENTAL:
                elemental_reaction(e,key,cx,s['facing'],s['next_hit']==len(times))
            elif key in ('THORNS','FROST','CLOCK'):
                e.frozen = {'THORNS':1.45, 'FROST':1.1, 'CLOCK':1.8}[key]
                e.knockback = 0
            elif key in ('TIDAL','QUAKE'):
                e.knockback_vx = s['facing'] * (150 if key=='TIDAL' else 245)
            elif key in ('TEMPEST','KRAKEN','SHADOWRIFT'):
                e.knockback_vx = (cx-e.x)*2.5
            elif key in ('FIREWAVE','GROUNDBREAK'):
                e.knockback_vx = s['facing'] * (170 if key=='FIREWAVE' else 255)
            elif key in ('FROSTLANCE','THUNDERCLAP'):
                e.frozen = .85 if key=='FROSTLANCE' else .28
                e.knockback = 0
            elif key in ('HOLYSMITE','SPIRITBARRAGE'):
                e.stagger = max(e.stagger,.28)
        heavy = power>=3 or (key in ELEMENTAL and s['next_hit']==len(times))
        g.shake = max(g.shake,.21 if heavy else .095)
        g.burst(cx,185,color,16 if heavy else 7)
        if len(times)>1 and s['next_hit']==len(times):
            g.presentation.sound(key.lower()+'-finish')
        else:
            g.presentation.training_sound(key, hit=True)
        if key=='SCARAB':
            for e in g.enemies:
                if not e.dead and abs(e.x+e.w/2-cx)<94:e.armor_broken=max(e.armor_broken,.8)
        if key=='BELL':
            for e in g.enemies:
                if not e.dead and abs(e.x+e.w/2-cx)<110:e.stagger=max(e.stagger,.32)
    if 'carried' in s:
        eagle_flight(g, s, s['age']-times[0], color)


def renderer(key):
    if key in room_book.SPELLS:
        import room_vfx
        return room_vfx
    if key in ELEMENTAL:
        return lab_elements
    if key in ULTIMATE:
        return lab_ultimates
    if key in MYTH:
        return lab_myth if key in MYTH[:4] else lab_arcane
    return lab_nature if key in TRIAL[:4] else lab_celestial


def draw_trial_accents(g,surface):
    for key,x,y,age,facing in g.accents:
        if key not in SPELLS:
            continue
        renderer(key).draw(surface,key,round(x-g.camera_x),round(y),age,facing)


def draw(g,surface,fire_only=None):
    for s in g.spell_sequences:
        if fire_only is not None and fire_vfx.active(s['key']) != fire_only:
            continue
        key = s['key']
        if key in SPELLS:
            args = (surface,key,round(s['x']-g.camera_x),s['y'],s['age'],s['facing'])
            if key in room_book.SPELLS:
                renderer(key).draw(*args, beast_hit=s.get('beast_hit',False),
                                   confirmed=s.get('confirmed',False))
            else:
                renderer(key).draw(*args)
