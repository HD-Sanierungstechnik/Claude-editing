# TNS Reel „They said trading is gambling“ (2026-12-13)

**Buch:** The Trader's North Star (READCHARGE) · **Plattform:** Reels/TikTok/Shorts, 9:16, 30 s · **CTA:** Link in Bio

## Ziel und Zielgruppe
Junge Trading-Einsteiger (18–30), die selbst schon „gezockt“ und verloren haben. Ziel: Wiedererkennung („das war ich“),
dann das Buch als Wendepunkt: Struktur, Risiko, Geduld statt Raten.

## Vorbild (nur Struktur übernommen)
Bildschirmaufnahme des Nutzers (Pixar-ähnliches Klassenzimmer-Reel „they say trading is gambling until you…“).
Übernommen: Klassenzimmer-Frage nach Traumberufen, Lehrer lacht, Absturz nachts, Wendepunkt, späte Genugtuung.
**Nicht übernommen:** Auto-/Geld-Geschenk am Ende (keine Luxus- oder Gewinnversprechen). Eigene Pointe:
Der Lehrer fragt, wie – bekommt das Buch – liest es nachts heimlich („He's on chapter three.“).

## Dramaturgie (Sprecher, englisch, Kokoro-TTS `am_michael`/`am_puck`)
| Zeit | Bild | Text |
|---|---|---|
| 0–2,3 | Klassenzimmer, Lehrer an der Tafel „WHAT'S YOUR DREAM?“ + Hook oben „THEY SAID TRADING IS GAMBLING…“ | Our teacher asked about our dreams. |
| 2,3–4,35 | Mädchen, Junge melden sich | Doctor. / Engineer. |
| 4,35–5,9 | Milo meldet sich, selbstbewusst | Then me. Trader. |
| 5,9–8,0 | Lehrer lacht, Klasse lacht | He laughed. Trading is gambling. |
| 8,0–11,45 | Nacht, rote Charts, Schock, „STOPPED OUT“ | So I tried it alone. And I lost. A lot. |
| 11,45–13,3 | Lampe an, Monitore aus, Milo mit dem Buch | Then I stopped guessing. |
| 13,3–17,7 | saubere Linien, Kalender füllt sich mit Haken (Morgen) | Structure. Risk. Patience. One plan. Every single day. |
| 17,7–21,35 | Jahre später: Lehrer fragt, Milo gibt ihm das Buch | Years later, he asked how. I gave him the book. |
| 21,35–23,4 | Nachts: Lehrer liest heimlich | He's on chapter three. |
| 23,4–30 | Buchpräsentation mit echtem Cover, CTA | The Trader's North Star. Link in bio. |

## Pflichten (Genre-Kit Trading)
- Keine Rendite-, Gewinn- oder Kursversprechen, kein Geld/Luxus als Belohnung.
- „WERBUNG“ durchgehend, Risikohinweis am Ende: „No financial advice. Trading involves risk of loss.“
- Keine realen Personen.

## Technik
Blender (bpy 5.3, Cycles 540×960, 16 Samples, „on twos“) → `scene.py`; Figuren `chars.py`; Requisiten Sculta (`sculta/`);
Texturen `gen_screens.py`, `gen_tex.py`; Sprecher `voice.py`; Schnitt/Text/Ton `comp.py`.

## Musik und Geräusche (Epidemic Sound, Lizenznachweis)
- Musik: „Your Greatest Adversary“ – John Utah, ID `4d3ddcfb-47a3-4fad-a06e-49dccb58b821` (0–9,8 s und ab 44 s)
- Klassenlachen: ID `71337bc1-e8b8-4380-bbd1-24635544b567`
- Seite umblättern: ID `a6780e74-6d41-443d-ba5d-36946e2967f5`
- Stift-Haken: ID `10a0d394-754c-45b2-8586-22ed8fe92df0`
- Wiederverwendet aus `assets/sfx/es/`: boom-dark-lowhit, fail, mouse-clicks, clock-tick, whoosh-impact, shimmer
