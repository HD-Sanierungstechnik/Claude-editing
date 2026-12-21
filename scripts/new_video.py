#!/usr/bin/env python3
"""Neues Video für ein E-Book anlegen: Ordner mit brief.md, Skript-Gerüst und vorbelegter edit.json.

    python3 scripts/new_video.py <buch> <A|B|C|D|E|F> <thema> [--datum 2027-01-12]

Die edit.json erbt Dachmarke (brands/ebook/brand.json), Ressort-Akzent, Look und Korrektur aus dem
Genre-Kit bzw. book.json. Danach nur noch Segmente, Hook und Musik eintragen und bauen:
    python3 scripts/build.py brands/ebook/books/<buch>/videos/<ordner> --draft
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAND = ROOT / "brands" / "ebook"

FORMATE = {
    "A": ("Cinematic Book Ad", "Begehren / Launch", [15, 30]),
    "B": ("30-Sekunden-Lektion", "Saves, Follows", [20, 35]),
    "C": ("Die Geschichte hinter …", "Watch Time, Sends", [30, 45]),
    "D": ("Denkfehler Nº", "Sends, Kommentare", [12, 25]),
    "E": ("Problem → Lösung", "Saves, Profilbesuche", [20, 35]),
    "F": ("Direct Response Ad", "Klick, Kauf", [15, 25]),
}


def merged(book, kit, key):
    """Buchwert schlägt Genre-Kit; leere Werte erben."""
    return book.get(key) or kit.get(key) or {}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("buch")
    ap.add_argument("format", choices=list(FORMATE))
    ap.add_argument("thema")
    ap.add_argument("--datum", default=dt.date.today().isoformat())
    a = ap.parse_args()

    bdir = BRAND / "books" / a.buch
    if not (bdir / "book.json").exists():
        sys.exit(f"Buch '{a.buch}' nicht gefunden. Anlegen mit scripts/new_book.py.")
    book = json.loads((bdir / "book.json").read_text())
    kit = json.loads((BRAND / "genres" / f"{book['genre']}.json").read_text())
    brand = json.loads((BRAND / "brand.json").read_text())
    palette = {**kit["palette"], **book.get("palette", {})}
    slug = re.sub(r"[^a-z0-9]+", "-", a.thema.lower()).strip("-")[:40]
    vdir = bdir / "videos" / f"{a.datum}-{a.format.lower()}-{slug}"
    if vdir.exists():
        sys.exit(f"{vdir.relative_to(ROOT)} existiert schon.")
    vdir.mkdir(parents=True)

    name, ziel, laenge = FORMATE[a.format]
    direct = a.format in "AF"
    edit = {
        "_info": f"{book.get('titel') or a.buch} · Format {a.format} ({name}) · Beat-Sheet: brands/ebook/formate.md",
        "format": "9:16",
        "reframe": "crop",
        "brand": {"file": "brands/ebook/brand.json", "primary": palette["bg"], "accent": palette["akzent"]},
        "look": merged(book, kit, "look"),
        "segments": [],
        "music": {"file": "", "volume": 0.3, "duck": True, "fadeOut": 1.2,
                  "_stimmung": merged(book, kit, "musik").get("stimmung", ""), "_epidemicId": ""},
        "audio": {"silent": False, "transitionSfx": False},
        "voice": {"clean": True},
        "sfx": [],
        "template": "readcharge",
        "kicker": f"{brand['name'].upper()} · Nº ___ · {kit['ressort'].upper()}",
        "hook": {"text": "", "durationSec": 2.4},
        "underline": "",
        "cover": book.get("cover") or None,
        "soundLogo": "chargelogo",
        "highlight": [],
        "captions": {"enabled": True, "wordsPerChunk": brand["captions"]["wordsPerChunk"]},
        "titles": [],
        "cta": ({"title": book.get("titel") or "Buchtitel", "subtitle": "Leseprobe gratis · Link in Bio", "durationSec": 3}
                if direct else {"title": "Lies dich jeden Tag auf.", "subtitle": "Folgen", "durationSec": 2.5}),
        "whisperModel": "small",
    }
    (vdir / "edit.json").write_text(json.dumps(edit, ensure_ascii=False, indent=1) + "\n")

    (vdir / "brief.md").write_text(f"""# {a.thema}

- **Buch:** {book.get('titel') or a.buch} · Ressort {kit['ressort']}
- **Format:** {a.format} – {name} · Ziel: {ziel} · Länge {laenge[0]}–{laenge[1]} s · 9:16
- **Serie / Nummer:** (Kicker: {brand['name'].upper()} · Nº ___ · {kit['ressort'].upper()})
- **Erkenntnis / Kapitel:**
- **Zielgruppe & Schmerzpunkt:** (aus ../../02-zielgruppe.md)
- **Hook – 3 Varianten:**
  1.
  2.
  3.
- **Gewählter Hook + Grund:**
- **CTA:** {edit['cta']['title']} / {edit['cta']['subtitle']}{' · Kennzeichnung „Werbung“' if direct else ''}
- **Musik:** {edit['music']['_stimmung']}
- **Pflicht (Genre):** {'; '.join(kit.get('pflicht', []))}

## Skript / Szenenplan
| Zeit | Bild | Text/Sprache | Ton | Warum |
|---|---|---|---|---|

## QC (vor Veröffentlichung)
- [ ] Hook in der ersten Sekunde, ohne Ton verständlich
- [ ] Anker: Kicker, Ladebalken, Unterstreichung, Endcard, Sound-Logo
- [ ] Untertitel korrekt, Safe Zone (oben 250, unten 420, rechts 140 px)
- [ ] Quelle genannt, Pflichten aus dem Genre-Kit erfüllt
- [ ] −14 LUFS, True Peak ≤ −1 dB
- [ ] Würde ich das jemandem schicken?
""")
    print(f"Angelegt: {vdir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
