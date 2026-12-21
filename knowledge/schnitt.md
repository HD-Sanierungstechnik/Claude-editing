# Schnitt & Übergänge

## Schnittarten (Tim Runia, Learn By Leo)
- **Flow Cut:** Bewegung läuft über den Schnitt in dieselbe Richtung weiter. Gegenrichtung = Reibung.
- **Smash Cut:** harter Bruch, oft mit plötzlicher Stille. Nur für echte Wendepunkte.
- **Jump Cut:** gleiche Einstellung, Zeitsprung; gut für Arbeitsfortschritt, auf den Beat.
- **Action Cut:** mitten in der Bewegung schneiden; wenige Frames machen den Unterschied.
- **Wide – Medium – Close:** wo sind wir, was passiert, welches Detail zählt.
- **Match Cut:** gleiche Form/Position verbinden; Augen bzw. Hauptobjekt an derselben Bildstelle. Vorher/Nachher ideal als Match Cut.
- **Blickpunkt-Regel:** wichtiger Punkt am Ende von Clip A = Ort des Wichtigen am Anfang von Clip B.

## Speed Ramping (Gaku Lange)
- Nur auf gleichmäßige Bewegungsclips (Gimbal, Kreisfahrt, Gehen). 4–6 Frames Rampe, Spitze ~1.000–3.000 %, 1 Frame vor Höchstgeschwindigkeit schneiden.
- Ohne Motion Blur wirkt es billig → im Studio `"motionBlur": true` (tmix mittelt übersprungene Frames).
- 60-fps-Material in 30-fps-Timeline ideal; Zeitlupe sonst mit `"smooth": true` (Zwischenbilder, langsam beim Rendern).

## Übergänge
- Whips und Blitze sind „faule Übergänge“: nur sparsam, als Lückenfüller (Lange). Flash nur für die eine Enthüllung.
- Farbe als Brücke: Wisch mit Farbunschärfe in ein Bild derselben Farbe.
- Match-Cut-Sequenz (Karl Shakur): runde Motive auf gemeinsamen Mittelpunkt, je 1–4 Frames, Rotation + Motion Blur, leicht größer skalieren gegen Ränder.

## Studio-Umsetzung
`transition`: dissolve, dip, flash, whip, slide, push, zoom, blur, circle, wipe, reveal, pixel (oder rohe xfade-Namen).
`zoom: [von, bis]` = Push-in/Pull-out, `ramp: [v0, v1]` = Speed Ramp, `speed` + `smooth` = Zeitlupe.
QC-Grenze: längste Einstellung ≤ 4 s im Social-Schnitt.
