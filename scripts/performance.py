#!/usr/bin/env python3
"""Performance aller E-Book-Videos auswerten (aus brands/ebook/books/*/performance.csv).

    python3 scripts/performance.py            # Übersicht nach Buch, Format, Hook-Typ, Plattform
    python3 scripts/performance.py --md out.md

Kennzahlen pro Gruppe: Videos, Ø Views, Ø Hook-Rate, Ø Wiedergabe %, Sends/Saves/Follows je 1.000 Views, Verkäufe.
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS = ROOT / "brands" / "ebook" / "books"


def num(v):
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        return None


def rows():
    for f in sorted(BOOKS.glob("*/performance.csv")):
        if f.parent.name == "_vorlage":
            continue
        for r in csv.DictReader(f.open(encoding="utf-8")):
            r["buch"] = f.parent.name
            yield r


def summary(data, key):
    g = defaultdict(list)
    for r in data:
        g[r.get(key) or "–"].append(r)
    out = []
    for k, rs in g.items():
        views = sum(num(r["views"]) or 0 for r in rs)

        def avg(col):
            vals = [num(r[col]) for r in rs if num(r[col]) is not None]
            return sum(vals) / len(vals) if vals else 0

        def per_k(col):
            return 1000 * sum(num(r[col]) or 0 for r in rs) / views if views else 0

        out.append((k, len(rs), views / len(rs), avg("hook_rate_pct"), avg("avg_watch_pct"),
                    per_k("shares"), per_k("saves"), per_k("follows"), sum(num(r["sales"]) or 0 for r in rs)))
    return sorted(out, key=lambda x: -x[5])


def table(title, rows_):
    lines = [f"### {title}", "", "| Gruppe | Videos | Ø Views | Hook-Rate % | Wiedergabe % | Sends/1k | Saves/1k | Follows/1k | Verkäufe |",
             "|---|---|---|---|---|---|---|---|---|"]
    for k, n, v, h, w, sh, sa, fo, s in rows_:
        lines.append(f"| {k} | {n} | {v:,.0f} | {h:.0f} | {w:.0f} | {sh:.1f} | {sa:.1f} | {fo:.1f} | {s:.0f} |")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--md", help="Bericht zusätzlich als Markdown speichern")
    a = ap.parse_args()
    data = list(rows())
    if not data:
        print("Noch keine Daten in brands/ebook/books/*/performance.csv.")
        return
    report = "\n".join(table(t, summary(data, k)) for t, k in
                       [("Nach Buch", "buch"), ("Nach Format", "format"), ("Nach Hook-Typ", "hook_typ"), ("Nach Plattform", "plattform")])
    print(report)
    if a.md:
        Path(a.md).write_text(report)


if __name__ == "__main__":
    main()
