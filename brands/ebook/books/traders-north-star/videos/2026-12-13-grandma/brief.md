# Grandma took my mouse – „Oma nimmt die Maus“

- **Buch:** THE TRADER'S NORTH STAR · READCHARGE · Ressort Geld
- **Format:** 9:16, 1080×1920, 30 fps, 29,2 s · Instagram Reels / TikTok / Shorts
- **Ziel:** Viraler Comedy-Kurzfilm im Pixar-ähnlichen 3D-Look (komplett in Blender, keine KI-Generatoren, keine Kosten), der das Buch natürlich einführt. Verkauf über **Link in Bio**.
- **Zielgruppe:** Trading-Einsteiger 18–30 mit zu vielen Indikatoren auf dem Chart, Overtrading, Ungeduld.
- **Kernbotschaft:** Eine Strategie allein reicht nicht. Struktur, Geduld und ein Plan schlagen 14 Indikatoren und 47 Trades am Tag. Die Oma hat es aus dem Buch.
- **CTA:** dezent am Ende: „THE E-BOOK · LINK IN BIO“ unter dem echten Cover.
- **Pflicht (Genre):** keine Rendite-, Kurs- oder Gewinnversprechen, kein Geld/Luxus. Der eine Trade der Oma hat **kein Ergebnis** (kein P&L, Bildschirm geht aus, sie strickt weiter); gezeigt wird nur Verhalten. Hinweis „No financial advice. Trading involves risk of loss.“ am Ende, „Werbung“ oben links über die ganze Länge.
- **Rechte:** eigene Figuren (Milo, 21; Oma Rose, 75), keine realen Personen, Marken oder Influencer. Aus den 5 Referenzen nur die Dramaturgie übernommen.

## Konzept
Running Gag statt Motivationsspruch: Milo ertrinkt in Indikator-Spaghetti (Trade #47 heute). Oma Rose schaut vom Ohrensessel zu, hört auf zu stricken, nimmt ihm die Maus weg, löscht alles, zieht zwei Linien, wartet mit Tee, klickt **einmal**, macht den Bildschirm aus und strickt weiter. Auflösung (Open Loop bis 21 s): „Grandma, where did you learn that?“ – sie zieht das Buch aus dem Strickkorb. Danach Buchpräsentation mit dem echten Cover.

Farbdramaturgie: Chaos = rotes, flackerndes Monitorlicht, kalt; nach dem Aufräumen warmes Lampenlicht, ruhige Bildschirme. Ton: komische Spannung → harter Stopp mit Plattenkratzer → Stille mit tickender Uhr → warmer Lo-Fi-Beat ab „DELETE“.

## Storyboard (13 Einstellungen + Buch)
| Zeit | Bild | Text | Ton |
|---|---|---|---|
| 0,0–2,4 | Extreme Nahaufnahme Milos Augen hinter der Brille, rotes Licht, Augen zucken | TRADE **#47** TODAY. | Klick-Gewitter, „Pet Detective“ |
| 2,4–4,8 | Über die Schulter: Chart voller Indikatoren, einer kommt dazu | ONE MORE INDICATOR... | Einzelklick |
| 4,8–7,4 | Oma im Ohrensessel, Nadeln stoppen, Braue hoch, Push-in | GRANDMA WAS WATCHING. | Plattenkratzer, Stille, Uhr |
| 7,4–8,7 | Low-Angle hinter dem Monitor: ihre Hand nimmt die Maus | NO. | tiefer Schlag |
| 8,7–10,0 | Milo geschockt, Kamerastoß | – | Whoosh |
| 10,0–11,2 | Bildschirm: Indikatoren verschwinden | DELETE. DELETE. DELETE. | schnelle Klicks, Beat setzt ein |
| 11,2–12,1 | Oma ruhig im Bildschirmlicht | – | Beat |
| 12,1–13,4 | Zwei saubere Linien, Nebenmonitore aus | STRUCTURE FIRST. | |
| 13,4–16,4 | Halbtotale: Oma trinkt Tee, Milo zappelt, Uhr | SHE WAITED. / AND WAITED. | Tasse, Uhr |
| 16,4–17,3 | Ein Klick | ONE TRADE. | Klick |
| 17,3–18,0 | Bildschirm geht aus | ONE TRADE. | tiefer Ton |
| 18,0–19,6 | Milos Kinnlade, hinten strickt Oma schon wieder (Schärfe wandert) | THEN KNITTING. | |
| 19,6–22,6 | Oma greift in den Strickkorb, hält das Buch (echtes Cover) | GRANDMA, WHERE DID YOU LEARN THAT?! → FROM THIS. | Shimmer |
| 22,6–29,2 | Buchpräsentation (Blender, echtes Cover) | STRUCTURE. PATIENCE. ONE PLAN. → THE E-BOOK · LINK IN BIO | Musik läuft aus |

## Ton und Lizenzen (Epidemic Sound)
- **Musik:** „Pet Detective“ (Stationary Sign), Track 135e6f1b-ec34-42f1-a72e-a6f60f5be56f, 0–5,6 s · „by the fireplace“ (baegel), Track 141c9de2-074b-41b1-88d7-8f11ee265cb6, ab 10,0 s.
- **SFX:** Mouse Clicks 567a2f36-50b7-4f28-8ce0-cf116f931be6, Mouse Button Click 2063f065-225b-4965-9f1d-61c88f9404e9, Record Scratch 08 663d9cdd-37fc-41cd-9a1a-3d6391eddaba, Tea Cup & Saucer e285a2e3-2dd9-4166-8667-22b3ac797558; aus früheren Projekten: Clock Tick, Shimmer, Whoosh Impact, Boom Dark Low Hit.
- **Schrift:** Inter Display Black / Inter SemiBold (OFL).
- **3D:** Figuren, Wohnzimmer und Charts komplett selbst gebaut (Blender 5.3 per Python). Harte Requisiten (Monitore, Maus, Tastatur, Schreibtisch, Teetasse) mit **Sculta** 0.4.6 (Open Source, GPL-3.0, `npm i sculta-3d`) als Skripte in `sculta/*.sculta` → `.glb`, in Blender importiert. Buchpräsentation = Blender-Render aus dem Striker-Reel mit dem aktuellen Cover.

## Bauen
```
D=brands/ebook/books/traders-north-star/videos/2026-12-13-grandma
for p in monitor mouse keyboard teacup desk; do npx -y sculta-3d eval --scene --out $D/sculta/$p.glb $D/sculta/$p.sculta; done   # Requisiten
python3 $D/gen_screens.py                                              # Monitor-Inhalte
python3 $D/scene.py --range 0 22.6 --step 2 --out $D/build/frames --samples 16 --res 540   # ~20 s/Frame, 339 Frames
python3 $D/comp.py                                                     # → output/2026-12-13-grandma_9x16.mp4
```
Einzelbilder testen: `scene.py --at 3.0 14.5 --out /tmp/t --samples 8 --res 360`. Text-Vorschau: `comp.py --preview 1.0,24.6`.
Figuren: `chars.py` (Mimik-Presets in `EXPR`, Zweigelenk-IK in `scene.py`).

## Recherche
Wissensbasis genutzt (Hook in 1 s, Open Loop, Schnitt alle 1–3 s, ein CTA). YouTube/NoteGPT-Recherche über den Browser nicht möglich (kein verbundener Browser).
