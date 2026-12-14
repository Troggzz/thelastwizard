"""Short illustrated bridges between the four playable chapters."""
import chapter_art
from prologue import GOLD, CREAM, NIGHT

SCENE = 2.5
BRIDGES = {
    1: ('II   ·   BA TIẾNG GÕ', (
        'Cổ Thụ vén rễ, để lộ cửa hầm.',
        'Elandor gõ ba tiếng như ngày đi học.',
        '“Suỵt! Ông thầy thuốc còn ở trong kia.”',
        '“Ông nhường bọn em liều giải độc cuối.”',
    )),
    2: ('III   ·   NGỌN ĐÈN TRÊN ĐÈO', (
        'Rời hầm, Elandor lần theo ánh đèn.',
        'Bé khăn đỏ quay lại. “Còn người đi sau!”',
        'Dấu chân em dừng trước cửa làng.',
        'Trên cao, Nữ Hoàng một mình giữ tuyết lở.',
    )),
    3: ('IV   ·   NGƯỜI HỌC TRÒ ĐẦU TIÊN', (
        'Trời quang. Bác thợ rèn trao chìa khóa cũ.',
        'Trên bàn thầy, sổ điểm danh vẫn mở.',
        'Tên đầu tiên trong sổ là Varkhan.',
        '“Đưa ba mảnh. Ta gọi thầy về.”',
    )),
}
DURATION = len(BRIDGES[1][1]) * SCENE
KNOCKS = tuple(SCENE + t for t in chapter_art.KNOCKS)


def beat_at(remaining):
    return min(len(BRIDGES[1][1]) - 1, int((DURATION - remaining + 1e-9) / SCENE))


def next_scene(remaining):
    return DURATION - (beat_at(remaining) + 1) * SCENE


def draw(s, game, text, normal, small):
    title, lines = BRIDGES[game.area_index]
    elapsed = DURATION - game.character_intro
    beat = beat_at(game.character_intro)
    t = max(0., elapsed - beat * SCENE)
    chapter_art.draw(s, game, game.area_index, beat, t)
    s.fill(NIGHT, (0, 194, 480, 76))
    s.fill((139, 103, 81), (0, 194, 480, 1))
    text(s, title, 240, 207, GOLD, small, True)
    text(s, lines[beat], 240, 226, CREAM, normal, True)
    for i in range(len(lines)):
        x = 20 + i * 31
        s.fill((68, 65, 90), (x, 251, 27, 2))
        if i <= beat:
            s.fill(GOLD, (x, 251, 27 if i < beat else round(27 * t / SCENE), 2))
    text(s, 'Enter  Tiếp     ·     Space / Nhấp chuột  Bỏ qua', 335, 252, (207, 200, 187), small, True)
