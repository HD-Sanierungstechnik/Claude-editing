# Schnittstudio – Referenz

Modularer Ablauf, jeder Schritt einzeln aufrufbar und über `projects/<p>/edit.json` steuerbar.

```
Wissensbasis lesen → analyze.py (Material sichten) → brief.md (Konzept) → lookbook.py (Look wählen)
→ edit.json → build.py --draft → build.py --format all --qc → QC-Bilder ansehen → knowledge/ ergänzen
```

| Skript | Zweck |
|---|---|
| `scripts/analyze.py projects/<p> [clips]` | Technik, Szenenwechsel, Helligkeit/Sättigung, Ton/Pausen + Kontaktbogen pro Clip |
| `scripts/lookbook.py CLIP --at 2.0` | alle Looks auf einem Standbild nebeneinander |
| `scripts/build.py projects/<p> [--draft] [--format 9:16\|16:9\|1:1\|all] [--quality social\|master] [--qc]` | Schnitt → Übergänge → Korrektur/Look → Ton → Remotion (Untertitel, Titel, Hook, Endcard) |
| `scripts/qc.py VIDEO --format F --timeline T` | technische Prüfung + Kontaktbogen, Übergangsbogen, erster/letzter Frame, Wellenform |
| `scripts/soundkit.py sfx` / `bed --len --drop --bpm` | lizenzfreie SFX und Musikbett (Fallback ohne Library) |
| `scripts/silence.py`, `transcribe.py`, `ingest.py` | Pausen finden, Untertitel, Uploads übernehmen |

## edit.json – alle Felder

**Projekt:** `format`, `reframe` (`blur`|`crop`), `resolution` (`"4k"`), `quality`, `look`, `music`, `atmo`, `audio`, `voice`, `sfx`, `sfxLead`, `hook`, `captions`, `highlight`, `titles`, `cta`, `by_format`.

**Segment:**
| Feld | Wirkung |
|---|---|
| `src`, `in`, `out` / `duration` | Quelle (Video oder Foto) |
| `transition` | `{"type": "whip", "dur": 0.25, "sfx": "whoosh"\|null}` – wie das Segment hereinkommt. Typen: dissolve, dip, flash, whip, whipright, slide, push, zoom, blur, circle, wipe, reveal, pixel, cut oder rohe xfade-Namen |
| `speed` | konstantes Tempo (Ton wird mitgezogen) |
| `ramp` | `[v0, v1]` lineare Speed-Ramp (Ton stumm, Sound kommt aus SFX) |
| `smooth` | Zeitlupe mit berechneten Zwischenbildern |
| `motionBlur` | Bewegungsunschärfe bei Beschleunigung |
| `zoom` | `[von, bis]` Push-in/Pull-out, `[1.1, 1.1]` = Punch-in |
| `focus` | `[x, y]` 0–1, Bildausschnitt bei `crop` bzw. Zoom-Zentrum |
| `correct` | `{"exposure", "contrast", "saturation", "gamma", "temp"}` Clip angleichen |
| `mute`, `volume` | Originalton |
| `by_format` | Überschreibungen je Format |
| `_warum` | Begründung (landet in `build/timeline_*.json`) |

**Look:** `{"name": "cinematic|dark_luxury|clean|documentary|commercial|corporate|vintage", "strength": 0.5}` oder `{"lut": "assets/luts/x.cube", "strength": 0.4}`.

**Ton:**
- `music`: `file`, `volume`, `start`, `duck`, `fadeIn`, `fadeOut`, `alignDrop: {"musicSec": 32.1, "videoSec": 4.7}` (Drop der Musik auf Bildmoment).
- `atmo`: `{"file", "volume"}` Hintergrundgeräusch über die ganze Länge.
- `audio`: `silent` (komplett stumm, keine Tonspur), `originalVolume`, `transitionSfx` (Auto-Whoosh/Impact an Übergängen), `lufs`, `truePeak`.
- `voice.clean`: Hochpass, Entrauschen, Kompressor für Sprache.
- `sfx`: `[{"file": "riser" | "assets/sfx/x.wav", "at": 3.1, "volume": 0.5}]`.

**Vorlage READCHARGE (E-Book-Dachmarke):** `template: "readcharge"` (oder aus `brand.json`), `kicker` („READCHARGE · Nº 014 · GELD“), `underline` (Wort im Hook, wird live unterstrichen), `cover` (Bild fürs Buchcover auf der Endcard), `soundLogo` (z. B. `"chargelogo"`, liegt automatisch auf dem Start der Endcard). Ladebalken füllt sich über die Inhaltslänge; Endcard = Papier, „100 % geladen“, Titel, CTA-Button (`cta.title` = Satz/Buchtitel, `cta.subtitle` = Button). Code: `remotion/src/ReadCharge.tsx`.

**Vorlage NOIR (Cinematic Dark Luxury):** `template: "noir"`, Look `noir`. `titles` = kleine zentrierte Zeilen Wort für Wort (`sub` = Wort in Akzentfarbe, `style: "center"` = größer). Ende: `cta.bookSec` (Buch-Reveal mit Licht-Sweep, `cta.line` darunter), danach CTA (`cta.subtitle` groß in Akzent, `cta.offer` darunter), `cover` = Buchcover, `kicker` = Kennzeichnung oben links. Code: `remotion/src/Noir.tsx`, Beispiel: `brands/ebook/books/traders-north-star/videos/2026-12-11-the-edge/`.

**Titel:** `titles: [{"text", "sub", "from", "to", "style": "center|lower|kicker"}]` – Mask-Reveal, max. 3 Wörter.

## Ausgaben
- `output/<p>_<format>.mp4` – fertiges Video
- `projects/<p>/build/timeline_<format>.json` – jede Schnittstelle mit Zeit, Übergang, SFX, Begründung
- `output/qc/<name>/` – bericht.md, kontaktbogen.png, uebergaenge.png, erster/letzter_frame.png, ton.png
