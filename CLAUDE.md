# Claude Video Editing – HD Sanierungstechnik + E-Book-Dachmarke

Dieses Repo ist der Schnittplatz für Marketing-Videos (Reels, Shorts, TikTok, Ads) zweier Marken:
**HD Sanierungstechnik** (Regeln unten) und die **E-Book-Dachmarke** (**READCHARGE**, alles unter `brands/ebook/`).
Claude schneidet, untertitelt, vertont und exportiert per Befehl.

## Rohmaterial
Clips werden direkt im Chat hochgeladen und landen in `/mnt/project-files/uploads/hearth/` (ohne Dateiendung).
Claude kopiert sie mit sprechendem Namen nach `input/raw/` (Typ per `ffprobe` prüfen) und arbeitet von dort.

## Ordner
- `input/raw/` – Rohclips (Baustelle, Interviews, Vorher/Nachher)
- `input/broll/` – Zusatzmaterial (Details, Drohne, Werkzeug)
- `input/referenz/` – Vorbild-Videos zum Analysieren (nur lernen, nie verwenden)
- `knowledge/` – Wissensbasis (Techniken, Werkzeuge, mit Quelle und Datum)
- `assets/brand/` – Logo, Farben, Endcard
- `assets/music/`, `assets/sfx/` – Musik und Soundeffekte (Epidemic Sound)
- `assets/fonts/` – Schriften
- `projects/<datum>-<thema>/` – ein Ordner pro Video: `brief.md`, Schnittliste, Untertitel
- `output/` – fertige Exporte (nicht im Git)
- `studio/` – **Knowledge Studio**: Web-App (Next.js + SQLite + Claude API), die YouTube-Transkripte zu einer Wissensdatenbank über Videoschnitt verarbeitet. Start: `cd studio && npm ci && npm run build && npm start`. Details: `studio/README.md`, Plan: `studio/PLAN.md`.

## Ablauf pro Video
0. Gibt es ein Vorbild-Video? Mit Skill `referenz-analyse` zerlegen und Erkenntnisse in den Brief übernehmen. **Wissensbasis lesen:** `knowledge/README.md` + passende Themen, `knowledge/quellen.md` (bekannte Quellen nicht neu recherchieren). Fehlt Wissen: gezielt recherchieren (YouTube/NoteGPT über den verbundenen Browser, sonst Websuche), kurzer Recherchebericht vor dem Schnitt.
1. Brief in `projects/<datum>-<thema>/brief.md`: Ziel, Zielgruppe, Plattform, Kernbotschaft, CTA **und Konzept** (Idee, Dramaturgie, Look, Rhythmus, Übergänge).
2. Material analysieren: `python3 scripts/analyze.py projects/<p>` → Kontaktbögen ansehen, Schnittliste (Zeitstempel + Grund).
3. Look wählen (`scripts/lookbook.py`), `edit.json` schreiben, `build.py --draft`, dann `build.py --format all --qc`.
4. QC-Bilder in `output/qc/<name>/` **ansehen** (Kontaktbogen, Übergänge, erster/letzter Frame, Ton) und die Checkliste unten durchgehen. Erst dann ist ein Video fertig.
5. Neue Erkenntnisse in `knowledge/` (Thema + `projekt-learnings.md`, Quellen in `quellen.md`) eintragen.

Vollständige Feld-Referenz für `edit.json` (Looks, Übergänge, Speed-Ramps, Zeitlupe, Kamerafahrten, Titel, Ton): `docs/STUDIO.md`.

## Werkzeuge (Hybrid: ffmpeg + Remotion)
Einmalig: `pip install -r requirements.txt` und `cd remotion && npm ci`
(in der Cloud-Umgebung „claude-editing“ passiert das automatisch).

| Schritt | Befehl |
|---|---|
| Uploads übernehmen | `python3 scripts/ingest.py` (oder `ingest.py DATEI name`) |
| Neues Projekt | `cp -r projects/_vorlage projects/<datum>-<thema>` |
| Pausen finden (Jump-Cuts) | `python3 scripts/silence.py input/raw/clip.mp4` → Segmente in `edit.json` |
| Untertitel einzeln | `python3 scripts/transcribe.py VIDEO projects/<p>` |
| Schneller Entwurf | `python3 scripts/build.py projects/<p> --draft` |
| Fertiges Video | `python3 scripts/build.py projects/<p>` → `output/<p>_9x16.mp4` |
| Anderes Format | `python3 scripts/build.py projects/<p> --format 4:5` |
| Vorlage live ansehen | `cd remotion && npm run studio` |
| Referenzvideo zerlegen | `rea-video decompose input/referenz/x.mp4 -o output/referenz/x --lang en` (Ablauf: Skill `referenz-analyse`) |
| Material analysieren | `python3 scripts/analyze.py projects/<p> [clips]` |
| Looks vergleichen | `python3 scripts/lookbook.py CLIP --at 2.0` |
| Alle Formate + QC | `python3 scripts/build.py projects/<p> --format all --qc` |
| Archivqualität | `python3 scripts/build.py projects/<p> --quality master` |
| Nur QC | `python3 scripts/qc.py output/X.mp4 --format 9:16 --timeline projects/<p>/build/timeline_9x16.json` |
| Lizenzfreie SFX / Musikbett | `python3 scripts/soundkit.py sfx` · `soundkit.py bed --len 15 --drop 6 --bpm 122` |

`build.py` macht: Segmente schneiden, Tempo/Speed-Ramp/Zeitlupe, aufs Format bringen (`reframe`: `blur` = unscharfer Hintergrund, `crop` mit `focus`), Push-in/Pull-out, Clip-Korrektur, Übergänge (xfade) mit Auto-SFX, Farblook, Fotos mit langsamem Zoom, Musik geduckt unter Sprache, Soundeffekte, Lautheit −14 LUFS, Untertitel (Whisper, Deutsch), dann Remotion: Hook-Text oben, animierte Wort-Untertitel, kinetische Titel, Endcard mit pulsierendem CTA-Button.

- Steuerdatei: `projects/<p>/edit.json` (Beispiel mit allen Feldern in `projects/_vorlage/`).
- Untertitel landen in `projects/<p>/words.json`. Fehler dort von Hand korrigieren, danach wird nicht neu erkannt (`--retranscribe` erzwingt es).
- `labels`: Fakten-Labels mit Einheit („85 % Feuchte“), ploppen auf dem gesprochenen Wort ein (`word`, sonst `at` in s). Ablauf für Erklär-Videos: Skill `erklaer-short`.
- `highlight`: Wörter, die gelb erscheinen (Zahlen automatisch). Gut für Schmerz- und Nutzenwörter.
- Marke: `assets/brand/brand.json` (Farben, Logo-Pfad z. B. `assets/brand/logo.png`).
- Nach dem Rendern Kontaktbogen prüfen: `ffmpeg -i output/X.mp4 -vf "fps=1,scale=270:-1,tile=6x3" -frames:v 1 check.png`

## E-Book-Dachmarke (`brands/ebook/`)
Eigene Marke mit eigenen Regeln – die HD-Psychologie-Regeln (Schadensbilder, „Kostenlose Schadensanalyse“) gelten dort **nicht**.
- Einstieg: `brands/ebook/README.md`; Marke `marke.md`, Look `identitaet.md`, Formate A–F `formate.md`, Strategie `strategie.md`, Ablauf `workflow.md`.
- Vererbung: `brand.json` → `genres/<genre>.json` → `books/<buch>/book.json` → `videos/<ordner>/edit.json` (Feld `"brand"` setzt Dachmarke + Ressort-Akzent).
- Neues Buch: `python3 scripts/new_book.py <slug> --titel "…" --genre <kit>`; neues Video: `python3 scripts/new_video.py <buch> <A-F> "<thema>"`; bauen wie gewohnt mit `build.py <videoordner>`.
- Bestehende Buchordner nie überschreiben; neue Genres als neues Kit in `genres/`.
- Pflichten aus dem Genre-Kit (z. B. Trading: keine Rendite-/Kursversprechen, BaFin/ESMA) gehören in jeden Brief.
- E-Book setzen (PDF, Leseprobe, Cover, Gumroad-Bilder): `python3 scripts/build_book.py brands/ebook/books/<buch>`; Layout in `brands/ebook/books/_layout/book.css`, Schriften in `assets/fonts/ebook/`.
- Performance: `books/<buch>/performance.csv`, Auswertung `python3 scripts/performance.py`.

## Psychologie-Regeln HD Sanierungstechnik (Pflicht)
- **Hook in 0–1,5 s**: stärkstes Bild zuerst (Schaden, Ergebnis, Überraschung), nie Logo-Intro.
  Hook-Text als Frage oder Spannung: „Das fand der Kunde hinter seiner Tapete…"
- **Open Loop**: Auflösung (Vorher→Nachher) erst gegen Ende, damit bis zum Schluss geschaut wird.
- **Tempo**: Schnitt alle 1,5–3 s, keine Pausen/„ähm", Jump-Cuts sind erlaubt.
- **Emotion & Vertrauen**: echte Menschen, echte Baustellen, Kundenstimmen. Sorge → Erleichterung.
- **Untertitel immer** (85 % schauen ohne Ton): groß, 1–3 Wörter pro Einblendung, Schlüsselwörter farbig.
- **Ein CTA** am Ende, konkret: „Kostenlose Schadensanalyse – Link in Bio".
- **Loop-Ende**: letzter Frame passt zum ersten, wo möglich.

## Formate
| Plattform | Format | Auflösung | Länge |
|---|---|---|---|
| Reels / TikTok / Shorts | 9:16 | 1080×1920 | 15–45 s |
| Feed | 4:5 oder 1:1 | 1080×1350 / 1080×1080 | 15–60 s |
| YouTube / Website | 16:9 | 1920×1080 | frei |

Safe Zone 9:16: oben 250 px und unten 420 px frei von Text (UI der Apps).
Export: H.264, 30 fps, AAC 48 kHz, Lautheit −14 LUFS (bei sehr spitzem Ton bis −15, damit True Peak ≤ −1,5 dB bleibt).

## Musik & Soundeffekte (Epidemic Sound Connector)
- Suche: `SearchRecordings` (Musik, `vocals: false` unter Sprache) und `SearchSoundEffects` (Whoosh, Bohrer, Pop, Ding).
- Stimmung nach Videoteil: Problem/Schaden = spannend, ruhig; Ergebnis = uplifting, hopeful. Beat-Drop auf das Vorher/Nachher.
- Länge anpassen: `EditRecording` mit `targetDurationMs` = Videolänge, dann `DownloadRecordingEdit`.
- Download: `DownloadRecording` / `DownloadSoundEffect` → nach `assets/music/` bzw. `assets/sfx/`, Track-ID im Projekt-Brief notieren (Lizenznachweis).
- Keine Low-Quality-Vorschau-MP3s im fertigen Video verwenden.
- Stand 2026-12-10: Der verbundene Epidemic-Account darf nicht herunterladen (FORBIDDEN). Bis das geklärt ist, `scripts/soundkit.py` (selbst erzeugt, lizenzfrei) nutzen und das im Brief vermerken.
- Kein Sound gewünscht → `"audio": {"silent": true}` (Video ohne Tonspur).
- Musik unter Sprache auf ca. −20 dB ducken.

## Export-Checkliste
- [ ] Hook in der ersten Sekunde sichtbar?
- [ ] Untertitel korrekt, in der Safe Zone?
- [ ] Ton −14 LUFS, Sprache klar verständlich?
- [ ] CTA + Logo am Ende?
- [ ] Würde ich selbst weiterschauen?
