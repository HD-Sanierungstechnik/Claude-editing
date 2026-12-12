# „Viral AI Video Master Guide“ (@khuzaima.tech): was taugt davon für uns

- **Quelle:** „Viral AI Video Master Guide“ von @khuzaima.tech (Instagram), PDF, 37 Seiten, erstellt
  10.12.2026, plus drei Skill-Dateien `khuzaima-cartoon-history`, `khuzaima-stickman`,
  `khuzaima-3d-family` (Google-Drive-Ordner „Viral AI Video Kit“). Vom Nutzer am 12.12.2026 geschickt.
- **Geprüft:** 12.12.2026, vollständig gelesen. Kein Code, keine Skripte, keine versteckten
  Anweisungen, keine Abfrage von Schlüsseln oder Passwörtern, keine Links außer zu den eigenen
  Drive-Dateien. Die `.skill`-Dateien sind ZIP-Archive mit genau dem Inhalt der `-SKILL.md`-Textdateien.
- **Eingebunden als:** diese Notiz, Studio-Skill `.claude/skills/erklaer-short/`, Fakten-Labels in
  `edit.json` (`labels`, erscheinen auf dem gesprochenen Wort).
- **Nicht übernommen:** die drei Skills selbst (siehe unten).

## Was drin ist

1. **Drei KI-Stile** (Bild-Modell → Bild-zu-Video-Modell → Schnitt): Cartoon History (2D-Zeichentrick,
   wahre Geschichten mit Twist), Stickman Explainer (Strichmännchen erklärt in 3D-Spielwelt, „warum ist
   X so?“), 3D Family Moment (Pixar-artige Gefühlsmomente). Je Stil: Look, Beat-Struktur mit Sekunden,
   Stimme, Musik, typische Fehler, fertige Prompts.
2. **Die drei Skills**: zu 95 % identisch. Sie schreiben ein Produktionspaket (3 Titel, Skript,
   Shotliste, Style-Lock-Prompt, Shot-Prompts, Sprecher, Musik, Schnittanweisung, bei Ads 3 Hook-Varianten).
   Sie verweisen auf je drei Formatdateien, enthalten aber nur eine.
3. **„Coded 3D Shorts with Claude“**: ein Kurzfilm, der komplett per Code gezeichnet wird (three.js im
   Headless-Browser, ffmpeg), Beispiel Kornnatter-Terrarium, 107 s, 59 Shots, 0 Video-Credits.

## Was wirklich gut ist (übernommen)

**Dramaturgie, passt 1:1 zu unseren Psychologie-Regeln und schärft sie:**
- **Erst scheitert die naheliegende Lösung, dann kommt die richtige.** (Stickman-Struktur) Für uns:
  „Schimmel einfach überstreichen?“ → kommt nach 3 Wochen wieder → warum (Feuchte in der Wand) →
  die echte Lösung. Zeigen statt erzählen: das Scheitern muss sichtbar sein.
- **Problem-Schleife alle ~12 s:** Problem als *sichtbares Verhalten* → ein Fakt warum → „also
  machen wir X“ → wie X wirkt → Name von X. Jede Schleife öffnet und schließt eine Frage.
- **Falsches Ende bei 50–60 %:** „Jetzt ist alles trocken … außer …“ und noch eine Schleife.
- **Twist bei ~75 %:** etwas, das wie ein Problem aussieht, aber normal ist (z. B. „Wand riecht nach
  der Trocknung noch, das ist normal“). Belohnt, wer dranbleibt, und ist der Satz, den Leute weitersagen.
- **Regel am Ende:** „Wenn bei dir X passiert, mach Y“ – fließt direkt in unseren CTA.
- **Die Baustelle ist der Fortschrittsbalken:** was erledigt ist, bleibt sichtbar im Bild.
- **Nie mit „Im Jahr 1963 …“ / „Wir sind die Firma …“ anfangen.** Jahr oder Ort erst in Shot 3–4.
- **Payoff halten:** die Auflösung (Nachher-Bild, erleichterter Kunde) 2–3 s stehen lassen, nicht wegschneiden.
- **Ende auf einer Reaktion** (1 s gehalten): das Bild, das Leute screenshotten.

**Bildsprache ohne Sätze:**
- Zahlen als schwebende Labels mit Einheit („85 % Feuchte“, „12 °C“, „3 cm Putz“), die genau auf dem
  gesprochenen Wort einploppen (mit kleinem Überschwingen). → umgesetzt als `labels` in `edit.json`.
- Pfeile für Unsichtbares (Luftstrom, Wärme, aufsteigende Feuchte), Häkchen für „erledigt“.
- Jedes Element erscheint auf dem Wort, das es nennt, nie davor. Alles an Wort-Zeitstempel binden,
  keine Sekunden von Hand tippen: dann passt sich das Bild an, wenn der Sprechertext sich ändert.

**Arbeitsweise (haben wir schon, bestätigt):**
- Kontaktbogen nach jedem Render ansehen: fast alle Fehler fallen im Bild auf, nicht im Code.
- Billig entwerfen, einmal final rendern (`build.py --draft`).
- Keine Schrift von KI-Modellen erzeugen lassen; Untertitel kommen im Schnitt.
- Bei KI-Bildern: zuerst eine Figur/Referenz festlegen und in **jedem** Shot mitgeben, ein
  markantes, immer gleiches Detail (bei uns z. B. die Firmenjacke, der gelbe Messkoffer).

## Kritisch / nicht übernommen

- **Für HD Sanierungstechnik passen die KI-Stile nur als Beiwerk.** Unser Vertrauen kommt aus echten
  Baustellen und echten Menschen. KI-Familien (Stil 3) oder erfundene „wahre Geschichten“ (Stil 1)
  wären für einen Handwerksbetrieb eher schädlich. Sinnvoll: kurze KI- oder Code-Animationen, die
  *Unsichtbares* erklären (wie Feuchte durch die Wand zieht), eingebettet zwischen echtem Material.
  KI-Material auf den Plattformen als KI kennzeichnen.
- **Zahlen wie „10M+ Views“, „9,5 Mio. Views“, „Millionen in Wochen“** sind nicht belegt. Werbesprache
  eines Creators, der weitere Kits verkauft (Lead-Magnet für Instagram).
- **Die drei Skills nicht in den Claude-Account laden:** sie fragen nach Format, das nicht enthalten ist,
  zielen auf „faceless pages“ und englische Inhalte, und unser Studio-Skill `erklaer-short` deckt
  das Brauchbare mit unseren Regeln (Deutsch, Safe Zone, Marke, CTA) ab.
- **edge-tts** (kostenlose Microsoft-Stimme im Coded-Short-Teil) nutzt einen inoffiziellen Zugang;
  für Werbung mit unklarer Lizenz, daher nicht verwenden.
- **Coded 3D Shorts** (three.js-Diorama): eindrucksvoll, aber ~100 KB Code pro Film. Für uns nur, wenn
  wir eine wiederkehrende Erklär-Serie mit eigenem Look wollen. Die Prinzipien daraus (Wort-Cues,
  Pop-ins, Labels) laufen bereits über Remotion.
- Schnittvorgaben im Skill (CRF 18, AAC 192k, Musik 20 dB unter Sprache, −14 LUFS) decken sich mit
  unseren; Untertitel bei 70 % Bildhöhe liegen bei uns schon bei 68 % in der Safe Zone.
