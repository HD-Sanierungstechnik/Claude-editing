# PS2-Game – „If my trading journey was a PS2 game“

- **Buch:** THE TRADER'S NORTH STAR · READCHARGE · Ressort Geld
- **Format:** 9:16, 1080×1920, 30 fps, 31,5 s · Instagram Reels / TikTok
- **Ziel:** Viraler Stil (PS2-Low-Poly, Spiel-HUD) mit dem Aufbau der fünf Referenz-Reels: Underdog scheitert → Mentor-Nachricht mit PDF → Wende. Verkauf über **Link in Bio**.
- **Zielgruppe:** Trading-Einsteiger 18–30, mit Games aufgewachsen; kennen Revenge-Trading und rote Tage.
- **Kernbotschaft:** Der Wendepunkt ist kein Glückstrade, sondern Regeln, Geduld und Disziplin, und genau darum geht es im Buch.
- **CTA:** „PRESS START“ → „LINK IN BIO · the e-book“.
- **Pflicht (Genre):** keine Rendite-, Kurs- oder Gewinnversprechen, kein Geld/Luxus als Ergebnis. Der Wunsch „und dann rich“ wurde deshalb ersetzt durch „LEVEL COMPLETE – THE CALM TRADER“ (20 Tage Regeln eingehalten). Verlust (−1.840) zeigt nur das Problem. „Werbung“ oben links über die ganze Länge.
- **Rechte:** Der in den Referenzen genannte Influencer (TJR) kommt weder mit Namen noch mit Aussehen oder Kanal vor; Mentor = anonymer Absender „anon ★“. Kein Discord-Logo/-Design (eigene Chat-Oberfläche). Nur die Dramaturgie der Referenzen übernommen, keine Figuren, Bilder oder Texte.

## Referenz-Analyse (5 Bildschirmaufnahmen, 2026-12-13)
| Merkmal | Referenzen | Eigene Umsetzung |
|---|---|---|
| Stil | KI-Pixar-3D, Close-ups mit großen Augen | PS2-Low-Poly aus Blöcken (Blender), 360×640 gerendert, 16-Bit-Dither, Pixel-Upscale |
| Aufbau | Zweifel/Pleite → Mentor (Anruf, DM, Setup) → rote Zahl → grüne Zahl → Status | Level 1 „Blown Account“ → Revenge Trades → GAME OVER? → DM mit PDF → ITEM ACQUIRED → Skills → LEVEL COMPLETE |
| Text | ein großes Wort mittig, Versalien mit Kontur | Spiel-HUD (Press Start 2P), Dialogboxen mit Tipp-Blips, Pop-ins mit Überschwingen |
| Tempo | Schnitt alle 1–2 s | 13 Shots, 1,5–3 s, auf 160-BPM-Takt (1,5 s) |
| CTA | „Comment PROFIT“ | „PRESS START → LINK IN BIO“ |

## Storyboard
| Zeit | Shot | HUD/Text | Ton |
|---|---|---|---|
| 0,0–2,6 | Zimmer nachts, Push-in auf Trader vor roten Monitoren | IF MY TRADING JOURNEY WAS A **PS2 GAME** | ruhiges Bit-Intro, Menü-Blip |
| 2,6–4,5 | Über die Schulter auf −1,840 | LEVEL 1 · THE BLOWN ACCOUNT · Account-HP sinkt | Fail-Ton |
| 4,5–6,3 | Gesicht, Hände am Kopf | Dialog YOU: „just one more trade…“ | Tipp-Blips |
| 6,3–8,1 | Hektisches Tippen, Rot-Puls | REVENGE TRADE x1/x2/x3, HP blinkt | Blips fallend |
| 8,1–10,0 | Totale, zusammengesackt; Monitor: neue Nachricht | GAME OVER? CONTINUE? 9 · „anon ★ sent you a file“ | Fail tief, Notification, Aufbau |
| 10,0–12,6 | DM mit PDF-Karte (Cover) | Dialog ANON ★: „stop chasing every setup. read this.“ · [PDF RECEIVED] | Blips |
| 12,6–15,6 | Item-Bühne, Buch dreht sich, Strahlen | NEW ITEM ACQUIRED! THE TRADER'S NORTH STAR | **Drop** + Item-Sound, Weißblitz |
| 15,6–17,1 | liest das Buch, Lampe | +1 PATIENCE | Level-up |
| 17,1–18,6 | schreibt Regeln | SKILL UNLOCKED · TRADING PLAN | Level-up |
| 18,6–20,1 | lehnt sich zurück, Setup passt nicht | BAD SETUP SKIPPED · +1 DISCIPLINE | Blip + Level-up |
| 20,1–21,6 | Journal mit 20 Haken | RULES FOLLOWED · DAY 1→20 · DISCIPLINE LV.2 | Zähl-Blips |
| 21,6–24,6 | Morgensonne, Siegerpose, Kamera kreist | LEVEL COMPLETE · THE CALM TRADER | Victory-Jingle |
| 24,6–31,5 | Buch auf der Item-Bühne | THE TRADER'S NORTH STAR · PRESS START → LINK IN BIO | Musik läuft aus |

## Ton und Lizenzen
- **Musik (Epidemic Sound):** „HeartBIT“ (Rocket Jr), Track cfdab215-df9a-4df8-bef8-bd812bd59fc6, selbst taktgenau geschnitten (`music_cut.py`, Original 5,4–13,5 · 49,5–54,0 · 54,0–72,9). Die automatische EditRecording-Anfrage (Job 780f5aa2-0c78-423d-9ab3-8cb424918ee3) lieferte kein Ergebnis.
- **SFX (Epidemic Sound):** Collect Item 01 f090422d-4b58-42f2-ad3c-2e08850b2bdc, 8 Bit Victory 3db0fac8-6ff1-4460-834c-2bd07ec13804, 8 Bit Level Up Tone 55de45fb-c739-480a-9f0f-a3ea9250ad16, Menu UI Select 21 962a98f6-0288-4744-bc81-a145cc920564, Notification Message a6dae59d-6111-42cb-887d-9bad152480e1, Retro Fail Level Down 02d8d7e4-4d22-4885-a821-ab5b7298b57e.
- **Schriften:** Press Start 2P, VT323 (OFL, `assets/fonts/game/`).
- **3D/Bild:** komplett selbst in Blender gebaut; Cover = offizielles neues Cover.

## Bauen
```
D=brands/ebook/books/traders-north-star/videos/2026-12-13-ps2
python3 $D/music_cut.py
python3 $D/gen_tex.py
python3 $D/blender_scene.py /tmp/ps2frames --samples 12      # ~2,5 s/Frame, 945 Frames
python3 $D/comp.py /tmp/ps2frames                           # → output/2026-12-13-ps2_9x16.mp4
python3 scripts/qc.py output/2026-12-13-ps2_9x16.mp4 --format 9:16
```
Einzelnen Shot neu rendern: `blender_scene.py OUT --only read`. HUD-Vorschau: `comp.py FRAMES --preview 1.2,13.9`.

## Recherche
Wissensbasis genutzt (Hook in 1 s, Schnitt auf Takt, Drop auf das Schlüsselereignis, ein CTA). YouTube/NoteGPT-Recherche über den Browser nicht möglich (kein verbundener Browser).
