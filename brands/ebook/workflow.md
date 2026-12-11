# Produktions-Workflow (wiederverwendbar für jedes Buch)

Zwei Ebenen: **einmal pro Buch** (Kampagne) und **einmal pro Video** (Produktion). Das Schnittstudio (`docs/STUDIO.md`) bleibt die eine Render-Maschine für alle Marken.

## A. Neues Buch (einmalig, ~1 Arbeitssitzung)
| # | Schritt | Ergebnis | Werkzeug |
|---|---|---|---|
| 1 | Buch anlegen | `books/<slug>/` | `python3 scripts/new_book.py <slug> --titel "…" --genre <kit>` |
| 2 | Buch analysieren (Manuskript/PDF hochladen) | `01-buch.md`: Inhalt, 10 stärkste Erkenntnisse, USPs, Zitate | Claude liest das Buch |
| 3 | Zielgruppe | `02-zielgruppe.md`: Schmerz in ihren Worten, Suchbegriffe | Websuche, Kommentare ähnlicher Accounts |
| 4 | Genre-Recherche (nur wenn Genre neu oder Wissen veraltet) | Einträge in `knowledge/` + `quellen.md` | YouTube → NoteGPT über den Browser des Nutzers, sonst Websuche |
| 5 | Marketingstrategie | `03-strategie.md`: Kernbotschaft, Formatmix, Launch-Bogen, Lead-Magnet | `strategie.md`, Genre-Kit |
| 6 | Visuelles Konzept | `04-visuell.md` + Lookbook | `scripts/lookbook.py`, Genre-Kit |
| 7 | Ideen-Backlog | `05-ideen.md`: 20–30 Videoideen mit je 3 Hooks | `formate.md` Hook-Baukasten |
| 8 | Plan | `06-plan.md`: erste 4 Wochen | Wochenplan aus `strategie.md` |
| 9 | Buch selbst schreiben (falls kein Manuskript) | `manuskript/*.md` (Namensschema siehe `scripts/build_book.py`) | Claude schreibt, Fakten mit Quellen |
| 10 | Buch + Leseprobe setzen | `output/books/<slug>/`: PDF, Leseprobe-PDF, Cover, Gumroad-Bilder | `python3 scripts/build_book.py brands/ebook/books/<slug>` |
**Freigabe durch den Nutzer** nach Schritt 6 (Look) und 8 (Plan).

## B. Pro Video (12 Schritte)
| # | Schritt | Wie |
|---|---|---|
| 1 | Idee aus Backlog wählen | `05-ideen.md` |
| 2 | Projekt anlegen | `python3 scripts/new_video.py <buch> <A-F> "<thema>"` → `brief.md` + `edit.json` mit Marke, Ressort-Akzent, Look |
| 3 | Skript + 3 Hooks | `brief.md` (Beat-Sheet aus `formate.md`) |
| 4 | Szenenplan | Tabelle im Brief: Zeit, Bild, Text, Ton, Warum |
| 5 | Material | Eigenmaterial-Kit → kuratiert Pexels/Unsplash → Typo-Tafeln; `scripts/ingest.py`, `scripts/analyze.py` |
| 6 | Stimme (nur C/A) | Standard text-first; sonst feste lizenzierte KI-Markenstimme, gekennzeichnet (kein Gesicht, keine Stimme des Inhabers) |
| 7 | Musik + SFX | Stimmung aus Genre-Kit; Epidemic Sound (sobald Download freigeschaltet) oder `scripts/soundkit.py` |
| 8 | Schnitt + Animation | `edit.json` (Segmente, Titel, Übergänge) → `build.py --draft` |
| 9 | Color Grading | Look aus Genre-Kit, `correct` pro Clip |
| 10 | Untertitel | Whisper → `words.json` korrigieren, `highlight` = Schlüsselwörter |
| 11 | Render | `python3 scripts/build.py <videoordner> --qc` (9:16; `--format all` für Feed/YouTube) |
| 12 | Kontrolle | QC-Bilder ansehen + Checkliste im Brief; erst dann fertig |
Danach: Eintrag in `06-plan.md`, nach 7 Tagen Zahlen in `performance.csv`.

## C. Monatlich
1. `python3 scripts/performance.py` → stärkste/schwächste Formate und Hook-Typen.
2. Entscheidungen in `knowledge/projekt-learnings.md` festhalten (was verdoppeln, was streichen).
3. Trend-Check: nur neue Quellen recherchieren (`knowledge/quellen.md` vorher prüfen).

## Effizienz-Regeln
- Ein Skript → drei Plattformen. Ein Videoordner → mehrere Hook-Varianten (Kopie mit anderem `hook`) für Tests.
- Bewährte Szenen (Endcard, Kicker, Typo-Tafeln) kommen aus der Vorlage, nicht aus Handarbeit.
- Batch-Produktion: 5 Videos eines Buchs am Stück (gleicher Look, gleiche Musikwelt), dann Ressort wechseln.
