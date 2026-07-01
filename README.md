# 🌲 Waldpfade — KI-gestütztes RPG

Ein browserbasiertes Text-RPG im Pixel-Art-Stil, entwickelt mit Python & Streamlit.
Du lebst in einem Wald nahe einer Stadt, redest mit NPCs, sammelst Ressourcen, craftst Gegenstände und erlebst eine von der KI erzählte Geschichte.

---

## Features

- **Freie Aktionseingabe** — schreibe was du tun willst, die KI (Claude) reagiert
- **Pixel-Art Sprites** — algorithmisch generierte Charaktere, Tiere, Gebäude, Pflanzen
- **NPCs mit Gedächtnis** — Beziehungssystem, Dialoge, Quests, Tauschhandel
- **Mehrere Welten** — wechsle zwischen Welten, alles wird getrennt gespeichert
- **Crafting-System** — stelle Gegenstände aus Materialien her
- **Tag/Nacht, Jahreszeiten, Wetter** — beeinflusst das Spielgeschehen
- **Vollständige Speicherung** — Spielstand, NPCs, Tagebuch, Achievements

---

## Installation & Start

### 1. Repository klonen
```bash
git clone https://github.com/DEIN-NAME/waldpfade.git
cd waldpfade
```

### 2. Abhängigkeiten installieren
```bash
pip install -r requirements.txt
```

### 3. API-Key eintragen
```bash
cp .env.example .env
```
Öffne `.env` und ersetze `sk-ant-DEIN-KEY-HIER` mit deinem echten Anthropic API-Key.
Einen Key bekommst du kostenlos auf [console.anthropic.com](https://console.anthropic.com).

### 4. Spiel starten
```bash
streamlit run app.py
```

---

## Auf Streamlit Cloud deployen

1. Repo auf GitHub hochladen
2. Auf [share.streamlit.io](https://share.streamlit.io) einloggen
3. "New app" → dein Repo auswählen → `app.py` als Hauptdatei
4. Unter **Secrets** folgendes eintragen:
```
ANTHROPIC_API_KEY = "sk-ant-dein-key"
```
5. Deploy klicken — fertig!

---

## Projektstruktur

```
waldpfade/
├── app.py                  # Streamlit-Hauptanwendung
├── requirements.txt        # Python-Abhängigkeiten
├── .env.example            # Vorlage für API-Key
├── .gitignore              # Git-Ausschlüsse
├── README.md               # Diese Datei
├── saves/                  # Spielstände (wird automatisch erstellt)
└── utils/
    ├── sprites.py          # Pixel-Art Sprite-Generator
    ├── game_state.py       # Spielzustand & Speicherung
    ├── ki.py               # Claude KI-Integration
    ├── map_renderer.py     # RPG-Karten-Renderer
    └── scene_renderer.py   # Szenen-Renderer (Pokémon-Stil)
```

---

## Technologien

- **Python 3.10+**
- **Streamlit** — Web-Interface
- **Anthropic Claude API** — KI-Spielleitung & NPC-Dialoge
- **Pillow** — Pixel-Art Grafikgenerierung
- **python-dotenv** — Umgebungsvariablen

---

*Schulprojekt — Informatik 2026*
