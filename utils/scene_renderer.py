"""
Waldpfade — Szenen-Renderer
Zeichnet die Hauptspielszene im Pokémon-ähnlichen Pixel-Art-Stil.
"""

from PIL import Image, ImageDraw
import math
import io
import random


def _r(seed: float) -> float:
    x = math.sin(seed + 1.0) * 99999.0
    return x - math.floor(x)


def _px(draw: ImageDraw.Draw, x: int, y: int, c: tuple, s: int = 4):
    draw.rectangle([x * s, y * s, (x + 1) * s - 1, (y + 1) * s - 1], fill=c)


def _hex2rgb(h: str) -> tuple:
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


# Hintergrund-Farben je Ort
ORT_HINTERGRUENDE = {
    "lager": {
        "himmel_oben": (10, 15, 40),
        "himmel_unten": (20, 40, 80),
        "boden": (20, 35, 10),
        "boden_dunkel": (10, 20, 5),
        "stimmung": "nacht"
    },
    "lichtung": {
        "himmel_oben": (100, 160, 255),
        "himmel_unten": (180, 220, 255),
        "boden": (60, 130, 30),
        "boden_dunkel": (40, 100, 20),
        "stimmung": "tag"
    },
    "tiefer_wald": {
        "himmel_oben": (5, 15, 5),
        "himmel_unten": (15, 40, 10),
        "boden": (15, 40, 10),
        "boden_dunkel": (5, 20, 5),
        "stimmung": "dunkel"
    },
    "fluss": {
        "himmel_oben": (80, 140, 220),
        "himmel_unten": (140, 190, 240),
        "boden": (30, 100, 160),
        "boden_dunkel": (20, 70, 130),
        "stimmung": "tag"
    },
    "waldrand": {
        "himmel_oben": (90, 150, 240),
        "himmel_unten": (160, 210, 250),
        "boden": (80, 140, 40),
        "boden_dunkel": (60, 110, 30),
        "stimmung": "tag"
    },
    "stadtrand": {
        "himmel_oben": (100, 120, 160),
        "himmel_unten": (160, 180, 210),
        "boden": (100, 90, 70),
        "boden_dunkel": (80, 70, 55),
        "stimmung": "stadt"
    },
    "ruine": {
        "himmel_oben": (30, 25, 50),
        "himmel_unten": (60, 50, 80),
        "boden": (60, 55, 45),
        "boden_dunkel": (40, 35, 30),
        "stimmung": "dunkel"
    },
    "hoehle": {
        "himmel_oben": (5, 5, 10),
        "himmel_unten": (10, 10, 20),
        "boden": (30, 25, 20),
        "boden_dunkel": (15, 12, 10),
        "stimmung": "hoehle"
    },
    "alter_baum": {
        "himmel_oben": (20, 40, 60),
        "himmel_unten": (40, 80, 60),
        "boden": (25, 60, 20),
        "boden_dunkel": (15, 40, 10),
        "stimmung": "mystisch"
    },
    "dunkelwald": {
        "himmel_oben": (3, 3, 8),
        "himmel_unten": (8, 8, 15),
        "boden": (10, 15, 8),
        "boden_dunkel": (5, 8, 4),
        "stimmung": "nacht"
    },
}


def szene_zeichnen(w: int = 380, h: int = 200,
                   ort_id: str = "lager",
                   tageszeit: str = "Abends",
                   wetter: str = "Bewölkt",
                   spieler_seed: int = 7,
                   npc_seeds: list = None,
                   welt_seed: int = 42) -> Image.Image:
    """Zeichnet die komplette Spielszene."""

    bg = ORT_HINTERGRUENDE.get(ort_id, ORT_HINTERGRUENDE["lager"])
    img = Image.new("RGB", (w, h), bg["himmel_oben"])
    draw = ImageDraw.Draw(img)

    # Himmel Gradient
    horizont = int(h * 0.55)
    for py in range(horizont):
        t = py / horizont
        r = int(bg["himmel_oben"][0] + (bg["himmel_unten"][0] - bg["himmel_oben"][0]) * t)
        g2 = int(bg["himmel_oben"][1] + (bg["himmel_unten"][1] - bg["himmel_oben"][1]) * t)
        b = int(bg["himmel_oben"][2] + (bg["himmel_unten"][2] - bg["himmel_oben"][2]) * t)
        draw.line([(0, py), (w, py)], fill=(r, g2, b))

    # Sterne (nachts)
    if tageszeit in ["Nachts", "Früh morgens"] or bg["stimmung"] in ["nacht", "dunkel", "hoehle"]:
        for i in range(60):
            sx = int(_r(welt_seed + i * 17) * w)
            sy = int(_r(welt_seed + i * 11) * horizont * 0.8)
            hell = int(_r(welt_seed + i * 7) * 100 + 155)
            sz = 2 if _r(welt_seed + i * 3) > 0.8 else 1
            draw.rectangle([sx, sy, sx + sz, sy + sz], fill=(hell, hell, hell))

    # Mond oder Sonne
    if tageszeit in ["Nachts", "Früh morgens"]:
        mx, my = int(w * 0.82), int(h * 0.15)
        draw.ellipse([mx - 16, my - 16, mx + 16, my + 16], fill=(211, 209, 199))
        draw.ellipse([mx + 4, my - 13, mx + 18, my + 3], fill=bg["himmel_oben"])
    elif tageszeit in ["Morgens", "Mittags", "Nachmittags"]:
        sx2, sy2 = int(w * 0.8), int(h * 0.12)
        draw.ellipse([sx2 - 20, sy2 - 20, sx2 + 20, sy2 + 20], fill=(255, 230, 80))
        draw.ellipse([sx2 - 16, sy2 - 16, sx2 + 16, sy2 + 16], fill=(255, 240, 120))

    # Regen
    if wetter in ["Regnerisch", "Stürmisch"]:
        for i in range(80):
            rx = int(_r(i * 13 + welt_seed) * w)
            ry = int(_r(i * 7 + welt_seed) * h)
            draw.line([(rx, ry), (rx - 2, ry + 8)], fill=(100, 140, 200), width=1)

    # Nebel
    if wetter == "Neblig":
        nebel = Image.new("RGBA", (w, h), (200, 200, 200, 0))
        nd = ImageDraw.Draw(nebel)
        for i in range(5):
            ny = int(horizont * 0.4 + i * 20)
            nd.rectangle([0, ny, w, ny + 15], fill=(180, 190, 200, 60 + i * 10))
        img = Image.alpha_composite(img.convert("RGBA"), nebel).convert("RGB")
        draw = ImageDraw.Draw(img)

    # Boden
    for py in range(horizont, h):
        t = (py - horizont) / (h - horizont)
        r = int(bg["boden_dunkel"][0] + (bg["boden"][0] - bg["boden_dunkel"][0]) * t)
        g2 = int(bg["boden_dunkel"][1] + (bg["boden"][1] - bg["boden_dunkel"][1]) * t)
        b = int(bg["boden_dunkel"][2] + (bg["boden"][2] - bg["boden_dunkel"][2]) * t)
        draw.line([(0, py), (w, py)], fill=(r, g2, b))

    # Ort-spezifische Hintergrunddetails
    _ort_details(draw, img, ort_id, w, h, horizont, welt_seed, tageszeit)

    # Spieler zeichnen
    _spieler_pixel(draw, int(w * 0.42), h - 55, spieler_seed)

    # NPCs zeichnen
    if npc_seeds:
        npc_positionen = [
            (int(w * 0.62), h - 50),
            (int(w * 0.25), h - 48),
            (int(w * 0.75), h - 45),
        ]
        for i, (ns, typ) in enumerate(npc_seeds[:3]):
            if i < len(npc_positionen):
                nx, ny = npc_positionen[i]
                _npc_pixel(draw, nx, ny, ns, typ)

    return img


def _ort_details(draw: ImageDraw.Draw, img: Image.Image, ort_id: str,
                 w: int, h: int, horizont: int, seed: int, tageszeit: str):
    """Zeichnet ort-spezifische Details."""

    if ort_id in ["lager", "lichtung", "tiefer_wald", "alter_baum", "dunkelwald", "waldrand"]:
        # Bäume im Hintergrund
        for i in range(8):
            tx = int(20 + i * (w / 7.5) + math.sin(i * 1.9) * 12)
            ty = int(horizont * 0.15 + math.sin(i * 1.2) * 20)
            th = int(60 + math.sin(i * 0.9) * 20)
            dunkel = ort_id in ["tiefer_wald", "dunkelwald"]
            farben = [
                (8, 30, 8) if dunkel else (15, 50, 15),
                (12, 45, 12) if dunkel else (25, 70, 15),
                (10, 35, 10) if dunkel else (29, 158, 117),
            ]
            draw.polygon([(tx, ty), (tx - 18, ty + int(th * 0.6)), (tx + 18, ty + int(th * 0.6))],
                         fill=farben[i % 3])
            draw.polygon([(tx, ty - 12), (tx - 13, ty + int(th * 0.38)), (tx + 13, ty + int(th * 0.38))],
                         fill=farben[(i + 1) % 3])
            draw.rectangle([tx - 3, ty + int(th * 0.6), tx + 3, horizont + int((h - horizont) * 0.3)],
                           fill=(70, 40, 15))

    if ort_id == "lager":
        # Lagerfeuer
        lfx, lfy = int(w * 0.38), h - 28
        draw.ellipse([lfx - 15, lfy - 5, lfx + 15, lfy + 5], fill=(80, 40, 10))
        for i in range(3):
            draw.polygon([(lfx - 5 + i * 4, lfy - 5),
                          (lfx - 8 + i * 4, lfy - 18 - i * 4),
                          (lfx + i * 2, lfy - 15 - i * 3)],
                         fill=[(239, 100, 20), (255, 160, 30), (255, 220, 80)][i])

    elif ort_id == "stadtrand":
        # Gebäude-Silhouetten
        for i in range(4):
            bx = int(w * 0.5 + i * 50)
            bh2 = int(40 + math.sin(i * 1.3) * 20)
            draw.rectangle([bx, horizont - bh2, bx + 35, horizont], fill=(40, 40, 50))
            for wy in range(horizont - bh2 + 5, horizont, 12):
                for wx in range(bx + 3, bx + 32, 8):
                    lit = _r(bx + wy + wx) > 0.5
                    draw.rectangle([wx, wy, wx + 4, wy + 6],
                                   fill=(200, 180, 80) if lit else (30, 30, 40))

    elif ort_id == "fluss":
        # Wasser
        for wy in range(horizont, h, 4):
            alpha = min(255, int((wy - horizont) / (h - horizont) * 200 + 55))
            wc = (20, 80, 160)
            draw.line([(0, wy), (w, wy)], fill=wc)
        # Wellen
        for i in range(5):
            wx2 = int(_r(seed + i * 3) * w)
            wy2 = horizont + int(_r(seed + i * 7) * (h - horizont) * 0.5)
            draw.arc([wx2 - 15, wy2 - 5, wx2 + 15, wy2 + 5], 200, 340, fill=(100, 180, 240), width=2)

    elif ort_id == "hoehle":
        # Stalaktiten
        for i in range(6):
            sx2 = int(30 + i * (w / 5.5))
            sh = int(20 + _r(seed + i * 3) * 40)
            draw.polygon([(sx2, 0), (sx2 - 8, sh), (sx2 + 8, sh)], fill=(50, 45, 40))

    elif ort_id == "ruine":
        # Ruinenmauern
        for i in range(3):
            rx = int(50 + i * 120)
            rh2 = int(30 + _r(seed + i) * 40)
            draw.rectangle([rx, horizont - rh2, rx + 25, horizont], fill=(80, 75, 65))
            # Kaputtmachen
            for j in range(4):
                mx = rx + int(_r(seed + i * j) * 20)
                my = horizont - rh2 + int(_r(seed + j * 3) * rh2)
                draw.rectangle([mx, my, mx + 6, my + 8], fill=(60, 55, 50))

    elif ort_id == "alter_baum":
        # Riesiger Baum in der Mitte
        tx = w // 2
        # Stamm
        draw.rectangle([tx - 20, int(h * 0.1), tx + 20, h], fill=(70, 40, 15))
        draw.rectangle([tx - 15, int(h * 0.08), tx + 15, int(h * 0.4)], fill=(90, 50, 20))
        # Krone
        for layer in range(4):
            ly2 = int(h * 0.02 + layer * 25)
            lw = int(60 + layer * 30)
            draw.ellipse([tx - lw, ly2, tx + lw, ly2 + 60], fill=(15, 50, 15))
            draw.ellipse([tx - lw + 10, ly2 + 5, tx + lw - 10, ly2 + 50], fill=(25, 70, 20))
        # Glühende Augen
        draw.ellipse([tx - 12, int(h * 0.35), tx - 4, int(h * 0.38)], fill=(180, 140, 20))
        draw.ellipse([tx + 4, int(h * 0.35), tx + 12, int(h * 0.38)], fill=(180, 140, 20))


def _spieler_pixel(draw: ImageDraw.Draw, cx: int, cy: int, seed: int):
    """Zeichnet den Spieler in der Szene (Pixel-Art, Pokémon-Stil)."""
    s = 7  # Pixel-Größe

    skins = [(245, 196, 179), (212, 149, 106), (160, 82, 45)]
    hairs = [(26, 10, 0), (139, 69, 19), (255, 215, 0), (50, 50, 50)]
    shirts = [(24, 95, 165), (59, 109, 17), (153, 60, 29), (83, 74, 183)]

    skin = skins[int(_r(seed) * len(skins))]
    hair = hairs[int(_r(seed + 1) * len(hairs))]
    shirt = shirts[int(_r(seed + 2) * len(shirts))]
    pants = (26, 42, 58)
    shoe = (26, 10, 0)

    def p(x, y, c):
        draw.rectangle([cx + x * s, cy + y * s, cx + (x + 1) * s - 1, cy + (y + 1) * s - 1], fill=c)

    # Haare
    for x in range(-1, 3): p(x, -4, hair)
    # Gesicht
    for x in range(-1, 3):
        for y in range(-3, -1): p(x, y, skin)
    p(-1, -2, (17, 10, 0)); p(2, -2, (17, 10, 0))  # Augen
    p(0, -1, (192, 96, 80)); p(1, -1, (192, 96, 80))  # Mund
    # Körper
    for x in range(-1, 3):
        for y in range(-1, 2): p(x, y, shirt)
    p(-2, 0, skin); p(3, 0, skin)  # Arme
    # Beine
    for x in [-1, 0]: 
        for y in range(2, 4): p(x, y, pants)
    for x in [1, 2]:
        for y in range(2, 4): p(x, y, pants)
    p(-1, 3, shoe); p(0, 3, shoe); p(1, 3, shoe); p(2, 3, shoe)

    # Name-Tag
    draw.rectangle([cx - 25, cy - 42, cx + 38, cy - 32], fill=(0, 0, 0))
    draw.rectangle([cx - 25, cy - 42, cx + 38, cy - 32], outline=(59, 109, 17), width=1)


def _npc_pixel(draw: ImageDraw.Draw, cx: int, cy: int, seed: int, npc_typ: str):
    """Zeichnet einen NPC in der Szene."""
    s = 6

    shirt_map = {
        "krauterfrau": (99, 153, 34),
        "haendler": (133, 78, 11),
        "waldgeist": (83, 74, 183),
        "wilderer": (44, 44, 42),
        "kind": (232, 160, 160),
        "forscher": (24, 95, 165),
        "ranger": (59, 109, 17),
    }

    skins = [(245, 196, 179), (212, 149, 106), (160, 82, 45)]
    skin = skins[int(_r(seed) * len(skins))]
    shirt = shirt_map.get(npc_typ, (99, 153, 34))

    def p(x, y, c):
        draw.rectangle([cx + x * s, cy + y * s, cx + (x + 1) * s - 1, cy + (y + 1) * s - 1], fill=c)

    hair = (26, 10, 0)
    for x in range(-1, 2): p(x, -4, hair)
    for x in range(-1, 2):
        for y in range(-3, -1): p(x, y, skin)
    p(-1, -2, (17, 10, 0)); p(1, -2, (17, 10, 0))
    for x in range(-1, 2):
        for y in range(-1, 2): p(x, y, shirt)
    p(-2, 0, skin); p(2, 0, skin)
    for y in range(2, 4):
        p(-1, y, (26, 42, 58)); p(0, y, (26, 42, 58))
    p(-1, 3, (26, 10, 0)); p(0, 3, (26, 10, 0))


def dialog_szene_zeichnen(npc_seed: int, npc_typ: str,
                           spieler_seed: int,
                           w: int = 680, h: int = 160) -> Image.Image:
    """
    Zeichnet die Dialog-Szene im Pokémon-Stil:
    - NPC groß in der Mitte/rechts
    - Spieler klein links
    """
    img = Image.new("RGB", (w, h), (5, 8, 5))
    draw = ImageDraw.Draw(img)

    # Hintergrund
    for py in range(h):
        t = py / h
        r = int(5 + t * 15)
        g2 = int(8 + t * 30)
        b = int(5 + t * 10)
        draw.line([(0, py), (w, py)], fill=(r, g2, b))

    # Bäume im Hintergrund (klein)
    for i in range(6):
        tx = int(60 + i * 110)
        draw.polygon([(tx, 10), (tx - 20, 70), (tx + 20, 70)], fill=(10, 35, 10))
        draw.polygon([(tx, 0), (tx - 13, 45), (tx + 13, 45)], fill=(15, 50, 12))

    # Boden
    draw.rectangle([0, int(h * 0.65), w, h], fill=(15, 35, 10))
    for px in range(0, w, 6):
        if _r(px * 0.7) > 0.5:
            draw.rectangle([px, int(h * 0.65), px + 3, int(h * 0.65) + 4], fill=(25, 55, 15))

    # NPC groß in Mitte
    npc_w, npc_h = 100, 130
    from utils.sprites import draw_npc_portrait
    npc_img = draw_npc_portrait(npc_seed, npc_typ, size=npc_h)
    npc_img_resized = npc_img.resize((npc_w, npc_h), Image.NEAREST)

    npc_x = w // 2 - npc_w // 2
    npc_y = h - npc_h - 5

    # Schatten unter NPC
    draw.ellipse([npc_x + 5, h - 12, npc_x + npc_w - 5, h - 4], fill=(5, 20, 5))

    if npc_img_resized.mode == "RGBA":
        img.paste(npc_img_resized, (npc_x, npc_y), npc_img_resized)
    else:
        img.paste(npc_img_resized, (npc_x, npc_y))

    # Spieler klein links
    spieler_h = 60
    from utils.sprites import draw_npc_portrait
    sp_img = draw_npc_portrait(spieler_seed, "player", size=spieler_h)
    sp_x = int(w * 0.08)
    sp_y = h - spieler_h - 5
    draw.ellipse([sp_x + 5, h - 10, sp_x + spieler_h - 5, h - 3], fill=(5, 20, 5))
    if sp_img.mode == "RGBA":
        img.paste(sp_img, (sp_x, sp_y), sp_img)
    else:
        img.paste(sp_img, (sp_x, sp_y))

    return img


def szene_zu_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
