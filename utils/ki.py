"""
Waldpfade — KI-Integration
Verbindet das Spiel mit der Claude API für dynamische Spielleitung.
"""

import re
import os
from typing import Optional

try:
    import anthropic
    ANTHROPIC_VERFUEGBAR = True
except ImportError:
    ANTHROPIC_VERFUEGBAR = False


def ki_verfuegbar(api_key: str) -> bool:
    """Prüft ob die KI einsatzbereit ist."""
    return ANTHROPIC_VERFUEGBAR and bool(api_key and api_key.startswith("sk-ant-"))


def aktion_ausfuehren(aktion: str, kontext: str, api_key: str,
                       gespraeche_history: list = None) -> dict:
    """
    Sendet eine Spieleraktion an Claude und gibt die Antwort zurück.
    
    Rückgabe:
    {
        "antwort": str,          # Die erzählerische Antwort
        "warnung": bool,         # True wenn ⚠️ WARNUNG enthalten
        "aenderungen": dict,     # Geparste Spielzustandsänderungen
        "fehler": str | None     # Fehlermeldung falls vorhanden
    }
    """
    if not ki_verfuegbar(api_key):
        return _fallback_antwort(aktion)

    try:
        client = anthropic.Anthropic(api_key=api_key)

        messages = []
        if gespraeche_history:
            for eintrag in gespraeche_history[-6:]:
                messages.append({"role": "user", "content": eintrag["aktion"]})
                messages.append({"role": "assistant", "content": eintrag["antwort"]})

        messages.append({"role": "user", "content": aktion})

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=400,
            system=kontext,
            messages=messages
        )

        antwort_text = response.content[0].text
        return _parse_antwort(antwort_text)

    except anthropic.AuthenticationError:
        return {
            "antwort": "❌ API-Key ungültig. Bitte überprüfe deinen Anthropic API-Key in den Einstellungen.",
            "warnung": False,
            "aenderungen": {},
            "fehler": "auth_error"
        }
    except anthropic.RateLimitError:
        return {
            "antwort": "⏳ Zu viele Anfragen. Bitte einen Moment warten.",
            "warnung": False,
            "aenderungen": {},
            "fehler": "rate_limit"
        }
    except Exception as e:
        return {
            "antwort": f"Die KI ist gerade nicht erreichbar. ({str(e)[:50]})",
            "warnung": False,
            "aenderungen": {},
            "fehler": str(e)
        }


def npc_dialog(npc: dict, spieler_frage: str, kontext: str, api_key: str,
               dialog_history: list = None) -> dict:
    """
    Lässt einen NPC auf eine Spielerfrage antworten.
    """
    if not ki_verfuegbar(api_key):
        return _fallback_npc_dialog(npc, spieler_frage)

    npc_kontext = f"""{kontext}

Du spielst jetzt den NPC: {npc['name']} ({npc['titel']})
Persönlichkeit: {npc['persoenlichkeit']}
Beschreibung: {npc['beschreibung']}
Beziehung zum Spieler: {npc['beziehung']}/100 ({npc['status']})

Sprich als diese Person. Bleib in der Rolle.
Antworte kurz (2-3 Sätze), authentisch und entsprechend der Beziehung.
Wenn Beziehung > 60: herzlich und offen.
Wenn Beziehung 20-60: freundlich aber vorsichtig.
Wenn Beziehung < 20: kurz angebunden oder misstrauisch.
Wenn Beziehung < -20: feindselig.

Erinnerungen an den Spieler: {', '.join(npc.get('erinnerungen', [])) or 'noch keine'}"""

    try:
        client = anthropic.Anthropic(api_key=api_key)

        messages = []
        if dialog_history:
            for d in dialog_history[-4:]:
                messages.append({"role": "user", "content": d["frage"]})
                messages.append({"role": "assistant", "content": d["antwort"]})

        messages.append({"role": "user", "content": spieler_frage})

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=200,
            system=npc_kontext,
            messages=messages
        )

        antwort = response.content[0].text
        return {
            "antwort": antwort,
            "stimmung": _stimmung_erkennen(antwort),
            "fehler": None
        }

    except Exception as e:
        return _fallback_npc_dialog(npc, spieler_frage)


def welt_generieren(welt_name: str, biom_beschreibung: str, api_key: str) -> dict:
    """
    Lässt Claude eine neue Welt mit NPCs und Geschichte generieren.
    """
    if not ki_verfuegbar(api_key):
        return _fallback_welt()

    try:
        client = anthropic.Anthropic(api_key=api_key)

        prompt = f"""Erstelle eine Spielwelt für das RPG "Waldpfade" mit folgenden Parametern:
Name: {welt_name}
Biom/Beschreibung: {biom_beschreibung}

Antworte NUR mit einem JSON-Objekt (kein Markdown, kein Text drumherum):
{{
  "beschreibung": "Kurze atmosphärische Beschreibung der Welt (2 Sätze)",
  "besonderheit": "Was macht diese Welt einzigartig?",
  "startgeschichte": "Einleitungstext wenn der Spieler die Welt betritt (3-4 Sätze)",
  "haupt_quest": "Name der Hauptquest",
  "haupt_quest_beschreibung": "Worum geht es?",
  "npc_extra": {{
    "name": "Name eines einzigartigen NPC dieser Welt",
    "titel": "Beruf/Rolle",
    "persoenlichkeit": "Persönlichkeitsbeschreibung",
    "beschreibung": "Wer ist diese Person?"
  }},
  "geheimnis": "Ein Geheimnis das der Spieler entdecken kann"
}}"""

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}]
        )

        text = response.content[0].text.strip()
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)

        import json
        return json.loads(text)

    except Exception as e:
        return _fallback_welt()


def _parse_antwort(text: str) -> dict:
    """Parst die KI-Antwort und extrahiert Spielzustandsänderungen."""
    warnung = text.startswith("⚠️") or "WARNUNG" in text[:30]

    aenderungen = {}

    # Items parsen
    for match in re.finditer(r'\[([+-])Item: ([^,]+),\s*(\d+)\]', text):
        op, item, menge = match.group(1), match.group(2).strip(), int(match.group(3))
        if "items" not in aenderungen:
            aenderungen["items"] = []
        aenderungen["items"].append({"op": op, "item": item.lower(), "menge": menge})

    # HP parsen
    m = re.search(r'\[HP:\s*([+-]?\d+)\]', text)
    if m:
        aenderungen["hp"] = int(m.group(1))

    # Hunger parsen
    m = re.search(r'\[HUNGER:\s*([+-]?\d+)\]', text)
    if m:
        aenderungen["hunger"] = int(m.group(1))

    # Durst parsen
    m = re.search(r'\[DURST:\s*([+-]?\d+)\]', text)
    if m:
        aenderungen["durst"] = int(m.group(1))

    # Energie parsen
    m = re.search(r'\[ENERGIE:\s*([+-]?\d+)\]', text)
    if m:
        aenderungen["energie"] = int(m.group(1))

    # Ruf parsen
    m = re.search(r'\[RUF_WALD:\s*([+-]?\d+)\]', text)
    if m:
        aenderungen["ruf_wald"] = int(m.group(1))
    m = re.search(r'\[RUF_STADT:\s*([+-]?\d+)\]', text)
    if m:
        aenderungen["ruf_stadt"] = int(m.group(1))

    # Zeit parsen
    m = re.search(r'\[ZEIT:\s*(\d+)\]', text)
    if m:
        aenderungen["zeit"] = int(m.group(1))

    # Tags aus der Antwort entfernen für die saubere Darstellung
    sauber = re.sub(r'\[[\w+\-:, ]+\]', '', text).strip()

    return {
        "antwort": sauber,
        "warnung": warnung,
        "aenderungen": aenderungen,
        "fehler": None
    }


def _aenderungen_anwenden(gs: dict, aenderungen: dict):
    """Wendet geparste KI-Änderungen auf den Spielzustand an."""
    from utils.game_state import spieler, inventar_hinzufuegen, inventar_entfernen, tick_zeit, log_eintrag

    sp = spieler(gs)

    if "hp" in aenderungen:
        sp["hp"] = max(0, min(sp["hp_max"], sp["hp"] + aenderungen["hp"]))

    if "hunger" in aenderungen:
        sp["hunger"] = max(0, min(100, sp["hunger"] + aenderungen["hunger"]))

    if "durst" in aenderungen:
        sp["durst"] = max(0, min(100, sp["durst"] + aenderungen["durst"]))

    if "energie" in aenderungen:
        sp["energie"] = max(0, min(100, sp["energie"] + aenderungen["energie"]))

    if "ruf_wald" in aenderungen:
        sp["ruf_wald"] = max(0, min(100, sp["ruf_wald"] + aenderungen["ruf_wald"]))

    if "ruf_stadt" in aenderungen:
        sp["ruf_stadt"] = max(0, min(100, sp["ruf_stadt"] + aenderungen["ruf_stadt"]))

    if "items" in aenderungen:
        for item_aend in aenderungen["items"]:
            if item_aend["op"] == "+":
                inventar_hinzufuegen(gs, item_aend["item"], item_aend["menge"])
                log_eintrag(gs, f"+{item_aend['menge']} {item_aend['item']} erhalten", "item")
            else:
                inventar_entfernen(gs, item_aend["item"], item_aend["menge"])

    if "zeit" in aenderungen:
        tick_zeit(gs, aenderungen["zeit"])


def _stimmung_erkennen(text: str) -> str:
    """Erkennt die Stimmung einer NPC-Antwort."""
    text_lower = text.lower()
    if any(w in text_lower for w in ["freut", "lächelt", "lacht", "wunderbar", "gerne"]):
        return "freudig"
    elif any(w in text_lower for w in ["müde", "seufzt", "schwer", "traurig"]):
        return "traurig"
    elif any(w in text_lower for w in ["warnt", "vorsicht", "gefahr", "aufpassen"]):
        return "besorgt"
    elif any(w in text_lower for w in ["runzelt", "misstrauisch", "nein", "geh weg"]):
        return "misstrauisch"
    else:
        return "neutral"


def _fallback_antwort(aktion: str) -> dict:
    """Fallback-Antworten wenn keine KI verfügbar ist."""
    antworten = [
        "Du handelst bedächtig. Die Natur um dich herum reagiert auf deine Präsenz.",
        "Der Wald nimmt deine Aktion zur Kenntnis. Ein leises Rascheln in den Blättern.",
        "Du setzt dein Vorhaben um. Die Zeit vergeht, während du dich beschäftigst.",
        "Mit ruhiger Hand führst du aus, was du geplant hast.",
        "Die Stille des Waldes begleitet deine Handlung.",
    ]
    import random
    return {
        "antwort": random.choice(antworten) + "\n\n*(Aktiviere die KI in den Einstellungen für echte KI-Antworten)*",
        "warnung": False,
        "aenderungen": {"zeit": 30},
        "fehler": "no_ki"
    }


def _fallback_npc_dialog(npc: dict, frage: str) -> dict:
    """Fallback NPC-Dialog ohne KI."""
    status = npc.get("status", "neutral")
    name = npc["name"]

    if status == "feindlich":
        antwort = f"{name} starrt dich misstrauisch an und sagt nichts."
    elif status in ["freundlich", "vertrauter_freund"]:
        antwort = f"{name} lächelt freundlich. 'Schön, dich zu sehen.' *(KI für echte Dialoge aktivieren)*"
    else:
        antwort = f"{name} schaut dich kurz an. *(KI für echte Dialoge aktivieren)*"

    return {"antwort": antwort, "stimmung": "neutral", "fehler": "no_ki"}


def _fallback_welt() -> dict:
    return {
        "beschreibung": "Eine mystische Welt voller Geheimnisse.",
        "besonderheit": "Hier gelten eigene Regeln.",
        "startgeschichte": "Du betrittst eine neue Welt. Alles ist möglich.",
        "haupt_quest": "Das große Geheimnis",
        "haupt_quest_beschreibung": "Entdecke was diese Welt verbirgt.",
        "npc_extra": {
            "name": "Unbekannte Gestalt",
            "titel": "Mysterium",
            "persoenlichkeit": "rätselhaft",
            "beschreibung": "Eine Gestalt, über die niemand Genaueres weiß."
        },
        "geheimnis": "Tief im Herz dieser Welt liegt eine Antwort verborgen."
    }
