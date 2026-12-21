"""Position the camera overlay. The native-resolution pass blits the RGB image."""
import pygame
from control_view import _fit


_LEFT = (80, 248, 221)
_RIGHT = (255, 184, 74)
_MUTED = (118, 145, 161)
_WARNING = (255, 168, 139)


def _caption(label, font):
    if font is None:
        return label
    # The native text pass enforces a 9 px minimum, even on small windows.
    window = pygame.display.get_surface()
    scale = window.get_width() / 480 if window else 1
    if scale < 1.35:
        label = {'Chốt 1 ngón trái · Esc hủy': '1 trái · Esc hủy',
                 'Nét chưa rõ · Hạ trỏ phải': 'Hạ trỏ phải · Nét lỗi',
                 'Chờ tay · Dùng bàn phím': 'Chờ tay · Phím',
                 'Mất tín hiệu · Dùng phím': 'Mất tay · Phím',
                 'Lỗi camera · Dùng phím': 'Lỗi cam · Phím'}.get(label, label)
    return _fit(label, 96, max(font.get_height(), round(9/scale)))


def _feedback(g, info, visible):
    hint = info.get('hint', '')
    split_roles = getattr(g.gesture, 'reserve_index', False)
    if not info.get('tracking_live', True):
        return 'Mất tín hiệu · Dùng phím', _WARNING
    if info.get('stroke_status'):
        outcome = info['stroke_status']
        return outcome, _RIGHT if outcome.startswith('Đã nhận') else _WARNING
    if 'trùng phía' in hint:
        return 'Trùng phía · Tách hai tay', _WARNING
    if info.get('mode') == 'Vẽ' or info.get('drawing', {}).get('active'):
        if split_roles:
            return hint, _WARNING if 'chưa rõ' in hint else _RIGHT
        if 'chưa rõ' in hint:
            return 'Nét chưa rõ · Hạ trỏ phải', _WARNING
        if 'Tạm dừng' in hint:
            return 'Xòe trái + trỏ phải', _RIGHT
        if hint.startswith('Vẽ'):
            return 'Chốt 1 ngón trái · Esc hủy', _RIGHT
        return hint, _RIGHT
    if not visible:
        return 'Chờ tay · Dùng bàn phím', _MUTED
    if getattr(g, 'gesture_flash_timer', 0) > 0:
        if getattr(g, 'hand_result', ('', '', ''))[2] and 'Phép' in g.gesture_flash:
            return g.hand_result[2], _WARNING
        return g.gesture_flash, _RIGHT
    if hint == 'Đưa tay vào khung hình' or not hint:
        return ('Trỏ phải để vẽ' if split_roles else 'Xòe trái + trỏ phải để vẽ'), _LEFT
    return hint, _LEFT


def _draw_digits(g, surface, text, font, info, y):
    # Mirror the two silhouettes so both thumbs point toward the counter.
    digits = info['digits']
    visible = info.get('visible_sides', tuple(digits)) if info.get('tracking_live', True) else ()
    if getattr(g.gesture, 'right_draw_only', False):
        hint, color = _feedback(g, info, visible)
        surface.fill((7, 15, 30), (372, y, 102, 24))
        text(surface, 'Tay phải' if 'right' in visible else 'Chờ tay phải', 423, y+6, _RIGHT, font, True)
        text(surface, _caption(hint, font), 423, y+17, color, font, True)
        return
    surface.fill((7, 15, 30), (372, y, 102, 24))
    total = 0
    for side, label, color, direction in (('left', 'T', _LEFT, -1), ('right', 'P', _RIGHT, 1)):
        values = digits.get(side, ()) if side in visible else ()
        text(surface, label, 423 + 44*direction, y+7, color if values else _MUTED, font, True)
        for i, height in enumerate((5, 8, 10, 8, 6)):
            x = 423 + (11+6*i)*direction
            active = i < len(values) and bool(values[i])
            total += int(active)
            pygame.draw.rect(surface, color if active else _MUTED,
                             (x-2, y+12-height, 4, height), 0 if active else 1)
    text(surface, str(total) if visible else '–', 423, y+7, (239, 248, 255), font, True)
    hint, color = _feedback(g, info, visible)
    text(surface, _caption(hint, font), 423, y+18, color, font, True)
    progress = min(1, max(0, info.get('progress', 0))) if visible else 0
    if progress:
        surface.fill(color, (373, y+23, round(progress*100), 1))


def draw(g, surface, text, font, panel, *, show_guide=True):
    g._preview_rect = pygame.Rect(0, 0, 0, 0)
    if not g.preview_visible or g.gesture is None or g.state != 'play' or g.menu_scene():
        return
    info = g.gesture.snapshot()
    if info['state'] == 'off':
        return
    y = 62 if g.training else 46
    preview = info.get('preview')
    if info['state'] != 'running' or not preview:
        error = info['state'] == 'error'
        color = (249, 167, 135) if error else (134, 216, 210)
        label = 'Lỗi camera' if error else 'Đang mở camera…'
        if error and 'gesture-bindings.json' in info.get('status', ''):
            label = 'Lỗi cấu hình cử chỉ'
        if error:
            label += ' · Dùng phím'
        panel(surface, pygame.Rect(373, y, 100, 17), (7, 15, 30, 232), color, 1)
        text(surface, _caption(label, font), 423, y + 8, color, font, True)
        return

    _, width, height = preview
    if width <= 0 or height <= 0:
        return
    scale = min(100 / width, 75 / height)
    rect = pygame.Rect(0, 0, max(1, round(width * scale)), max(1, round(height * scale)))
    rect.topright = (473, y)
    pygame.draw.rect(surface, (9, 16, 27), rect.inflate(4, 4))
    pygame.draw.rect(surface, (97, 181, 180), rect.inflate(2, 2), 1)
    g._preview_rect = rect
    if show_guide and 'digits' in info:
        _draw_digits(g, surface, text, font, info, rect.bottom+2)
