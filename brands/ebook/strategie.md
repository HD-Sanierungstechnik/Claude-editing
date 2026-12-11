# Social-Media-Strategie (langfristig)

Plattformen: Instagram Reels + Stories, TikTok, YouTube Shorts. Ein Video, drei Plattformen – aber **ohne fremde Wasserzeichen** hochladen (Instagram stuft Wasserzeichen-Videos herunter) und Text/Keywords pro Plattform anpassen.

## 1. Content-Mix: 80 % Wert, 20 % Buch
| Anteil | Inhalt |
|---|---|
| 50 % | Wert ohne Buchbezug im Video (B, D) – Reichweite, Follows |
| 30 % | Wert mit Quelle „aus Buch X, Kap. Y“ (B, C, E) – Vertrauen, Interesse |
| 20 % | Buch im Mittelpunkt (A, F, Launch-Content) – Verkauf |
Bezahlte Ads (F) laufen getrennt und zählen nicht in diesen Mix.

## 2. Ressort-Balance
- **Solange nur ein Buch existiert (Trading):** 60 % Geld, 40 % Brückenthemen, die mehrere Ressorts verbinden (Entscheidungspsychologie, Disziplin, Gewohnheiten). So wird der Account nicht zum Trading-Kanal und spätere Bücher passen sofort.
- **Ab 3 Büchern:** nie mehr als 2 Posts hintereinander aus demselben Ressort; Gewichtung nach aktiven Launches und Performance.
- Das Raster im Feed bleibt ruhig, weil alle Ressorts dieselben Anker und denselben Papierton nutzen.

## 3. Rhythmus
| Phase | Reels/Shorts/TikTok | Stories | Karussell |
|---|---|---|---|
| Start (Woche 1–8) | 5 pro Woche | täglich | 1 pro Woche |
| Wachstum (ab ~2.000 Follower) | 5–7 pro Woche, Trial Reels für Hook-Tests | täglich | 2 pro Woche |
| Skalierung (mehrere Bücher) | 7 + bezahlte Ads je Buch | täglich | 2 pro Woche |
Buffer-Auswertung von 11 Mio. TikToks: mehr Posts pro Woche → mehr Views pro Post. Qualität bleibt Pflicht; lieber 5 gute als 10 mittelmäßige.

## 4. Wochenplan (Standard)
| Tag | Serie | Format |
|---|---|---|
| Mo | Denkfehler Nº | D |
| Di | 30-Sekunden-Lektion | B |
| Mi | Die Geschichte hinter … | C |
| Do | 30-Sekunden-Lektion | B oder E |
| Fr | Problem → Lösung / Buch-Fokus | E oder A |
| So | Charge der Woche | Karussell + Story |

## 5. Launch-Bogen pro Buch (4 Wochen + Evergreen)
1. **Woche −2 – Problem säen:** Videos zum Problem des Buchs, ohne Buch zu nennen. Kommentare sammeln.
2. **Woche −1 – Neugier:** „Ich arbeite an etwas …“, Kapitel-Teaser, Cover-Reveal mit Countdown (Story).
3. **Launch-Woche:** A (Cinematic Ad) zum Start, 2× E mit Buchquelle, Story-Countdown, Kommentar-Keyword („KAPITEL“) → DM mit Leseprobe.
4. **Woche +1 – Beweis:** erste Leserstimmen, „Leser fragen“, F als bezahlte Ad mit den besten organischen Hooks.
5. **Evergreen:** jedes Buch bekommt dauerhaft ~1 Video pro Woche mit Quelle; die besten Videos laufen als Ads weiter.
Neue Bücher starten ihren eigenen Bogen; laufende Kampagnen bleiben unverändert.

## 6. Funnel
Verkauf über **Gumroad** (entschieden 2026-12-11).
Video → Profil (Bio: Versprechen + „Lies dich auf. Jeden Tag eine Idee aus einem Buch.“) → **Gumroad-Profil als Link-Hub** (alle Bücher, nach Ressort sortiert) → Produktseite → Kauf.
- **Leseprobe als kostenloses Gumroad-Produkt** (Preis 0 €) je Buch: Gumroad erfasst die E-Mail jedes Downloads → eigene Liste ohne Zusatztool. Kommentar-Keyword „KAPITEL“ → DM mit Link zur Leseprobe.
- **Die Liste ist das wichtigste Gut der Dachmarke:** jedes neue Buch geht per Gumroad-Mail (Posts/Workflows) an alle bisherigen Käufer und Leseproben-Leser, auch genreübergreifend.
- **Tracking:** Rabatt- bzw. Angebotscode pro Plattform (z. B. `TT10`, `IG10`, `YT10`) und Gumroad-Analytics nach Referrer; Werte monatlich in `performance.csv` (Spalten link_clicks, leads, sales).
- **Bündel** (z. B. alle Bücher eines Ressorts) und Upsell nach dem Kauf über Gumroad, sobald es 2+ Bücher gibt.
- Produktseite im READCHARGE-Look: Cover auf Papier, Inhaltsverzeichnis als Beweis, 3 Erkenntnisse, Leseprobe-Link.

## 7. Community
- Jede Frage in den Kommentaren in der ersten Stunde beantworten; gute Fragen werden zu „Leser fragen“-Videos.
- Am Ende von D-Videos ein Send-Trigger („Schick das jemandem, der …“), bei B ein Save-Trigger („Speicher dir das für …“). Nie beides.
- Umfragen in Stories entscheiden das nächste Thema mit → Leser fühlen sich als Teil der Redaktion.

## 8. Kennzahlen und Auswertung
In `books/<buch>/performance.csv` eintragen, monatlich `python3 scripts/performance.py` laufen lassen.
| Kennzahl | Ziel (Start) | Was sie sagt |
|---|---|---|
| Hook-Rate (angesehen vs. weggewischt) | ≥ 70 % | Funktioniert die erste Sekunde? |
| Durchschnittliche Wiedergabe | ≥ 60 % der Länge | Trägt die Dramaturgie? |
| Sends pro Reichweite | steigend | Wird es weitergeschickt (Reichweite bei Nicht-Followern)? |
| Saves pro Reichweite | steigend | Echter Mehrwert? |
| Follows pro 1.000 Reichweite | ≥ 3 | Will man mehr davon? |
| Link-Klicks, Leads, Verkäufe pro Buch | wachsend | Verdient das System Geld? |
Regel: Nach 10 Videos pro Format die schwächsten Hook-Typen streichen, die stärksten verdoppeln. Erkenntnisse in `knowledge/projekt-learnings.md`.

## 9. Recht und Plattformregeln (kein Rechtsrat, Stand 2026-12)
- Werbung für eigene Bücher kennzeichnen (Paid-Partnership-Label bzw. „Werbung“).
- **Trading/Finanzen:** BaFin und ESMA (Finfluencer-Factsheet, 9.1.2026) sehen auch Lehrinhalte und Kursmeinungen als mögliche Anlageberatung; Disclaimer schützen nicht zuverlässig. Daher: keine Kurs- oder Renditeversprechen, keine Einzelwert-Empfehlungen, Risiken nennen, Fakten und Meinung trennen.
- **Gesundheit:** Heilmittelwerbegesetz – keine Heilversprechen.
- Nur lizenzierte oder selbst erzeugte Musik; Originalinhalte statt Reposts (Instagram bestraft Aggregator-Accounts).
