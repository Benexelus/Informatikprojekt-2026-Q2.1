"""
Waldpfade — Karten-Renderer
Zeichnet die stilisierte RPG-Weltkarte mit Pixel-Art-Stil.
"""

from PIL import Image, ImageDraw, ImageFont
import math
import io


def _r(seed: float) -> float:
    x = math.sin(seed + 1.0) * 99999.0
    return x - math.floor(x)


def _noise(x: float, y: float, s: float = 0.02) -> float:
    return (math.sin(x * s + 1.3) * math.cos(y * s * 0.8 + 0.7) +
            math.sin(x * s * 2.5 + y * s * 1.1) * 0.5 +
            math.cos(x * s * 0.7 - y * s * 0.9) * 0.3)


ORTE_KARTE = [
    {"id": "lager",       "x": 320, "y": 180, "icon": "⛺", "label": "Dein Lager",      "farbe": (239,159,39),  "bg": (42,26,0)},
    {"id": "lichtung",    "x": 220, "y": 130, "icon": "🌸", "label": "Lichtung",         "farbe": (192,221,151), "bg": (26,58,0)},
    {"id": "tiefer_wald", "x": 130, "y": 190, "icon": "🌲", "label": "Tiefer Wald",      "farbe": (45,90,27),    "bg": (10,26,10)},
    {"id": "fluss",       "x": 420, "y": 130, "icon": "💧", "label": "Fluss",            "farbe": (55,138,221),  "bg": (4,44,83)},
    {"id": "waldrand",    "x": 500, "y": 190, "icon": "🏘", "label": "Waldrand",         "farbe": (239,159,39),  "bg": (42,26,0)},
    {"id": "stadtrand",   "x": 590, "y": 90,  "icon": "🏙", "label": "Stadt",            "farbe": (170,170,170), "bg": (40,40,40)},
    {"id": "ruine",       "x": 310, "y": 260, "icon": "🏚", "label": "Ruine",            "farbe": (175,169,236), "bg": (20,20,50)},
    {"id": "hoehle",      "x": 100, "y": 280, "icon": "🕳", "label": "Höhle",            "farbe": (136,135,128), "bg": (20,20,20)},
    {"id": "alter_baum",  "x": 200, "y": 90,  "icon": "🌳", "label": "Alter Baum",       "farbe": (97,196,89),   "bg": (10,40,10)},
    {"id": "dunkelwald",  "x": 70,  "y": 150, "icon": "🌑", "label": "Dunkelwald",       "farbe": (80,70,100),   "bg": (10,5,15)},
]

PFADE = [
    ("lager", "lichtung"),
    ("lager", "waldrand"),
    ("lager", "fluss"),
    ("lager", "ruine"),
    ("lichtung", "alter_baum"),
    ("lichtung", "tiefer_wald"),
    ("waldrand", "stadtrand"),
    ("tiefer_wald", "dunkelwald"),
    ("tiefer_wald", "alter_baum"),
    ("ruine", "hoehle"),
]


def karte_zeichnen(w: int = 680, h: int = 320,
                   aktueller_ort: str = "lager",
                   erkundete_orte: list = None,
                   welt_seed: int = 42) -> Image.Image:
    """Zeichnet die komplette RPG-Weltkarte."""
    if erkundete_orte is None:
        erkundete_orte = ["lager"]

    img = Image.new("RGB", (w, h), (8, 18, 8))
    draw = ImageDraw.Draw(img)

    # Hintergrund-Terrain (grob, Pixel-Art)
    step = 4
    for px in range(0, w, step):
        for py in range(0, h, step):
            n = _noise(px, py, 0.018) + _noise(px, py, 0.045) * 0.4
            if n > 0.5:
                c = (20, 60, 15)
            elif n > 0.25:
                c = (30, 80, 20)
            elif n > 0.05:
                c = (55, 110, 30)
            elif n > -0.15:
                c = (74, 138, 34)
            elif n > -0.35:
                c = (97, 160, 50)
            elif n > -0.55:
                c = (55, 100, 140)
            else:
                c = (30, 70, 120)
            draw.rectangle([px, py, px + step - 1, py + step - 1], fill=c)

    # Fluss zeichnen
    fluss_punkte = [(420, 0), (430, 40), (425, 80), (420, 130), (430, 170), (440, 210), (420, 260), (400, 310)]
    for i in range(len(fluss_punkte) - 1):
        x1, y1 = fluss_punkte[i]
        x2, y2 = fluss_punkte[i + 1]
        for t_step in range(20):
            t = t_step / 20
            rx = int(x1 + (x2 - x1) * t)
            ry = int(y1 + (y2 - y1) * t)
            draw.rectangle([rx - 3, ry - 2, rx + 3, ry + 2], fill=(30, 100, 180))
            draw.rectangle([rx - 2, ry - 1, rx + 2, ry + 1], fill=(55, 138, 221))

    # Pfade zeichnen
    ort_pos = {o["id"]: (o["x"], o["y"]) for o in ORTE_KARTE}
    for a, b in PFADE:
        if a in ort_pos and b in ort_pos:
            x1, y1 = ort_pos[a]
            x2, y2 = ort_pos[b]
            erkundet = a in erkundete_orte and b in erkundete_orte
            farbe = (120, 90, 40) if erkundet else (50, 40, 20)
            schritte = 30
            for i in range(schritte):
                t = i / schritte
                px2 = int(x1 + (x2 - x1) * t)
                py2 = int(y1 + (y2 - y1) * t)
                if i % 3 != 2:  # gestrichelt
                    draw.rectangle([px2 - 1, py2 - 1, px2 + 1, py2 + 1], fill=farbe)

    # Orts-Icons zeichnen
    for ort_data in ORTE_KARTE:
        oid = ort_data["id"]
        ox, oy = ort_data["x"], ort_data["y"]
        erkundet = oid in erkundete_orte
        ist_aktuell = oid == aktueller_ort

        bw, bh = 52, 28
        bx, by = ox - bw // 2, oy - bh

        # Schatten
        draw.rectangle([bx + 2, by + 2, bx + bw + 2, by + bh + 2],
                       fill=(0, 0, 0, 128) if erkundet else (0, 0, 0, 80))

        if erkundet:
            bg_c = ort_data["bg"]
            border_c = (239, 159, 39) if ist_aktuell else ort_data["farbe"]
        else:
            bg_c = (15, 15, 15)
            border_c = (50, 50, 50)

        draw.rectangle([bx, by, bx + bw, by + bh], fill=bg_c)
        bord_w = 2 if ist_aktuell else 1
        draw.rectangle([bx, by, bx + bw, by + bh], outline=border_c, width=bord_w)

        # Punkt
        pt_c = (239, 159, 39) if ist_aktuell else (ort_data["farbe"] if erkundet else (60, 60, 60))
        pt_r = 5 if ist_aktuell else 4
        draw.ellipse([ox - pt_r, oy - pt_r, ox + pt_r, oy + pt_r], fill=pt_c)
        draw.ellipse([ox - 2, oy - 2, ox + 2, oy + 2], fill=(0, 0, 0))

        # Label
        if erkundet:
            label = ort_data["label"]
            char_w = 5
            text_x = bx + max(2, (bw - len(label) * char_w) // 2)
            text_y = by + 8
            # Pixel-Font simulieren
            for ci, ch in enumerate(label[:9]):
                lx = bx + 3 + ci * 5
                if lx < bx + bw - 4:
                    draw.rectangle([lx, text_y, lx + 3, text_y + 5],
                                   fill=ort_data["farbe"] if erkundet else (80, 80, 80))
        else:
            for i in range(3):
                draw.rectangle([bx + 10 + i * 12, by + 10, bx + 18 + i * 12, by + 13],
                               fill=(40, 40, 40))

        if ist_aktuell:
            # Pfeil nach unten
            draw.polygon([(ox, oy + pt_r + 6), (ox - 5, oy + pt_r + 1), (ox + 5, oy + pt_r + 1)],
                         fill=(239, 159, 39))

    # Legende
    legende_items = [
        ((55, 138, 221), "Wasser"),
        ((55, 110, 30), "Wald"),
        ((239, 159, 39), "Aktuell"),
        ((80, 80, 80), "Unentdeckt"),
    ]
    draw.rectangle([4, h - 56, 110, h - 4], fill=(5, 10, 5))
    draw.rectangle([4, h - 56, 110, h - 4], outline=(40, 80, 20), width=1)

    # "LEGENDE" Text (pixel-art Stil)
    ly_start = h - 50
    for i, (col, text) in enumerate(legende_items):
        ly = ly_start + i * 12
        draw.rectangle([10, ly, 16, ly + 6], fill=col)
        # Text simulieren
        for ci, _ in enumerate(text[:10]):
            tx = 20 + ci * 5
            if tx < 108:
                draw.rectangle([tx, ly + 1, tx + 3, ly + 5], fill=(160, 160, 140))

    return img


def karte_zu_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
