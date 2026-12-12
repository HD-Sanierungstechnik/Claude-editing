---
name: referenz-analyse
description: Referenzvideo (Reel, TikTok, Ad, Imagefilm) mit rea-video Szene für Szene zerlegen und die Erkenntnisse in Brief und edit.json eines HD-Sanierungstechnik-Projekts übertragen. Nutzen, wenn der Nutzer ein Vorbild-Video schickt, fragt „wie wurde das gemacht / ist das KI / so etwas will ich auch“, oder vor einem neuen Reel Referenzen analysiert werden sollen.
---

# Referenz-Analyse im Schnittplatz

Werkzeug: `rea-video` (CLI, über `requirements.txt` installiert) plus der Original-Skill
`.claude/skills/rea-video/SKILL.md` (chinesisch, enthält den vollständigen Ablauf und alle Regeln für
die Bildprüfung). Hintergrund und Grenzen: `knowledge/rea-video.md`.

Ziel ist **lernen, nicht kopieren**: Aufbau, Tempo, Hook, Untertitel-Stil, Musik-Timing übernehmen,
aber nie fremdes Material, fremde Musik oder fremde Personen.

## Ablauf

1. **Bereitstellen.** Referenz nach `input/referenz/<kurzname>.mp4` kopieren (Uploads aus
   `/mnt/project-files/uploads/hearth/`, Typ per `ffprobe` prüfen). Möglichst die Originaldatei, nicht
   eine mehrfach neu komprimierte Kopie: dann ist die Erkennung echt/KI deutlich sicherer.
2. **Prüfen, ob installiert:** `rea-video --help`. Fehlt es: `pip install -r requirements.txt`.
   Einmalig `rea-video prefs lang en` (das Tool kann nur Englisch oder Chinesisch, Claude fasst
   auf Deutsch zusammen).
3. **Zerlegen** (läuft offline, ca. 1 min pro 10 s Video):
   ```bash
   rea-video decompose input/referenz/<kurzname>.mp4 -o output/referenz/<kurzname> --lang en
   rea-video summary output/referenz/<kurzname>/breakdown.json
   ```
   Englische Einblendungen: `--ocr-lang en`. Mit Gemini-Schlüssel in `.env`
   (`GEMINI_API_KEY=…`, nie ins Git): `rea-video --env-file .env decompose … --vlm`.
4. **Selbst hinschauen (Pflicht).** Claude kann Bilder sehen und ersetzt damit das Vision-Modell:
   `rea-video review output/referenz/<kurzname>`, die Bilder aus `review_tasks.json` ansehen,
   `review_answers.json` ausfüllen (Regeln: `.claude/skills/rea-video/references/review.md`), dann
   `rea-video apply-review output/referenz/<kurzname> --by claude`.
5. **Lesen, sparsam:** zuerst `VIDEO.md`, dann `video/timeline.md` und `video/rhythm.md`. Nicht
   `breakdown.json` lesen (riesig).
6. **Übersetzen ins Projekt.** In `projects/<p>/brief.md` einen Abschnitt `## Referenz` ergänzen:

   | Was die Referenz macht | Messwert | Übernehmen für uns |
   |---|---|---|
   | Hook (erste 1,5 s) | | |
   | Schnitt-Tempo (Ø Szenenlänge) | | Studio-Regel: 1,5–3 s |
   | Open Loop / Auflösung | | |
   | Untertitel-Stil (Wörter pro Einblendung, Farbe, Animation) | | |
   | Musik (Stimmung, BPM, Drop-Zeitpunkt) | | Epidemic-Suche danach |
   | Soundeffekte (wo, worauf) | | |
   | CTA / Ende / Loop | | |

   Dann konkrete Werte in `edit.json` setzen (Segmentlängen, `highlight`-Wörter, Hook-Text).
   Jede übernommene Technik gegen die Psychologie-Regeln in `CLAUDE.md` prüfen.
7. **Dem Nutzer berichten** (Deutsch, kurz): Was ist echt gefilmt / KI / Grafik, die 3 stärksten
   Tricks der Referenz und wie wir sie in unserem Video umsetzen. `report.html` kann als Anhang
   mitgeschickt werden (englisch).
8. **Lernen festhalten:** Wirklich neue Techniken mit Quelle und Datum in `knowledge/` eintragen.

## Grenzen

- Auf Plattform-Downloads (TikTok/Instagram neu komprimiert) ist die Echt/KI-Erkennung ohne
  Bildprüfung nur ca. 89 % genau. Schritt 4 nie auslassen.
- Gesichtserkennung lädt ihr Modell von einer in der Cloud gesperrten Adresse; sie fällt automatisch
  auf eine einfachere Methode zurück. Kein Fehler.
- `remake`, `remake-run`, `capsule-*` erzeugen mit bezahlten KI-Modellen Videos: nur auf
  ausdrücklichen Wunsch und erst nach `--dry-run`.
