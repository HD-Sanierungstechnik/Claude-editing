# AI Video Editing Knowledge Studio – Technischer Entwicklungsplan

## 1. Ausgangslage (Repository-Analyse)

Das Repo `claude-editing` ist bisher der Schnittplatz für Marketing-Videos:
Python-Skripte (`scripts/` – ffmpeg-Schnitt, Whisper-Untertitel, Musik-Ducking),
eine Remotion-Vorlage (`remotion/` – Hook, animierte Untertitel, Endcard) und
`CLAUDE.md` mit den Psychologie-Regeln für Reels. Es gab **keine Web-App, keine
Datenbank und keine API-Anbindung**.

Das Knowledge Studio entsteht deshalb als eigenständige App im Ordner `studio/`,
ohne die bestehende Pipeline anzufassen. Später kann es die Pipeline „füttern“
(siehe Phase 6).

## 2. Architektur-Entscheidungen

| Thema | Entscheidung | Warum |
|---|---|---|
| App | Next.js 16 (App Router, TypeScript), ein Prozess für Oberfläche + API | Eine Codebasis, Server-Komponenten lesen direkt aus der DB, einfach zu hosten |
| Datenbank | SQLite (better-sqlite3, WAL) in `studio/data/studio.db` | Dauerhaft auf der Platte, kein DB-Server nötig, Backup = Datei kopieren. Alle SQL-Zugriffe liegen in `src/lib/*` → Umzug auf Postgres möglich |
| Volltextsuche | SQLite FTS5 (`transcripts_fts`, `items_fts`) | Schnelle Suche über Titel, Themen, Inhalte, Erkenntnisse – ohne Zusatzdienst |
| KI | Claude API (Opus 5.5 Standard, Sonnet/Haiku wählbar) | Sehr lange Kontexte (1 Mio. Tokens → ganze Transkripte in einer Anfrage), Structured Outputs (garantiert gültiges JSON), sehr gute Quellentreue |
| Analyse-Ausgabe | JSON-Schema (Zod → Structured Outputs), Streaming | Keine kaputten Antworten, keine Timeouts bei langen Videos |
| Hintergrundjobs | Warteschlange im Server-Prozess, Status in der DB | Import blockiert nie; nach Neustart werden offene Aufträge fortgesetzt |
| Uploads | Pro Datei eine Anfrage, Typ-Whitelist + Signaturprüfung, 50 MB Limit, Original wird gespeichert | Sicher, klare Rückmeldung je Datei, Quelle bleibt nachvollziehbar |

## 3. Datenmodell

```
transcripts        Transkript (Rohtext, bereinigter Text, Zeitmarken-Segmente, Hash, Status, Analyse-Metadaten)
analysis_runs      Protokoll jeder Analyse (Modell, Tokens, Dauer, Rohantwort, Fehler)
categories         15 feste Kategorien (Cutting … Workflow & Productivity)
knowledge_items    Eine Erkenntnis (Technik/Ablauf/Tipp/Konzept/Werkzeug/Fehler), quellenübergreifend
evidence           Was EINE Quelle zu einer Erkenntnis sagt: Aussage, Schritte, Werkzeuge,
                   Schwierigkeit, klar/unklar, Originalzitate mit Zeichenposition + Videosekunde
item_relations     Verknüpfungen: verwandt | Variante (anderer Ansatz) | Widerspruch
terms/term_sources Fachbegriffe & Werkzeuge mit Erklärung je Quelle
syntheses          Konsolidierte Wissensseite pro Kategorie (mit Quellenliste)
chats/chat_messages Verlauf des Wissensassistenten
settings           API-Schlüssel (optional), Modelle, Gründlichkeit, Sprache
```

**Duplikate:** Transkripte über SHA-256 des normalisierten Textes (unabhängig von
Leerzeichen/Groß-Klein). Erkenntnisse: Claude bekommt bei jeder Analyse die Liste
vorhandener Einträge und entscheidet `new | same | variant | contradicts`; zusätzlich
werden gleichnamige Einträge derselben Kategorie zusammengeführt. Varianten und
Widersprüche werden **nie** zusammengeführt, sondern als eigene Einträge mit
Verknüpfung gespeichert.

**Quellentreue:** Jedes Zitat wird im Originaltext gesucht (robust gegen Satzzeichen
und Zeilenumbrüche). Gefunden → Position + Videosekunde (YouTube-Deeplink).
Nicht gefunden → sichtbar als „nicht belegt“ markiert. Unklare Aussagen werden
von Claude mit `certainty = unclear` + Begründung gekennzeichnet.

## 4. Ablauf einer Analyse

1. Upload → Text extrahieren (TXT/MD/PDF/DOCX/SRT/VTT oder eingefügt)
2. Bereinigen: YouTube-Zeitmarken entfernen, aber als Segmente merken; Absätze bilden
3. Duplikatprüfung → Speichern → Status `queued`
4. Worker: Transkript (ab ~250.000 Zeichen in Teilen) + vorhandenes Wissen an Claude
5. Ergebnis validieren (Zod), Zitate verorten, Erkenntnisse zusammenführen/verknüpfen,
   Volltextindex aktualisieren – alles in einer Transaktion
6. Status `done` (oder `error` mit verständlicher Meldung → „Erneut analysieren“)

## 5. Phasen

| Phase | Inhalt | Stand |
|---|---|---|
| 1 | Transkript-Upload & Import (Einfügen, Mehrfach-Upload, alle Formate, YouTube-Link, Duplikate) | ✅ umgesetzt |
| 2 | Automatische Analyse & Wissensextraktion mit Zitat-Belegen, Unklar-Markierung | ✅ umgesetzt |
| 3 | Dauerhafte Wissensdatenbank mit 15 Kategorien, Glossar, Verknüpfungen | ✅ umgesetzt |
| 4 | Bibliothek: Suche, Filter, Status, Detailseite, erneut analysieren, löschen, Original-Download | ✅ umgesetzt |
| 5 | KI-Wissensassistent (nur eigene Quellen, Zitate verlinkt) + konsolidierte Wissensseiten | ✅ Grundversion |
| 6 | Erweiterungen (siehe unten) | geplant |

### Phase 6 – nächste sinnvolle Ausbaustufen
- **YouTube-Link genügt:** Transkript automatisch laden (ohne Kopieren).
- **Semantische Suche** (Embeddings) für den Assistenten, sobald die DB > ~1.000 Erkenntnisse hat.
- **Lernpfade:** Techniken nach Schwierigkeitsgrad als Übungsplan.
- **Brücke zur Schnitt-Pipeline:** Erkenntnisse als Regeln in `CLAUDE.md`/`edit.json`
  übernehmen (z. B. „Speed Ramp auf Vorher/Nachher-Schnitt“).
- **Online-Betrieb:** Docker-Image auf einem Server mit Volume, Login (aktuell: Passwortschutz per `STUDIO_PASSWORD`).
- **Mobile Navigation** und Teilen einzelner Wissensseiten.
