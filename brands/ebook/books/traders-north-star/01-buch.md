# Buch: THE TRADER'S NORTH STAR

- **Titel / Untertitel:** THE TRADER'S NORTH STAR – Dein Kompass für Risiko, Disziplin und einen ruhigen Kopf (Titel vom Nutzer gewählt am 2026-12-11)
- **Genre / Ressort:** Trading · Ressort Geld (`genres/trading.json`)
- **Umfang, Preis, Verkaufsweg:** 81 Seiten A5-PDF, 12 Kapitel in 4 Teilen, Anhang mit Checklisten, Tabellen, Plan-Vorlage, Glossar, Quellen. Gumroad. Preis offen.
- **Inhalt in 3 Sätzen:** Einsteiger scheitern selten an der Strategie, sondern an zu großen Positionen und Entscheidungen unter Stress. Das Buch baut den „Nordstern“: feste Regeln für Risiko (1-%-Regel, Positionsgröße, Stop, Hebel, Kosten) und für den Kopf (Denkfallen, FOMO, Rachetrades, Tilt, Rituale). Am Ende stehen ein schriftlicher Trading-Plan, ein Journal und ein 90-Tage-Übungsplan.
- **Leseprobe (Lead-Magnet):** Einleitung + Teil I (Kap. 1 und 2), 21 Seiten, mit vollständigem Inhaltsverzeichnis („IM BUCH“) und CTA-Seite.
- **Quellen der Manuskriptdateien:** `manuskript/*.md`, Satz mit `python3 scripts/build_book.py brands/ebook/books/traders-north-star`.

## Die 10 stärksten Erkenntnisse (Rohstoff für Videos)
| # | Erkenntnis | Kapitel | Warum überraschend? | Format-Idee |
|---|---|---|---|---|
| 1 | −50 % braucht +100 %, −75 % braucht +300 % | 2 | Fühlt sich symmetrisch an, ist es nicht | Typo-Tafel mit hochzählender Zahl |
| 2 | +20 % und dann −20 % = Minus | 2 | Fast jeder rechnet falsch | „Rechne mit“-Frage im Hook |
| 3 | Gleiche Strategie: 1 % Risiko ≈ 0 % Halbierungsgefahr, 20 % Risiko ≈ 83 % | 2 | Die Strategie ist nicht das Problem | Zwei Balken nebeneinander, Ladebalken |
| 4 | Bei 50 % Trefferquote kommen in 100 Trades mit ~81 % Wahrscheinlichkeit 5 Verluste am Stück | 2 | „Pech“ ist Statistik | Münzwurf-Animation |
| 5 | 80 % Trefferquote kann Geld verlieren, 40 % kann Geld verdienen | 1 | Trefferquote gilt als Qualitätsmerkmal | Trader A vs. B |
| 6 | Der Stop bestimmt die Positionsgröße, nicht umgekehrt | 4 | Anfänger kaufen „nach Gefühl“ | 30-Sekunden-Lektion mit Formel |
| 7 | Verluste fühlen sich ~2× so stark an wie Gewinne (Kahneman/Tversky) | 7 | Erklärt Verlust-Aussitzen | Denkfehler-Serie |
| 8 | Das aktivste Fünftel der Anleger: 11,4 % vs. Markt 17,9 % (Barber/Odean 2000) | 1 | Mehr handeln = schlechter | Zahl + Quelle eingeblendet |
| 9 | Rachetrade-Kette: aus −80 € werden −19 % an einem Vormittag | 8 | Jeder kennt das Gefühl | Uhrzeit-Timeline (Max) |
| 10 | Lenas Plan hat kein Gewinnziel, nur ein Prozessziel | 10 | Widerspricht der Lambo-Kultur | Ruhiges Storytelling |

## Besondere Verkaufsargumente
- Was kann dieses Buch, was kostenlose YouTube-Videos nicht können? Eine vollständige Reihenfolge (Risiko → Kopf → System), eigene Simulationen, druckfertige Checklisten, Plan-Vorlage und ein 90-Tage-Plan statt Einzeltipps.
- Ehrlichkeit als Positionierung: keine Signale, keine Gewinnversprechen, Studien mit Quellen.
- Beweise: Studien (ESMA 2018, Chague et al. 2019, Barber/Odean 2000, Kahneman/Tversky 1992), eigene Monte-Carlo-Simulationen (`werkzeuge/simulation_kapitel2.py`). Leserstimmen: noch keine.

## Zitate / Sätze mit Unterstreich-Potenzial
- „Der Markt bewegt sich. Dein Nordstern nicht.“
- „Schnell reich werden ist das Versprechen. Lange genug überleben ist die Strategie.“
- „Eine gute Strategie mit zu viel Risiko ist eine schlechte Strategie.“
- „Im Trading fühlen sich die richtigen Entscheidungen oft falsch an.“
- „Es gibt immer einen nächsten Trade.“
- „Wenn du eine Regel nur einhältst, wenn sie bequem ist, ist es keine Regel.“

## Vor dem Verkauf offen
- Impressum: Name eingetragen (Louis Heiberger, 2026-12-11); Anschrift fehlt noch (`book.json → impressum`).
- Preis und Gumroad-Link (`shop_url`) eintragen; der Link erscheint dann als Knopf am Ende der Leseprobe.
