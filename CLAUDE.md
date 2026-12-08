# Claude Video Editing – HD Sanierungstechnik

Dieses Repo ist der Schnittplatz für Marketing-Videos (Reels, Shorts, TikTok, Ads).
Claude schneidet, untertitelt, vertont und exportiert per Befehl.

## Rohmaterial
Clips werden direkt im Chat hochgeladen und landen in `/mnt/project-files/uploads/hearth/` (ohne Dateiendung).
Claude kopiert sie mit sprechendem Namen nach `input/raw/` (Typ per `ffprobe` prüfen) und arbeitet von dort.

## Ordner
- `input/raw/` – Rohclips (Baustelle, Interviews, Vorher/Nachher)
- `input/broll/` – Zusatzmaterial (Details, Drohne, Werkzeug)
- `assets/brand/` – Logo, Farben, Endcard
- `assets/music/`, `assets/sfx/` – Musik und Soundeffekte (Epidemic Sound)
- `assets/fonts/` – Schriften
- `projects/<datum>-<thema>/` – ein Ordner pro Video: `brief.md`, Schnittliste, Untertitel
- `output/` – fertige Exporte (nicht im Git)

## Ablauf pro Video
1. Brief in `projects/<datum>-<thema>/brief.md`: Ziel, Zielgruppe, Plattform, Kernbotschaft, CTA.
2. Rohmaterial sichten, beste Momente als Schnittliste notieren (Zeitstempel + Grund).
3. Rohschnitt → Untertitel → Musik/SFX → Branding → Export.
4. Vor dem Export die Checkliste unten durchgehen.

## Psychologie-Regeln (Pflicht)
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
Export: H.264, 30 fps, AAC 48 kHz, Lautheit −14 LUFS.

## Musik & Soundeffekte (Epidemic Sound Connector)
- Suche: `SearchRecordings` (Musik, `vocals: false` unter Sprache) und `SearchSoundEffects` (Whoosh, Bohrer, Pop, Ding).
- Stimmung nach Videoteil: Problem/Schaden = spannend, ruhig; Ergebnis = uplifting, hopeful. Beat-Drop auf das Vorher/Nachher.
- Länge anpassen: `EditRecording` mit `targetDurationMs` = Videolänge, dann `DownloadRecordingEdit`.
- Download: `DownloadRecording` / `DownloadSoundEffect` → nach `assets/music/` bzw. `assets/sfx/`, Track-ID im Projekt-Brief notieren (Lizenznachweis).
- Keine Low-Quality-Vorschau-MP3s im fertigen Video verwenden.
- Musik unter Sprache auf ca. −20 dB ducken.

## Export-Checkliste
- [ ] Hook in der ersten Sekunde sichtbar?
- [ ] Untertitel korrekt, in der Safe Zone?
- [ ] Ton −14 LUFS, Sprache klar verständlich?
- [ ] CTA + Logo am Ende?
- [ ] Würde ich selbst weiterschauen?
