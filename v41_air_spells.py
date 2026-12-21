"""DTW cho sáu nét trong sách phép Pháp sư cuối cùng, không dùng dữ liệu thu.

Nguồn: web/src/{labels,symbol_guides,config,preprocess,dtw}.js; ngưỡng thử
từ nhánh hình học của web/src/game/dtw_recognizer.js, chưa đo trên webcam.
"""

from math import cos, hypot, inf, isfinite, sin, tau

__all__ = ["SPELL_GUIDES", "recognize_spell"]

RESAMPLE_POINTS = 32
_WINDOW = 3
_MAX_DISTANCE = 0.125
# Chặt hơn ngưỡng web: bản này không có nhánh lọc đa giác riêng.
_MAX_CIRCLE_DISTANCE = 0.075
_MIN_MARGIN = 0.018
_CUTOFF = (_MAX_DISTANCE + _MIN_MARGIN) * RESAMPLE_POINTS

# (Ký hiệu, nhãn). Vòng O bắt đầu từ đỉnh như hướng dẫn.
SPELL_GUIDES = (
    ("O", "fire"),
    ("Z", "lightning"),
    ("V", "ice"),
    ("—", "blink"),
    ("∧", "heal"),
    ("W", "wind"),
)

# Tọa độ SVG từ symbol_guides.js; riêng hai cung tròn được lấy mẫu từ đỉnh.
_GUIDE_PATHS = (
    tuple(
        (60 + 36 * sin(tau * i / 31), 52 - 36 * cos(tau * i / 31))
        for i in range(31)
    ) + ((60, 16),),
    ((22, 20), (98, 20), (22, 84), (98, 84)),
    ((22, 20), (60, 84), (98, 20)),
    ((20, 52), (100, 52)),
    ((22, 84), (60, 20), (98, 84)),
    ((12, 20), (36, 84), (60, 32), (84, 84), (108, 20)),
)


def _preprocess(points):
    """Lấy mẫu đều theo độ dài, dời hộp bao, chia theo cạnh lớn nhất."""
    if not isinstance(points, (list, tuple)) or len(points) < 2:
        return None
    vertices = []
    distances = []
    total = 0.0
    for point in points:
        if not isinstance(point, (list, tuple)) or len(point) < 2:
            return None
        x, y = point[:2]  # Tọa độ đã sửa tỷ lệ; bỏ metadata/thời gian.
        if type(x) not in (int, float) or type(y) not in (int, float):
            return None
        try:
            x, y = float(x), float(y)
        except OverflowError:
            return None
        if not (isfinite(x) and isfinite(y)):
            return None
        if vertices:
            px, py = vertices[-1]
            next_distance = total + hypot(x - px, y - py)
            if not isfinite(next_distance):
                return None
            if next_distance == total:
                continue
            total = next_distance
        vertices.append((x, y))
        distances.append(total)
    if total == 0:
        return None

    samples = [vertices[0]]
    end = 1
    for i in range(1, RESAMPLE_POINTS - 1):
        distance = total * (i / (RESAMPLE_POINTS - 1))
        while distances[end] < distance:
            end += 1
        x1, y1 = vertices[end - 1]
        x2, y2 = vertices[end]
        fraction = (distance - distances[end - 1]) / (distances[end] - distances[end - 1])
        samples.append((x1 + (x2 - x1) * fraction, y1 + (y2 - y1) * fraction))
    samples.append(vertices[-1])

    xs, ys = zip(*samples)
    min_x, min_y = min(xs), min(ys)
    scale = max(max(xs) - min_x, max(ys) - min_y)
    if scale <= 0 or not isfinite(scale):
        return None
    return tuple(((x - min_x) / scale, (y - min_y) / scale) for x, y in samples)


# Hai mẫu độc lập mỗi nhãn; không đảo nét đầu vào khi nhận dạng.
_TEMPLATES = tuple(
    (label, _preprocess(path), _preprocess(path[::-1]))
    for (_, label), path in zip(SPELL_GUIDES, _GUIDE_PATHS)
)


def _dtw(a, b, cutoff=_CUTOFF):
    """Tổng khoảng cách Euclid với cửa sổ Sakoe–Chiba, hai hàng 33 ô."""
    previous = [0.0] + [inf] * RESAMPLE_POINTS
    for i, (x, y) in enumerate(a, 1):
        current = [inf] * (RESAMPLE_POINTS + 1)
        row_min = inf
        for j in range(max(1, i - _WINDOW), min(RESAMPLE_POINTS, i + _WINDOW) + 1):
            u, v = b[j - 1]
            cost = hypot(x - u, y - v) + min(previous[j], current[j - 1], previous[j - 1])
            current[j] = cost
            if cost < row_min:
                row_min = cost
        if row_min > cutoff:
            return inf
        previous = current
    distance = previous[-1]
    return distance if distance <= cutoff else inf


def recognize_spell(points):
    """Nhận một nét hoàn tất: list/tuple (x, y), cùng tỷ lệ, y hướng xuống.

    Chỉ gọi lúc kết thúc nét. Trả nhãn viết thường hoặc None nếu không chắc.
    Tiền xử lý tuyến tính theo số điểm thô; mỗi lượt DTW chỉ dùng 32 điểm.
    """
    query = _preprocess(points)
    if query is None:
        return None

    best_label, best, runner_up = None, inf, inf
    for label, forward, reverse in _TEMPLATES:
        forward_score = _dtw(query, forward)
        distance = min(forward_score, _dtw(query, reverse, min(_CUTOFF, forward_score)))
        if distance < best:
            best_label, best, runner_up = label, distance, best
        elif distance < runner_up:
            runner_up = distance

    threshold = _MAX_CIRCLE_DISTANCE if best_label == "fire" else _MAX_DISTANCE
    if best > threshold * RESAMPLE_POINTS or runner_up - best < _MIN_MARGIN * RESAMPLE_POINTS:
        return None
    return best_label
