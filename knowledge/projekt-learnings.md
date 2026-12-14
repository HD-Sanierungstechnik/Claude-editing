# Projekt-Learnings

## 2026-12-10 – Studio-Demo (Testvideo, synthetisches Material)
- Ausgangsmaterial war ein Pipeline-Testclip (Testbilder mit eingebranntem Text, kein echter Ton) → Untertitel/Hook aus, Originalton auf 0.
- **Einstiegspunkte genau prüfen:** Text im Material wechselt nicht exakt auf dem Szenenwechsel; erster Durchgang zeigte „SCHIMMEL ÜBERALL“ noch im Folgeclip. Kontaktbogen mit 4 Bildern/s (QC) deckt das auf.
- **Endcard-Durchscheinen:** 90 % Markenfarbe reichte nicht, das letzte Bild war lesbar. Lösung: Backdrop-Blur + 93 %.
- **Push-in auf Text:** Zoom > 1,1 schneidet Textzeilen am Rand an → bei Text im Bild höchstens 1,08–1,12, QC-Kontaktbogen prüfen.
- **Rampe in einen Flash** verschluckt den Inhalt der Rampe; wichtige Info vor die Rampe legen.
- **Musik-Drop exakt:** Drop = `at` der Flash-Transition aus `build/timeline_*.json`, Musikbett mit `soundkit.py bed --drop <at>` erzeugen.
- Synth-Musikbett: Hall-Impulsantwort normieren, sonst Rauschteppich; Spannungsteil ~6 dB leiser als Drop.
- Renderzeit 1080p, 11 s, drei Formate: ~6 min (Zeitlupe mit Zwischenbildern + Zoom auf doppelter Auflösung kosten am meisten).

## 2026-12-11 – Aufbau E-Book-Dachmarke (Systemtest, synthetisches Material)
- Marke pro Video über `edit.json → brand` funktioniert: Ressort-Akzent (Trading-Grün) erscheint in Hook-Box, Titel-Linie und Endcard-Button.
- **Lange Einzelwörter in `titles`** („Verlustaversion“) wurden bei 9:16 abgeschnitten → `Titles.tsx` verkleinert die Schrift jetzt automatisch, bis das längste Wort in 86 % der Breite passt.
- Remotion braucht `cd remotion && npm ci`, falls `node_modules` fehlt (frischer Container).

## 2026-12-11 – READCHARGE-Vorlage (Demo, synthetisches Material)
- Serif-Hook braucht ~104 px (1,35 × hookSize), sonst wirkt er neben dem Ladebalken zu leise; Untertitel in Normalschreibung ~92 px.
- Endcard ohne Cover: Block vertikal zentrieren + `text-wrap: balance`, sonst bleibt ein Wort allein („auf.“) und unten entsteht ein Loch.
- Sound-Logo gehört exakt auf `contentSec` (Start der Endcard) – `soundLogo` in edit.json erledigt das.
- Fontsource-woff2 „latin“ enthält ä/ö/ü/ß; Schriften liegen in `remotion/public/fonts/` mit OFL-Lizenz.

## 2026-12-11 · Cinematic Reel „the edge“ (THE TRADER'S NORTH STAR, Dark Luxury)
- **Stock legal beschaffen:** Pexels-Videos lassen sich über den offiziellen Download-Link `https://www.pexels.com/download/video/<id>/` laden (leitet auf `videos.pexels.com`); IDs per Websuche mit `allowed_domains: pexels.com` finden. Suchseiten selbst sind per Cloudflare gesperrt, nicht umgehen.
- **Personen-Konsistenz mit Stock:** Protagonist fast nur als Silhouette/Rückansicht zeigen (dunkle Haare, dunkle Kleidung), höchstens eine Einstellung mit Gesicht im Halbschatten. Augen-Close-ups anderer Personen weglassen, sie brechen die Figur.
- **Musik aufs Schnittraster:** Segmentlängen als Vielfache eines halben Schlags (80 BPM → 0,375 s) planen; Übergänge mit Dauer (dip/dissolve) verkürzen die Zeitleiste → das Segment danach um die Übergangsdauer verlängern, sonst rutscht alles vom Raster.
- **Eigene Filmmusik:** `score.py` im Videoordner (Drone, Felt-Piano, Uhr-Ticken als Motiv, Herzschlag, Boom). Booms nicht >6–8 dB über dem Rest, sonst drückt loudnorm den ganzen Track; Wendepunkt muss lauter/wärmer sein als die Spannung davor (RMS je 1,5 s prüfen).
- **Look `noir`:** Teal-Schatten, Sättigung 0,72, Luma-Korn `noise=c0s=7:c0f=t+u` – vereinheitlicht Stock aus sehr unterschiedlichen Quellen gut. Helle Clips (Papier, Wand) zusätzlich mit `correct.exposure` −0,08 bis −0,16 angleichen.
- **Crop-Fokus vertikal:** bei Rückansicht vor heller Wand `focus` y ≈ 0,6 + Zoom 1,1; y = 0,85 schnitt den Kopf ab.
- **Typo:** bei zentrierten Zeilen `textWrap: 'balance'`, sonst bleibt ein Wort allein in Zeile 2 („entry.“, „you.“).
- Remotion-Vorlage `template: "noir"` (`remotion/src/Noir.tsx`): Wort-für-Wort-Zeilen aus `titles` (`sub` = Akzentwort, `style: center` = größer), Buch-Reveal (`cta.bookSec`, `cta.line`) und CTA (`cta.subtitle` groß, `cta.offer`), `kicker` = Kennzeichnung oben links.

## 2026-12-11 · TNS Reel „the edge“ v2
- Ein-Wort-Untertitel: Wörter < 0,2 s („the“, „a“) mit dem Folgewort koppeln, sonst 2-Frame-Blitz. Remotion `interpolate` braucht streng steigende Stützstellen → Mindestlänge 4 Frames.
- Text mittig auf Luftbildern: Schilder/Logos im Bild prüfen; Abschnitt mit anderem In-Punkt wählen statt Text zu verschieben.
- KI-Voiceover ohne Hugging Face: Kokoro ONNX von GitHub-Releases; Wortzeiten per DTW gegen einzeln synthetisierte Wörter.
- three.js in Remotion: Texturen async → nach Laden `advance()` aufrufen, erst dann `continueRender`; Render mit `--gl=swangle`. Nebel mit der Kamera mitziehen, sonst wird das Objekt beim Rückzug dunkel.
- Epidemic Downloads brauchen Host `audiocdn.epidemicsound.com` in der Netzwerk-Allowlist.

## 2026-12-12 · TNS Reel „Striker“ (Blender-Buch)
- Prominente als „What if“-Aufhänger: nie echte Person (Name, Gesicht, Nummer, Doppelgänger) ohne Erlaubnis; Archetyp („the world's best striker“) mit Silhouetten trägt die Idee genauso.
- Musik-Drop exakt auf den Ballkontakt legen (Kick-SFX + Drop auf demselben Frame) = stärkster Moment im ersten Drittel.
- Blender per pip (`bpy` 5.3, Python 3.13) läuft headless in der Cloud: Cycles CPU, 20 Samples + OIDN, 1080×1920 ≈ 16 s/Frame auf 4 Kernen (261 Frames ≈ 70 min, im Hintergrund rendern).
- bpy-Falle: `primitive_cube_add` bringt eine eigene UV-Map mit. Eigene UV-Ebene anlegen reicht nicht, die Textur nutzt die aktive Render-UV → alte UV-Ebenen löschen oder `active_render = True`, sonst erscheint statt des Covers ein Farbverlauf.
- Buch-Cover in Cycles: Coat 0 und `Specular IOR Level` ≈ 0,25, Key neutral statt warm, sonst wird ein schwarzes Cover braun.
- Gegenlicht macht einen hellen Fleck auf glänzendem Boden vor der Kamera: Light Linking (`light.light_linking.receiver_collection` = nur Buchteile) statt Spread/Umpositionieren.
- Seitenrichtung three.js → Blender: (x, y, z) → (x, −z, y); nach der Übertragung Rücken-/Schnittseite im Testbild prüfen (war gespiegelt).

## 2026-12-13 · TNS Reel „PS2 Game“ (Blender, Spiel-HUD)
- Viral-Format „If my X was a PS2 game“: Story als Level erzählen (LEVEL 1, GAME OVER?, NEW ITEM ACQUIRED, SKILL UNLOCKED, LEVEL COMPLETE). Das Produkt wird zum Item, das die Wende bringt – Produktplatzierung ohne Werbegefühl.
- PS2-Look günstig: in 360×640 rendern (Cycles 12 Samples ≈ 2,5 s/Frame auf 4 Kernen), Farbtiefe 5 Bit/Kanal mit 4×4-Bayer-Dither, dann Nearest-Upscale ×3, jede dritte Zeile 7 % dunkler. Texturen mit `interpolation = "Closest"`, flache Schattierung, Figur aus Quadern mit Pivot-Empties (Schulter/Ellbogen/Hüfte/Knie) statt Rig.
- Gesichter als 64×64-PNG mit Alpha auf einer Ebene vor dem Kopf; Ausdruck (stress/sad/focus/smile) pro Shot tauschen = sofort lesbare Emotion.
- bpy-Armwinkel: Euler XYZ, x = Arm nach vorn heben, danach z dreht nach innen (rechter Arm +z, linker −z). Hände am Kopf: Schulter 155°, Ellbogen 105°, z ±38°.
- „Rich“-Enden der Trading-Referenzen (Geld, Autos) nicht übernehmen: Ersatz-Payoff = Status/Ruhe („THE CALM TRADER“, Tage mit eingehaltenen Regeln).
- Epidemic EditRecording mit `requiredRegionsAtOffsets` kann ohne Ergebnis enden (`edit: null`). Dann Volltrack laden und selbst auf Taktgrenzen schneiden (Takt = 60/BPM × 4), 12 ms Überblendung.

## 2026-12-13 · TNS Reel „Grandma took my mouse“ (Blender, Pixar-ähnliche Figuren)
- Comedy-Kurzfilm statt Motivationsspruch: Gegensatz-Figur (Oma mit Strickzeug) löst das Problem des Zielkunden in 4 Handgriffen (Maus nehmen, löschen, zwei Linien, ein Klick). Das Buch ist die Pointe („where did you learn that?“), nicht die Werbung. Ergebnis des Trades bewusst offen lassen (Bildschirm aus, sie strickt weiter) → keine Gewinnaussage nötig.
- Pixar-Look ohne KI-Generator: Figuren aus Grundkörpern (Kugeln mit Subdivision, Bevel-Quader, Bezier-Röhren), große Augen mit Coat-Sklera, Lider als Halbkugel-Schalen (Rotation = Lidschluss), Lippe als Bezier mit verschiebbaren Mundwinkeln, SSS-Haut, Sheen-Stoffe. AgX „Medium High Contrast“, Belichtung −1,2 bis −1,5, sonst wirken die Farben ausgewaschen.
- Arme per eigener Zweigelenk-IK (Schulter-Euler aus Ober-/Unterarmrichtung + Pol-Vektor, Ellbogen = −(π − Innenwinkel)) statt Winkel raten: Hand landet zuverlässig auf Maus, Tasse, Buch.
- Requisit zur Kamera ausrichten (Buch mit `to_track_quat("Y","Z")` auf die Kamera drehen, Hand per IK an die Kante) ist robuster als es an das Handgelenk zu hängen.
- Vertikales 9:16 ist schmal: Zwei Figuren in einem Bild nur, wenn sie aus Kamerasicht < 25° auseinander stehen; sonst Möbel verschieben oder Kamera erhöht von vorn über die Monitore.
- Rendern auf Zweien (jedes 2. Frame, nur innerhalb einer Einstellung, damit Schnitte framegenau bleiben) halbiert die Zeit; bei stilisierten Figuren fällt das kaum auf. 540×960, 16 Samples + OIDN ≈ 20 s/Frame auf 4 Kernen, mit Lanczos + leichter Unschärfemaske auf 1080×1920.
- Farbdramaturgie trägt die Geschichte: Chaos = rotes flackerndes Monitorlicht; nach dem Aufräumen warmes Lampenlicht und ruhige Bildschirme.
- 2026-12-13 Sculta (Open Source, Rust, 3D-CAD-Kern für KI-Agenten, v0.4.6, `npm i sculta-3d`, Quelle: github.com/wrong-nebula/sculta README) für harte Requisiten genutzt: Monitor, Maus, Tastatur, Schreibtisch, Teetasse als `.sculta`-Skripte (`box | bevel | cut | mat`, `revolve | shell`, `array`), Export `eval --scene --out X.glb` in ~30 ms, Import in Blender per `import_scene.gltf`. Gut für technische/hart-kantige Teile; Figuren, Mimik, Licht und Rendering bleiben in Blender. Fallen: keine verschachtelten Comprehensions (`for i … for j …` → zweimal `array`), `bevel(segs>1)` nur an Rändern/Prismen (sonst Fase), ohne `--scene` wird nur das letzte Teil exportiert. Lizenz GPL-3.0 (nur Werkzeug, die erzeugten Modelle sind eigene Arbeit).

## 2026-12-13 · TNS Reel „They said trading is gambling“ (Blender, Klassenzimmer)
- Vorbild-Struktur „Lehrer lacht über den Traum → Absturz → Lernen → späte Genugtuung“ funktioniert ohne Geld-Ende: Genugtuung = der Zweifler fragt „wie?“, bekommt das Buch und liest es heimlich nachts („He's on chapter three.“). Das Buch ist Pointe und Beweis zugleich, ohne Gewinnaussage.
- Englischer Sprecher (Kokoro) + Wortgruppen-Untertitel (1–3 Wörter, Schlüsselwörter gelb/rot) statt reiner Texttafeln: Untertitel aus den Wortzeiten erzeugen, Gruppen je Zeile von Hand festlegen.
- Zwei Sets in einer Blender-Datei: zweites Set um 20 m in x versetzen und Lichter pro Set per `hide_render` schalten (`mode()` je Einstellung: Tag/Nacht/Lampe/Morgen). Eine Figur (Milo) wandert zwischen den Sets.
- Spiegel-Falle Monitor-Nahaufnahme: Die Kamera schaut Richtung −y auf den Bildschirm, also liegt Welt-+x im Bild links. Testbild mit kurzer Brennweite machen, bevor man auf ein Detail (z. B. „STOPPED OUT“) zielt.
- Nahaufnahmen im Hochformat: Kopf + gehobene Hand brauchen ~1,7 m Abstand bei 38 mm (sensor_height 24); unter 1 m füllt das Gesicht das ganze Bild.
- Musikdramaturgie: nachdenklicher Track bis zum Verlust, harter Stopp mit Low-Hit, Stille unter „A lot.“, dann derselbe Track ab der Aufbau-Stelle (44 s) zur Wende. Ducking unter Sprache ca. −9 dB.
