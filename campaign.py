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
    ('HẦM NGỤC VỌNG ÂM', 'Mảnh Độc Tố đang nuốt lấy ông ấy.',
     'Phải gỡ lời nguyền trước khi nó lan vào phổi.'),
    ('VƯƠNG QUỐC BĂNG GIÁ', 'Nữ Hoàng đang ghì cơn lở tuyết!',
     'Lấy Băng Tâm trước khi cả làng vỡ nát.'),
    ('PHÁO ĐÀI MA VƯƠNG', 'Varkhan giữ mảnh phong ấn cuối cùng.',
     'Cánh cửa lớp học sau lưng hắn vẫn đóng.'),
)
CLUES = (
    'Có tiếng trẻ con… dưới lòng đất?',
    'Ông khóa trái cửa để giữ khói độc lại.',
    'Từng mái nhà đều có một lớp băng che.',
    'Bên lề sổ, nét chữ thầy… “Phép đổi phép.”',
)
MIDPOINTS = (
    'Rễ vẫn che tổ chim. Bà còn tỉnh!',
    'Mảnh Độc Tố đã ngấm vào tay ông ấy!',
    'Băng Tâm đang đóng băng cả tay bà!',
    'Gọi thầy về, lá chắn của làng sẽ vỡ!',
)
CHALLENGES = (
    'Chạy đi con! Rễ không nghe ta nữa!',
    'Đừng lại gần! Hơi thở ta có độc!',
    'Ta mà buông tay, tuyết sẽ vùi cả làng!',
    'Một ngôi làng… đáng giá hơn thầy sao?',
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
# The player may have missed the greeting while collecting the relic.
# Each exchange also makes sense on its own when replayed at the counter.
GATE_TALKS = (
    ('Ba tiếng gõ dưới rễ cây… là ai vậy?',
     'Lũ trẻ đấy. Gõ lại ba tiếng, chúng sẽ mở cửa.',
     'Cốc, cốc, cốc. Hồi bé tôi cũng gõ thế.'),
    ('Đứa bé quàng khăn đỏ qua đèo chưa?',
     'Rồi. Con bé quay lại thắp đèn cho người đi sau.',
     'Vậy tôi sẽ theo ánh đèn ấy.'),
    ('Bác còn giữ chìa khóa lớp học không?',
     'Đây. Tôi rèn thêm một chiếc cho bé khăn đỏ.',
     'Nhờ bác nhắn em ấy giữ chỗ cho tôi.'),
    ('Thầy tôi có dặn gì trước khi đi không?',
     'Ông ấy bảo để đèn sáng. Có đứa hay về muộn.',
     'Lần này, để tôi chờ lũ trẻ.'),
)
SHOP_LINES = (
    'Xuống hầm nhớ mang theo bình máu.',
    'Qua đèo à? Cài bùa vào áo đi.',
    'Nhấc tay lên, tôi đo vai cho.',
    'Chọn đi. Tôi trông đèn cho cậu.',
)
ENDING = (
    ('TRÁI TIM NGUYÊN SƠ', 'Bốn mảnh liền lại.', 'Lá chắn Aetheria bừng sáng.'),
    ('NGỌN ĐÈN CỦA THẦY', '“Thầy ơi, con về rồi.”', 'Cốc. Cốc. Cốc.'),
    ('HỌC TRÒ ĐẦU TIÊN', '“Thầy dạy con nhé?”', '“Vào đi. Ta học thắp đèn.”'),
)

class Campaign:
    def __init__(self):
        self.queue = deque()
        self.current = None
        self.remaining = 0.0
        self.merchant_ready = False
        self.greeted = False
        self.shop_open = False
        self.npc_x = 0
        self.area = 0
        self.story_step = 0
        self.clue_seen = False
        self.owned = set()
        self.intro_time = 0.0
        self.title = ''
        self.intro_safe = False

    def speak(self, text, speaker='Elandor', anchor='player', replace=False, *, exchange=False):
        if replace:
            self.queue.clear()
            self.current = None
        self.queue.append({'text':text,'speaker':speaker,'anchor':anchor,'exchange':exchange})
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
        self.clue_seen = False
        self.queue.clear()
        self.current = None
        self.merchant_ready = self.shop_open = False
        self.greeted = False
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
        if self.merchant_ready:
            if not self.greeted and not self.shop_open and self.near_npc(player_x):
                # Let the boss finish speaking before the merchant answers.
                self.talk(player_x)
            return
        if self.shop_open:
            return
        if self.area != area:
            self.area = area
            self.story_step = 0
            self.clue_seen = False
        if boss_active and self.story_step < 2:
            self.story_step = 2
            self.speak(CHALLENGES[area], EPILOGUES[area][0], 'boss', replace=True)
        elif self.story_step == 0 and player_x >= world_w * .46:
            self.story_step = 1
            self.speak(MIDPOINTS[area])
        elif self.story_step == 0 and not self.clue_seen and player_x >= world_w * .25:
            self.clue_seen = True
            self.speak(CLUES[area])

    def after_boss(self, area, world_w, resumed=False):
        self.area = area
        self.story_step = 3
        self.intro_safe = False
        self.intro_time = 0.
        self.merchant_ready = True
        self.greeted = False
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

    def talk(self, player_x):
        """Queue a conversation without locking movement or pausing purchases."""
        if not self.near_npc(player_x):
            return False
        self.greeted = True
        question, answer, reply = GATE_TALKS[self.area]
        self.speak(question, exchange=True)
        self.speak(answer, NPCS[self.area], 'npc', exchange=True)
        self.speak(reply, exchange=True)
        return True

    def _counter_speech(self, text):
        # Resolve the most recent purchase immediately, then resume the story.
        pending = [line for line in (self.current, *self.queue) if line and line.get('exchange')]
        self.speak(text, NPCS[self.area], 'npc', replace=True)
        self.queue.extend(pending)

    def toggle_shop(self, player_x):
        if not self.near_npc(player_x):
            return False
        self.shop_open = not self.shop_open
        if self.shop_open:
            self._counter_speech(SHOP_LINES[self.area])
            if not self.greeted:
                self.talk(player_x)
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
        self._counter_speech(message)
        return gold, ok
