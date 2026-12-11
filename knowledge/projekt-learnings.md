# Projekt-Learnings

## 2026-12-10 – Studio-Demo (Testvideo, synthetisches Material)
- Ausgangsmaterial war ein Pipeline-Testclip (Testbilder mit eingebranntem Text, kein echter Ton) → Untertitel/Hook aus, Originalton auf 0.
- **Einstiegspunkte genau prüfen:** Text im Material wechselt nicht exakt auf dem Szenenwechsel; erster Durchgang zeigte „SCHIMMEL ÜBERALL“ noch im Folgeclip. Kontaktbogen mit 4 Bildern/s (QC) deckt das auf.
- **Endcard-Durchscheinen:** 90 % Markenfarbe reichte nicht, das letzte Bild war lesbar. Lösung: Backdrop-Blur + 93 %.
- **Push-in auf Text:** Zoom > 1,1 schneidet Textzeilen am Rand an → bei Text im Bild höchstens 1,08–1,12, QC-Kontaktbogen prüfen.
- **Rampe in einen Flash** verschluckt den Inhalt der Rampe; wichtige Info vor die Rampe legen.
- **Musik-Drop exakt:** Drop = `at` der Flash-Transition aus `build/timeline_*.json`, Musikbett mit `soundkit.py bed --drop <at>` erzeugen.
- Synth-Musikbett: Hall-Impulsantwort normieren, sonst Rauschteppich; Spannungsteil ~6 dB leiser als Drop.
- Renderzeit 1080p, 11 s, drei Formate: ~6 min (Zeitlupe mit Zwischenbildern + Zoom auf doppelter Auflösung kosten am meisten).

## 2026-12-11 – Aufbau E-Book-Dachmarke (Systemtest, synthetisches Material)
- Marke pro Video über `edit.json → brand` funktioniert: Ressort-Akzent (Trading-Grün) erscheint in Hook-Box, Titel-Linie und Endcard-Button.
- **Lange Einzelwörter in `titles`** („Verlustaversion“) wurden bei 9:16 abgeschnitten → `Titles.tsx` verkleinert die Schrift jetzt automatisch, bis das längste Wort in 86 % der Breite passt.
- Remotion braucht `cd remotion && npm ci`, falls `node_modules` fehlt (frischer Container).

## 2026-12-11 – READCHARGE-Vorlage (Demo, synthetisches Material)
- Serif-Hook braucht ~104 px (1,35 × hookSize), sonst wirkt er neben dem Ladebalken zu leise; Untertitel in Normalschreibung ~92 px.
- Endcard ohne Cover: Block vertikal zentrieren + `text-wrap: balance`, sonst bleibt ein Wort allein („auf.“) und unten entsteht ein Loch.
- Sound-Logo gehört exakt auf `contentSec` (Start der Endcard) – `soundLogo` in edit.json erledigt das.
- Fontsource-woff2 „latin“ enthält ä/ö/ü/ß; Schriften liegen in `remotion/public/fonts/` mit OFL-Lizenz.

## 2026-12-11 · READCHARGE Reel 01 „Nordstern“ (Trading, Format A)
- Farbrauschen (`noise=alls`) auf einer synthetischen Nacht-Fläche bläht die Datei auf 150–300 Mbit/s auf und wirkt billig. Text-first-Flächen nur mit feinem Luma-Korn (`noise=c0s=2:c0f=t`) bauen: 20 s ≈ 25 MB.
- Remotion-AAC hebt den True Peak um ca. 0,5 dB an: bei READCHARGE `audio.truePeak: -2.0` setzen, dann landet das Ergebnis bei ≈ −1,0 dBTP.
- Hook als Identitäts-Spannung („Du kennst deinen Plan. Und brichst ihn trotzdem.“) statt Beschreibung („Der Markt bewegt sich.“): spricht den Schmerz direkt an, ohne Renditeversprechen.
- `kickerHold: null` aus edit.json brach den Kicker (Default greift nur bei undefined) → in Reel.tsx `?? undefined`, Kicker mit Mindestdauer.
- Sehr dunkle Flächen lösen im QC „Schwarzbild“ aus; bei reinen Grafik-Reels (Format D) Grafiken dichter takten und Zahlen-Suffixe nicht umbrechen lassen (offen für Reel 02).
