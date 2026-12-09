# Knowledge Studio – AI Video Editing

Persönliche Wissensdatenbank für professionellen Videoschnitt. YouTube-Transkripte
einfügen oder als Datei hochladen → Claude extrahiert Techniken, Arbeitsschritte,
Tipps und Fachbegriffe mit wörtlichen Belegstellen → alles landet dauerhaft in einer
durchsuchbaren, verknüpften Wissensdatenbank mit KI-Assistent.

Technischer Plan & Architektur: [PLAN.md](PLAN.md)

## Starten (lokal)

Voraussetzung: Node.js 20 oder neuer.

```bash
cd studio
npm ci
npm run build
npm start            # → http://localhost:3000
```

Für die Entwicklung: `npm run dev`.

Danach in der App unter **Einstellungen** den Claude-API-Schlüssel eintragen
(console.anthropic.com → API Keys). Alternativ `.env.example` nach `.env` kopieren
und `ANTHROPIC_API_KEY` setzen.

## Daten

- Alles liegt in `studio/data/` (SQLite-Datenbank + Originaldateien). Sicherung = Ordner kopieren
  oder in der App unter Einstellungen → Export (JSON).
- Anderer Speicherort: `STUDIO_DATA_DIR=/pfad`.

## Online betreiben

Die App braucht einen dauerhaft laufenden Node-Prozess und eine persistente Festplatte
(z. B. Railway/Render/Fly.io mit Volume oder ein eigener Server). Serverless-Hosting
(Vercel) passt nicht, weil die Analyse im Hintergrund läuft und SQLite eine Platte braucht.

```bash
docker build -t knowledge-studio .
docker run -p 3000:3000 -v studio-data:/app/data \
  -e ANTHROPIC_API_KEY=sk-ant-… -e STUDIO_PASSWORD=geheim knowledge-studio
```

`STUDIO_PASSWORD` schaltet einen Passwortschutz für die ganze App ein – online Pflicht.

## Tests

```bash
npm test          # Transkript-Bereinigung, Zitatsuche, Duplikat-Hash
npm run typecheck
```

Ende-zu-Ende ohne API-Kosten: `STUDIO_FAKE_AI=1 npm start` ersetzt Claude durch eine
feste Test-Analyse (nur für Entwicklung).
