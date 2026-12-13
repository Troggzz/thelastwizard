"""Truyện và thương nhân: trạng thái độc lập với cách vẽ Pygame."""
from collections import deque

STOCK = (
    {'id':'hp','name':'BÌNH MÁU','price':25,'detail':'+1 bình hồi máu'},
    {'id':'mp','name':'BÌNH MANA','price':30,'detail':'+1 bình năng lượng'},
    {'id':'armor','name':'GIÁP HỘ MỆNH','price':110,'detail':'+2 phòng thủ · mua một lần'},
    {'id':'focus','name':'BÙA CỘNG HƯỞNG','price':150,'detail':'+1 sức mạnh · mua một lần'},
)
NPCS = ('Lữ khách rừng xanh','Người giữ đèn','Thợ rèn xứ tuyết','Người giữ bình minh')
MEMORIES = (
    ('ĐÊM HỘI PHÁP SƯ SỤP ĐỔ', 'Varkhan phá cả bốn phong ấn.'),
    ('THẦY GIỮ CỬA CHO LŨ TRẺ CHẠY', '“Khi con về, nhớ thắp đèn.”'),
    ('ELANDOR', '“Giá mà con ở lại cùng thầy…”'),
)
CHAPTERS = (
    ('RỪNG TINH LINH', 'Trượng của thầy chỉ về phía Cổ Thụ.',
     'Mảnh Sinh Mệnh đang hành hạ bà!'),
    ('HẦM NGỤC VỌNG ÂM', 'Lại ba tiếng gõ. Từ phòng bào chế!',
     'Mảnh Độc Tố làm cả hầm ngạt khói.'),
    ('VƯƠNG QUỐC BĂNG GIÁ', 'Đèn vẫn sáng. Sao phố vắng thế?',
     'Vết chân bé xíu dẫn lên cung điện.'),
    ('PHÁO ĐÀI MA VƯƠNG', 'Chỉ còn mảnh Hỏa Nguyên.',
     'Dấu Hội… Varkhan cũng từng là học trò.'),
)
MIDPOINTS = (
    'Rễ vẫn che tổ chim. Bà còn tỉnh!',
    'Lọ thuốc giải của ông ấy… trống rỗng.',
    'Bà tự đóng băng để giữ Băng Tâm!',
    'Hắn phá ấn để độc chiếm nguồn phép.',
)
CHALLENGES = (
    'Chạy đi con! Rễ không nghe ta nữa!',
    'Liều cuối… ta cho lũ trẻ rồi.',
    'Ta mà buông tay, tuyết sẽ vùi cả làng!',
    'Đổi ba mảnh lấy thầy ngươi chứ?',
)
EPILOGUES = (
    ('Cổ Thụ', 'Dưới rễ ta… có ai gõ ba tiếng.'),
    ('Chúa Tể Độc Dược', 'Đứa bé quàng khăn đỏ… qua đèo chưa?'),
    ('Nữ Hoàng Băng Sương', 'Tuyết tan rồi. Nghe lũ trẻ cười kìa!'),
    ('Varkhan', 'Ngươi nỡ bỏ thầy lần nữa sao?'),
)
GATE_LINES = (
    'Lũ trẻ mắc dưới hầm. Tôi biết lối!',
    'Qua rồi! Tôi treo đèn suốt dọc đèo.',
    'Bé khăn đỏ hỏi bao giờ lớp mở lại.',
    'Đèn bên cửa lớp vẫn còn dầu đấy.',
)
SHOP_LINES = (
    'Xuống hầm nhớ mang theo bình máu.',
    'Qua đèo à? Cài bùa vào áo đi.',
    'Nhấc tay lên, tôi đo vai cho.',
    'Chọn đi. Tôi trông đèn cho cậu.',
)
ENDING = (
    ('TRÁI TIM NGUYÊN SƠ', 'Bốn mảnh liền lại.', 'Aetheria bừng sáng.'),
    ('NGỌN ĐÈN CỦA THẦY', '“Thầy ơi, con về rồi.”', 'Cốc. Cốc. Cốc.'),
    ('HỌC TRÒ ĐẦU TIÊN', '“Thầy dạy con nhé?”', '“Vào đi. Ta học thắp đèn.”'),
)

class Campaign:
    def __init__(self):
        self.queue = deque()
        self.current = None
        self.remaining = 0.0
        self.merchant_ready = False
        self.shop_open = False
        self.npc_x = 0
        self.area = 0
        self.story_step = 0
        self.owned = set()
        self.intro_time = 0.0
        self.title = ''
        self.intro_safe = False

    def speak(self, text, speaker='Elandor', anchor='player', replace=False):
        if replace:
            self.queue.clear()
            self.current = None
        self.queue.append({'text':text,'speaker':speaker,'anchor':anchor})
        if self.current is None:
            self._advance()

    def _advance(self):
        self.current = self.queue.popleft() if self.queue else None
        self.remaining = min(2.9, max(2.1, len(self.current['text'])/13)) if self.current else 0

    def skip_line(self):
        """Dismiss one bubble without replaying its trigger or consuming later lines."""
        if not self.current:
            return False
        self._advance()
        if not self.current:
            self.intro_time = 0.
            self.intro_safe = False
        return True

    def begin(self, area):
        self.area = area
        self.story_step = 0
        self.queue.clear()
        self.current = None
        self.merchant_ready = self.shop_open = False
        self.title = CHAPTERS[area][0]
        self.intro_time = 2.5
        self.intro_safe = True
        for line in CHAPTERS[area][1:]:
            self.speak(line)

    def tick(self, dt, paused=False):
        if paused:
            return
        self.intro_time = max(0, self.intro_time-dt)
        if self.current:
            self.remaining -= dt
            if self.remaining <= 0:
                self._advance()

    def on_progress(self, area, player_x, world_w, boss_active=False):
        """Trigger each encounter at most once, even if the player doubles back."""
        if self.merchant_ready or self.shop_open:
            return
        if self.area != area:
            self.area = area
            self.story_step = 0
        if boss_active and self.story_step < 2:
            self.story_step = 2
            self.speak(CHALLENGES[area], EPILOGUES[area][0], 'boss', replace=True)
        elif self.story_step == 0 and player_x >= world_w * .46:
            self.story_step = 1
            self.speak(MIDPOINTS[area])

    def after_boss(self, area, world_w, resumed=False):
        self.area = area
        self.story_step = 3
        self.intro_safe = False
        self.intro_time = 0.
        self.merchant_ready = True
        self.shop_open = False
        self.npc_x = world_w-185
        if not resumed:
            speaker, line = EPILOGUES[area]
            self.speak(line, speaker, 'boss', replace=True)
            if area == 3:
                self.speak('Thầy giữ cửa cho họ. Giờ đến lượt ta.')
        self.speak(GATE_LINES[area], NPCS[area], 'npc', replace=resumed)

    def near_npc(self, player_x):
        return self.merchant_ready and abs(player_x-self.npc_x) < 90

    def toggle_shop(self, player_x):
        if not self.near_npc(player_x):
            return False
        self.shop_open = not self.shop_open
        if self.shop_open:
            self.speak(SHOP_LINES[self.area],
                       NPCS[self.area], 'npc', replace=True)
        return True

    def buy(self, index, player, gold):
        if not self.shop_open or not 0 <= index < len(STOCK):
            return gold, False
        item = STOCK[index]
        if item['id'] in self.owned:
            message, ok = 'Cậu đã có món này rồi.', False
        elif gold < item['price']:
            message, ok = 'Cậu còn thiếu vàng. Xem món khác nhé?', False
        else:
            gold -= item['price']
            if index < 2:
                key = 'potions_hp' if index == 0 else 'potions_mp'
                setattr(player, key, getattr(player, key)+1)
            elif index == 2:
                player.defense += 2
                self.owned.add(item['id'])
            else:
                player.power += 1
                self.owned.add(item['id'])
            message, ok = 'Của cậu đây. '+item['name'].capitalize()+'!', True
        self.speak(message, NPCS[self.area], 'npc', replace=True)
        return gold, ok
