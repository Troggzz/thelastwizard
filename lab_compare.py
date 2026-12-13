"""Side-by-side previews driven by the same clock and spell data as the arena."""
import pygame

import room_book
import room_vfx


def draw(surface, number, elapsed, boxes, text):
    """Compare one slot across all eight elements, without spawning extra attacks."""
    keys = [f'{school}_{number:02}' for school in room_book.SCHOOLS]
    end = max(room_book.SPELLS[key].duration for key in keys)
    elapsed = max(0., elapsed)
    surface.fill((7, 13, 23), (0, 41, 480, 168))
    # A uniform 3:1 reduction preserves relative reach and the pixel-art aspect.
    stage = pygame.Surface((348, 186))
    thumb = pygame.Surface((116, 62))
    for i, key in enumerate(keys):
        x, y = 2 + (i % 4) * 120, 42 + (i // 4) * 84
        spell = room_book.SPELLS[key]
        name, _, ink, *_ = room_book.SCHOOLS[spell.school]
        # Keep the current beat legible briefly before showing the next one.
        index = next((j for j, t in enumerate(spell.beats) if t + .09 > elapsed),
                     len(spell.beats) - 1)
        beat = spell.beats[index]
        contact = 0 <= elapsed - beat < .09
        stage.fill((18, 29, 43))
        stage.fill((24, 38, 51), (0, 168, 348, 18))
        stage.fill((52, 72, 87), (12, 168, 324, 3))
        if elapsed < spell.duration:
            room_vfx.draw(stage, key, 174, 168, elapsed, 1)
            if boxes and elapsed < beat + .09:
                center = (174 + spell.offsets[index], 156)
                color = (255, 237, 148) if contact else (129, 194, 212)
                pygame.draw.circle(stage, color, center, spell.radius, 3)
                pygame.draw.circle(stage, color, center, 5)
        pygame.transform.scale(stage, thumb.get_size(), thumb)
        surface.blit(thumb, (x, y + 13))
        surface.fill((36, 51, 66), (x, y, 116, 13))
        surface.fill(ink, (x, y, 2, 13))
        text(f'{name} {number:02}', x + 5, y, ink)
        label = f'{index + 1}/{len(spell.beats)}    {beat:.2f}s'.replace('.', ',')
        text(label, x + 61, y, (255, 236, 155) if contact else (200, 217, 230))
        # All eight tracks use seconds on the same scale, including recovery.
        scale = 113 / end
        surface.fill((61, 78, 94), (x + 1, y + 77, round(spell.duration * scale), 2))
        for t in spell.beats:
            surface.fill(ink, (x + round(t * scale), y + 76, 3, 4))
        cursor = x + 1 + round(min(elapsed, end) * scale)
        surface.fill((248, 248, 242), (cursor, y + 75, 1, 6))
