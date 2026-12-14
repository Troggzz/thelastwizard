"""Compact pixel HUD with a quiet center playfield."""
from functools import lru_cache
import pygame
import stage_preview
import training
import balance_config as cfg
import journey_spells
import day_cycle
from spell_specs import MANA_COSTS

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
        yield training.room_rect(9), pygame.K_TAB, 'Tab  Bộ', getattr(g, 'reserve_open', False)
    yield training.room_rect(10), pygame.K_F2, 'F2  Kho', archive


def lab_buttons(g):
    lab = g.lab
    sound = not g.presentation.muted and bool(g.presentation.volume)
    rows = (
        ((pygame.K_p, 'P  Tiếp' if lab.paused else 'P  Dừng', lab.paused),
         (pygame.K_PERIOD, '.  Từng khung', False),
         (pygame.K_k, f'K   {lab.speed:g}×', lab.speed < 1),
         (pygame.K_l, 'L  Lặp', lab.loop),
         (pygame.K_i, 'I  Vùng trúng', lab.boxes)),
        ((pygame.K_o, 'O  1 bia' if lab.single else 'O  4 bia', lab.single),
         (pygame.K_f, 'F  Di chuyển' if g.sparring else 'F  Đứng yên', g.sparring),
         (pygame.K_m, 'M  Có tiếng' if sound else 'M  Tắt tiếng', sound),
         (pygame.K_v, 'V  So sánh 8 hệ', lab.compare)))
    for r, row in enumerate(rows):
        width = 300 // len(row)
        for i, (key, label, active) in enumerate(row):
            yield pygame.Rect(7+i*width, 6+r*18, width-1, 17), key, label, active
    yield from _page_buttons(g)


def draw(g,s,draw_text,font,tiny):
    p=g.player
    def text(t,x,y,col=(223,230,229),small=False):
        draw_text(s,str(t),x,y,col,tiny if small else font,shadow=False)
    def card(rect):
        pygame.draw.rect(s,(12,21,29),rect)
        pygame.draw.rect(s,(66,87,98),rect,1)
        pygame.draw.line(s,(153,137,100),(rect[0]+2,rect[1]),(rect[0]+13,rect[1]))
    mint = (110,241,201)
    spirit = g.souls
    top = 209 if g.training else 215
    pygame.draw.rect(s,(9,16,23),(0,top,480,270-top))
    pygame.draw.line(s,(79,94,103),(0,top),(480,top))
    if g.training:
        for rect, key, label, active in lab_buttons(g):
            card(rect)
            if active:
                s.fill((28,64,71), rect.inflate(-2,-2))
            draw_text(s,label,*rect.center,mint if active else (229,235,240),tiny,True,False)
        g.lab.draw(g,s,lambda t,x,y,c: text(t,x,y,c,True))
    else:
        card((7,6,157,41))
        portrait=pygame.transform.scale(g.skin_portraits.get(g.equipped_skin,g.mage_portrait),(33,33))
        s.blit(portrait,(10,10))
        text('ELANDOR',48,9,(226,204,155));text('Lv '+str(p.level),130,9)
        for y,value,total,color,label in [(23,p.hp,p.max_hp,(193,73,81),'HP'),(33,p.mp,p.max_mp,(67,146,183),'MP')]:
            text(label,48,y-2,small=True)
            pygame.draw.rect(s,(27,38,47),(63,y,94,6))
            pygame.draw.rect(s,color,(63,y,round(94*max(0,min(1,value/total))),6))
            pygame.draw.line(s,tuple(min(255,c+45) for c in color),(63,y),(63+round(94*max(0,min(1,value/total))),y))
            text(str(int(value))+'/'+str(total),91,y-2,(255,255,255),True)
        card((7,47,157,15))
        text(f'HỒN Lv{spirit.level}',11,49,mint)
        for i in range(3):
            pygame.draw.rect(s,mint if spirit.charge>i else (44,75,80),(56+i*8,52,6,5))
        text(spirit.progress,84,49,mint,True)
        text(f'Đội {len(spirit.allies)}/{spirit.capacity}',126,49,mint,True)
    card((312,6,161,35))
    if g.training:
        room = training.room_index(g)
        if not room:
            title, hint = 'PHÒNG TẬP   /   '+training.TITLES[g.trial_page], 'Tab  Đổi bộ'
        elif getattr(g, 'archive_open', False):
            title, hint = 'KHO   /   '+training.TITLES[g.trial_page], 'Tab  Đổi bộ     F2  Đóng kho'
        else:
            reserve = getattr(g, 'reserve_open', False)
            title = training.ROOMS[room].upper() + ('   /   Dự bị' if reserve else '   /   Hành trình')
            hint = ('Tab  Hành trình' if reserve else 'Tab  Dự bị') if training.reserve_page(g) else ''
            hint = (hint+'     F2  Mở kho cũ').strip()
        text(title,318,9,(248,210,140))
        text(hint,318,25,small=True)
        text('Miễn phí phép    ·    Không hồi chiêu',10,46,mint,True)
        text('Backspace  Đặt lại',317,46,mint,True)
        card(LAB_BACK)
        draw_text(s, 'Esc   Trở lại', *LAB_BACK.center, mint, tiny, True, False)
    else:
        text(g.area['name'],319,10,(226,204,155))
        card((312,41,161,16))
        _, darkness, dusk, dawn = day_cycle.light(g.day_time)
        if darkness>.5:
            color=(177,205,255)
            pygame.draw.circle(s,color,(322,49),5)
            pygame.draw.circle(s,(12,21,29),(324,47),4)
        else:
            color=(255,196,108) if max(dusk,dawn)>.25 else (255,230,136)
            pygame.draw.circle(s,color,(322,49),3)
            for dx,dy in ((0,5),(0,-5),(-5,0),(5,0),(4,4),(-4,-4),(-4,4),(4,-4)):
                s.set_at((322+dx,49+dy),color)
        text(day_cycle.clock_text(g.day_time),332,43,color)
        if darkness>.01:
            text('Quái mạnh hơn',370,43,(253,164,126))
            for i in range(5):
                s.fill((247,120,90) if i<round(darkness*5) else (76,54,63),(444+4*i,52-i,3,2+i))
        else:
            text('Hoàng hôn' if dusk>.1 else 'Bình minh' if dawn>.1 else 'Ban ngày',370,43,color)
        text(f'{g.coins} vàng   {g.gems} ngọc    {len(g.boss_relics_collected)}/4 ấn',319,23,small=True)
        pygame.draw.rect(s,(37,53,62),(320,37,145,2))
        pygame.draw.rect(s,(198,172,113),(320,37,round(145*min(1,p.x/g.world_w)),2))
        if g.campaign.shop_open:
            objective = '1–4  Mua đồ   ·   Esc  Đóng quầy'
        elif g.campaign.near_npc(p.x):
            objective = 'Enter  Nói   ·   F  Quầy   ·   Cổng →'
            if g.gesture and g.gesture.enabled:
                objective = 'Enter  Nói   ·   F / Giữ 1 ngón'
        elif g.portal_x is not None:
            objective = 'Gặp người bán trước cổng →' if g.campaign.merchant_ready else 'Qua cổng →'
        elif g.boss:
            objective = 'Đang thu hồn thủ lĩnh…' if g.boss.dead else 'Hạ thủ lĩnh để mở cổng'
        elif g.quest_completed:
            objective = 'Tìm thủ lĩnh ở cuối đường →'
        else:
            goal=g.area['quest_goal']
            objective=g.area['quest_name']+f'   {min(goal,g.quest_kills)}/{goal}'
        card((7,62,157,16))
        text(objective,11,64,(244,228,193))
    skills=[('Q','SÉT',(112,207,237)),('E','LỬA',(236,148,79)),('R','HƯ KHÔNG',(170,123,209)),('GRAVITY','HÚT',(183,131,224)),('SWORDS','KIẾM',(154,207,221)),('METEOR','THẠCH',(230,159,103)),('SOUL','GỌI HỒN',mint),('DRAGON','LÔI LONG',(125,218,239)),('CHAINS','XIỀNG',(204,174,130))]
    elements={'Q':'LÔI','E':'HỎA','R':'HƯ VÔ','GRAVITY':'HƯ VÔ','SWORDS':'KIM','METEOR':'HỎA','SOUL':'LINH','DRAGON':'LÔI','CHAINS':'ÁM'}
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
            draw_text(s,name,*rect.center,(10,21,31) if active else ink,tiny,True,False)
    for i,(key,label,color) in enumerate(skills):
        if g.training:
            rect=training.slot_rect(i)
            x,y=rect.topleft
            card(rect)
            cd=p.spell_cd.get(key,0)
            if cd>0:
                pygame.draw.rect(s,(36,53,68),rect.inflate(-2,-2))
            binding = f'{(i+1)%10}/{keys[i]}'
            draw_text(s,binding,x+11 if cd>0 else rect.centerx,y+6,color,tiny,True,False)
            if cd>0:
                text(f'{cd:.1f}s',x+23,y+2,(239,221,179),True)
            draw_text(s,_slot_name(label,tiny.get_height()),rect.centerx,y+17,(235,242,244),tiny,True,False)
            pygame.draw.line(s,color,(x+2,y+25),(rect.right-3,y+25))
            continue
        locked = p.level < levels.get(key, 1)
        if locked:
            color = (134, 142, 158)
        cd=p.spell_cd.get(key,0)
        status = f'Khóa C{levels[key]}' if locked else str(costs.get(key,0))+' MP'
        if key=='SOUL':
            cd = spirit.cooldown
            status = 'SẴN SÀNG' if spirit.charge==3 else f'{spirit.charge}/3 hồn'
        status = format(cd,'.1f')+'s' if cd>0 else status
        if g.school:
            rect = training.slot_rect(i)
            card(rect)
            draw_text(s,keys[i],rect.centerx,222,color,font,True,False)
            draw_text(s,_slot_name(label,tiny.get_height()),rect.centerx,rect.y+7,color,tiny,True,False)
            shade = (235,183,130) if locked else (179,198,205)
            draw_text(s,status,rect.centerx,rect.y+19,shade,tiny,True,False)
        else:
            x=8+i*52;card((x,221,48,34))
            pygame.draw.line(s,color,(x+3,223),(x+44,223),2)
            text(keys[i],x+4,226,color);text(elements[key],x+15,226,color,True);draw_text(s,label.title(),x+24,241,color,tiny,True,False)
            text(status,x+4,245,(179,198,205),True)
    if g.training:
        text('J  Trượng    Shift  Lướt    Esc  Rời phòng',10,258,(193,211,218),True)
        numbers = '1–9, 0' if len(keys)==10 else ('1' if len(keys)==1 else f'1–{len(keys)}')
        footer = ('1+2  Vân Long     3+4  Đại Phá Lăng Kính' if page==training.FUSIONS
                  else f'{numbers}   Ra phép    [  ]  Đổi phòng    Rê ô xem chiêu')
        text(footer,180,258,mint,True)
    else:
        for x, label in ((9,'J  Trượng'), (70,'Shift  Lướt'), (131,f'1  Máu ×{p.potions_hp}'), (196,f'2  Mana ×{p.potions_mp}')):
            text(label,x,258,(193,211,218),True)
        footer = f'U  Nâng cấp +{p.skill_points}' if p.skill_points else 'F  Tương tác   Esc  Dừng'
        if stage_preview.active(g):
            footer = 'Thử màn   ·   Esc  Chọn lại'
        text(footer,262,258,mint,True)
    if g.message_timer>0 and not g.campaign.shop_open and g.campaign.current is None:
        text(g.message,12,202,(235,207,146),True)
    if g.training:
        training.tooltip(g,s,text)
    g.draw_gesture_hud(s)
