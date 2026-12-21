"""Read-only one-hand gesture HUD, separate from gameplay and menu input."""
from functools import lru_cache
import math

import pygame


_SIZE = (328, 185)
_COMPACT_SIZE = (300, 100)
_COL_TEXT = (247, 243, 230)
_COL_MUTED = (173, 190, 218)
_COL_CYAN = (134, 216, 230)
_COL_GREEN = (113, 231, 200)
_COL_AMBER = (255, 210, 128)
_MODES = {"move": ("DI CHUYỂN", _COL_GREEN), "spell": ("VẼ CHIÊU", _COL_CYAN)}
_HELP = (
    "Chụm cái + trỏ 0,55 giây: đổi chế độ",
    "Kéo bàn tay: trái/phải để đi, lên để nhảy",
    "Giữ 1–5 ngón: tung chiêu ở chế độ vẽ",
    "Trỏ để vẽ, nắm tay để chốt",
    "O / Z / V / — / ∧ / W",
)


@lru_cache(maxsize=16)
def _default_font(size, bold):
    return pygame.font.SysFont(("segoeui", "dejavusans", "tahoma"), size, bold=bold)


@lru_cache(maxsize=96)
def _text_image(font, text, color, width, height, fit):
    # Several bundled/system fonts draw a missing-glyph box for ∧.
    wedge_space = "   "
    if not fit and font.size(text.replace("∧", wedge_space))[0] > width:
        while text and font.size(text.replace("∧", wedge_space) + "…")[0] > width:
            text = text[:-1]
        text += "…"
    image = font.render(text.replace("∧", wedge_space), True, color)
    if "∧" in text:
        pieces = text.split("∧")
        field = font.size(wedge_space)[0]
        rise = max(2, image.get_height() // 3)
        half = min(rise, max(1, (field - 2) // 2))
        top = max(0, (image.get_height() - rise) // 2)
        for i in range(1, len(pieces)):
            center = font.size(wedge_space.join(pieces[:i]))[0] + field // 2
            pygame.draw.lines(image, color, False, ((center - half, top + rise),
                                                   (center, top),
                                                   (center + half, top + rise)))
    ratio = min(1.0, width / max(1, image.get_width()), height / max(1, image.get_height()))
    if ratio < 1:
        image = pygame.transform.smoothscale(
            image, (max(1, int(image.get_width() * ratio)), max(1, int(image.get_height() * ratio)))
        )
    return image


def _value(value, empty="—"):
    if value is None:
        return empty
    # Single line, and no embedded control characters passed to SDL_ttf.
    text = " ".join(str(value).replace("\x00", "").split())
    return text[:120] or empty


def _draw_trace(panel, raw_points, px, label, font):
    box = pygame.Rect(*(px(v) for v in (244, 54, 72, 80)))
    pygame.draw.rect(panel, (8, 15, 25, 248), box, border_radius=px(6))
    pygame.draw.rect(panel, (66, 104, 122), box, max(1, px(1)), border_radius=px(6))
    field = pygame.Rect(*(px(v) for v in (250, 60, 60, 57)))
    grid = (34, 56, 72)
    pygame.draw.line(panel, grid, field.midtop, field.midbottom)
    pygame.draw.line(panel, grid, field.midleft, field.midright)

    points = []
    for point in raw_points if raw_points is not None else ():
        try:
            x, y = float(point[0]), float(point[1])
        except (IndexError, KeyError, TypeError, ValueError, OverflowError):
            continue
        if math.isfinite(x) and math.isfinite(y):
            points.append((
                field.x + round(max(0.0, min(1.0, x)) * (field.w - 1)),
                field.y + round(max(0.0, min(1.0, y)) * (field.h - 1)),
            ))
    if len(points) > 1:
        pygame.draw.lines(panel, _COL_CYAN, False, points, max(1, px(2)))
    if points:
        pygame.draw.circle(panel, _COL_TEXT, points[-1], px(3))
    label(font, "Nét vẽ", 264, 117, 46, _COL_MUTED)


def draw_solo_panel(surface, snapshot, font=None, compact=False):
    """Draw the small help card and return its blitted Rect, or None if absent.

    A ``solo_mode`` of ``move`` or ``spell`` enables it. Optional values:
    ``solo_fingers`` (count), ``solo_hint`` (last event/current prompt),
    ``solo_result`` (recognizer display text), ``solo_points`` (normalized
    XY pairs) and ``solo_try_only`` (whether gestures only show feedback).
    Call on the native WINDOW after the game has scaled its 480×270 canvas.
    The caller decides whether to draw it at all, e.g. after an H key toggle.
    """
    mode = _MODES.get(snapshot.get("solo_mode")) if snapshot is not None else None
    if mode is None:
        return None
    sw, sh = surface.get_size()
    size = _COMPACT_SIZE if compact else _SIZE
    scale = min(2.0, max(0.67, min(sw / 960, sh / 540)),
                (sw - 20) / size[0], (sh - 20) / size[1])
    if scale < 0.55:
        return None
    if not pygame.font.get_init():
        pygame.font.init()
    def px(value):
        return round(value * scale)

    body = font if font is not None else _default_font(px(14), False)
    head = font if font is not None else _default_font(px(14), True)
    panel = pygame.Surface(tuple(px(v) for v in size), pygame.SRCALPHA)

    def label(face, text, x, y, width, color, *, fit=True, right=False):
        image = _text_image(face, text, color, px(width), px(16), fit)
        left = px(x + width) - image.get_width() if right else px(x)
        panel.blit(image, (left, px(y) + (px(16) - image.get_height()) // 2))

    if compact:
        # Bản nhỏ: giữ ô camera và trạng thái nhận diện, bỏ danh sách hướng dẫn dài.
        name, accent = mode
        pygame.draw.rect(panel, (12, 16, 34, 237), panel.get_rect(), border_radius=px(9))
        pygame.draw.rect(panel, (92, 113, 147), panel.get_rect(), max(1, px(1)), border_radius=px(9))
        label(head, "CỬ CHỈ 1 TAY", 10, 5, 150, _COL_TEXT)
        label(body, "H · Ẩn", 210, 5, 80, _COL_MUTED, right=True)
        label(head, name, 10, 26, 100, accent)
        label(body, f"Ngón: {_value(snapshot.get('solo_fingers'))}", 115, 26, 85, _COL_TEXT)
        label(body, "Kéo: đi/nhảy · 1–5: chiêu · nắm: chốt", 10, 45, 280, _COL_CYAN)
        label(body, f"Tay: {_value(snapshot.get('solo_hint'))}", 10, 61, 280, _COL_MUTED, fit=False)
        label(head, f"Nhận dạng: {_value(snapshot.get('solo_result'))}", 10, 78, 280, accent, fit=False)
        x = sw - panel.get_width() - round(sw * 7 / 480)
        bottom = round(sh * 207 / 270) if snapshot.get("solo_training") else sh - px(10)
        y = max(px(8), min(round(sh * 142 / 270), bottom - panel.get_height()))
        rect = surface.blit(panel, (x, y))
        return rect if rect.width and rect.height else None

    pygame.draw.rect(panel, (12, 16, 34, 237), panel.get_rect(), border_radius=px(9))
    pygame.draw.rect(panel, (92, 113, 147), panel.get_rect(), max(1, px(1)), border_radius=px(9))
    pygame.draw.rect(panel, (24, 31, 54), tuple(px(v) for v in (8, 28, 312, 22)), border_radius=px(5))
    label(head, "CỬ CHỈ 1 TAY", 12, 8, 205, _COL_TEXT)
    label(body, "H · Ẩn/hiện", 246, 8, 70, _COL_MUTED, right=True)
    name, accent = mode
    label(head, name, 12, 31, 110, accent)
    label(body, f"Ngón: {_value(snapshot.get('solo_fingers'))}", 129, 31, 88, _COL_TEXT)
    if snapshot.get("solo_try_only", snapshot.get("try_only")):
        label(head, "CHỈ THỬ", 230, 31, 84, _COL_AMBER, right=True)
    for i, instruction in enumerate(_HELP):
        label(body, instruction, 12, 53 + 17 * i, 226,
              _COL_CYAN if i == len(_HELP) - 1 else _COL_TEXT)
    _draw_trace(panel, snapshot.get("solo_points"), px, label, body)
    pygame.draw.line(panel, (60, 75, 104), (px(12), px(139)), (px(315), px(139)))
    label(body, f"Tay: {_value(snapshot.get('solo_hint'))}", 12, 143, 304, _COL_MUTED, fit=False)
    label(head, f"Nhận dạng: {_value(snapshot.get('solo_result'))}", 12, 162, 304, accent, fit=False)

    x = sw - panel.get_width() - round(sw * 7 / 480)
    # Không che hàng phép phía dưới, đặc biệt là thanh riêng của phòng tập.
    bottom = round(sh * 207 / 270) if snapshot.get("solo_training") else sh - px(10)
    y = max(px(8), min(round(sh * 142 / 270), bottom - panel.get_height()))
    rect = surface.blit(panel, (x, y))
    return rect if rect.width and rect.height else None
