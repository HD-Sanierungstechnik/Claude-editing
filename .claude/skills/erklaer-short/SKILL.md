---
name: erklaer-short
description: Erklär-Reel für HD Sanierungstechnik planen und schneiden („Warum kommt Schimmel wieder?“, „Was passiert bei der Trocknung?“). Nutzen, wenn ein Video ein Problem erklären soll statt nur Vorher/Nachher zu zeigen, wenn der Nutzer nach einem Explainer, „warum …“-Video oder Wissens-Reel fragt, oder Zahlen/Messwerte ins Bild sollen.
---

# Erklär-Short (Problem → falsche Lösung → echte Lösung)

Hintergrund und Quelle: `knowledge/viral-ai-video-guide.md` (Dramaturgie aus dem „Viral AI Video
Master Guide“, angepasst auf echte Baustellen). Die Pflicht-Regeln aus `CLAUDE.md` gelten zusätzlich.

## 1. Fehlendes in einer Nachricht klären (sonst Standard nehmen und sagen)

- Thema / Frage, die das Video beantwortet. Nur ein Thema genannt? 5 Ideen in je einer Zeile anbieten.
- Organisch oder Anzeige? Standard: organisch, 30–45 s (Anzeige: 15–25 s).
- Welches Material gibt es (Baustelle, Messgerät, Interview, Fotos)? Was fehlt, wird als Drehliste
  zurückgegeben, nicht mit KI erfunden.

## 2. Dramaturgie (Beat-Sheet)

| Beat | Zeit (35 s) | Inhalt | Bild |
|---|---|---|---|
| Hook | 0–2 s | Das bekannte Problem in Aktion, ohne Erklärung | stärkstes Schadensbild |
| Falsche Lösung | 2–10 s | Was die meisten tun (überstreichen, Silikon drüber, Lüften im Sommer) … | sichtbar scheitern lassen |
| Warum | 10–18 s | Ein Satz, ein Fakt, eine Zahl | Messgerät + Label mit Einheit |
| Echte Lösung | 18–28 s | Was wir machen, wie es wirkt | Arbeit am Objekt, Pfeile/Labels |
| (Falsches Ende) | nur bei > 40 s | „Jetzt ist alles trocken … außer …“ + eine Schleife | |
| Auflösung | 28–32 s | Ergebnis, 2–3 s halten | Nachher, Messwert grün |
| Regel + CTA | letzte 3 s | „Wenn bei dir X, dann Y“ → Kostenlose Schadensanalyse | Endcard |

- Länger als 40 s: Schleifen à ~12 s (Problem als sichtbares Verhalten → warum → „also …“ → wie es
  wirkt → Name), bei 50–60 % falsches Ende, bei ~75 % ein Twist („riecht noch, ist normal“).
- Die Baustelle ist der Fortschrittsbalken: Erledigtes bleibt im Bild.
- Nie mit Firmenname, Jahr oder Ort anfangen.

## 3. Lieferung an den Nutzer (vor dem Schnitt)

1. 3 Hook-Texte (Frage oder Spannung, max. 7 Wörter)
2. Sprechertext fürs Ohr: kurze Sätze unter 14 Wörtern, ca. 2,5 Wörter/s, jeder Satz in einem Bild zeigbar
3. Shotliste: Nr., Sekunden, Satz, was man sieht, Grund für den Schnitt, Quelle (Clip + Zeitstempel oder „fehlt → drehen“)
4. Labels: welche Zahl auf welchem Wort (siehe unten)
5. Musik/SFX-Plan (Epidemic Sound, Stimmung je Teil, Drop auf die Auflösung)
6. Bei Anzeigen: 3 alternative erste 2 Sekunden zum A/B-Test

Freigabe für Hook + Text abwarten, außer der Nutzer sagt „mach alles“.

## 4. Umsetzung im Studio

- Projekt anlegen, Segmente in `edit.json` nach der Shotliste (`scripts/silence.py` für Interview-Pausen).
- **Labels** in `edit.json` (erscheinen auf dem gesprochenen Wort, ploppen mit Überschwingen):
  ```json
  "labels": [
    {"text": "85 % Feuchte", "word": "feuchtigkeit", "y": 0.38, "durationSec": 2.2},
    {"text": "✓ trocken", "word": "trocken", "occurrence": 2, "color": "#2ECC71"},
    {"text": "12 °C", "at": 14.5, "x": 0.7, "y": 0.3}
  ]
  ```
  `word` = Wort aus `words.json` (Groß/Klein egal, `occurrence` = welches Vorkommen, Standard 1),
  alternativ `at` in Sekunden. `x`/`y` = Position 0–1; Text bleibt automatisch in der Safe Zone und über den Untertiteln.
  Zahlen immer mit Einheit, max. 3 Wörter, nur echte Messwerte vom Objekt.
- Unsichtbares erklären (Feuchtewanderung, Taupunkt): kurze Grafik oder Animation zwischen echtem
  Material, nie als ganzes Video. KI-generierte Bilder nur für Illustration, nie als „unsere Baustelle“
  ausgeben, auf der Plattform als KI kennzeichnen.
- Bauen, Kontaktbogen ansehen, Export-Checkliste aus `CLAUDE.md`.

## Fehler, die das Video töten

- Nur reden, nichts zeigen → das Scheitern und die Lösung müssen im Bild passieren.
- 2 s ohne neue Information → schneiden.
- Auflösung weggeschnitten → mindestens 2 s halten.
- Fakten, die nicht stimmen, oder Heilsversprechen („nie wieder Schimmel“) → nur prüfbare Aussagen.
