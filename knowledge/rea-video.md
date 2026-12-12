# rea-video: Referenzvideos rückwärts analysieren

- **Quelle:** https://github.com/JuneYaooo/rea-video (Website reavideo.ai), Apache-2.0, ca. 18 k Sterne
- **Stand:** 12.12.2026, Commit `79840bd`, Version 0.1.0
- **Eingebunden als:** CLI über `requirements.txt`, Original-Skill in `.claude/skills/rea-video/`,
  Studio-Ablauf in `.claude/skills/referenz-analyse/`

## Was es macht

Zerlegt ein Video Szene für Szene und sagt pro Szene, wie sie entstanden ist: echt gefilmt,
KI-generiert, Avatar, 3D, Code/Template (z. B. Remotion), Bildschirmaufnahme oder Foto mit Zoom.
Dazu: Schnittpunkte und Tempo, Untertitel mit Zeiten (Export als SRT/ASS), Texteinblendungen,
Sticker, Musik (BPM, Bibliothek oder KI), Soundeffekte und worauf sie fallen, bei echten Aufnahmen
Kamera, Licht (12 Lichtsetups mit Ausrüstung) und Farblook. Am Ende ein Plan, wie man es nachbaut.

Ausgabe pro Video:
- `report.html` / `report.md`: lesbarer Bericht (englisch oder chinesisch)
- `VIDEO.md` + `video/`: gestufte Kurzfassung für Claude (spart Tokens: erst Karte, dann Timeline,
  dann einzelne Szenen)
- `storyboard.jpg`, `audio.png`, `shots/`, `stems/` (Stimme, Musik, Effekte getrennt)

## Wie es arbeitet

1. Video in Szenen schneiden, Ton in Stimme / Musik / Effekte trennen (UVR MDX-Net, BandIt v2;
   Modelle ca. 220 MB, werden beim ersten Lauf nach `~/.cache/rea-video/models/` geladen).
2. Belege sammeln: Bildrate, Sensorrauschen, ob das Bild sich wie eine flache Ebene bewegt,
   KI-Kennzeichnung in den Metadaten, OCR für Text.
3. Entscheiden: harte Belege schlagen „sieht aus wie“. Unsichere Szenen werden markiert.
4. Prüfung durch Augen: Ein Vision-Modell (Gemini, optional) oder der Agent selbst schaut die
   markierten Szenen an (`review` → `apply-review`). Claude kann das ohne Schlüssel.

## Genauigkeit (laut Projekt, eval/RESULTS.md)

| | Originaldateien | Neu komprimierte Downloads |
|---|---|---|
| Nur Werkzeuge (offline, gratis) | 98–99 % | 88,6 % |
| + Bildprüfung durch Agent | 99,6–99,8 % | 100 % |

Folgerung für uns: Bei Instagram/TikTok-Downloads immer die Bildprüfung machen.

## Eigener Test (12.12.2026)

`video-setup/testvideo_9x16.mp4` (11,5 s, von unserer eigenen Pipeline gebaut): 5 Szenen in 73 s
erkannt, Urteil „81 % Code/Template, 19 % Foto mit Zoom, 5 Untertitelzeilen, 1 Soundeffekt auf
Texteinblendung“. Das stimmt mit dem Bau (Remotion + Foto-Zoom) überein.

## Für unsere Reels nützlich

- Hook, Schnitt-Tempo und Untertitel-Stil erfolgreicher Handwerker-/Sanierungs-Reels messen statt
  schätzen.
- Musik-BPM und Drop-Zeitpunkt der Referenz als Suchvorgabe für Epidemic Sound.
- Prüfen, ob Konkurrenz-Videos KI-Material nutzen (Glaubwürdigkeit: wir setzen auf echte Baustellen).
- Code-/Template-Szenen lassen sich direkt als Remotion-Szene nachbauen (`video/rhythm.md`).

## Grenzen und Hinweise

- Berichte nur auf Englisch oder Chinesisch; Claude fasst auf Deutsch zusammen.
- Agent-Skill-Text und Fähigkeitstabellen sind chinesisch (für Claude kein Problem).
- In der Cloud-Umgebung ist der Download des Gesichtserkennungs-Modells gesperrt
  (media.githubusercontent.com); das Tool fällt still auf eine einfachere Methode zurück.
- Optional: lokale Spracherkennung (`rea-video[asr]`, ca. 160 MB) für Videos ohne eingebrannte
  Untertitel. Für uns reicht meist Whisper aus `scripts/transcribe.py`.
- Optional: `GEMINI_API_KEY` für ein Vision-Modell. Nicht nötig, weil Claude die Bilder selbst prüft.
- Nachbau-Befehle (`remake`, `remake-run`) rufen bezahlte KI-Videomodelle auf: nur auf Wunsch.
- Rechtlich: nur Struktur und Technik lernen, nie fremdes Material, Musik oder Personen verwenden.
