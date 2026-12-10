# Brief: Studio-Demo am Testvideo

- **Ziel:** Nachweis, dass der neue Schnitt-Workflow (Looks, Übergänge, Ramps, Sound, 3 Formate, QC) Ende-zu-Ende funktioniert
- **Plattform & Format:** Reels 9:16 + YouTube 16:9 + Feed 1:1
- **Zielgruppe:** Hausbesitzer mit Feuchte-/Schimmelschaden
- **Schmerzpunkt:** „Was ist hinter meiner Wand?“
- **Kernbotschaft:** Schimmel gefunden – in 3 Tagen trocken.
- **Hook (0–1,5 s):** Frage „Was steckt hinter dieser Wand?“ mit Push-in
- **Auflösung / Payoff:** NACHHER auf Weißblitz + Impact + Musik-Drop
- **CTA:** Kostenlose Schadensanalyse – Link in Bio
- **Musik:** selbst synthetisiert (`python3 scripts/soundkit.py bed --len 11.1 --drop 4.697 --bpm 122 --out assets/music/studio-demo_bed.wav`), SFX `soundkit.py sfx`. Epidemic Sound verweigert mit dem verbundenen Account Downloads (FORBIDDEN).
- **Rohmaterial:** `input/raw/testvideo_9x16.mp4` (= Projekt-Dateien `video-setup/testvideo_9x16.mp4`, synthetische Testbilder mit eingebranntem Text)

## Konzept
- **Videoidee:** Sorge → Erleichterung in 7,5 s plus Endcard.
- **Dramaturgie:** Frage (Hook) → Fund → Problem wird enger → Wende „In 3 Tagen“ → Zeitraffer → Enthüllung „Nachher“ → CTA.
- **Look:** Commercial 50 % nach Korrektur; Problemteil kühl/entsättigt (temp −0,06…−0,08), Ergebnis warm (+0,07) und heller.
- **Rhythmus:** Ø 1,1 s pro Einstellung im Problemteil, Ergebnis ruhig (Zeitlupe 0,6×, 3 s), Musikbett: Spannung (Puls, Moll) bis 4,7 s, Drop (Dur) exakt auf der Enthüllung.
- **Übergänge & Sound:** Whip (+ Whoosh) für den Ortswechsel hinter die Wand; Zoom-Übergang ohne SFX (nicht jeder Schnitt bekommt einen Akzent); Riser vor dem Drop; Flash + Impact auf die Enthüllung; zweiter, leiser Riser in die Endcard.
- **Recherche:** knowledge/ (Musik zuerst, Wendepunkt auf Drop, Riser→Hit, Whips sparsam, Korrektur vor Look, LUT 25–50 %, Text ≤ 3 Wörter).

## Schnittliste
| # | Quelle | In | Out | Technik | Warum |
|---|---|---|---|---|---|
| 1 | testvideo | 0,00 | 1,45 | Push-in 1,0→1,1 | Hook: Frage sofort, Spannung |
| 2 | testvideo | 1,80 | 2,40 | Whip 0,25 s | Ortswechsel hinter die Wand |
| 3 | testvideo | 2,45 | 3,50 | Jump-Cut, Punch-in 1,12 | Fund, Tempo steigt |
| 4 | testvideo | 3,65 | 4,80 | Zoom-Übergang, Push-in 1,0→1,15 | Höhepunkt der Sorge |
| 5 | testvideo | 4,97 | 5,42 | harter Schnitt | Wende: „In 3 Tagen“ |
| 6 | testvideo | 5,42 | 6,45 | Speed-Ramp 1→2,5×, Motion Blur | Zeitraffer der Trocknung |
| 7 | testvideo | 6,50 | 8,30 | Flash, Zeitlupe 0,6×, Pull-out | Enthüllung, Erleichterung |
| – | Remotion | – | – | Endcard 3,5 s | CTA + Marke |
