# Low-Poly-Szene (three.js, per Code gerendert)

Einmalig: `cd projects/2026-12-12-north-star-lowpoly/scene && npm i three @fontsource/fraunces @fontsource/inter @fontsource/jetbrains-mono && cp /mnt/project-files/ebooks/traders-north-star/cover.png .`

1. Server: `python3 -m http.server 8765` (in diesem Ordner)
2. Testbilder: `node capture.js stills 0.5,4.6,12.3,22` → `stills/`
3. Video: `node capture.js video video_raw.mp4 30 26` (ca. 5 Min., SwiftShader)
4. Ton anlegen: siehe `brief.md` (Abschnitt Ton).

Alles hängt an `window.renderFrame(t)`: Kamera-Shots in `shot()`, Texte in `TX` (Start, Ende, Text, Klasse, y-Position),
Blitze in `FLASH`. Zeiten ändern, Testbilder rendern, fertig.
