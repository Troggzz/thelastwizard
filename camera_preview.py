"""Position the camera overlay. The native-resolution pass blits the RGB image."""
import pygame


def draw(g, surface, text, font, panel):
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
        panel(surface, pygame.Rect(373, y, 100, 17), (7, 15, 30, 232), color, 1)
        text(surface, label, 423, y + 8, color, font, True)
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
