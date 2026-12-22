"""Compact pixel HUD with a quiet center playfield."""
from functools import lru_cache
import pygame
from control_bindings import key_label
import stage_preview
import training
import balance_config as cfg
import journey_spells
import day_cycle
from spell_specs import MANA_COSTS

BAR_TOP = 230
LAB_BACK = pygame.Rect(408, 43, 65, 15)


@lru_cache(maxsize=4)
def _measure_font(height):
    path = pygame.font.match_font('segoeui') or pygame.font.match_font('arial')
    font = pygame.font.Font(path, 4*height)
    font.set_bold(True)
    return font


@lru_cache(maxsize=512)
def _slot_name(label, height):
    # Measure at the same scale as the high-resolution text overlay.
    font = _measure_font(height)
    words = label.title().split()
    for i in range(len(words)-1):
        if font.size(' '.join(words))[0] <= 41*4:
            break
        words[i] = words[i][0]+'.'
    return ' '.join(words)


def _page_buttons(g):
    if not training.room_index(g):
        return
    archive = getattr(g, 'archive_open', False)
    if archive or training.reserve_page(g):
        yield training.room_rect(9), pygame.K_TAB, f'{key_label(g,pygame.K_TAB)}  Bộ', getattr(g, 'reserve_open', False)
    yield training.room_rect(10), pygame.K_F2, f'{key_label(g,pygame.K_F2)}  Kho', archive


def lab_buttons(g):
    lab = g.lab
    sound = not g.presentation.muted and bool(g.presentation.volume)
    rows = (
        ((pygame.K_p, 'Tiếp' if lab.paused else 'Dừng', lab.paused),
         (pygame.K_PERIOD, 'Từng khung', False),
         (pygame.K_k, f'{lab.speed:g}×', lab.speed < 1),
         (pygame.K_l, 'Lặp', lab.loop),
         (pygame.K_i, 'Vùng trúng', lab.boxes)),
        ((pygame.K_o, '1 bia' if lab.single else '4 bia', lab.single),
         (pygame.K_f, 'Di chuyển' if g.sparring else 'Đứng yên', g.sparring),
         (pygame.K_m, 'Có tiếng' if sound else 'Tắt tiếng', sound),
         (pygame.K_v, 'So sánh 8 hệ', lab.compare)))
    for r, row in enumerate(rows):
        width = 300 // len(row)
        for i, (key, label, active) in enumerate(row):
            yield pygame.Rect(7+i*width, 6+r*18, width-1, 17), key, f'{key_label(g,key)}  {label}', active
    yield from _page_buttons(g)


def draw(g,s,draw_text,font,tiny,compact=None):
    p=g.player
    compact = compact or tiny
    def text(t,x,y,col=(223,230,229),small=False):
        draw_text(s,str(t),x,y,col,compact if small else tiny,shadow=False)
    def card(rect):
        pygame.draw.rect(s,(12,21,29),rect)
        pygame.draw.rect(s,(66,87,98),rect,1)
        pygame.draw.line(s,(153,137,100),(rect[0]+2,rect[1]),(rect[0]+13,rect[1]))
    mint = (110,241,201)
    spirit = g.souls
    top = 210 if g.training else BAR_TOP
    pygame.draw.rect(s,(9,16,23),(0,top,480,270-top))
    pygame.draw.line(s,(79,94,103),(0,top),(480,top))
    if g.training:
        for rect, key, label, active in lab_buttons(g):
            card(rect)
            if active:
                s.fill((28,64,71), rect.inflate(-2,-2))
            draw_text(s,label,*rect.center,mint if active else (229,235,240),compact,True,False)
        g.lab.draw(g,s,lambda t,x,y,c: text(t,x,y,c,True))
    else:
        card((7,6,141,34))
        portrait=pygame.transform.scale(g.skin_portraits.get(g.equipped_skin,g.mage_portrait),(28,28))
        s.blit(portrait,(10,9))
        text('ELANDOR',42,7,(226,204,155))
        text(f'Lv {p.level}',117,7)
        for y,value,total,color,label in [(19,p.hp,p.max_hp,(165,52,64),'HP'),(29,p.mp,p.max_mp,(39,107,148),'MP')]:
            text(label,42,y-1,small=True)
            fill = round(86*max(0,min(1,value/total)))
            s.fill((27,38,47),(57,y,86,8))
            s.fill(color,(57,y,fill,8))
            s.fill(tuple(c+45 for c in color),(57,y,fill,1))
            draw_text(s,f'{int(value)}/{total}',100,y+4,(255,255,255),compact,True,False)
        card((7,40,141,13))
        text(f'HỒN Lv{spirit.level}',11,41,mint,True)
        for i in range(3):
            s.fill(mint if spirit.charge>i else (44,75,80),(47+i*7,44,5,5))
        text(spirit.progress,73,41,mint,True)
        text(f'Đội {len(spirit.allies)}/{spirit.capacity}',115,41,mint,True)
    card((312,6,161,35))
    if g.training:
        room = training.room_index(g)
        tab = key_label(g,pygame.K_TAB)
        archive = key_label(g,pygame.K_F2)
        if not room:
            title, hint = 'PHÒNG TẬP   /   '+training.TITLES[g.trial_page], f'{tab}  Đổi bộ'
        elif getattr(g, 'archive_open', False):
            title, hint = 'KHO   /   '+training.TITLES[g.trial_page], f'{tab}  Đổi bộ     {archive}  Đóng kho'
        else:
            reserve = getattr(g, 'reserve_open', False)
            title = training.ROOMS[room].upper() + ('   /   Dự bị' if reserve else '   /   Hành trình')
            hint = (f'{tab}  Hành trình' if reserve else f'{tab}  Dự bị') if training.reserve_page(g) else ''
            hint = (hint+f'     {archive}  Mở kho cũ').strip()
        text(title,318,9,(248,210,140))
        text(hint,318,25,small=True)
        text('Miễn phí phép    ·    Không hồi chiêu',10,46,mint,True)
        text(f'{key_label(g,pygame.K_BACKSPACE)}  Đặt lại',317,46,mint,True)
        card(LAB_BACK)
        draw_text(s, f'{key_label(g,pygame.K_ESCAPE)}   Trở lại', *LAB_BACK.center, mint, tiny, True, False)
    else:
        text(g.area['name'],318,7,(226,204,155))
        _, darkness, dusk, dawn = day_cycle.light(g.day_time)
        if darkness>.5:
            color=(177,205,255)
            pygame.draw.circle(s,color,(322,32),5)
            pygame.draw.circle(s,(12,21,29),(324,30),4)
        else:
            color=(255,196,108) if max(dusk,dawn)>.25 else (255,230,136)
            pygame.draw.circle(s,color,(322,32),3)
            for dx,dy in ((0,5),(0,-5),(-5,0),(5,0),(4,4),(-4,-4),(-4,4),(4,-4)):
                s.set_at((322+dx,32+dy),color)
        text(day_cycle.clock_text(g.day_time),332,27,color,True)
        if darkness>.01:
            text('Quái mạnh hơn',367,27,(253,164,126),True)
            for i in range(5):
                s.fill((247,120,90) if i<round(darkness*5) else (76,54,63),(444+4*i,33-i,3,2+i))
        else:
            text('Hoàng hôn' if dusk>.1 else 'Bình minh' if dawn>.1 else 'Ban ngày',367,27,color,True)
        text(f'{g.coins} xu   {g.gems} ngọc    {len(g.boss_relics_collected)}/4 ấn',318,17,small=True)
        s.fill((37,53,62),(318,38,149,2))
        s.fill((198,172,113),(318,38,round(149*min(1,p.x/g.world_w)),2))
        if g.campaign.shop_open:
            objective = 'Quầy hàng'
        elif g.near_gate():
            objective = 'F · Qua cổng cuối' if g.campaign.farewell else 'F · Sang màn tiếp'
        elif g.campaign.farewell:
            objective = 'Chiến thắng · Ra cổng cuối →'
        elif g.campaign.near_npc(p.x):
            objective = 'Gặp người bán   ·   Cổng →'
        elif g.portal_x is not None:
            objective = 'Gặp người bán trước cổng →' if g.campaign.merchant_ready else 'Qua cổng →'
        elif g.boss:
            objective = 'Đang thu hồn thủ lĩnh…' if g.boss.dead else 'Hạ thủ lĩnh để mở cổng'
        elif g.quest_completed:
            objective = 'Tìm thủ lĩnh ở cuối đường →'
        else:
            goal=g.area['quest_goal']
            objective=g.area['quest_name']+f'   {min(goal,g.quest_kills)}/{goal}'
        card((7,53,141,13))
        text(objective,11,54,(244,228,193),True)
    skills=[('Q','SÉT',(112,207,237)),('E','LỬA',(236,148,79)),('R','HƯ KHÔNG',(170,123,209)),('GRAVITY','HÚT',(183,131,224)),('SWORDS','KIẾM',(154,207,221)),('METEOR','THẠCH',(230,159,103)),('SOUL','GỌI HỒN',mint),('DRAGON','LÔI LONG',(125,218,239)),('CHAINS','XIỀNG',(204,174,130))]
    keys=training.hotkeys(g) if g.training else training.HOTKEYS
    page = training.current_page(g) if g.training else None
    common = {'SOUL': ('SOUL','GỌI HỒN',mint), 'SWORDS': ('SWORDS','VẠN KIẾM',mint)}
    if g.training and page != training.STANDARD:
        skills = [common[k] if k in common else (k,training.SPELLS[k][0],training.SPELLS[k][2]) for k in page]
    costs=MANA_COSTS
    levels = {}
    if not g.training and g.school:
        keys = journey_spells.HOTKEYS
        costs = {**MANA_COSTS, **dict(zip(journey_spells.SLOTS, cfg.SLOT_MP))}
        levels = dict(zip(journey_spells.SLOTS, cfg.SLOT_LEVELS))
        skills = []
        for key in journey_spells.ACTIONS:
            if key in common:
                skills.append(common[key])
                continue
            spell = journey_spells.spell_id(g.school, journey_spells.SLOTS.index(key))
            label, _, color, *_ = training.SPELLS[spell]
            skills.append((key, label, color))
    if g.training:
        for i,name in enumerate(training.ROOMS):
            rect=training.room_rect(i)
            active=training.room_index(g)==i
            ink=training.SPELLS[training.PAGES[training.first_page(i)][0]][2] if i else mint
            pygame.draw.rect(s,ink if active else (24,37,50),rect,border_radius=2)
            draw_text(s,name,*rect.center,(10,21,31) if active else ink,compact,True,False)
    for i,(key,label,color) in enumerate(skills):
        # Only the visible cards shrink. Mouse input and hover use the full slot.
        rect = training.slot_rect(i)
        rect.height = 23
        rect.bottom = 254
        if not g.training and not g.school:
            rect.x, rect.width = 8+i*52, 48
        card(rect)
        cd = p.spell_cd.get(key,0)
        name = _slot_name(label,compact.get_height())
        if g.training:
            if cd>0:
                pygame.draw.rect(s,(36,53,68),rect.inflate(-2,-2))
            binding = f'{(i+1)%10}/{key_label(g,keys[i])}'
            if cd>0:
                text(binding,rect.x+2,rect.y+1,color,True)
                draw_text(s,f'{cd:.1f}s',rect.right-10,rect.y+6,(239,221,179),compact,True,False)
            else:
                draw_text(s,binding,rect.centerx,rect.y+6,color,compact,True,False)
            draw_text(s,name,rect.centerx,rect.y+16,(235,242,244),compact,True,False)
            pygame.draw.line(s,color,(rect.x+2,rect.bottom-1),(rect.right-3,rect.bottom-1))
            continue
        locked = p.level < levels.get(key, 1)
        if locked:
            color = (134, 142, 158)
        status = f'Khóa C{levels[key]}' if locked else str(costs.get(key,0))+' MP'
        if key=='SOUL':
            cd = spirit.cooldown
            status = 'Đủ hồn' if spirit.charge==3 else f'{spirit.charge}/3 hồn'
        status = format(cd,'.1f')+'s' if cd>0 else status
        shade = (235,183,130) if locked else (179,198,205)
        binding = key_label(g,keys[i])
        measure = _measure_font(compact.get_height())
        width = max(11, 3+measure.size(binding)[0]//4)
        if width + measure.size(status)[0]/4 > rect.width-5:
            status = status.replace('Khóa ','').replace(' hồn','').replace(' MP','MP')
        s.fill((30,47,60),(rect.x+2,rect.y+2,width,9))
        draw_text(s,binding,rect.x+2+width//2,rect.y+6,color,compact,True,False)
        draw_text(s,status,rect.centerx+(width+1)//2,rect.y+6,shade,compact,True,False)
        draw_text(s,name,rect.centerx,rect.y+16,color,compact,True,False)
    if g.training:
        footer = ('1+2  Vân Long     3+4  Đại Phá Lăng Kính' if page==training.FUSIONS
                  else 'Rê chuột lên chiêu để xem chi tiết')
        text(footer,10,258,mint,True)
        prev, next_room = (key_label(g,k) for k in (pygame.K_LEFTBRACKET,pygame.K_RIGHTBRACKET))
        text(f'{prev}  {next_room}   Đổi phòng',359,258,mint,True)
    else:
        for x,key,label in ((36,pygame.K_j,'Trượng'), (98,pygame.K_LSHIFT,'Lướt'),
                            (161,pygame.K_1,f'Máu ×{p.potions_hp}'), (227,pygame.K_2,f'Mana ×{p.potions_mp}')):
            draw_text(s,f'{key_label(g,key)}  {label}',x,263,(193,211,218),compact,True,False)
        footer = (f'{key_label(g,pygame.K_u)}  Nâng cấp +{p.skill_points}' if p.skill_points
                  else f'{key_label(g,pygame.K_f)}  Tương tác')
        if stage_preview.active(g):
            footer = f'Thử màn   ·   {key_label(g,pygame.K_ESCAPE)}  Chọn lại'
        draw_text(s,footer,320,263,mint,compact,True,False)
    if g.message_timer>0 and not g.campaign.shop_open and g.campaign.current is None:
        text(g.message,12,198 if g.training else 212,(235,207,146),True)
    if g.training:
        training.tooltip(g,s,text)
    g.draw_gesture_hud(s)
