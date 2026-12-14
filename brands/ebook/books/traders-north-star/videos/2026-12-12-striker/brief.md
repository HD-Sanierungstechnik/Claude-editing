# Striker – „What if the world's best striker became a trader?“

- **Buch:** THE TRADER'S NORTH STAR · READCHARGE · Ressort Geld
- **Format:** 9:16, 1080×1920, 30 fps, ~34 s · Instagram Reels / TikTok
- **Ziel:** Neugier über ein „What if“-Gedankenspiel (Fußball-Weltstar als Trader), Übertragung der Profi-Disziplin auf Trading, dann organisch zum Buch. Verkauf über **Link in Bio** (kein Kommentar-Trigger).
- **Zielgruppe:** junge Trading-Einsteiger (18–35), fußballaffin, die an Ungeduld und Emotionen scheitern.
- **Kernbotschaft:** Weltklasse ist kein Talent, sondern Disziplin. Und Disziplin kann man lernen.
- **CTA:** „Link in bio“ (Endcard: THE E-BOOK · THE TRADER'S NORTH STAR · Link in bio).
- **Pflicht (Genre):** keine Rendite-, Kurs- oder Gewinnversprechen, keine Kauf-/Verkaufsempfehlung. „Werbung“ oben links über die ganze Länge.
- **Persönlichkeitsrecht:** Der Wunsch war „What if Cristiano Ronaldo became a profitable trader?“. Eine echte Person (Name, Gesicht, Rückennummer, Doppelgänger) für Werbung ohne Erlaubnis ist nicht zulässig, und „profitable“ wäre ein Gewinnversprechen. Umsetzung daher mit fiktivem „world's best striker“, nur Silhouetten/Details, keine Trikotnummern, kein Vereinslogo.

## Konzept
Stil wie das Referenzvideo (Upload, nur Technik übernommen, keine Personen/Inhalte): Low-Key-Nachtbilder, ein Wort pro Einblendung, tiefe ruhige Stimme, harte Schnitte auf die Sprache.
Dramaturgie: Hook (Stadion + Frage) → Parallele Stürmer/Trader (warten auf den einen Ball / den einen Trade) → Schuss (Musik-Drop auf dem Ballkontakt) → keine Rache, keine Panik (Stadion schreit, Mann bleibt ruhig) → Routine → „That's not talent. That's discipline.“ (Boom) → „And discipline can be learned.“ → Buch in Blender, Licht geht an → CTA.

| Zeit | Bild (Pexels-ID) | Sprache |
|---|---|---|
| 0,0–2,4 | Stadion nachts (11918917) | What if the world's best striker |
| 2,4–4,2 | Trader von hinten (20563164) | became a trader? |
| 4,2–7,7 | Stürmer geht ins Dunkel (3192198), Chart (38736274), Ball (3192082) | He wouldn't chase every ball. He'd wait for the right one. |
| 7,7–11,3 | Silhouette (4440937), Schuss (3192082, Kontakt auf 11,2 s = Drop) | Years of practice. For one shot. |
| 11,3–15,5 | Charts (38374731), Mann sitzt (8860242), ruhiger Mann (4018218) | No revenge after a miss. |
| 15,5–18,0 | Menge schreit (37636010) | No panic when the stadium screams. |
| 18,0–21,8 | Schuhe binden (853820), Stift (34993447), Tastatur (5281595) | Same routine. Every single day. |
| 21,8–25,2 | Stadion-Luftbild (2249402), Rücken vor Skyline (36244111) | That's not talent. That's discipline. And discipline can be learned. |
| 25,2–34,0 | Blender-Buchpräsentation, dann CTA | The Trader's North Star. Link in bio. |

## Buchpräsentation (Blender)
`blender_book.py` (bpy 5.3, Cycles CPU, 20 Samples, OIDN, AgX Medium High Contrast) rendert 261 Frames → `remotion/public/jobs/2026-12-12-striker/bookshot.mp4`.
Paperback aus Quadern mit Fase, Cover = neues offizielles Cover „Erde im Sternenlicht“ (`remotion/public/book/cover.png`), schwarzer leicht glänzender Boden, Softbox oben links, kühles Gegenlicht nur aufs Buch (Light Linking), goldenes Kantenlicht. Kamera und Timing wie die frühere three.js-Aufnahme (Licht an in 0,9 s, ab 4,2 s Rückzug für den CTA).
```
python3 blender_book.py /tmp/bl --frames 1-261 --res 1.0 --samples 20
ffmpeg -framerate 30 -i /tmp/bl/%04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p remotion/public/jobs/2026-12-12-striker/bookshot.mp4
```
Typo der Endcard an das Cover angepasst: Inter Display Light, Versalien, weite Laufweite, Gold-Akzent #D8B878.

## Ton und Lizenzen
- **Stimme:** Kokoro TTS (Apache 2.0, lokal), am_onyx 0.6 + am_michael 0.4, Tempo 0.9 (`voice.py`, Wortzeiten `align.py`). Keine echte Person.
- **Musik (Epidemic Sound):** „Our Last Stand“ (FormantX), Track cb0803cf-113e-3590-ad1c-1e928286f92f, Edit-Job f9f6c167-8805-47d0-9c19-fec99b9ec23a / Edit 80edb173-b670-4666-a580-370efc4533b8 (36 s).
- **SFX (Epidemic Sound):** Crowd 5991250f-a67b-4c28-823d-73b7fd69ae79, Ball-Kick bf0c5403-fefd-4a90-bd65-c365c7cb319f, Boom d106e784-e06e-4673-ae48-a36e145a715d, Uhr-Ticken edd316ef-6fd9-457e-9f46-fdc185ea46e9, Whoosh f36bb87b-ca7c-4faf-b83d-59b1dd51b03c, Shimmer 59869c0c-1388-480e-b06d-4592db0c3415.
- **Mischung:** `mix.py` (Musik, Stimme, SFX → `assets/music/tns-striker-mix.wav`, Wörter → `words.json`).
- **Video:** Pexels-Lizenz: 11918917, 20563164, 3192198, 38736274, 3192082, 4440937, 38374731, 8860242, 4018218, 37636010, 853820, 34993447, 5281595, 2249402, 36244111. Lokal unter `input/raw/striker/` (nicht im Git).

## Recherche
Wissensbasis `knowledge/` genutzt (Ein-Wort-Typo, Schnitt auf Sprache, Drop auf das Schlüsselereignis, Noir-Look). Eine YouTube/NoteGPT-Recherche über den Browser des Nutzers war nicht möglich (kein verbundener Browser).

## Bauen
```
python3 brands/ebook/books/traders-north-star/videos/2026-12-12-striker/voice.py
python3 brands/ebook/books/traders-north-star/videos/2026-12-12-striker/align.py
python3 brands/ebook/books/traders-north-star/videos/2026-12-12-striker/mix.py
python3 scripts/build.py brands/ebook/books/traders-north-star/videos/2026-12-12-striker --qc
```
QC: der Flag „Schwarzbild 25,2–25,6 s“ ist gewollt (Buch taucht aus der Dunkelheit auf).
