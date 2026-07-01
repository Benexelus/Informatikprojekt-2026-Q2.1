"""
Waldpfade — Haupt-Streamlit-App
KI-gestütztes RPG im Pixel-Art-Stil (Pokémon-ähnlich)
"""

import streamlit as st
import os
import io
import random
from PIL import Image
from dotenv import load_dotenv

# Eigene Module
from utils.game_state import (
    neuer_spieler, neue_welt, neuer_spielstand,
    speichern, laden, speichern_vorhanden,
    welt, spieler, ort, tageszeit, jahreszeit,
    tick_zeit, log_eintrag, inventar_hinzufuegen,
    inventar_entfernen, kann_craften, crafting_durchfuehren,
    npc_beziehung_aendern, beziehungs_sterne, reisen_zu,
    ki_kontext_aufbauen, ORTS_DEFINITIONEN, CRAFTING_REZEPTE,
    NPC_TEMPLATES
)
from utils.sprites import get_sprite, img_to_base64
from utils.ki import ki_verfuegbar, aktion_ausfuehren, npc_dialog, _aenderungen_anwenden
from utils.map_renderer import karte_zeichnen, karte_zu_bytes
from utils.scene_renderer import szene_zeichnen, szene_zu_bytes, dialog_szene_zeichnen

# ── Konfiguration ────────────────────────────────────────────────────────────

load_dotenv()

st.set_page_config(
    page_title="Waldpfade RPG",
    page_icon="🌲",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── CSS ─────────────────────────────────────────────────────────────────────

st.markdown("""
<style>
/* Grundlayout */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #0d0d16 !important;
    color: #C0DD97;
    font-family: 'Courier New', monospace;
}
[data-testid="stHeader"] { background: transparent !important; }
.block-container { padding: 0.5rem 1rem 1rem 1rem !important; max-width: 1200px; }

/* Buttons */
.stButton > button {
    background: #0d1a0d !important;
    color: #97C459 !important;
    border: 1px solid #3B6D11 !important;
    border-radius: 3px !important;
    font-family: 'Courier New', monospace !important;
    font-size: 11px !important;
    padding: 4px 10px !important;
    transition: all 0.1s;
}
.stButton > button:hover {
    background: #1a3a00 !important;
    border-color: #97C459 !important;
    color: #C0DD97 !important;
}
.stButton > button:active {
    background: #3B6D11 !important;
}

/* Inputs */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
    background: #050510 !important;
    color: #C0DD97 !important;
    border: 1px solid #3B6D11 !important;
    border-radius: 3px !important;
    font-family: 'Courier New', monospace !important;
    font-size: 12px !important;
}

/* Panels */
.game-panel {
    background: #0f1a0f;
    border: 1px solid #1a3a1a;
    border-radius: 4px;
    padding: 8px;
    margin-bottom: 6px;
}
.panel-title {
    color: #97C459;
    font-size: 9px;
    font-weight: bold;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    border-bottom: 1px solid #1a3a1a;
    padding-bottom: 3px;
    margin-bottom: 6px;
}

/* Stat-Bars */
.stat-row {
    display: flex;
    justify-content: space-between;
    font-size: 9px;
    color: #888;
    margin-bottom: 1px;
}
.stat-bar-bg {
    background: #050510;
    border: 1px solid #1a1a2a;
    border-radius: 2px;
    height: 5px;
    margin-bottom: 5px;
}
.stat-bar-fill {
    height: 3px;
    border-radius: 1px;
    margin-top: 1px;
}

/* Log-Box */
.log-box {
    background: #050510;
    border: 1px solid #1a1a2a;
    border-radius: 3px;
    padding: 8px;
    min-height: 120px;
    max-height: 200px;
    overflow-y: auto;
    font-size: 11px;
    line-height: 1.7;
}
.log-system  { color: #444; font-style: italic; }
.log-ki      { color: #5DCAA5; }
.log-spieler { color: #C0DD97; }
.log-warn    { color: #EF9F27; }
.log-item    { color: #97C459; }
.log-reise   { color: #AFA9EC; }

/* NPC Karte */
.npc-card {
    background: #0d1a0d;
    border: 1px solid #1a3a1a;
    border-radius: 3px;
    padding: 5px;
    margin-bottom: 4px;
    cursor: pointer;
}
.npc-card:hover { border-color: #3B6D11; }

/* Dialog */
.dialog-box {
    background: #0d0d16;
    border: 2px solid #3B6D11;
    border-radius: 4px;
    padding: 10px 14px;
}
.dialog-name { color: #97C459; font-size: 12px; font-weight: bold; margin-bottom: 6px; }
.dialog-text { color: #C0DD97; font-size: 12px; line-height: 1.7; }

/* Warnung */
.warnung-box {
    background: #2a1500;
    border: 2px solid #EF9F27;
    border-radius: 4px;
    padding: 8px 12px;
    color: #EF9F27;
    font-size: 11px;
    margin: 6px 0;
}

/* Inventar Grid */
.inv-slot {
    background: #050510;
    border: 1px solid #1a1a2a;
    border-radius: 3px;
    padding: 4px;
    text-align: center;
    min-height: 50px;
    font-size: 10px;
}
.inv-slot-filled { border-color: #1a3a1a; }

/* Top-Bar */
.top-bar {
    background: #090912;
    border: 1px solid #1a1a2a;
    border-radius: 4px;
    padding: 5px 10px;
    display: flex;
    align-items: center;
    margin-bottom: 6px;
}

/* Badges */
.badge {
    background: #0d1a0d;
    border: 1px solid #3B6D11;
    border-radius: 2px;
    color: #97C459;
    font-size: 9px;
    padding: 2px 6px;
    margin-left: 6px;
    font-family: 'Courier New', monospace;
}
.badge-warn { border-color: #BA7517; color: #EF9F27; background: #1a0d00; }
.badge-danger { border-color: #8B2000; color: #F0997B; background: #1a0500; }

/* Tabs */
div[data-testid="stTabs"] > div > div > div > button {
    background: #0d0d16 !important;
    color: #888 !important;
    border: 1px solid #1a1a2a !important;
    border-radius: 3px 3px 0 0 !important;
    font-family: 'Courier New', monospace !important;
    font-size: 10px !important;
}
div[data-testid="stTabs"] > div > div > div > button[aria-selected="true"] {
    background: #1a3a00 !important;
    color: #97C459 !important;
    border-color: #3B6D11 !important;
}

/* Selectbox Labels */
label { color: #97C459 !important; font-size: 10px !important; font-family: 'Courier New', monospace !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #050510; }
::-webkit-scrollbar-thumb { background: #1a3a1a; border-radius: 2px; }
</style>
""", unsafe_allow_html=True)


# ── Session State initialisieren ─────────────────────────────────────────────

def init_session():
    if "gs" not in st.session_state:
        st.session_state.gs = None
    if "screen" not in st.session_state:
        st.session_state.screen = "start"        # start | char_create | game | map | dialog | inv | settings | world_create
    if "log_anzeige" not in st.session_state:
        st.session_state.log_anzeige = []
    if "aktiver_npc" not in st.session_state:
        st.session_state.aktiver_npc = None
    if "dialog_history" not in st.session_state:
        st.session_state.dialog_history = {}
    if "inv_tab" not in st.session_state:
        st.session_state.inv_tab = "items"
    if "warnung_pending" not in st.session_state:
        st.session_state.warnung_pending = None
    if "aktion_pending" not in st.session_state:
        st.session_state.aktion_pending = None
    if "sprite_cache" not in st.session_state:
        st.session_state.sprite_cache = {}
    if "char_seed" not in st.session_state:
        st.session_state.char_seed = random.randint(0, 9999)


def get_api_key() -> str:
    """Holt den API-Key aus Streamlit Secrets oder .env."""
    try:
        return st.secrets.get("ANTHROPIC_API_KEY", "")
    except:
        return os.getenv("ANTHROPIC_API_KEY", "")


def log_hinzufuegen(text: str, typ: str = "ki"):
    st.session_state.log_anzeige.append({"text": text, "typ": typ})
    if len(st.session_state.log_anzeige) > 50:
        st.session_state.log_anzeige = st.session_state.log_anzeige[-50:]


def sprite_holen(typ: str, seed: int, subtyp: str = None) -> Image.Image:
    key = f"{typ}_{seed}_{subtyp}"
    if key not in st.session_state.sprite_cache:
        st.session_state.sprite_cache[key] = get_sprite(typ, seed, subtyp)
    return st.session_state.sprite_cache[key]


# ── Bildhelfer ───────────────────────────────────────────────────────────────

def pil_zu_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# ── SCREEN: Startbildschirm ──────────────────────────────────────────────────

def screen_start():
    st.markdown("""
    <div style='text-align:center; padding: 2rem 0 1rem 0;'>
        <div style='font-size:48px'>🌲</div>
        <div style='font-size:28px; font-weight:bold; color:#97C459; letter-spacing:0.1em; font-family:monospace'>
            WALDPFADE
        </div>
        <div style='font-size:12px; color:#555; font-family:monospace; margin-top:4px'>
            Ein KI-gestütztes RPG · Pixel Art · Open World
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1, 1])

    with col2:
        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

        if st.button("⚔  Neues Spiel starten", use_container_width=True):
            st.session_state.screen = "char_create"
            st.rerun()

        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

        if speichern_vorhanden(0):
            if st.button("📂  Spiel laden", use_container_width=True):
                gs = laden(0)
                if gs:
                    st.session_state.gs = gs
                    st.session_state.screen = "game"
                    log_hinzufuegen("Spielstand geladen. Willkommen zurück!", "system")
                    st.rerun()

        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

        if st.button("⚙  Einstellungen", use_container_width=True):
            st.session_state.screen = "settings"
            st.rerun()

        st.markdown("""
        <div style='margin-top:30px; text-align:center; font-size:10px; color:#333; font-family:monospace'>
            Entwickelt als Schulprojekt · Python + Streamlit + Claude API
        </div>
        """, unsafe_allow_html=True)


# ── SCREEN: Charaktererstellung ───────────────────────────────────────────────

def screen_char_create():
    st.markdown("<div style='font-size:16px; font-weight:bold; color:#97C459; font-family:monospace; margin-bottom:12px'>⚔ CHARAKTERERSTELLUNG</div>", unsafe_allow_html=True)

    col_sprite, col_form = st.columns([1, 2])

    with col_sprite:
        st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>Vorschau</div>", unsafe_allow_html=True)

        sprite = sprite_holen("person", st.session_state.char_seed)
        sprite_gross = sprite.resize((128, 128), Image.NEAREST)
        st.image(sprite_gross, use_container_width=False)

        if st.button("🎲 Neu würfeln", use_container_width=True):
            st.session_state.char_seed = random.randint(0, 9999)
            key = f"person_{st.session_state.char_seed}_None"
            if key in st.session_state.sprite_cache:
                del st.session_state.sprite_cache[key]
            st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

    with col_form:
        st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>Wer bist du?</div>", unsafe_allow_html=True)

        name = st.text_input("Name", value="Elias", max_chars=20)

        klasse = st.selectbox("Klasse", [
            "Waldläufer", "Heiler", "Forscher", "Händler", "Krieger"
        ])

        klassen_info = {
            "Waldläufer":  "Stark im Wald · +HP · Startet mit Messer & Holz",
            "Heiler":      "Kräuterexpert · Startet mit Heilmitteln & Wasser",
            "Forscher":    "Wissensdurstig · Startet mit Buch & Proviant",
            "Händler":     "Redegewandt · Startet mit Gold & Handelswaren",
            "Krieger":     "Kampferprobt · Höchste HP · Startet mit Waffe & Schild",
        }
        st.markdown(f"<div style='font-size:9px; color:#555; font-family:monospace; margin-bottom:8px'>{klassen_info[klasse]}</div>", unsafe_allow_html=True)

        persoenlichkeit = st.selectbox("Persönlichkeit (beeinflusst KI-Dialoge)", [
            "Neugierig & abenteuerlustig",
            "Ruhig & besonnen",
            "Mutig & direkt",
            "Humorvoll & locker",
            "Misstrauisch & vorsichtig",
        ])

        hintergrund = st.text_area(
            "Hintergrundgeschichte (optional)",
            placeholder="Warum bist du im Wald? Was ist deine Vergangenheit?",
            max_chars=200,
            height=70
        )

        ziel = st.text_input(
            "Persönliches Ziel",
            value="Das Geheimnis des alten Waldes lüften",
            max_chars=100
        )

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
    st.markdown("<div class='panel-title'>Startwelt wählen</div>", unsafe_allow_html=True)

    welt_col1, welt_col2, welt_col3 = st.columns(3)

    welt_wahl_map = {
        "welt_a": False,
        "welt_b": False,
        "welt_c": False,
    }

    with welt_col1:
        st.markdown("""
        <div style='background:#0d1a0d; border:1px solid #3B6D11; border-radius:3px; padding:8px; text-align:center;'>
            <div style='font-size:20px'>🌲</div>
            <div style='color:#97C459; font-size:10px; font-weight:bold'>Grüner Wald</div>
            <div style='color:#555; font-size:9px'>Klassisch · Anfängerfreundlich</div>
        </div>
        """, unsafe_allow_html=True)
        welt_a = st.checkbox("Wählen", key="welt_a_cb", value=True)

    with welt_col2:
        st.markdown("""
        <div style='background:#0d0d1a; border:1px solid #534AB7; border-radius:3px; padding:8px; text-align:center;'>
            <div style='font-size:20px'>🌫</div>
            <div style='color:#AFA9EC; font-size:10px; font-weight:bold'>Nebelstadt</div>
            <div style='color:#555; font-size:9px'>Mysteriös · Fortgeschritten</div>
        </div>
        """, unsafe_allow_html=True)
        welt_b = st.checkbox("Wählen", key="welt_b_cb")

    with welt_col3:
        st.markdown("""
        <div style='background:#1a0d00; border:1px solid #BA7517; border-radius:3px; padding:8px; text-align:center;'>
            <div style='font-size:20px'>✨</div>
            <div style='color:#EF9F27; font-size:10px; font-weight:bold'>Zufallswelt</div>
            <div style='color:#555; font-size:9px'>KI-generiert · Jedes Mal anders</div>
        </div>
        """, unsafe_allow_html=True)
        welt_c = st.checkbox("Wählen", key="welt_c_cb")

    st.markdown("</div>", unsafe_allow_html=True)

    col_btn1, col_btn2 = st.columns([1, 3])
    with col_btn1:
        if st.button("← Zurück", use_container_width=True):
            st.session_state.screen = "start"
            st.rerun()
    with col_btn2:
        if st.button("🌲  Abenteuer beginnen!", use_container_width=True):
            if not name.strip():
                st.error("Bitte gib einen Namen ein.")
                return

            # Welten aufbauen
            welten = []
            if welt_a or (not welt_b and not welt_c):
                welten.append(neue_welt("Grüner Wald", "wald", seed=12345))
            if welt_b:
                welten.append(neue_welt("Nebelstadt", "nebel", seed=54321))
            if welt_c:
                welten.append(neue_welt("Zufallswelt", "zufall", seed=random.randint(0, 99999)))
            if not welten:
                welten.append(neue_welt("Grüner Wald", "wald", seed=12345))

            sp = neuer_spieler(
                name=name.strip(),
                klasse=klasse,
                persoenlichkeit=persoenlichkeit,
                hintergrund=hintergrund or "Ein einfacher Mensch, der das Leben im Wald gewählt hat.",
                ziel=ziel,
                seed=st.session_state.char_seed
            )

            gs = neuer_spielstand(sp, welten)
            gs["einstellungen"]["ki_api_key"] = get_api_key()
            gs["einstellungen"]["ki_aktiv"] = ki_verfuegbar(get_api_key())

            st.session_state.gs = gs
            st.session_state.screen = "game"

            log_hinzufuegen(f"Willkommen in Waldpfade, {name}! Dein Abenteuer beginnt.", "system")
            log_hinzufuegen(
                "Du stehst an deinem Lager am Rande des Waldes. Die Bäume rauschen leise im Wind, "
                "und irgendwo in der Ferne singt ein Vogel. Was möchtest du tun?", "ki"
            )

            speichern(gs)
            st.rerun()


# ── SCREEN: Hauptspiel ───────────────────────────────────────────────────────

def screen_game():
    gs = st.session_state.gs
    if not gs:
        st.session_state.screen = "start"
        st.rerun()
        return

    sp = spieler(gs)
    w = welt(gs)
    o = ort(gs)
    api_key = gs["einstellungen"].get("ki_api_key", "") or get_api_key()

    # ── Top-Bar ──
    col_menu, col_title, col_badges = st.columns([1, 4, 3])

    with col_menu:
        if st.button("☰  Menü", use_container_width=True):
            st.session_state.screen = "menu"
            st.rerun()

    with col_title:
        st.markdown(
            f"<div style='font-family:monospace; font-size:11px; color:#C0DD97; padding-top:6px'>"
            f"WALDPFADE &nbsp;·&nbsp; {w['name']} &nbsp;·&nbsp; Tag {w['tag']} &nbsp;·&nbsp; "
            f"{tageszeit(gs)} &nbsp;·&nbsp; {jahreszeit(gs)} &nbsp;·&nbsp; {w['wetter']}"
            f"</div>",
            unsafe_allow_html=True
        )

    with col_badges:
        hp_pct = sp["hp"] / sp["hp_max"] * 100
        hp_cls = "badge-danger" if hp_pct < 25 else ("badge-warn" if hp_pct < 50 else "badge")
        hunger_cls = "badge-warn" if sp["hunger"] < 30 else "badge"
        ene_cls = "badge-warn" if sp["energie"] < 30 else "badge"
        st.markdown(
            f"<div style='padding-top:4px'>"
            f"<span class='{hp_cls}'>HP {sp['hp']:.0f}/{sp['hp_max']}</span>"
            f"<span class='{hunger_cls}'>HUNGER {sp['hunger']:.0f}</span>"
            f"<span class='{ene_cls}'>ENE {sp['energie']:.0f}</span>"
            f"</div>",
            unsafe_allow_html=True
        )

    # ── Hauptlayout: Links | Mitte | Rechts ──
    col_links, col_mitte, col_rechts = st.columns([1, 2.5, 1])

    # ── LINKE SPALTE: Status & Inventar ──
    with col_links:
        st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>Status</div>", unsafe_allow_html=True)

        stats = [
            ("HP",      sp["hp"],       sp["hp_max"],  "#3B6D11"),
            ("Hunger",  sp["hunger"],   100,           "#BA7517"),
            ("Durst",   sp["durst"],    100,           "#185FA5"),
            ("Energie", sp["energie"],  100,           "#8B2000"),
            ("Magie",   sp["magie"],    sp["magie_max"], "#534AB7"),
            ("Ruf Wald",sp["ruf_wald"], 100,           "#0F6E56"),
            ("Ruf Stadt",sp["ruf_stadt"],100,          "#554422"),
        ]

        for label, val, mx, farbe in stats:
            pct = max(0, min(100, val / mx * 100))
            st.markdown(
                f"<div class='stat-row'><span>{label}</span><span style='color:{farbe}'>{val:.0f}</span></div>"
                f"<div class='stat-bar-bg'><div class='stat-bar-fill' style='width:{pct}%;background:{farbe}'></div></div>",
                unsafe_allow_html=True
            )

        st.markdown("</div>", unsafe_allow_html=True)

        # Mini-Inventar
        st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>Inventar (Kurzübersicht)</div>", unsafe_allow_html=True)

        inv = sp.get("inventar", {})
        if inv:
            for item, menge in list(inv.items())[:8]:
                st.markdown(
                    f"<div style='font-size:9px; color:#C0DD97; display:flex; justify-content:space-between; padding:2px 0; border-bottom:1px solid #1a1a1a'>"
                    f"<span>{item}</span><span style='color:#97C459'>x{menge}</span></div>",
                    unsafe_allow_html=True
                )
            if len(inv) > 8:
                st.markdown(f"<div style='font-size:8px; color:#444; margin-top:4px'>+{len(inv)-8} weitere...</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='font-size:9px; color:#444'>Inventar leer</div>", unsafe_allow_html=True)

        if st.button("🎒 Inventar öffnen", use_container_width=True):
            st.session_state.screen = "inv"
            st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

        # Welt & Ort
        st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>Welt & Ort</div>", unsafe_allow_html=True)
        st.markdown(
            f"<div style='font-size:9px; color:#C0DD97; line-height:1.8'>"
            f"<b style='color:#97C459'>{w['name']}</b><br>"
            f"{o['icon']} {o['name']}<br>"
            f"<span style='color:#555'>{jahreszeit(gs)} · {tageszeit(gs)}<br>"
            f"{w['wetter']}</span></div>",
            unsafe_allow_html=True
        )
        if st.button("🗺 Karte öffnen", use_container_width=True):
            st.session_state.screen = "map"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # ── MITTLERE SPALTE: Szene + Aktionen ──
    with col_mitte:
        # Szene rendern
        npc_liste = []
        for npc_id in o.get("npcs", [])[:3]:
            if npc_id in w["npcs"]:
                n = w["npcs"][npc_id]
                npc_liste.append((n["seed"], n["typ"]))

        szene_img = szene_zeichnen(
            w=460, h=200,
            ort_id=w["aktueller_ort"],
            tageszeit=tageszeit(gs),
            wetter=w["wetter"],
            spieler_seed=sp["sprite_seed"],
            npc_seeds=npc_liste,
            welt_seed=w["seed"]
        )

        szene_bytes = szene_zu_bytes(szene_img)

        # Spielername über der Szene
        st.markdown(
            f"<div style='text-align:center; font-family:monospace; font-size:10px; "
            f"color:#C0DD97; background:#090912; border:1px solid #1a1a2a; "
            f"border-radius:3px 3px 0 0; padding:3px'>"
            f"{sp['name']} — {sp['klasse']} · {o['icon']} {o['name']}"
            f"</div>",
            unsafe_allow_html=True
        )
        st.image(szene_bytes, use_container_width=True)

        # Warnung anzeigen
        if st.session_state.warnung_pending:
            st.markdown(
                f"<div class='warnung-box'>⚠️ WARNUNG: {st.session_state.warnung_pending}<br>"
                f"<small>Trotzdem fortfahren?</small></div>",
                unsafe_allow_html=True
            )
            col_ja, col_nein = st.columns(2)
            with col_ja:
                if st.button("✅ Ja, fortfahren", use_container_width=True):
                    _aktion_verarbeiten(gs, st.session_state.aktion_pending, api_key, ignoriere_warnung=True)
                    st.session_state.warnung_pending = None
                    st.session_state.aktion_pending = None
                    st.rerun()
            with col_nein:
                if st.button("❌ Abbrechen", use_container_width=True):
                    st.session_state.warnung_pending = None
                    st.session_state.aktion_pending = None
                    st.rerun()

        # Spiellog
        st.markdown("<div class='log-box'>", unsafe_allow_html=True)
        log_html = ""
        for eintrag in reversed(st.session_state.log_anzeige[-15:]):
            css_class = f"log-{eintrag['typ']}"
            if eintrag["typ"] == "spieler":
                text = f"<b>Du:</b> {eintrag['text']}"
            else:
                text = eintrag["text"]
            log_html += f"<div class='{css_class}'>{text}</div>"
        st.markdown(log_html + "</div>", unsafe_allow_html=True)

        # Vorschlag-Buttons
        aktionen_vorschlaege = o.get("aktionen", [])
        if aktionen_vorschlaege:
            cols = st.columns(min(len(aktionen_vorschlaege), 4))
            for i, aktion_name in enumerate(aktionen_vorschlaege[:4]):
                with cols[i]:
                    if st.button(aktion_name.replace("_", " ").title(), use_container_width=True, key=f"sugg_{i}"):
                        _aktion_verarbeiten(gs, aktion_name.replace("_", " "), api_key)
                        st.rerun()

        # Freitext-Eingabe
        col_inp, col_btn = st.columns([4, 1])
        with col_inp:
            aktion_text = st.text_input(
                "Aktion",
                placeholder="Was tust du? (z.B. Ich gehe zum Fluss und angle...)",
                label_visibility="collapsed",
                key="aktion_input"
            )
        with col_btn:
            if st.button("OK ▶", use_container_width=True) and aktion_text.strip():
                _aktion_verarbeiten(gs, aktion_text.strip(), api_key)
                st.rerun()

        # KI-Status
        if not ki_verfuegbar(api_key):
            st.markdown(
                "<div style='font-size:9px; color:#444; font-family:monospace; margin-top:4px'>"
                "⚠ KI nicht aktiv — Einstellungen → API-Key eintragen für echte KI-Antworten"
                "</div>",
                unsafe_allow_html=True
            )

    # ── RECHTE SPALTE: NPCs & Quests ──
    with col_rechts:
        # NPCs hier
        npcs_am_ort = [w["npcs"][nid] for nid in o.get("npcs", []) if nid in w["npcs"]]

        if npcs_am_ort:
            st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
            st.markdown("<div class='panel-title'>NPCs in der Nähe</div>", unsafe_allow_html=True)

            for npc in npcs_am_ort:
                beziehung = npc["beziehung"]
                status_farbe = {
                    "vertrauter_freund": "#1D9E75",
                    "freundlich": "#3B6D11",
                    "neutral": "#BA7517",
                    "skeptisch": "#993C1D",
                    "feindlich": "#8B2000",
                    "mysterioes": "#534AB7",
                }.get(npc["status"], "#888")

                # Mini-Sprite
                npc_sprite = sprite_holen("person", npc["seed"],
                                           npc["typ"] if npc["typ"] in ["krauterfrau","haendler","wilderer","kind","forscher"] else None)
                npc_mini = npc_sprite.resize((32, 32), Image.NEAREST)

                col_spr, col_info = st.columns([1, 2])
                with col_spr:
                    st.image(pil_zu_bytes(npc_mini), width=32)
                with col_info:
                    st.markdown(
                        f"<div style='font-size:9px; font-weight:bold; color:#C0DD97'>{npc['name']}</div>"
                        f"<div style='font-size:8px; color:{status_farbe}'>{beziehungs_sterne(beziehung)} {npc['status']}</div>"
                        f"<div style='font-size:8px; color:#555'>{npc['titel']}</div>",
                        unsafe_allow_html=True
                    )

                if st.button(f"💬 {npc['name']} ansprechen", key=f"npc_{npc['name']}", use_container_width=True):
                    st.session_state.aktiver_npc = npc["name"].lower().replace(" ", "_")
                    st.session_state.screen = "dialog"
                    st.rerun()

                st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

        # Aktive Quests
        quests = w.get("quests_aktiv", [])
        if quests:
            st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
            st.markdown("<div class='panel-title'>Aktive Quests</div>", unsafe_allow_html=True)
            for q in quests[:3]:
                st.markdown(
                    f"<div style='background:#0d0d1a; border:1px solid #1a1a3a; border-radius:2px; padding:5px; margin-bottom:3px'>"
                    f"<div style='color:#AFA9EC; font-size:8px; font-weight:bold'>{q.get('name','Quest')}</div>"
                    f"<div style='color:#555; font-size:7px'>{q.get('beschreibung','...')}</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )
            st.markdown("</div>", unsafe_allow_html=True)

        # Gebäude in Sicht
        st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>Gebäude & Orte</div>", unsafe_allow_html=True)

        gebaeude_typen = ["huette", "rathaus", "kirche", "schmiede", "taverne", "turm", "markt"]
        ort_idx = list(ORTS_DEFINITIONEN.keys()).index(w["aktueller_ort"]) if w["aktueller_ort"] in ORTS_DEFINITIONEN else 0

        for i, gtyp in enumerate(gebaeude_typen[:3]):
            if (ort_idx + i) % 3 == 0:
                bld_sprite = sprite_holen("building", i, gtyp)
                bld_mini = bld_sprite.resize((24, 24), Image.NEAREST)
                col_bld, col_bld_info = st.columns([1, 3])
                with col_bld:
                    st.image(pil_zu_bytes(bld_mini), width=24)
                with col_bld_info:
                    namen_map = {
                        "huette": "Hütte", "rathaus": "Rathaus", "kirche": "Kirche",
                        "schmiede": "Schmiede", "taverne": "Taverne", "turm": "Turm", "markt": "Markt"
                    }
                    st.markdown(
                        f"<div style='font-size:9px; color:#C0DD97; padding-top:4px'>{namen_map.get(gtyp, gtyp)}</div>",
                        unsafe_allow_html=True
                    )

        st.markdown("</div>", unsafe_allow_html=True)

        # Welten-Switcher
        if len(gs["welten"]) > 1:
            st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
            st.markdown("<div class='panel-title'>Welten wechseln</div>", unsafe_allow_html=True)
            for i, welt_obj in enumerate(gs["welten"]):
                ist_aktiv = i == gs["aktive_welt_idx"]
                farbe = "#97C459" if ist_aktiv else "#555"
                prefix = "●" if ist_aktiv else "○"
                st.markdown(
                    f"<div style='font-size:9px; color:{farbe}; font-family:monospace; padding:2px 0'>"
                    f"{prefix} {welt_obj['name']}</div>",
                    unsafe_allow_html=True
                )
                if not ist_aktiv:
                    if st.button(f"→ {welt_obj['name']}", key=f"welt_switch_{i}", use_container_width=True):
                        gs["aktive_welt_idx"] = i
                        log_hinzufuegen(f"Du wechselst zur Welt: {welt_obj['name']}", "reise")
                        speichern(gs)
                        st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

    # Autosave alle paar Aktionen
    if gs["statistiken"]["aktionen_gesamt"] % 5 == 0:
        speichern(gs)


# ── Aktionsverarbeitung ──────────────────────────────────────────────────────

def _aktion_verarbeiten(gs: dict, aktion_text: str, api_key: str, ignoriere_warnung: bool = False):
    """Verarbeitet eine Spieleraktion."""
    gs["statistiken"]["aktionen_gesamt"] += 1
    log_hinzufuegen(aktion_text, "spieler")
    log_eintrag(gs, aktion_text, "spieler")

    kontext = ki_kontext_aufbauen(gs)
    ergebnis = aktion_ausfuehren(aktion_text, kontext, api_key,
                                  gespraeche_history=welt(gs).get("ki_kontext", []))

    if ergebnis["warnung"] and not ignoriere_warnung:
        st.session_state.warnung_pending = ergebnis["antwort"]
        st.session_state.aktion_pending = aktion_text
        return

    log_hinzufuegen(ergebnis["antwort"], "ki")
    log_eintrag(gs, ergebnis["antwort"], "ki")

    if ergebnis["aenderungen"]:
        _aenderungen_anwenden(gs, ergebnis["aenderungen"])

    # Kontext-History aktualisieren
    welt(gs).setdefault("ki_kontext", []).append({
        "aktion": aktion_text,
        "antwort": ergebnis["antwort"]
    })
    if len(welt(gs)["ki_kontext"]) > 20:
        welt(gs)["ki_kontext"] = welt(gs)["ki_kontext"][-20:]

    tick_zeit(gs, 30)
    speichern(gs)


# ── SCREEN: Dialog ────────────────────────────────────────────────────────────

def screen_dialog():
    gs = st.session_state.gs
    if not gs or not st.session_state.aktiver_npc:
        st.session_state.screen = "game"
        st.rerun()
        return

    w = welt(gs)
    sp = spieler(gs)
    api_key = gs["einstellungen"].get("ki_api_key", "") or get_api_key()

    # NPC finden
    npc_id = st.session_state.aktiver_npc
    npc = None
    for nid, n in w["npcs"].items():
        if nid == npc_id or n["name"].lower().replace(" ", "_") == npc_id:
            npc = n
            break

    if not npc:
        st.session_state.screen = "game"
        st.rerun()
        return

    # Dialog-Szene
    dialog_img = dialog_szene_zeichnen(
        npc_seed=npc["seed"],
        npc_typ=npc["typ"],
        spieler_seed=sp["sprite_seed"],
        w=700, h=160
    )
    st.image(szene_zu_bytes(dialog_img), use_container_width=True)

    # Dialog-Box
    beziehung = npc["beziehung"]
    status_farbe = "#1D9E75" if beziehung >= 40 else ("#BA7517" if beziehung >= 0 else "#8B2000")

    st.markdown(
        f"<div class='dialog-box'>"
        f"<div class='dialog-name'>{npc['name']} — {npc['titel']} "
        f"<span style='color:{status_farbe}; font-size:10px'>{beziehungs_sterne(beziehung)}</span></div>",
        unsafe_allow_html=True
    )

    # Dialog-History anzeigen
    hist_key = npc["name"]
    if hist_key not in st.session_state.dialog_history:
        st.session_state.dialog_history[hist_key] = []

    dialog_hist = st.session_state.dialog_history[hist_key]

    if dialog_hist:
        letzter = dialog_hist[-1]
        st.markdown(
            f"<div class='dialog-text'>\"{letzter['antwort']}\"</div>",
            unsafe_allow_html=True
        )
    else:
        # Begrüßung
        begruessung = {
            "freundlich": f"\"Ach, {sp['name']}! Schoen dich zu sehen. Was fuehrt dich zu mir?\"",
            "vertrauter_freund": f"\"{sp['name']}! Genau der/die Richtige. Ich hab schon auf dich gewartet.\"",
            "neutral": f"\"Ja? Was willst du?\"",
            "skeptisch": "\"Was willst du von mir?\" *(misstrauischer Blick)*",
            "feindlich": "\"Verschwinde. Ich hab nichts mit dir zu reden.\"",
            "mysterioes": "*Die Gestalt betrachtet dich schweigend fuer einen langen Moment.*",
        }.get(npc["status"], "\"Hm? Was ist?\"")
        st.markdown(f"<div class='dialog-text'>{begruessung}</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # Schnell-Antworten
    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
    schnell = ["Was weißt du über den Wald?", "Hast du etwas zu tauschen?", "Kannst du mir eine Quest geben?", "Erzähl mir von dir."]
    cols = st.columns(2)
    for i, s_text in enumerate(schnell):
        with cols[i % 2]:
            if st.button(s_text, key=f"schnell_{i}", use_container_width=True):
                _dialog_verarbeiten(gs, npc, s_text, api_key)
                st.rerun()

    # Freitext Dialog
    col_inp, col_send = st.columns([4, 1])
    with col_inp:
        frage = st.text_input("Deine Antwort / Frage", placeholder="Was sagst du?", label_visibility="collapsed", key="dialog_input")
    with col_send:
        if st.button("Sagen ▶", use_container_width=True) and frage.strip():
            _dialog_verarbeiten(gs, npc, frage.strip(), api_key)
            st.rerun()

    # Tausch & Zurück
    col_t, col_z = st.columns(2)
    with col_t:
        if npc.get("tausch") and st.button("🔄 Tauschen", use_container_width=True):
            st.info(f"{npc['name']} handelt mit: {', '.join(npc['tausch'])}")
    with col_z:
        if st.button("← Zurück zum Spiel", use_container_width=True):
            st.session_state.screen = "game"
            st.rerun()


def _dialog_verarbeiten(gs: dict, npc: dict, frage: str, api_key: str):
    kontext = ki_kontext_aufbauen(gs)
    hist_key = npc["name"]
    hist = st.session_state.dialog_history.get(hist_key, [])

    ergebnis = npc_dialog(npc, frage, kontext, api_key, dialog_history=hist)

    hist.append({"frage": frage, "antwort": ergebnis["antwort"]})
    st.session_state.dialog_history[hist_key] = hist

    # NPC erinnert sich
    if frage not in npc.get("erinnerungen", []):
        npc.setdefault("erinnerungen", []).append(frage[:50])

    # Beziehung minimal verbessern durch Gespräch
    npc_beziehung_aendern(gs, npc["name"].lower(), 1)
    log_eintrag(gs, f"[Dialog mit {npc['name']}] Du: {frage}", "dialog")
    speichern(gs)


# ── SCREEN: Karte ─────────────────────────────────────────────────────────────

def screen_map():
    gs = st.session_state.gs
    w = welt(gs)

    st.markdown(
        f"<div style='font-family:monospace; font-size:12px; color:#97C459; margin-bottom:8px'>"
        f"🗺 WELTKARTE — {w['name'].upper()}</div>",
        unsafe_allow_html=True
    )

    karte_img = karte_zeichnen(
        w=700, h=320,
        aktueller_ort=w["aktueller_ort"],
        erkundete_orte=w["erkundete_orte"],
        welt_seed=w["seed"]
    )
    st.image(karte_zu_bytes(karte_img), use_container_width=True)

    st.markdown("<div style='font-family:monospace; font-size:10px; color:#555; margin:6px 0'>Wähle ein Ziel:</div>", unsafe_allow_html=True)

    # Reise-Buttons in einem Grid
    orte_liste = list(ORTS_DEFINITIONEN.items())
    cols = st.columns(3)
    for i, (ort_id, ort_data) in enumerate(orte_liste):
        ist_aktuell = ort_id == w["aktueller_ort"]
        ist_erkundet = ort_id in w["erkundete_orte"]
        with cols[i % 3]:
            label = f"{ort_data['icon']} {ort_data['name']}"
            if ist_aktuell:
                st.markdown(
                    f"<div style='font-size:9px; color:#97C459; font-family:monospace; "
                    f"background:#1a3a00; border:1px solid #3B6D11; border-radius:2px; "
                    f"padding:4px 6px; margin-bottom:4px'>📍 {ort_data['name']}</div>",
                    unsafe_allow_html=True
                )
            elif ist_erkundet:
                if st.button(label, key=f"reise_{ort_id}", use_container_width=True):
                    ok, msg = reisen_zu(gs, ort_id)
                    if ok:
                        log_hinzufuegen(msg, "reise")
                        speichern(gs)
                        st.session_state.screen = "game"
                        st.rerun()
            else:
                st.markdown(
                    f"<div style='font-size:9px; color:#333; font-family:monospace; "
                    f"border:1px solid #1a1a1a; border-radius:2px; "
                    f"padding:4px 6px; margin-bottom:4px'>🔒 ???</div>",
                    unsafe_allow_html=True
                )

    if st.button("← Zurück zum Spiel", use_container_width=True):
        st.session_state.screen = "game"
        st.rerun()


# ── SCREEN: Inventar & Crafting ───────────────────────────────────────────────

def screen_inv():
    gs = st.session_state.gs
    sp = spieler(gs)

    st.markdown(
        "<div style='font-family:monospace; font-size:12px; color:#97C459; margin-bottom:8px'>🎒 INVENTAR</div>",
        unsafe_allow_html=True
    )

    tab_items, tab_equip, tab_craft = st.tabs(["📦 ITEMS", "⚔ AUSRÜSTUNG", "🔨 CRAFTING"])

    # ── Items Tab ──
    with tab_items:
        inv = sp.get("inventar", {})
        st.markdown(
            f"<div style='font-size:9px; color:#555; font-family:monospace; margin-bottom:8px'>"
            f"Gold: {sp.get('geld', 0)} 🪙 · {len(inv)} verschiedene Items</div>",
            unsafe_allow_html=True
        )

        if inv:
            cols = st.columns(4)
            for i, (item, menge) in enumerate(inv.items()):
                with cols[i % 4]:
                    st.markdown(
                        f"<div class='inv-slot inv-slot-filled'>"
                        f"<div style='font-size:20px'>📦</div>"
                        f"<div style='font-size:8px; color:#C0DD97'>{item}</div>"
                        f"<div style='font-size:10px; color:#97C459; font-weight:bold'>x{menge}</div>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
            # Leere Slots auffüllen
            leere = 16 - len(inv)
            for j in range(min(leere, 8)):
                with cols[(len(inv) + j) % 4]:
                    st.markdown("<div class='inv-slot'></div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='color:#444; font-size:11px; font-family:monospace; padding:20px'>Inventar ist leer.</div>", unsafe_allow_html=True)

    # ── Ausrüstung Tab ──
    with tab_equip:
        equip = sp.get("ausruestung", {})
        slots = [
            ("kopf", "👒", "Kopf"),
            ("koerper", "👕", "Oberkörper"),
            ("waffe", "⚔", "Waffe"),
            ("beine", "👖", "Beine"),
            ("schuhe", "👟", "Schuhe"),
        ]
        cols = st.columns(2)
        for i, (slot_id, icon, label) in enumerate(slots):
            item = equip.get(slot_id)
            with cols[i % 2]:
                st.markdown(
                    f"<div style='background:#050510; border:1px solid {'#1a3a1a' if item else '#1a1a2a'}; "
                    f"border-radius:3px; padding:8px; margin-bottom:6px'>"
                    f"<div style='font-size:8px; color:#555'>{icon} {label}</div>"
                    f"<div style='font-size:11px; color:{'#C0DD97' if item else '#333'}'>"
                    f"{'— leer —' if not item else item}</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )

    # ── Crafting Tab ──
    with tab_craft:
        st.markdown(
            "<div style='font-size:9px; color:#555; font-family:monospace; margin-bottom:8px'>VERFÜGBARE REZEPTE</div>",
            unsafe_allow_html=True
        )

        for rezept_id, rezept in CRAFTING_REZEPTE.items():
            machbar = kann_craften(gs, rezept_id)
            border = "#3B6D11" if machbar else "#1a1a2a"
            bg = "#0d1a0d" if machbar else "#0a0a0a"

            zutaten_text = " + ".join([f"{item} x{menge}" for item, menge in rezept["zutaten"].items()])

            col_info, col_btn = st.columns([3, 1])
            with col_info:
                st.markdown(
                    f"<div style='background:{bg}; border:1px solid {border}; border-radius:3px; padding:6px; margin-bottom:4px'>"
                    f"<div style='color:{'#97C459' if machbar else '#555'}; font-size:10px; font-weight:bold'>"
                    f"{rezept['icon']} {rezept['name']}</div>"
                    f"<div style='color:#555; font-size:8px'>{zutaten_text}</div>"
                    f"<div style='color:#444; font-size:8px'>{rezept['beschreibung']}</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )
            with col_btn:
                if machbar:
                    if st.button(f"Craften", key=f"craft_{rezept_id}", use_container_width=True):
                        ok, msg = crafting_durchfuehren(gs, rezept_id)
                        if ok:
                            log_hinzufuegen(msg, "item")
                        else:
                            st.error(msg)
                        speichern(gs)
                        st.rerun()
                else:
                    st.markdown(
                        "<div style='font-size:8px; color:#333; font-family:monospace; padding-top:8px'>fehlt</div>",
                        unsafe_allow_html=True
                    )

    if st.button("← Zurück zum Spiel", use_container_width=True):
        st.session_state.screen = "game"
        st.rerun()


# ── SCREEN: Menü ──────────────────────────────────────────────────────────────

def screen_menu():
    gs = st.session_state.gs

    st.markdown(
        "<div style='font-family:monospace; font-size:14px; color:#97C459; margin-bottom:12px'>☰ MENÜ</div>",
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>Navigation</div>", unsafe_allow_html=True)
        if st.button("⚔ Zurück zum Spiel", use_container_width=True):
            st.session_state.screen = "game"
            st.rerun()
        if st.button("🗺 Weltkarte", use_container_width=True):
            st.session_state.screen = "map"
            st.rerun()
        if st.button("🎒 Inventar & Crafting", use_container_width=True):
            st.session_state.screen = "inv"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>Welten</div>", unsafe_allow_html=True)
        if gs:
            for i, w_obj in enumerate(gs["welten"]):
                ist_aktiv = i == gs["aktive_welt_idx"]
                farbe = "#97C459" if ist_aktiv else "#555"
                st.markdown(
                    f"<div style='font-size:9px; color:{farbe}; font-family:monospace'>"
                    f"{'●' if ist_aktiv else '○'} {w_obj['name']} (Tag {w_obj['tag']})</div>",
                    unsafe_allow_html=True
                )
                if not ist_aktiv:
                    if st.button(f"→ Wechseln", key=f"menu_welt_{i}", use_container_width=True):
                        gs["aktive_welt_idx"] = i
                        speichern(gs)
                        st.session_state.screen = "game"
                        st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with col3:
        st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>System</div>", unsafe_allow_html=True)
        if st.button("💾 Manuell speichern", use_container_width=True):
            if gs and speichern(gs):
                st.success("Gespeichert!")
        if st.button("⚙ Einstellungen", use_container_width=True):
            st.session_state.screen = "settings"
            st.rerun()
        if st.button("📊 Statistiken", use_container_width=True):
            st.session_state.screen = "statistiken"
            st.rerun()
        if st.button("📖 Tagebuch", use_container_width=True):
            st.session_state.screen = "tagebuch"
            st.rerun()
        if st.button("🏠 Hauptmenü", use_container_width=True):
            if gs:
                speichern(gs)
            st.session_state.screen = "start"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)


# ── SCREEN: Einstellungen ─────────────────────────────────────────────────────

def screen_settings():
    st.markdown(
        "<div style='font-family:monospace; font-size:14px; color:#97C459; margin-bottom:12px'>⚙ EINSTELLUNGEN</div>",
        unsafe_allow_html=True
    )

    gs = st.session_state.gs

    st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
    st.markdown("<div class='panel-title'>🤖 KI / Anthropic API</div>", unsafe_allow_html=True)

    st.markdown("""
    <div style='font-size:10px; color:#888; font-family:monospace; margin-bottom:8px; line-height:1.6'>
    Für echte KI-Antworten und NPC-Dialoge benötigst du einen API-Key von Anthropic.<br>
    1. Gehe auf <b style='color:#97C459'>console.anthropic.com</b><br>
    2. Registriere dich kostenlos<br>
    3. Gehe zu "API Keys" → "Create Key"<br>
    4. Kopiere den Key (beginnt mit sk-ant-...) und trage ihn hier ein
    </div>
    """, unsafe_allow_html=True)

    aktueller_key = ""
    if gs:
        aktueller_key = gs["einstellungen"].get("ki_api_key", "")
    if not aktueller_key:
        aktueller_key = get_api_key()

    neuer_key = st.text_input(
        "Anthropic API-Key",
        value=aktueller_key,
        type="password",
        placeholder="sk-ant-...",
        help="Wird lokal gespeichert, niemals auf GitHub hochladen!"
    )

    if ki_verfuegbar(neuer_key):
        st.success("✅ API-Key gültig — KI ist aktiv!")
    elif neuer_key:
        st.warning("⚠ Key eingetragen, aber Format nicht erkannt (sk-ant-...)")
    else:
        st.info("ℹ Kein API-Key — Spiel läuft im Offline-Modus")

    if st.button("API-Key speichern", use_container_width=True):
        if gs:
            gs["einstellungen"]["ki_api_key"] = neuer_key
            gs["einstellungen"]["ki_aktiv"] = ki_verfuegbar(neuer_key)
            speichern(gs)
            st.success("Gespeichert!")
        else:
            # In .env speichern wenn kein aktives Spiel
            try:
                with open(".env", "w") as f:
                    f.write(f"ANTHROPIC_API_KEY={neuer_key}\n")
                st.success("In .env gespeichert!")
            except:
                st.error("Konnte nicht speichern.")

    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("← Zurück", use_container_width=True):
        if gs:
            st.session_state.screen = "game"
        else:
            st.session_state.screen = "start"
        st.rerun()


# ── SCREEN: Statistiken ────────────────────────────────────────────────────────

def screen_statistiken():
    gs = st.session_state.gs
    if not gs:
        st.session_state.screen = "start"
        st.rerun()
        return

    st.markdown(
        "<div style='font-family:monospace; font-size:14px; color:#97C459; margin-bottom:12px'>📊 STATISTIKEN</div>",
        unsafe_allow_html=True
    )

    sp = spieler(gs)
    stats = gs["statistiken"]
    w = welt(gs)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>Spieler</div>", unsafe_allow_html=True)
        for label, wert in [
            ("Name", sp["name"]),
            ("Klasse", sp["klasse"]),
            ("Level", sp["level"]),
            ("Erfahrung", sp["erfahrung"]),
        ]:
            st.markdown(
                f"<div style='display:flex; justify-content:space-between; font-size:10px; "
                f"color:#C0DD97; padding:3px 0; border-bottom:1px solid #1a1a1a'>"
                f"<span style='color:#555'>{label}</span><span>{wert}</span></div>",
                unsafe_allow_html=True
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("<div class='game-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>Abenteuer</div>", unsafe_allow_html=True)
        for label, wert in [
            ("Aktionen gesamt", stats["aktionen_gesamt"]),
            ("Tage überlebt", stats["tage_ueberlebt"]),
            ("NPCs getroffen", stats["npcs_getroffen"]),
            ("Quests abgeschl.", stats["quests_abgeschlossen"]),
            ("Items gecraftet", stats["items_gecraftet"]),
            ("Orte erkundet", stats["orte_erkundet"]),
        ]:
            st.markdown(
                f"<div style='display:flex; justify-content:space-between; font-size:10px; "
                f"color:#C0DD97; padding:3px 0; border-bottom:1px solid #1a1a1a'>"
                f"<span style='color:#555'>{label}</span><span style='color:#97C459'>{wert}</span></div>",
                unsafe_allow_html=True
            )
        st.markdown("</div>", unsafe_allow_html=True)

    if st.button("← Zurück", use_container_width=True):
        st.session_state.screen = "menu"
        st.rerun()


# ── SCREEN: Tagebuch ──────────────────────────────────────────────────────────

def screen_tagebuch():
    gs = st.session_state.gs
    if not gs:
        st.session_state.screen = "start"
        st.rerun()
        return

    st.markdown(
        "<div style='font-family:monospace; font-size:14px; color:#97C459; margin-bottom:12px'>📖 TAGEBUCH</div>",
        unsafe_allow_html=True
    )

    w = welt(gs)
    log = w.get("ereignisse_log", [])

    if not log:
        st.markdown("<div style='color:#444; font-family:monospace'>Noch keine Einträge.</div>", unsafe_allow_html=True)
    else:
        for eintrag in reversed(log[-30:]):
            typ_farbe = {
                "ki": "#5DCAA5", "spieler": "#C0DD97",
                "system": "#444", "item": "#97C459",
                "reise": "#AFA9EC", "dialog": "#EF9F27"
            }.get(eintrag["typ"], "#888")

            st.markdown(
                f"<div style='border-bottom:1px solid #1a1a1a; padding:4px 0; font-size:10px'>"
                f"<span style='color:#333; font-family:monospace'>Tag {eintrag['tag']}</span> "
                f"<span style='color:{typ_farbe}'>{eintrag['text']}</span>"
                f"</div>",
                unsafe_allow_html=True
            )

    if st.button("← Zurück", use_container_width=True):
        st.session_state.screen = "menu"
        st.rerun()


# ── HAUPTSCHLEIFE ─────────────────────────────────────────────────────────────

def main():
    init_session()

    screen = st.session_state.screen

    if screen == "start":
        screen_start()
    elif screen == "char_create":
        screen_char_create()
    elif screen == "game":
        screen_game()
    elif screen == "dialog":
        screen_dialog()
    elif screen == "map":
        screen_map()
    elif screen == "inv":
        screen_inv()
    elif screen == "menu":
        screen_menu()
    elif screen == "settings":
        screen_settings()
    elif screen == "statistiken":
        screen_statistiken()
    elif screen == "tagebuch":
        screen_tagebuch()
    else:
        st.session_state.screen = "start"
        st.rerun()


if __name__ == "__main__":
    main()
