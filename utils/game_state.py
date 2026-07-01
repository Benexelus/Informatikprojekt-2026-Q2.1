"""
Waldpfade — Spielzustand & Speicherung
Verwaltet alle Spielzustände, Welten, NPCs und Speicherung via JSON.
"""

import json
import os
import random
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

SAVES_DIR = Path("saves")
SAVES_DIR.mkdir(exist_ok=True)

# ── Startdaten ─────────────────────────────────────────────────────────────

NPC_TEMPLATES = {
    "marta": {
        "name": "Marta",
        "typ": "krauterfrau",
        "titel": "Kräuterfrau",
        "beschreibung": "Eine weise alte Frau, die tief im Wald lebt und die Geheimnisse der Pflanzen kennt.",
        "persoenlichkeit": "weise, gütig, geheimnisvoll",
        "beziehung": 40,
        "status": "freundlich",
        "seed": 42,
        "ort": "lichtung",
        "quests": ["martas_geheimnis"],
        "tausch": ["kräuter", "heiltrank", "pilze"],
        "gespraeche": [],
        "erinnerungen": []
    },
    "finn": {
        "name": "Finn",
        "typ": "haendler",
        "titel": "Wanderhändler",
        "beschreibung": "Ein umherreisender Händler mit einem Karren voller Waren aus fernen Städten.",
        "persoenlichkeit": "geschäftstüchtig, freundlich, neugierig",
        "beziehung": 20,
        "status": "neutral",
        "seed": 77,
        "ort": "waldrand",
        "quests": ["finns_lieferung"],
        "tausch": ["messer", "seil", "brot", "fackel"],
        "gespraeche": [],
        "erinnerungen": []
    },
    "waldgeist": {
        "name": "Waldgeist",
        "typ": "waldgeist",
        "titel": "Geist des Waldes",
        "beschreibung": "Eine uralte Präsenz, die den Wald seit Jahrhunderten bewohnt. Niemand weiß, ob er Freund oder Feind ist.",
        "persoenlichkeit": "rätselhaft, uralt, unberechenbar",
        "beziehung": 0,
        "status": "mysterioes",
        "seed": 33,
        "ort": "alter_baum",
        "quests": ["waldgeist_pruefung"],
        "tausch": [],
        "gespraeche": [],
        "erinnerungen": []
    },
    "gregor": {
        "name": "Gregor",
        "typ": "wilderer",
        "titel": "Wilderer",
        "beschreibung": "Ein gefährlicher Wilderer, der kein Gesetz im Wald respektiert. Vorsicht ist geboten.",
        "persoenlichkeit": "grob, misstrauisch, gierig",
        "beziehung": -30,
        "status": "feindlich",
        "seed": 88,
        "ort": "dunkelwald",
        "quests": [],
        "tausch": ["fell", "fleisch"],
        "gespraeche": [],
        "erinnerungen": []
    },
    "lena": {
        "name": "Lena",
        "typ": "kind",
        "titel": "Verlorenes Kind",
        "beschreibung": "Ein kleines Mädchen aus der Stadt, das sich im Wald verlaufen hat. Sie sucht den Weg nach Hause.",
        "persoenlichkeit": "ängstlich, neugierig, ehrlich",
        "beziehung": 10,
        "status": "neutral",
        "seed": 55,
        "ort": "lichtung",
        "quests": ["lenas_heimweg"],
        "tausch": [],
        "gespraeche": [],
        "erinnerungen": []
    },
    "thomas": {
        "name": "Thomas",
        "typ": "forscher",
        "titel": "Stadtforscher",
        "beschreibung": "Ein Wissenschaftler aus der Stadt, der den Wald für seine Studien erforscht.",
        "persoenlichkeit": "intellektuell, enthusiastisch, etwas naiv",
        "beziehung": 15,
        "status": "freundlich",
        "seed": 61,
        "ort": "waldrand",
        "quests": ["thomas_proben"],
        "tausch": ["buch", "kompass"],
        "gespraeche": [],
        "erinnerungen": []
    },
}

ORTS_DEFINITIONEN = {
    "lager": {
        "name": "Dein Lager",
        "beschreibung": "Dein Heimatlager am Rande des Waldes. Hier bist du sicher.",
        "icon": "⛺",
        "npcs": ["marta"],
        "aktionen": ["schlafen", "kochen", "bauen", "lagern"],
        "ressourcen": ["holz", "wasser"],
        "gefahr": 0,
        "x": 320, "y": 180
    },
    "lichtung": {
        "name": "Sonnige Lichtung",
        "beschreibung": "Eine idyllische Lichtung, auf der Wildblumen blühen und Schmetterlinge tanzen.",
        "icon": "🌸",
        "npcs": ["marta", "lena"],
        "aktionen": ["sammeln", "beobachten", "ausruhen"],
        "ressourcen": ["blumen", "samen", "pilze"],
        "gefahr": 1,
        "x": 220, "y": 130
    },
    "tiefer_wald": {
        "name": "Tiefer Wald",
        "beschreibung": "Das dunkle Herz des Waldes. Hier leben die scheuen Tiere — und vielleicht mehr.",
        "icon": "🌲",
        "npcs": ["waldgeist"],
        "aktionen": ["jagen", "sammeln", "erkunden", "tiere_zaehmen"],
        "ressourcen": ["holz", "beeren", "pilze", "fell"],
        "gefahr": 3,
        "x": 150, "y": 200
    },
    "fluss": {
        "name": "Fluss & Teich",
        "beschreibung": "Ein klarer Gebirgsbach, der durch den Wald fließt und in einem kleinen Teich endet.",
        "icon": "💧",
        "npcs": [],
        "aktionen": ["angeln", "wasser_holen", "schwimmen", "waschen"],
        "ressourcen": ["fisch", "wasser", "kiesel"],
        "gefahr": 1,
        "x": 420, "y": 150
    },
    "waldrand": {
        "name": "Waldrand",
        "beschreibung": "Wo der Wald auf die Felder trifft. Manchmal kommen Leute aus der Stadt hier vorbei.",
        "icon": "🏘",
        "npcs": ["finn", "thomas"],
        "aktionen": ["handeln", "beobachten", "patrouillieren"],
        "ressourcen": ["info", "waren"],
        "gefahr": 1,
        "x": 500, "y": 200
    },
    "stadtrand": {
        "name": "Stadtrand",
        "beschreibung": "Die Außenbezirke der nahegelegenen Stadt. Laut, hektisch — aber voller Möglichkeiten.",
        "icon": "🏙",
        "npcs": [],
        "aktionen": ["handeln", "informationen_sammeln", "quests_annehmen"],
        "ressourcen": ["geld", "waren", "info"],
        "gefahr": 2,
        "x": 580, "y": 100
    },
    "ruine": {
        "name": "Alte Ruine",
        "beschreibung": "Überreste einer vergessenen Zivilisation, überwuchert vom Wald. Was liegt hier verborgen?",
        "icon": "🏚",
        "npcs": [],
        "aktionen": ["erkunden", "graben", "raetsel_loesen"],
        "ressourcen": ["artefakt", "stein", "geheimnisse"],
        "gefahr": 4,
        "x": 300, "y": 260
    },
    "hoehle": {
        "name": "Dunkle Höhle",
        "beschreibung": "Eine tiefe Höhle am Bergfuß. Gerüchten zufolge wohnt hier etwas Altes.",
        "icon": "🕳",
        "npcs": [],
        "aktionen": ["erkunden", "abbauen", "vorsichtig_vorgehen"],
        "ressourcen": ["stein", "erz", "kristall"],
        "gefahr": 5,
        "x": 100, "y": 280
    },
    "alter_baum": {
        "name": "Der Alte Baum",
        "beschreibung": "Ein uralter Baum, so groß wie ein Haus. Sein Stamm flüstert, wenn der Wind weht.",
        "icon": "🌳",
        "npcs": ["waldgeist"],
        "aktionen": ["lauschen", "beten", "erkunden"],
        "ressourcen": ["magie", "samen"],
        "gefahr": 2,
        "x": 200, "y": 100
    },
    "dunkelwald": {
        "name": "Dunkelwald",
        "beschreibung": "Der finsterste Teil des Waldes. Tageslicht dringt kaum durch die dichten Kronen.",
        "icon": "🌑",
        "npcs": ["gregor"],
        "aktionen": ["jagen", "schleichen", "falle_stellen"],
        "ressourcen": ["fell", "knochen", "dunkle_beeren"],
        "gefahr": 5,
        "x": 80, "y": 150
    }
}

CRAFTING_REZEPTE = {
    "lagerfeuer": {
        "name": "Lagerfeuer",
        "zutaten": {"holz": 3, "stein": 2},
        "ergebnis": {"waerme": 1, "kochmoeglichkeit": 1},
        "beschreibung": "Wärme und Kochmöglichkeit. Pflichtausrüstung für die Nacht.",
        "icon": "🔥"
    },
    "heiltrank": {
        "name": "Heiltrank",
        "zutaten": {"kraeutер": 2, "wasser": 1},
        "ergebnis": {"hp": 30},
        "beschreibung": "Stellt 30 HP wieder her.",
        "icon": "🧪"
    },
    "bogen": {
        "name": "Einfacher Bogen",
        "zutaten": {"holz": 3, "seil": 1},
        "ergebnis": {"schaden": 12, "reichweite": "fern"},
        "beschreibung": "Ein einfacher Holzbogen. Gut für die Jagd.",
        "icon": "🏹"
    },
    "hütte": {
        "name": "Kleine Hütte",
        "zutaten": {"holz": 15, "stein": 5, "seil": 2},
        "ergebnis": {"unterkunft": 1, "schutz": 3},
        "beschreibung": "Ein festes Dach über dem Kopf.",
        "icon": "🏠"
    },
    "marmelade": {
        "name": "Waldmarmelade",
        "zutaten": {"beeren": 4, "honig": 1},
        "ergebnis": {"hunger": -30},
        "beschreibung": "Sättigt kräftig und schmeckt hervorragend.",
        "icon": "🫙"
    },
    "fackel": {
        "name": "Fackel",
        "zutaten": {"holz": 1, "fell": 1},
        "ergebnis": {"licht": 1, "schutz_dunkel": 2},
        "beschreibung": "Erhellt dunkle Orte und schreckt Tiere ab.",
        "icon": "🕯"
    },
    "falle": {
        "name": "Tierfalle",
        "zutaten": {"holz": 2, "seil": 1, "stein": 1},
        "ergebnis": {"jagd_bonus": 2},
        "beschreibung": "Stellt automatisch Tiere.",
        "icon": "⚙"
    },
    "rucksack": {
        "name": "Größerer Rucksack",
        "zutaten": {"fell": 3, "seil": 2},
        "ergebnis": {"inventar_slots": 6},
        "beschreibung": "Erweitert dein Inventar um 6 Slots.",
        "icon": "🎒"
    },
}

JAHRESZEITEN = ["Frühling", "Sommer", "Herbst", "Winter"]
TAGESZEITEN = ["Früh morgens", "Morgens", "Mittags", "Nachmittags", "Abends", "Nachts"]
WETTER_TYPEN = ["Sonnig", "Bewölkt", "Regnerisch", "Stürmisch", "Neblig", "Schneefall"]

# ── Spielzustand ────────────────────────────────────────────────────────────

def neuer_spieler(name: str, klasse: str, persoenlichkeit: str,
                   hintergrund: str, ziel: str, seed: int) -> dict:
    """Erstellt einen neuen Spielercharakter."""
    klassen_boni = {
        "Waldläufer":  {"hp_max": 100, "start_items": {"holz": 5, "messer": 1, "beeren": 3}},
        "Heiler":      {"hp_max": 90,  "start_items": {"kräuter": 5, "heiltrank": 1, "wasser": 5}},
        "Forscher":    {"hp_max": 85,  "start_items": {"buch": 1, "feder": 1, "brot": 3}},
        "Händler":     {"hp_max": 90,  "start_items": {"geld": 20, "waren": 3, "brot": 2}},
        "Krieger":     {"hp_max": 120, "start_items": {"schwert": 1, "schild": 1, "verband": 2}},
    }
    bonus = klassen_boni.get(klasse, klassen_boni["Waldläufer"])

    return {
        "name": name,
        "klasse": klasse,
        "persoenlichkeit": persoenlichkeit,
        "hintergrund": hintergrund,
        "ziel": ziel,
        "sprite_seed": seed,
        "level": 1,
        "erfahrung": 0,
        "hp": bonus["hp_max"],
        "hp_max": bonus["hp_max"],
        "hunger": 80,
        "durst": 80,
        "energie": 100,
        "magie": 30,
        "magie_max": 30,
        "staerke": 10,
        "geschicklichkeit": 10,
        "intelligenz": 10,
        "ruf_wald": 50,
        "ruf_stadt": 30,
        "inventar": bonus["start_items"],
        "ausruestung": {
            "kopf": None, "koerper": None,
            "waffe": "messer" if klasse == "Waldläufer" else None,
            "beine": None, "schuhe": None
        },
        "geld": 10 if klasse != "Händler" else 20,
        "faehigkeiten": [],
        "begleitete_tiere": [],
        "gebaute_strukturen": [],
        "erkundete_orte": ["lager"],
        "gezaehmte_tiere": []
    }


def neue_welt(welt_name: str, biom: str = "wald", seed: int = None) -> dict:
    """Erstellt eine neue Spielwelt."""
    if seed is None:
        seed = random.randint(0, 99999)

    return {
        "name": welt_name,
        "biom": biom,
        "seed": seed,
        "tag": 1,
        "stunde": 8,
        "jahreszeit_idx": 0,
        "wetter": "Sonnig",
        "wetter_timer": 0,
        "aktueller_ort": "lager",
        "erkundete_orte": ["lager"],
        "npcs": {k: dict(v) for k, v in NPC_TEMPLATES.items()},
        "strukturen": [],
        "ereignisse_log": [],
        "welt_ereignisse": [],
        "ressourcen_welt": {
            "holz_vorrat": 100,
            "wasser_sauber": True,
            "tier_population": {"fuchs": 8, "reh": 12, "wolf": 3, "hase": 20, "vogel": 30},
        },
        "quests_aktiv": [],
        "quests_abgeschlossen": [],
        "tagebuch": [],
        "achievements": [],
        "ki_kontext": []
    }


def neuer_spielstand(spieler: dict, welten: list) -> dict:
    """Erstellt einen vollständigen neuen Spielstand."""
    return {
        "version": "1.0",
        "erstellt": datetime.now().isoformat(),
        "zuletzt_gespielt": datetime.now().isoformat(),
        "spielzeit_minuten": 0,
        "spieler": spieler,
        "aktive_welt_idx": 0,
        "welten": welten,
        "einstellungen": {
            "sprache": "de",
            "dark_mode": True,
            "sound": False,
            "pause": False,
            "ki_api_key": "",
            "ki_aktiv": False
        },
        "statistiken": {
            "aktionen_gesamt": 0,
            "tage_ueberlebt": 0,
            "npcs_getroffen": 0,
            "quests_abgeschlossen": 0,
            "tiere_gezaehmt": 0,
            "items_gecraftet": 0,
            "orte_erkundet": 0,
        }
    }


# ── Speichern & Laden ───────────────────────────────────────────────────────

def speichern(spielstand: dict, slot: int = 0) -> bool:
    """Speichert den Spielstand als JSON."""
    try:
        spielstand["zuletzt_gespielt"] = datetime.now().isoformat()
        pfad = SAVES_DIR / f"spielstand_{slot}.json"
        with open(pfad, "w", encoding="utf-8") as f:
            json.dump(spielstand, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Speicherfehler: {e}")
        return False


def laden(slot: int = 0) -> Optional[dict]:
    """Lädt einen Spielstand."""
    pfad = SAVES_DIR / f"spielstand_{slot}.json"
    if not pfad.exists():
        return None
    try:
        with open(pfad, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Ladefehler: {e}")
        return None


def speichern_vorhanden(slot: int = 0) -> bool:
    return (SAVES_DIR / f"spielstand_{slot}.json").exists()


def alle_spielstaende() -> list:
    """Gibt eine Liste aller vorhandenen Spielstände zurück."""
    staende = []
    for i in range(5):
        pfad = SAVES_DIR / f"spielstand_{i}.json"
        if pfad.exists():
            try:
                with open(pfad, "r", encoding="utf-8") as f:
                    d = json.load(f)
                    staende.append({
                        "slot": i,
                        "spieler": d["spieler"]["name"],
                        "klasse": d["spieler"]["klasse"],
                        "tag": d["welten"][d["aktive_welt_idx"]]["tag"],
                        "zuletzt": d["zuletzt_gespielt"]
                    })
            except:
                pass
    return staende


# ── Spiellogik-Hilfsfunktionen ──────────────────────────────────────────────

def welt(gs: dict) -> dict:
    """Gibt die aktive Welt zurück."""
    return gs["welten"][gs["aktive_welt_idx"]]


def spieler(gs: dict) -> dict:
    """Gibt den Spieler zurück."""
    return gs["spieler"]


def ort(gs: dict) -> dict:
    """Gibt den aktuellen Ort zurück."""
    return ORTS_DEFINITIONEN.get(welt(gs)["aktueller_ort"], ORTS_DEFINITIONEN["lager"])


def tageszeit(gs: dict) -> str:
    stunde = welt(gs)["stunde"]
    if stunde < 6: return "Nachts"
    elif stunde < 9: return "Früh morgens"
    elif stunde < 12: return "Morgens"
    elif stunde < 14: return "Mittags"
    elif stunde < 18: return "Nachmittags"
    elif stunde < 21: return "Abends"
    else: return "Nachts"


def jahreszeit(gs: dict) -> str:
    return JAHRESZEITEN[welt(gs)["jahreszeit_idx"]]


def tick_zeit(gs: dict, minuten: int = 30):
    """Vergeht Zeit im Spiel (in Minuten)."""
    w = welt(gs)
    w["stunde"] += minuten / 60.0
    if w["stunde"] >= 24:
        w["stunde"] -= 24
        w["tag"] += 1
        gs["statistiken"]["tage_ueberlebt"] += 1
        if w["tag"] % 30 == 0:
            w["jahreszeit_idx"] = (w["jahreszeit_idx"] + 1) % 4
            log_eintrag(gs, f"Die Jahreszeit wechselt zu {jahreszeit(gs)}!")

    # Ressourcen sinken
    sp = spieler(gs)
    sp["hunger"] = max(0, sp["hunger"] - minuten * 0.1)
    sp["durst"] = max(0, sp["durst"] - minuten * 0.15)
    sp["energie"] = max(0, sp["energie"] - minuten * 0.05)

    if sp["hunger"] < 10:
        sp["hp"] = max(1, sp["hp"] - 2)
    if sp["durst"] < 10:
        sp["hp"] = max(1, sp["hp"] - 3)


def log_eintrag(gs: dict, text: str, typ: str = "system"):
    """Fügt einen Eintrag zum Spiellog hinzu."""
    w = welt(gs)
    eintrag = {
        "tag": w["tag"],
        "stunde": round(w["stunde"], 1),
        "text": text,
        "typ": typ,
        "zeitstempel": datetime.now().isoformat()
    }
    w["ereignisse_log"].append(eintrag)
    if len(w["ereignisse_log"]) > 200:
        w["ereignisse_log"] = w["ereignisse_log"][-200:]


def inventar_hinzufuegen(gs: dict, item: str, menge: int = 1) -> bool:
    """Fügt ein Item ins Inventar hinzu."""
    inv = spieler(gs)["inventar"]
    inv[item] = inv.get(item, 0) + menge
    return True


def inventar_entfernen(gs: dict, item: str, menge: int = 1) -> bool:
    """Entfernt ein Item aus dem Inventar. Gibt False zurück wenn nicht genug vorhanden."""
    inv = spieler(gs)["inventar"]
    if inv.get(item, 0) < menge:
        return False
    inv[item] -= menge
    if inv[item] <= 0:
        del inv[item]
    return True


def kann_craften(gs: dict, rezept_id: str) -> bool:
    """Prüft ob ein Rezept gecrafted werden kann."""
    rezept = CRAFTING_REZEPTE.get(rezept_id)
    if not rezept:
        return False
    inv = spieler(gs)["inventar"]
    for item, menge in rezept["zutaten"].items():
        if inv.get(item, 0) < menge:
            return False
    return True


def crafting_durchfuehren(gs: dict, rezept_id: str) -> tuple[bool, str]:
    """Führt ein Crafting durch. Gibt (Erfolg, Nachricht) zurück."""
    rezept = CRAFTING_REZEPTE.get(rezept_id)
    if not rezept:
        return False, "Unbekanntes Rezept."
    if not kann_craften(gs, rezept_id):
        return False, "Nicht genügend Materialien."

    for item, menge in rezept["zutaten"].items():
        inventar_entfernen(gs, item, menge)

    name = rezept["name"]
    inventar_hinzufuegen(gs, name.lower().replace(" ", "_"))
    gs["statistiken"]["items_gecraftet"] += 1
    log_eintrag(gs, f"Du hast {name} gecraftet!", "crafting")
    return True, f"✅ {name} erfolgreich gecraftet!"


def npc_beziehung_aendern(gs: dict, npc_id: str, menge: int):
    """Ändert die Beziehung zu einem NPC."""
    npcs = welt(gs)["npcs"]
    if npc_id in npcs:
        npcs[npc_id]["beziehung"] = max(-100, min(100, npcs[npc_id]["beziehung"] + menge))
        b = npcs[npc_id]["beziehung"]
        if b >= 70:
            npcs[npc_id]["status"] = "vertrauter_freund"
        elif b >= 40:
            npcs[npc_id]["status"] = "freundlich"
        elif b >= 10:
            npcs[npc_id]["status"] = "neutral"
        elif b >= -20:
            npcs[npc_id]["status"] = "skeptisch"
        else:
            npcs[npc_id]["status"] = "feindlich"


def beziehungs_sterne(beziehung: int) -> str:
    if beziehung >= 70: return "★★★★★"
    elif beziehung >= 40: return "★★★★"
    elif beziehung >= 10: return "★★★"
    elif beziehung >= -20: return "★★"
    else: return "★"


def reisen_zu(gs: dict, ort_id: str) -> tuple[bool, str]:
    """Reist zu einem neuen Ort."""
    if ort_id not in ORTS_DEFINITIONEN:
        return False, "Unbekannter Ort."
    w = welt(gs)
    alter_ort = ORTS_DEFINITIONEN[w["aktueller_ort"]]["name"]
    neuer_ort = ORTS_DEFINITIONEN[ort_id]["name"]
    w["aktueller_ort"] = ort_id
    if ort_id not in w["erkundete_orte"]:
        w["erkundete_orte"].append(ort_id)
        gs["statistiken"]["orte_erkundet"] += 1
        log_eintrag(gs, f"Neuen Ort entdeckt: {neuer_ort}!", "entdeckung")
    tick_zeit(gs, 60)
    log_eintrag(gs, f"Du reist von {alter_ort} nach {neuer_ort}.", "reise")
    return True, f"Du bist jetzt in: {neuer_ort}"


def ki_kontext_aufbauen(gs: dict) -> str:
    """Baut den KI-Kontext für die aktuelle Spielsituation auf."""
    sp = spieler(gs)
    w = welt(gs)
    o = ort(gs)
    npcs_hier = [w["npcs"][nid] for nid in o.get("npcs", []) if nid in w["npcs"]]
    npc_namen = [n["name"] for n in npcs_hier]

    letzten_log = w["ereignisse_log"][-10:] if w["ereignisse_log"] else []
    log_text = "\n".join([f"[{e['typ']}] {e['text']}" for e in letzten_log])

    kontext = f"""Du bist der KI-Spielleiter des Textspiels "Waldpfade".

SPIELER:
- Name: {sp['name']} ({sp['klasse']})
- HP: {sp['hp']}/{sp['hp_max']} | Hunger: {sp['hunger']:.0f}/100 | Durst: {sp['durst']:.0f}/100
- Energie: {sp['energie']:.0f}/100 | Magie: {sp['magie']}/{sp['magie_max']}
- Inventar: {', '.join([f"{k} x{v}" for k,v in sp['inventar'].items()]) or 'leer'}
- Ruf im Wald: {sp['ruf_wald']} | Ruf in Stadt: {sp['ruf_stadt']}
- Persönlichkeit: {sp['persoenlichkeit']}
- Hintergrund: {sp['hintergrund']}
- Ziel: {sp['ziel']}

WELT:
- Ort: {o['name']} — {o['beschreibung']}
- Tag {w['tag']}, {tageszeit(gs)}, {jahreszeit(gs)}
- Wetter: {w['wetter']}
- NPCs hier: {', '.join(npc_namen) or 'niemand'}
- Gefahrenstufe: {o['gefahr']}/5
- Verfügbare Ressourcen: {', '.join(o.get('ressourcen', []))}

LETZTE EREIGNISSE:
{log_text}

SPIELREGELN:
- Antworte auf Deutsch, max 3-4 Sätze
- Sei erzählerisch und atmosphärisch
- Berücksichtige HP/Hunger/Energie realistisch
- Wenn eine Aktion gefährlich ist, schreibe am Anfang: ⚠️ WARNUNG:
- Wenn der Spieler etwas bekommt, schreibe: [+Item: Name, Menge]
- Wenn etwas verloren geht: [-Item: Name, Menge]
- Wenn HP sich ändert: [HP: +/-Menge]
- Wenn Hunger sich ändert: [HUNGER: +/-Menge]
- Wenn Ruf sich ändert: [RUF_WALD: +/-Menge] oder [RUF_STADT: +/-Menge]
- Wenn Zeit vergeht: [ZEIT: Minuten]
- NPCs sollten ihrer Persönlichkeit entsprechend reagieren

Spieler schreibt eine Aktion. Antworte als Spielleiter auf diese Aktion."""

    return kontext
