"""
Waldpfade — KI-Integration (Google Gemini)
Verbindet das Spiel mit der Gemini API für dynamische Spielleitung.
"""

import re
import os
import json
from typing import Optional

try:
    import google.generativeai as genai
    GEMINI_VERFUEGBAR = True
except ImportError:
    GEMINI_VERFUEGBAR = False


def ki_verfuegbar(api_key: str) -> bool:
    """Prüft ob die KI einsatzbereit ist."""
    return GEMINI_VERFUEGBAR and bool(api_key and len(api_key) > 10)


def _get_model(api_key: str):
    """Gibt ein konfiguriertes Gemini-Modell zurück."""
    genai.configure(api_key=api_key)
    # gemini-2.0-flash-lite hat höhere kostenlose Limits (30 RPM statt 15)
    return genai.GenerativeModel("gemini-2.0-flash-lite")


def _generate_with_retry(model, prompt: str, max_versuche: int = 3) -> str:
    """Führt eine Anfrage mit automatischem Retry bei Rate-Limit durch."""
    import time
    for versuch in range(max_versuche):
        try:
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            fehler = str(e).lower()
            if "quota" in fehler or "limit" in fehler or "429" in fehler:
                if versuch < max_versuche - 1:
                    time.sleep(5 + versuch * 5)
                    continue
            raise e
    raise Exception("Rate limit nach mehreren Versuchen")


def aktion_ausfuehren(aktion: str, kontext: str, api_key: str,
                       gespraeche_history: list = None) -> dict:
    """
    Sendet eine Spieleraktion an Gemini und gibt die Antwort zurück.

    Rückgabe:
    {
        "antwort": str,
        "warnung": bool,
        "aenderungen": dict,
        "fehler": str | None
    }
    """
    if not ki_verfuegbar(api_key):
        return _fallback_antwort(aktion)

    try:
        model = _get_model(api_key)

        # Gesprächshistorie aufbauen
        history_text = ""
        if gespraeche_history:
            for eintrag in gespraeche_history[-6:]:
                history_text += f"\nSpieler: {eintrag['aktion']}\nSpielleiter: {eintrag['antwort']}"

        prompt = f"{kontext}\n\n{history_text}\n\nSpieler: {aktion}\nSpielleiter:"

        antwort_text = _generate_with_retry(model, prompt)
        return _parse_antwort(antwort_text)

    except Exception as e:
        fehler = str(e)
        if "API_KEY" in fehler.upper() or "invalid" in fehler.lower():
            return {
                "antwort": "❌ Gemini API-Key ungültig. Bitte überprüfe deinen Key in den Einstellungen.",
                "warnung": False,
                "aenderungen": {},
                "fehler": "auth_error"
            }
        elif "quota" in fehler.lower() or "limit" in fehler.lower():
            return {
                "antwort": "⏳ Zu viele Anfragen. Bitte einen Moment warten.",
                "warnung": False,
                "aenderungen": {},
                "fehler": "rate_limit"
            }
        else:
            return {
                "antwort": f"Die KI ist gerade nicht erreichbar. ({fehler[:60]})",
                "warnung": False,
                "aenderungen": {},
                "fehler": fehler
            }


def npc_dialog(npc: dict, spieler_frage: str, kontext: str, api_key: str,
               dialog_history: list = None) -> dict:
    """Lässt einen NPC auf eine Spielerfrage antworten."""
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
        model = _get_model(api_key)

        history_text = ""
        if dialog_history:
            for d in dialog_history[-4:]:
                history_text += f"\nSpieler: {d['frage']}\n{npc['name']}: {d['antwort']}"

        prompt = f"{npc_kontext}\n{history_text}\n\nSpieler: {spieler_frage}\n{npc['name']}:"

        antwort = _generate_with_retry(model, prompt)

        return {
            "antwort": antwort,
            "stimmung": _stimmung_erkennen(antwort),
            "fehler": None
        }

    except Exception as e:
        return _fallback_npc_dialog(npc, spieler_frage)


def welt_generieren(welt_name: str, biom_beschreibung: str, api_key: str) -> dict:
    """Lässt Gemini eine neue Welt generieren."""
    if not ki_verfuegbar(api_key):
        return _fallback_welt()

    try:
        model = _get_model(api_key)

        prompt = f"""Erstelle eine Spielwelt für das RPG "Waldpfade":
Name: {welt_name}
Biom: {biom_beschreibung}

Antworte NUR mit einem JSON-Objekt, kein Markdown:
{{
  "beschreibung": "Kurze atmosphärische Beschreibung (2 Sätze)",
  "besonderheit": "Was macht diese Welt einzigartig?",
  "startgeschichte": "Einleitungstext (3-4 Sätze)",
  "haupt_quest": "Name der Hauptquest",
  "haupt_quest_beschreibung": "Worum geht es?",
  "npc_extra": {{
    "name": "Name eines einzigartigen NPC",
    "titel": "Beruf/Rolle",
    "persoenlichkeit": "Persönlichkeit",
    "beschreibung": "Wer ist diese Person?"
  }},
  "geheimnis": "Ein Geheimnis das der Spieler entdecken kann"
}}"""

        text = _generate_with_retry(model, prompt)
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        return json.loads(text)

    except Exception as e:
        return _fallback_welt()


def _parse_antwort(text: str) -> dict:
    """Parst die KI-Antwort und extrahiert Spielzustandsänderungen."""
    warnung = text.startswith("⚠️") or "WARNUNG" in text[:30]

    aenderungen = {}

    for match in re.finditer(r'\[([+-])Item: ([^,]+),\s*(\d+)\]', text):
        op, item, menge = match.group(1), match.group(2).strip(), int(match.group(3))
        if "items" not in aenderungen:
            aenderungen["items"] = []
        aenderungen["items"].append({"op": op, "item": item.lower(), "menge": menge})

    m = re.search(r'\[HP:\s*([+-]?\d+)\]', text)
    if m:
        aenderungen["hp"] = int(m.group(1))

    m = re.search(r'\[HUNGER:\s*([+-]?\d+)\]', text)
    if m:
        aenderungen["hunger"] = int(m.group(1))

    m = re.search(r'\[DURST:\s*([+-]?\d+)\]', text)
    if m:
        aenderungen["durst"] = int(m.group(1))

    m = re.search(r'\[ENERGIE:\s*([+-]?\d+)\]', text)
    if m:
        aenderungen["energie"] = int(m.group(1))

    m = re.search(r'\[RUF_WALD:\s*([+-]?\d+)\]', text)
    if m:
        aenderungen["ruf_wald"] = int(m.group(1))

    m = re.search(r'\[RUF_STADT:\s*([+-]?\d+)\]', text)
    if m:
        aenderungen["ruf_stadt"] = int(m.group(1))

    m = re.search(r'\[ZEIT:\s*(\d+)\]', text)
    if m:
        aenderungen["zeit"] = int(m.group(1))

    sauber = re.sub(r'\[[\w+\-:, ]+\]', '', text).strip()

    return {
        "antwort": sauber,
        "warnung": warnung,
        "aenderungen": aenderungen,
        "fehler": None
    }


def _aenderungen_anwenden(gs: dict, aenderungen: dict):
    """Wendet geparste KI-Änderungen auf den Spielzustand an."""
    from utils.game_state import (spieler, inventar_hinzufuegen,
                                   inventar_entfernen, tick_zeit, log_eintrag)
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
    import random
    antworten = [
        "Du handelst bedächtig. Die Natur um dich herum reagiert auf deine Präsenz.",
        "Der Wald nimmt deine Aktion zur Kenntnis. Ein leises Rascheln in den Blättern.",
        "Du setzt dein Vorhaben um. Die Zeit vergeht, während du dich beschäftigst.",
        "Mit ruhiger Hand führst du aus, was du geplant hast.",
        "Die Stille des Waldes begleitet deine Handlung.",
    ]
    return {
        "antwort": random.choice(antworten) + "\n\n*(KI nicht aktiv — Gemini API-Key in den Einstellungen eintragen)*",
        "warnung": False,
        "aenderungen": {"zeit": 30},
        "fehler": "no_ki"
    }


def _fallback_npc_dialog(npc: dict, frage: str) -> dict:
    status = npc.get("status", "neutral")
    name = npc["name"]
    if status == "feindlich":
        antwort = f"{name} starrt dich misstrauisch an und sagt nichts."
    elif status in ["freundlich", "vertrauter_freund"]:
        antwort = f"{name} lächelt freundlich. *(Gemini API-Key aktivieren für echte Dialoge)*"
    else:
        antwort = f"{name} schaut dich kurz an. *(Gemini API-Key aktivieren für echte Dialoge)*"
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
