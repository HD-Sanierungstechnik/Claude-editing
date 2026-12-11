#!/usr/bin/env python3
"""Neues E-Book als eigenen Marketingbereich anlegen (bestehende Bücher bleiben unberührt).

    python3 scripts/new_book.py trading-psychologie --titel "Der ruhige Trader" --genre trading
    python3 scripts/new_book.py --list          # Bücher und Genre-Kits anzeigen

Legt brands/ebook/books/<slug>/ aus der Vorlage an und trägt Titel/Genre in book.json ein.
Farben, Look und Musik erbt das Buch aus genres/<genre>.json, solange book.json sie nicht überschreibt.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRAND = ROOT / "brands" / "ebook"
BOOKS = BRAND / "books"
GENRES = BRAND / "genres"


def genres():
    return sorted(p.stem for p in GENRES.glob("*.json"))


def books():
    return sorted(p.parent.name for p in BOOKS.glob("*/book.json") if p.parent.name != "_vorlage")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?", help="kurzer Name, nur a-z, 0-9 und -")
    ap.add_argument("--titel", default="")
    ap.add_argument("--genre", help="eines der Genre-Kits in brands/ebook/genres/")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    if a.list or not a.slug:
        print("Bücher:", ", ".join(books()) or "(noch keine)")
        print("Genre-Kits:", ", ".join(genres()))
        return
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a.slug):
        sys.exit("Slug bitte nur aus a-z, 0-9 und Bindestrichen.")
    if a.genre not in genres():
        sys.exit(f"Unbekanntes Genre '{a.genre}'. Vorhanden: {', '.join(genres())}. "
                 f"Neues Genre: Kit als brands/ebook/genres/<name>.json anlegen (Vorlage: ein bestehendes Kit kopieren).")
    dest = BOOKS / a.slug
    if dest.exists():
        sys.exit(f"{dest.relative_to(ROOT)} gibt es schon – bestehende Kampagnen werden nie überschrieben.")

    shutil.copytree(BOOKS / "_vorlage", dest)
    book = json.loads((dest / "book.json").read_text())
    book.update({"slug": a.slug, "titel": a.titel, "genre": a.genre})
    (dest / "book.json").write_text(json.dumps(book, ensure_ascii=False, indent=1) + "\n")
    kit = json.loads((GENRES / f"{a.genre}.json").read_text())
    for f in dest.glob("0*.md"):
        f.write_text(f.read_text().replace("<Titel>", a.titel or a.slug))
    print(f"Angelegt: {dest.relative_to(ROOT)}  (Ressort {kit['ressort']}, Look {kit['look']['name']})")
    print("Nächste Schritte: 01-buch.md → 02-zielgruppe.md → 03-strategie.md → 04-visuell.md → 05-ideen.md")


if __name__ == "__main__":
    main()
