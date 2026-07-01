"""
Waldpfade — Pixel Art Sprite Generator
Erzeugt 64x64 Pixel-Art Sprites im Pokémon-Stil für NPCs, Tiere, Gebäude und Pflanzen.
"""

import numpy as np
from PIL import Image, ImageDraw
import math
import io
import base64


def _r(seed: float) -> float:
    """Deterministischer Pseudozufall basierend auf seed."""
    x = math.sin(seed + 1.0) * 99999.0
    return x - math.floor(x)


def _px(draw: ImageDraw.Draw, x: int, y: int, color: str, size: int = 4):
    """Zeichnet ein Pixel der gegebenen Größe."""
    draw.rectangle([x * size, y * size, (x + 1) * size - 1, (y + 1) * size - 1], fill=color)


def _hex(h: str) -> tuple:
    """Konvertiert Hex-Farbe zu RGB-Tuple."""
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def draw_person(seed: int, shirt_color: str = None, bg: str = "#0a0a14") -> Image.Image:
    """Zeichnet eine Person im Pokémon-Stil (64x64)."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = 4

    skins = ['#F5C4B3', '#D4956A', '#A0522D', '#FDEBD0', '#8B6355']
    hairs = ['#1a0a00', '#8B4513', '#FFD700', '#333333', '#CC4400', '#000000']
    shirts_palette = ['#3B6D11', '#185FA5', '#993C1D', '#534AB7', '#0F6E56', '#854F0B']

    skin = skins[int(_r(seed) * len(skins))]
    hair = hairs[int(_r(seed + 1) * len(hairs))]
    shirt = shirt_color or shirts_palette[int(_r(seed + 2) * len(shirts_palette))]
    pants = ['#1a2a3a', '#2C1810', '#1a1a3a'][int(_r(seed + 3) * 3)]
    shoe = ['#1a0a00', '#2a1a0a', '#3a2a1a'][int(_r(seed + 4) * 3)]

    # Haare
    for x in range(4, 12):
        for y in range(0, 4):
            _px(draw, x, y, hair, s)
    # Gesicht
    for x in range(4, 12):
        for y in range(3, 10):
            _px(draw, x, y, skin, s)
    # Augen
    _px(draw, 6, 5, '#111111', s)
    _px(draw, 9, 5, '#111111', s)
    # Nase
    _px(draw, 7, 7, '#c07060', s)
    _px(draw, 8, 7, '#c07060', s)
    # Mund
    for x in range(6, 10):
        _px(draw, x, 9, '#c05050', s)
    # Körper (Hemd)
    for x in range(3, 13):
        for y in range(10, 14):
            _px(draw, x, y, shirt, s)
    # Arme
    for y in range(10, 13):
        _px(draw, 2, y, skin, s)
        _px(draw, 13, y, skin, s)
    _px(draw, 1, 13, skin, s)
    _px(draw, 14, 13, skin, s)
    # Hände
    _px(draw, 0, 13, skin, s)
    _px(draw, 15, 13, skin, s)
    # Hose links
    for x in range(3, 8):
        for y in range(14, 16):
            _px(draw, x, y, pants, s)
    # Hose rechts
    for x in range(8, 13):
        for y in range(14, 16):
            _px(draw, x, y, pants, s)
    # Schuhe
    for x in range(3, 8):
        _px(draw, x, 15, shoe, s)
    for x in range(8, 13):
        _px(draw, x, 15, shoe, s)

    return img


def draw_npc_portrait(seed: int, npc_type: str = "default", size: int = 96) -> Image.Image:
    """Zeichnet ein großes NPC-Portrait für den Dialog (96x96 oder größer)."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    shirt_map = {
        "krauterfrau": "#639922",
        "haendler": "#854F0B",
        "waldgeist": "#534AB7",
        "wilderer": "#2C2C2A",
        "ranger": "#3B6D11",
        "kind": "#E8A0A0",
        "forscher": "#185FA5",
        "player": "#185FA5",
    }
    shirt = shirt_map.get(npc_type, "#3B6D11")

    # Skaliert auf size
    scale = size / 64
    small = draw_person(seed, shirt)
    return small.resize((size, size), Image.NEAREST)


def draw_fox(seed: int) -> Image.Image:
    """Zeichnet einen Fuchs (64x64)."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = 4
    b = '#D4530F'; be = '#F5A87A'; d = '#1a0800'; w = '#FAFAFA'

    for x in range(3, 13):
        for y in range(7, 13):
            _px(draw, x, y, b, s)
    for x in range(5, 11):
        for y in range(8, 13):
            _px(draw, x, y, be, s)
    for x in range(4, 12):
        for y in range(4, 9):
            _px(draw, x, y, b, s)
    _px(draw, 3, 5, b, s); _px(draw, 3, 4, b, s); _px(draw, 4, 3, b, s)
    _px(draw, 12, 5, b, s); _px(draw, 12, 4, b, s); _px(draw, 11, 3, b, s)
    _px(draw, 4, 4, d, s); _px(draw, 11, 4, d, s)
    _px(draw, 6, 6, d, s); _px(draw, 9, 6, d, s)
    _px(draw, 7, 7, be, s); _px(draw, 8, 7, be, s)
    for x in range(3, 6):
        for y in range(12, 16):
            _px(draw, x, y, b, s)
    for x in range(10, 13):
        for y in range(12, 16):
            _px(draw, x, y, b, s)
    for x in range(12, 16):
        for y in range(9, 13):
            _px(draw, x, y, b, s)
    _px(draw, 14, 8, w, s); _px(draw, 15, 8, w, s)
    return img


def draw_deer(seed: int) -> Image.Image:
    """Zeichnet ein Reh (64x64)."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = 4
    b = '#C8762A'; d = '#7A3B10'; w = '#FFF5E0'

    for x in range(4, 12):
        for y in range(7, 14):
            _px(draw, x, y, b, s)
    for x in range(5, 11):
        for y in range(4, 9):
            _px(draw, x, y, b, s)
    for x in range(6, 10):
        for y in range(8, 11):
            _px(draw, x, y, w, s)
    _px(draw, 6, 5, d, s); _px(draw, 9, 5, d, s)
    _px(draw, 7, 7, d, s); _px(draw, 8, 7, d, s)
    # Geweihe
    _px(draw, 4, 2, d, s); _px(draw, 3, 1, d, s); _px(draw, 2, 0, d, s)
    _px(draw, 11, 2, d, s); _px(draw, 12, 1, d, s); _px(draw, 13, 0, d, s)
    for x in range(4, 7):
        for y in range(13, 16):
            _px(draw, x, y, d, s)
    for x in range(9, 12):
        for y in range(13, 16):
            _px(draw, x, y, d, s)
    return img


def draw_wolf(seed: int) -> Image.Image:
    """Zeichnet einen Wolf (64x64)."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = 4
    b = '#666666'; d = '#333333'; w = '#cccccc'

    for x in range(3, 13):
        for y in range(7, 14):
            _px(draw, x, y, b, s)
    for x in range(4, 12):
        for y in range(4, 9):
            _px(draw, x, y, b, s)
    for x in range(6, 10):
        for y in range(8, 12):
            _px(draw, x, y, w, s)
    _px(draw, 3, 4, b, s); _px(draw, 3, 3, d, s); _px(draw, 4, 2, d, s)
    _px(draw, 12, 4, b, s); _px(draw, 12, 3, d, s); _px(draw, 11, 2, d, s)
    _px(draw, 6, 5, d, s); _px(draw, 9, 5, d, s)
    for x in range(3, 6):
        for y in range(13, 16):
            _px(draw, x, y, d, s)
    for x in range(10, 13):
        for y in range(13, 16):
            _px(draw, x, y, d, s)
    for x in range(13, 16):
        for y in range(9, 14):
            _px(draw, x, y, b, s)
    return img


def draw_rabbit(seed: int) -> Image.Image:
    """Zeichnet einen Hasen (64x64)."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = 4
    b = '#E8E0D0'; d = '#C0B8A8'; pk = '#F4C0D1'

    for x in range(5, 11):
        for y in range(8, 15):
            _px(draw, x, y, b, s)
    for x in range(5, 11):
        for y in range(4, 9):
            _px(draw, x, y, b, s)
    # Ohren
    _px(draw, 4, 2, b, s); _px(draw, 4, 1, b, s); _px(draw, 4, 0, b, s)
    _px(draw, 4, 1, pk, s)
    _px(draw, 11, 2, b, s); _px(draw, 11, 1, b, s); _px(draw, 11, 0, b, s)
    _px(draw, 11, 1, pk, s)
    _px(draw, 6, 6, d, s); _px(draw, 9, 6, d, s)
    _px(draw, 7, 8, pk, s); _px(draw, 8, 8, pk, s)
    for x in range(4, 7):
        for y in range(14, 16):
            _px(draw, x, y, d, s)
    for x in range(9, 12):
        for y in range(14, 16):
            _px(draw, x, y, d, s)
    _px(draw, 14, 10, b, s); _px(draw, 15, 9, b, s)
    return img


def draw_owl(seed: int) -> Image.Image:
    """Zeichnet eine Eule (64x64)."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = 4
    b = '#8B6914'; d = '#5A4010'; y2 = '#EF9F27'; w = '#F5F5E0'

    for x in range(4, 12):
        for y in range(5, 15):
            _px(draw, x, y, b, s)
    for x in range(5, 11):
        for y in range(2, 7):
            _px(draw, x, y, b, s)
    _px(draw, 3, 3, b, s); _px(draw, 12, 3, b, s)
    for x in range(5, 8):
        for y in range(4, 7):
            _px(draw, x, y, w, s)
    for x in range(8, 11):
        for y in range(4, 7):
            _px(draw, x, y, w, s)
    _px(draw, 6, 5, y2, s); _px(draw, 9, 5, y2, s)
    _px(draw, 7, 7, d, s); _px(draw, 8, 7, d, s)
    for x in range(5, 11):
        for y in range(10, 14):
            if (x + y) % 2 == 0:
                _px(draw, x, y, d, s)
    _px(draw, 4, 14, d, s); _px(draw, 5, 14, d, s)
    _px(draw, 10, 14, d, s); _px(draw, 11, 14, d, s)
    return img


def draw_tree(seed: int, tree_type: str = "oak") -> Image.Image:
    """Zeichnet einen Baum (64x64). Typen: oak, pine, autumn, willow."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = 4
    tc_options = ['#8B4513', '#6B3410', '#5A2800']
    tc = tc_options[int(_r(seed + 5) * len(tc_options))]

    if tree_type == "oak":
        leaf_palettes = [
            ['#1a4a1a', '#2d5a1b', '#4a8a22'],
            ['#1a5c1a', '#267326', '#33993a'],
            ['#3d6b00', '#4d8700', '#5fa300'],
        ]
        lc = leaf_palettes[int(_r(seed + 2) * len(leaf_palettes))]
        tw = int(_r(seed) * 2) + 2
        tx = (16 - tw) // 2
        for x in range(tx, tx + tw):
            for y in range(10, 16):
                _px(draw, x, y, tc, s)
        for x in range(2, 14):
            for y in range(6, 12):
                d = abs(x - 7.5) + abs(y - 8.5)
                if d < 6:
                    _px(draw, x, y, lc[2] if d < 2.5 else (lc[1] if d < 4 else lc[0]), s)
        for x in range(4, 12):
            for y in range(2, 8):
                d = abs(x - 7.5) + abs(y - 5)
                if d < 4.5:
                    _px(draw, x, y, lc[2] if d < 1.5 else (lc[1] if d < 3 else lc[0]), s)
        for x in range(6, 10):
            for y in range(0, 4):
                d = abs(x - 7.5) + abs(y - 2)
                if d < 3:
                    _px(draw, x, y, lc[1], s)

    elif tree_type == "pine":
        for x in range(7, 9):
            for y in range(5, 16):
                _px(draw, x, y, tc, s)
        cols = ['#264d00', '#3B6D11', '#639922']
        for r in range(6):
            hw = min(r + 1, 6)
            for x in range(8 - hw, 8 + hw + 1):
                if 0 <= x < 16:
                    _px(draw, x, r, cols[r % 3], s)
        for r in range(6, 11):
            hw = min(r - 4, 7)
            for x in range(8 - hw, 8 + hw + 1):
                if 0 <= x < 16:
                    _px(draw, x, r, cols[r % 2], s)

    elif tree_type == "autumn":
        for x in range(7, 9):
            for y in range(8, 16):
                _px(draw, x, y, tc, s)
        for r in range(9):
            hw = (r // 2) + 1
            lc = '#CC6600' if r % 2 == 0 else '#FF8C00'
            for x in range(8 - hw, 8 + hw + 1):
                if 0 <= x < 16:
                    _px(draw, x, r + 1, lc, s)

    elif tree_type == "willow":
        for x in range(6, 10):
            for y in range(8, 16):
                _px(draw, x, y, tc, s)
        lcs = ['#1a4a1a', '#2d5a1b', '#3B6D11']
        for x in range(1, 15):
            for y in range(0, 11):
                d = abs(x - 7.5) + abs(y - 5)
                if d < 7:
                    _px(draw, x, y, lcs[int(d / 3) % 3], s)
        # Hängende Zweige
        for i in range(5):
            bx = 3 + i * 2
            for by in range(9, 9 + int(_r(seed + i) * 4) + 2):
                if by < 16:
                    _px(draw, bx, by, '#2d5a1b', s)

    return img


def draw_building(seed: int, building_type: str = "huette") -> Image.Image:
    """Zeichnet ein Gebäude (64x64)."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = 4

    if building_type == "huette":
        w = '#C8A878'; r = '#8B2000'; dark = '#6B1800'; d = '#6B4226'
        wi = '#87CEEB'; wf = '#378ADD'
        for x in range(1, 15):
            for y in range(5, 9):
                _px(draw, x, y, r if x % 2 == 0 else dark, s)
        for x in range(2, 14):
            for y in range(9, 16):
                _px(draw, x, y, w, s)
        for x in range(6, 10):
            for y in range(11, 16):
                _px(draw, x, y, d, s)
        for x in range(3, 6):
            for y in range(11, 14):
                _px(draw, x, y, wi, s)
        for x in range(10, 13):
            for y in range(11, 14):
                _px(draw, x, y, wi, s)
        for pos in [(4, 11), (4, 13), (3, 12), (5, 12)]:
            _px(draw, pos[0], pos[1], wf, s)
        for pos in [(11, 11), (11, 13), (10, 12), (12, 12)]:
            _px(draw, pos[0], pos[1], wf, s)

    elif building_type == "rathaus":
        w = '#D4C8A8'; col = '#B0A090'; r = '#5A4A3A'; d = '#4A3020'; win = '#87CEEB'
        for x in range(1, 15):
            for y in range(9, 16):
                _px(draw, x, y, w, s)
        for x in range(5, 11):
            for y in range(6, 10):
                _px(draw, x, y, w, s)
        for x in range(4, 12):
            for y in range(4, 7):
                _px(draw, x, y, r, s)
        for x in range(5, 11):
            for y in range(2, 5):
                _px(draw, x, y, r, s)
        for x in range(6, 10):
            for y in range(0, 3):
                _px(draw, x, y, r, s)
        for x in range(7, 9):
            _px(draw, x, 0, r, s)
        for x in range(2, 4):
            for y in range(8, 15):
                _px(draw, x, y, col, s)
        for x in range(12, 14):
            for y in range(8, 15):
                _px(draw, x, y, col, s)
        for x in range(6, 10):
            for y in range(11, 16):
                _px(draw, x, y, d, s)
        for x in range(3, 6):
            for y in range(10, 13):
                _px(draw, x, y, win, s)
        for x in range(10, 13):
            for y in range(10, 13):
                _px(draw, x, y, win, s)

    elif building_type == "kirche":
        w = '#D0C8C0'; r = '#3A3A5A'; d = '#4A3020'
        cross = '#EF9F27'; win_s = '#534AB7'
        for x in range(2, 14):
            for y in range(8, 16):
                _px(draw, x, y, w, s)
        for x in range(4, 12):
            for y in range(4, 9):
                _px(draw, x, y, w, s)
        for x in range(5, 11):
            for y in range(1, 5):
                _px(draw, x, y, r, s)
        for x in range(6, 10):
            for y in range(0, 3):
                _px(draw, x, y, r, s)
        # Kreuz
        _px(draw, 7, 0, cross, s); _px(draw, 8, 0, cross, s)
        for x in range(6, 10):
            _px(draw, x, 1, cross, s)
        _px(draw, 7, 2, cross, s); _px(draw, 8, 2, cross, s)
        for x in range(2, 14):
            for y in range(6, 9):
                _px(draw, x, y, r, s)
        for x in range(6, 10):
            for y in range(11, 16):
                _px(draw, x, y, d, s)
        for x in range(3, 6):
            for y in range(9, 13):
                _px(draw, x, y, win_s, s)
        for x in range(10, 13):
            for y in range(9, 13):
                _px(draw, x, y, win_s, s)

    elif building_type == "schmiede":
        w = '#8B8078'; r = '#5A3020'; ch = '#D4530F'
        met = '#888888'; fire = '#EF9F27'
        for x in range(1, 14):
            for y in range(8, 16):
                _px(draw, x, y, w, s)
        for x in range(1, 14):
            for y in range(5, 9):
                _px(draw, x, y, r, s)
        for x in range(10, 13):
            for y in range(2, 6):
                _px(draw, x, y, met, s)
        _px(draw, 11, 0, '#555', s); _px(draw, 10, 1, '#555', s); _px(draw, 12, 1, '#555', s)
        for x in range(4, 9):
            for y in range(10, 14):
                _px(draw, x, y, ch, s)
        _px(draw, 5, 11, fire, s); _px(draw, 6, 10, fire, s); _px(draw, 7, 11, fire, s)
        for x in range(3, 5):
            for y in range(7, 9):
                _px(draw, x, y, '#87CEEB', s)

    elif building_type == "taverne":
        w = '#C8A060'; r = '#8B4513'; d = '#5A2A10'; win = '#EF9F27'
        for x in range(1, 15):
            for y in range(7, 16):
                _px(draw, x, y, w, s)
        for x in range(0, 16):
            for y in range(4, 8):
                _px(draw, x, y, r, s)
        for x in range(1, 15):
            for y in range(6, 8):
                _px(draw, x, y, d, s)
        for x in range(6, 10):
            for y in range(10, 16):
                _px(draw, x, y, d, s)
        for x in range(2, 5):
            for y in range(9, 13):
                _px(draw, x, y, win, s)
        for x in range(11, 14):
            for y in range(9, 13):
                _px(draw, x, y, win, s)
        for x in range(5, 11):
            for y in range(2, 5):
                _px(draw, x, y, r, s)
        for x in range(6, 10):
            for y in range(2, 5):
                _px(draw, x, y, '#C8A060', s)

    elif building_type == "turm":
        w = '#A09080'; bat = '#8B7060'; d = '#3A2A1A'; win = '#87CEEB'
        for x in range(4, 12):
            for y in range(3, 16):
                _px(draw, x, y, w, s)
        for x in range(3, 13):
            for y in range(1, 4):
                _px(draw, x, y, bat, s)
        for bx in [3, 5, 7, 9, 11, 12]:
            _px(draw, bx, 0, bat, s)
        for x in range(6, 10):
            for y in range(12, 16):
                _px(draw, x, y, d, s)
        for x in range(5, 8):
            for y in range(5, 7):
                _px(draw, x, y, win, s)
        for x in range(8, 11):
            for y in range(9, 11):
                _px(draw, x, y, win, s)

    elif building_type == "markt":
        w = '#D4C090'; r = '#D4530F'; d = '#8B4513'; aw = '#EF9F27'
        for x in range(0, 16):
            for y in range(7, 16):
                _px(draw, x, y, w, s)
        for x in range(0, 16):
            for y in range(4, 8):
                _px(draw, x, y, r, s)
        for x in range(0, 16):
            for y in range(7, 9):
                if x % 2 == 0:
                    _px(draw, x, y, aw, s)
        _px(draw, 7, 3, d, s); _px(draw, 8, 3, d, s)
        for x in range(6, 10):
            for y in range(10, 16):
                _px(draw, x, y, d, s)
        for x in range(1, 5):
            for y in range(9, 14):
                _px(draw, x, y, '#FFD700', s)
        for x in range(11, 15):
            for y in range(9, 14):
                _px(draw, x, y, '#E8E0A0', s)

    return img


def draw_flower(seed: int) -> Image.Image:
    """Zeichnet eine Blume (64x64)."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = 4
    colors = ['#D4537E', '#E24B4A', '#EF9F27', '#534AB7', '#1D9E75', '#FFD700']
    fc = colors[int(_r(seed + 1) * len(colors))]

    for x in range(6, 10):
        for y in range(12, 16):
            _px(draw, x, y, '#3B6D11', s)
    for x in range(5, 11):
        for y in range(7, 13):
            d = abs(x - 7.5) + abs(y - 9.5)
            if d < 4:
                _px(draw, x, y, fc, s)
    _px(draw, 7, 8, '#ffffff', s); _px(draw, 8, 8, '#ffffff', s)
    for x in range(3, 13):
        for y in range(10, 15):
            v = _r(x * 3 + y * 7 + seed)
            if v < 0.3:
                _px(draw, x, y, '#639922', s)
    return img


def draw_mushroom(seed: int) -> Image.Image:
    """Zeichnet einen Pilz (64x64)."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = 4
    caps = ['#CC3300', '#D4530F', '#8B2000', '#8B4513']
    cap = caps[int(_r(seed) * len(caps))]

    for x in range(6, 10):
        for y in range(10, 16):
            _px(draw, x, y, '#E8D8C0', s)
    for x in range(3, 13):
        for y in range(4, 11):
            d = abs(x - 7.5) + abs(y - 7)
            if d < 5.5:
                _px(draw, x, y, cap, s)
    for spot in [(6, 5), (9, 6), (7, 8), (5, 7)]:
        _px(draw, spot[0], spot[1], '#ffffff', s)
    return img


def draw_grass_patch(seed: int) -> Image.Image:
    """Zeichnet einen Grasfleck (64x64)."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s = 4
    gc = '#4a8a22'

    for i in range(8):
        gx = 3 + int(_r(seed + i) * 10)
        h = 3 + int(_r(seed + i + 1) * 4)
        for gh in range(h):
            _px(draw, gx, 15 - gh, gc, s)
    for x in range(2, 14):
        for y in range(13, 16):
            if _r(x + y * seed + 1) < 0.4:
                _px(draw, x, y, '#3B6D11', s)
    return img


def img_to_base64(img: Image.Image) -> str:
    """Konvertiert ein PIL-Image zu Base64-String für Streamlit."""
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()


def get_sprite(sprite_type: str, seed: int = 0, subtype: str = None) -> Image.Image:
    """Universelle Sprite-Funktion. Gibt ein 64x64 PIL-Image zurück."""
    if sprite_type == "person":
        return draw_person(seed)
    elif sprite_type == "npc":
        return draw_npc_portrait(seed, subtype or "default")
    elif sprite_type == "fox":
        return draw_fox(seed)
    elif sprite_type == "deer":
        return draw_deer(seed)
    elif sprite_type == "wolf":
        return draw_wolf(seed)
    elif sprite_type == "rabbit":
        return draw_rabbit(seed)
    elif sprite_type == "owl":
        return draw_owl(seed)
    elif sprite_type == "tree":
        return draw_tree(seed, subtype or "oak")
    elif sprite_type == "building":
        return draw_building(seed, subtype or "huette")
    elif sprite_type == "flower":
        return draw_flower(seed)
    elif sprite_type == "mushroom":
        return draw_mushroom(seed)
    elif sprite_type == "grass":
        return draw_grass_patch(seed)
    else:
        return draw_person(seed)
