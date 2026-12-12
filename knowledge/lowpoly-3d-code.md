# Low-Poly-3D-Animation per Code (three.js + Playwright)

- **Quelle:** eigenes Projekt `projects/2026-12-12-north-star-lowpoly/` (E-Book-Promo), 12.12.2026.
  Idee „Coded 3D Shorts" aus [viral-ai-video-guide.md](viral-ai-video-guide.md), hier zum ersten Mal umgesetzt.
- **Wann:** wenn kein echtes Material da ist (digitale Produkte, E-Books, Erklärungen) oder eine Metapher
  gezeigt werden soll (Sturm = Markt, Stern = Regeln). 0 Credits, voll steuerbar, Marke 1:1.

## Was funktioniert
- **Look:** `flatShading: true` + `toNonIndexed()` auf Meer/Wolken = Low-Poly-Facetten. Nebel, ACES-Tonemapping
  (Belichtung ~1,35), Bloom (UnrealBloomPass, Schwelle 0,8) nur für Licht-Highlights.
- **Deterministisch:** alles hängt an `renderFrame(t)`; Zufall nur über festen Seed. Dann ist jedes Bild
  reproduzierbar und Testbilder zeigen genau, was im Video kommt.
- **Texte als HTML über dem Canvas** (echte Schriften, Pop-in mit Überschwingen), werden per Screenshot mit erfasst.
- **Testbilder zuerst** (`capture.js stills`), erst dann 780 Frames rendern (~0,37 s/Frame mit SwiftShader, ~5 Min.).
- **Schnitte = Kamera-Shots** nach Zeitfenstern; 1,3 s pro Schlagwort wirkt wie harte Schnitte.

## Fehler, die passiert sind (beim nächsten Mal direkt vermeiden)
- Punktlicht mit hoher Intensität färbt alles grün → Stern über Sprite + Himmel-Glow, Licht nur ~1.
- Hochformat: horizontales Sichtfeld ist nur ~26° bei fov 44 → Kamera weiter weg als gedacht (Boot ~20 Einheiten).
- Objekte zwischen Kamera und Held (Kerzen, Wellen) verdecken Frame 0 → Sektor vor der Kamera freihalten.
- Blitz nicht auf Frame 0 legen: das erste Bild (Vorschaubild) soll das Motiv zeigen, nicht Weiß.
- Requisiten (Boot) vor dem Produkt-Reveal aus dem Bild nehmen, sonst ragen sie ins Buch.
