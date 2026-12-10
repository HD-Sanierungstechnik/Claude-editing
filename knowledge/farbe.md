# Color Grading

- **Reihenfolge:** erst Korrektur (Weißabgleich, Belichtung, Clips angleichen), dann Look (Film Riot). Im Studio: pro Segment `correct`, danach globaler `look`.
- **Scopes statt Augenmaß:** Waveform (Belichtung), RGB-Parade (Farbstich), Vektorskop mit Skin-Line (Haut). Ersatz im Studio: `analyze.py` misst Helligkeit/Sättigung pro Clip.
- **Profi-Gewohnheiten (Darren Mostyn):** Clip ganz abspielen, nie nur Frame 1 graden; nach jedem Schritt Vorher/Nachher; Störlichter mit weichem Fenster absenken; Hauptmotiv leicht aufhellen.
- **LUT/Look-Dosierung:** kreative Looks nur 25–50 % Deckkraft. Im Studio `look.strength`.
- **Farbe nach Gefühl (Neog):** entsättigen lenkt auf Person; hoher Kontrast = Intensität; angehobene Schwarzwerte = verträumt; warm = einladend, kalt = roh.
- **HD-Standard:** „Clean Commercial“ = Look `commercial` bei ~50 %; Vorher leicht kühler (`temp` −0.06 bis −0.08, Sättigung 0.9), Nachher warm/klar (`temp` +0.07, `exposure` +0.02).
- Film-Look (Kodak 2383, Halation) nur stark reduziert.
- Lookbook: `python3 scripts/lookbook.py CLIP --at SEK` → alle 7 Looks nebeneinander, dann entscheiden.
