"""Nét đơn trong phòng thử. Mỗi lượt chỉ so khớp một bộ ký tự."""
import math

from .strokes import TEMPLATES, resample

# Mỗi cặp xy là một đỉnh trên lưới 0–8. Đi đè để nối các nét rời.
# Các khóa có sẵn lấy lại quỹ đạo của game, kể cả hướng và tỷ lệ gốc.
_BASE = dict(reversed(TEMPLATES))
_GLYPHS = [
    ('A', '08 40 88 64 24', 'Từ chân trái lên đỉnh, xuống phải, lùi nửa cạnh rồi gạch ngang về trái.', 'Thiếu thanh ngang.'),
    ('B', '08 00 50 71 73 54 04 54 75 77 58 08', 'Từ chân trái đi lên, vòng bụng trên rồi bụng dưới.', 'Hai bụng chưa chạm sống dọc.'),
    ('C', '81 60 30 11 03 05 17 38 68 87', 'Từ phải trên vòng sang trái, đi xuống rồi cong sang phải.', 'Khép miệng chữ thành O.'),
    ('D', '08 00 40 71 83 85 77 48 08', 'Từ chân trái đi lên, vòng qua phải và khép ở chân trái.', 'Cạnh trái cong quá giống O.'),
    ('E', '80 00 04 64 04 08 88', 'Từ phải trên sang trái, xuống giữa, gạch qua lại rồi xuống chân và sang phải.', 'Quên gạch giữa hoặc chân dưới.'),
    ('F', '80 00 04 64 04 08', 'Từ phải trên sang trái, xuống giữa, gạch qua lại rồi xuống chân.', 'Thêm nét ngang dưới thành E.'),
    ('G', '81 60 30 11 03 05 17 38 68 87 84 44', 'Vẽ C rồi kéo lên ở bên phải và gạch về giữa.', 'Thiếu móc vào trong.'),
    ('H', '00 08 04 84 80 88', 'Xuống cạnh trái, trở lại giữa, qua phải, lên đỉnh rồi xuống chân.', 'Kéo chéo thay vì ngang.'),
    ('I', '00 80 40 48 08 88', 'Gạch đầu sang phải, lùi đến tâm, đi xuống và gạch chân hai phía.', 'Bỏ một thanh ngang.'),
    ('J', '70 76 67 48 28 16', 'Từ trên phải đi xuống, uốn đáy về trái và hất nhẹ lên.', 'Đuôi lên quá cao thành U.'),
    ('K', '00 08 04 80 04 88', 'Xuống cạnh trái, lùi về giữa, lên phải, trở lại giữa rồi xuống phải.', 'Hai nhánh không gặp nhau.'),
    ('L', '00 08 88', 'Từ trên trái đi thẳng xuống rồi rẽ phải.', 'Bo góc quá tròn hoặc chân quá ngắn.'),
    ('M', '08 00 45 80 88', 'Từ dưới trái đi lên, xuống giữa, lên phải rồi xuống chân.', 'Hai cạnh ngoài nghiêng quá nhiều.'),
    ('N', '08 00 88 80', 'Từ dưới trái đi lên, chéo xuống phải rồi đi lên.', 'Vẽ chéo ngược hướng.'),
    ('O', _BASE['O'], 'Từ mép phải vòng lên trên, qua trái, xuống dưới rồi khép kín.', 'Khe hở lớn dễ thành C.'),
    ('P', '08 00 50 71 73 54 04', 'Từ dưới trái đi lên rồi vẽ một bụng tròn phía trên.', 'Bụng quá thấp giống D.'),
    ('Q', '66 47 27 06 02 20 50 71 75 66 55 88', 'Từ dưới phải vòng kín, lùi vào trong rồi kéo đuôi chéo ra ngoài.', 'Đuôi chưa vượt ra khỏi vòng.'),
    ('R', '08 00 50 71 73 54 04 34 88', 'Vẽ P rồi từ bụng giữa kéo chéo xuống phải.', 'Quên chân chéo.'),
    ('S', '81 60 30 11 12 23 64 75 76 67 48 18 07', 'Từ trên phải vòng về trái, qua giữa sang phải rồi uốn đáy về trái.', 'Hai cung cùng phía.'),
    ('T', '00 80 40 48', 'Gạch ngang từ trái, lùi về giữa và đi xuống.', 'Nét dọc lệch sang một bên.'),
    ('U', '00 06 17 38 58 77 86 80', 'Từ trên trái đi xuống, vòng đáy và đi lên bên phải.', 'Đáy nhọn giống V.'),
    ('V', _BASE['V'], 'Từ trên trái xuống đỉnh giữa rồi lên phải.', 'Đáy bị bo tròn thành U.'),
    ('W', _BASE['DOUBLE_V'], 'Vẽ hai chữ V nối tiếp từ trái sang phải.', 'Hai đáy không cùng độ cao.'),
    ('X', '00 88 44 80 08', 'Từ trên trái chéo xuống phải, lùi về tâm, lên phải rồi chéo xuống trái.', 'Nhấc tay giữa hai đường chéo.'),
    ('Y', '00 44 80 44 48', 'Vẽ V nhỏ ở trên, quay về giữa rồi kéo thẳng xuống.', 'Thiếu thân dọc.'),
    ('Z', _BASE['Z'], 'Gạch ngang sang phải, chéo xuống trái rồi sang phải.', 'Bỏ nét cuối hoặc bo tròn nét đầu.'),
    ('0', _BASE['O'], 'Từ phải vòng lên, qua trái, xuống dưới rồi khép kín.', 'Vẽ thêm nét gạch ngang qua vòng.'),
    ('1', '13 40 48 18 78', 'Hất chéo lên, kéo thẳng xuống rồi gạch chân hai bên.', 'Thiếu móc đầu hoặc chân ngang.'),
    ('2', '02 11 30 50 71 72 63 08 88', 'Từ trái vòng qua đỉnh sang phải, chéo xuống trái và gạch ngang.', 'Đỉnh quá phẳng như chữ Z.'),
    ('3', '01 20 50 71 72 63 44 24 54 75 76 67 48 28 07', 'Từ trái trên vòng sang phải hai lần, trở về trái sau mỗi vòng.', 'Khép hai vòng thành số 8.'),
    ('4', '60 05 85 65 60 68', 'Từ trên phải chéo xuống trái, gạch sang phải, lùi về trụ, lên rồi xuống.', 'Đường ngang thấp sát chân.'),
    ('5', '80 10 14 33 53 74 76 67 48 28 07', 'Từ phải trên kéo ngang về trái, đi xuống rồi vòng bụng qua phải.', 'Kéo cong phần đầu như chữ S.'),
    ('6', '70 40 21 13 16 27 48 68 77 75 64 44 25 16', 'Từ trên phải vòng xuống trái, khép một vòng nhỏ ở đáy.', 'Vòng dưới chưa khép.'),
    ('7', '00 80 28', 'Gạch ngang sang phải rồi chéo xuống trái.', 'Thêm chân ngang như chữ Z.'),
    ('8', '44 23 12 21 40 60 71 72 63 44 25 16 27 48 68 77 76 65 44', 'Bắt đầu ở giữa, vòng lên trái, quay qua tâm rồi vòng xuống trái.', 'Hai vòng không cắt ở tâm.'),
    ('9', '74 55 35 14 12 21 40 60 71 74 67 48 28', 'Từ phải giữa vòng kín phía trên rồi kéo đuôi xuống và cong trái.', 'Đuôi quá ngắn.'),
]


def _card(key, path, steps, error):
    if isinstance(path, str):
        path = [(int(x), int(y)) for x,y in path.split()]
    digit = key.isdigit()
    return dict(id=key, group=5, title=('Số ' if digit else 'Chữ ') + key,
                steps=steps, error=error, mode='digit' if digit else 'letter',
                path=resample(path, 65))


CARDS = [_card(*row) for row in _GLYPHS]
try:
    from .shapes_lab import SHAPES
except ModuleNotFoundError as exc:
    if exc.name != __package__ + '.shapes_lab':
        raise
else:
    CARDS.extend(SHAPES)


def _distance(norm, template):
    """So hai hướng. Cho phép đổi điểm bắt đầu trên một đường khép kín."""
    closed = math.dist(template[0], template[-1]) < .06
    if closed and math.dist(norm[0], norm[-1]) < .25:
        # Bỏ điểm cuối trùng và dịch điểm đầu dọc đường bao, giữ nguyên góc ảnh.
        ring = template[:-1]
        seq = norm[:-1]
        return min(sum(math.dist(p,q) for p,q in zip(seq, order[i:]+order[:i]))/len(seq)
                   for order in (ring, ring[::-1]) for i in range(0,len(ring),2))
    return min(sum(math.dist(p,q) for p,q in zip(norm, order))/len(norm)
               for order in (template, template[::-1]))


def _valid(path):
    return (len(path) >= 8 and all(math.isfinite(value) for pair in path for value in pair)
            and max(max(axis)-min(axis) for axis in zip(*path)) >= .075)


def match(points, mode, samples=None, enabled=None, *, result=None):
    """Nhận nét (x, y) đã xác nhận. Chỉ nạp mẫu cá nhân thuộc chế độ đang bật."""
    if not _valid(points):
        return None
    norm = resample(points, 65)
    if not norm or sum(map(math.dist, norm, norm[1:])) > 10:
        return None
    scores = []
    for card in CARDS:
        key = card['id']
        if mode != card['mode'] or (enabled is not None and key not in enabled):
            continue
        best = _distance(norm, card['path'])
        for path in (samples or {}).get(key, ()):
            if _valid(path):
                template = resample(path, 65)
                if template:
                    best = min(best, _distance(norm, template))
        scores.append((best, key))
    scores.sort()
    if not scores or scores[0][0] > .165:
        return None
    if len(scores) > 1 and scores[1][0] - scores[0][0] < .012:
        return None
    if result is not None:
        result.confidence = min(result.confidence, 1-scores[0][0])
    return scores[0][1]
