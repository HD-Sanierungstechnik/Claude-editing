# Visuelle Grundidentität

Werte als Tokens in `brand.json` (Dachmarke) und `genres/*.json` (Ressort). Ein Buch erbt beide und kann in `book.json` einzelne Werte überschreiben.

## Farbsystem
| Token | Wert | Einsatz |
|---|---|---|
| Papier | `#F2EDE4` | Endcard, Texttafeln, Karussells |
| Tinte | `#141414` | Text auf Papier, dunkle Tafeln |
| Signalrot | `#E5432D` | **nur** Ladebalken, Nummer, „100 % geladen“ – nie flächig |
| Grau | `#8A857C` | Quellenangaben, Kicker |
| Ressort-Akzent | aus `genres/*.json` | Schlüsselwort-Unterstreichung, Highlights in Untertiteln, Grafiken |

Regel: **Pro Bild höchstens Rot + ein Akzent.** Alles andere ist Papier, Tinte oder das gegradete Bild.

## Typografie (alle OFL, frei nutzbar)
- **Fraunces** (Serif, optisch variabel) – Hook-Text, Titel, Zitate. Wirkt wie ein Buch, nicht wie ein Ad.
- **Inter** – Untertitel (Semibold/Bold), Bauchbinden. Höchste Lesbarkeit auf dem Handy.
- **JetBrains Mono** – Kicker, Nummern, Zahlen, Quellen. Gibt den „Notiz“-Charakter.
- Untertitel in normaler Schreibung, 2 Wörter pro Einblendung, Schlüsselwort im Ressort-Akzent.
- Hook-Text max. 7 Wörter, Serif, linksbündig am Ladebalken.

## Die 5 Anker
1. **Ladebalken** – 6 px senkrechte Linie in Signalrot am linken Rand. Füllt sich über die ganze Videolänge von oben nach unten: Der Zuschauer sieht, dass er „auflädt“ und wie viel noch kommt (Fortschritt motiviert zum Zu-Ende-Schauen). Hook und Tafeln stehen direkt rechts daneben.
2. **Kicker** – oben links, Mono, Grau: `READCHARGE · Nº 014 · GELD`. Steht 0–2 s, dann weg. Nummer = laufende Videonummer → Sammelgefühl.
3. **Unterstreichung** – das wichtigste Wort des Videos wird mit einem Stiftstrich unterstrichen (SVG-Pfad, 10 Frames, Akzentfarbe). Einmal pro Video.
4. **Papier-Endcard** – Papierton mit leichter Struktur, Buchcover leicht schräg mit weichem Schatten, ein Satz Nutzen, ein CTA, Ladebalken voll mit „100 % geladen“. 2,5–3 s.
5. **Sound-Logo** – Seite blättert + kurzer aufsteigender Lade-Ton (0,8 s), nur auf der Endcard. Nach 20 Videos hört man den Account.

## Layout 9:16 (1080×1920)
- Safe Zone: oben 250 px, unten 420 px textfrei, rechts 140 px frei (Buttons).
- Kicker bei y≈270, Hook-Block y 300–700, Untertitel bei ~65 % Höhe, Endcard-Inhalt zwischen y 400 und 1400.
- Raster: 72 px Rand links (Ladebalken bei x=72, Text ab x=100).

## Bildsprache (gegen KI- und Stock-Ästhetik)
- **Echt vor perfekt:** Hände, Licht, Texturen, Alltagsorte. Keine glatten KI-Gesichter, keine Stock-Klischees (siehe `vermeiden` im Genre-Kit).
- **Typografie als Hauptdarsteller:** Viele Videos tragen sich über Text, Rhythmus und Musik – das wirkt hochwertig und ist schnell produzierbar.
- **Eigenmaterial-Kit (empfohlen, einmalig 1 Stunde):** 15–20 Handyclips in 4K: Hände blättern im Tablet/E-Reader, Notizen schreiben, Kaffee, Fensterlicht, Schreibtisch top-down, Gehen in der Stadt. Das ist der Unterschied zu jedem Stock-Account.
- **Stock nur kuratiert** (Pexels/Unsplash), immer im Kampagnenlook gegradet, nie als erstes Bild.
- Grading: erst Korrektur, dann Look aus dem Genre-Kit bei 35–50 % (siehe `knowledge/farbe.md`).

## Motion
- Ease-Out rein, Ease-In raus; nichts blinkt, nichts springt ohne Grund.
- Text kommt per Mask-Reveal (vorhanden: `titles` im Studio) und am Ladebalken entlang.
- Übergänge pro Ressort aus dem Genre-Kit; Flash/Whip höchstens einmal pro Video.

## Was im Studio schon geht und was nach der Freigabe gebaut wird
- **Umgesetzt (2026-12-11):** Remotion-Vorlage `template: "readcharge"` (`remotion/src/ReadCharge.tsx`) mit allen 5 Ankern: Ladebalken, Kicker, Serif-Hook mit Unterstreichung, Inter-Untertitel, Serif-Titel, Papier-Endcard mit Cover und „100 % geladen“, Sound-Logo `assets/sfx/chargelogo.wav` (`scripts/soundkit.py sfx`). `new_video.py` setzt alles vor. Referenz: `projects/2026-12-11-readcharge-demo/`.
- **Später:** Karussell-/Story-Vorlagen im selben Look, Cover-Mockup in 3D-Ansicht.
