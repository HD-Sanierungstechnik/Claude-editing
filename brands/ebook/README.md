# E-Book-Dachmarke (Arbeitsname „Randnotiz“)

Ein zentraler Account, beliebig viele E-Books aus beliebigen Genres. Jedes Buch hat seinen eigenen Bereich und Look, alle teilen dieselben Marken-Anker.

```
brands/ebook/
├── README.md          ← du bist hier
├── brand.json         Dachmarke: Name, Farben, Schriften, 5 Anker, CTAs (Tokens)
├── marke.md           Markenkonzept: Idee, Psychologie, Positionierung, Ressorts, Stimme
├── identitaet.md      Visuelle Grundidentität: Farben, Typo, Layout, Bildsprache, Motion
├── formate.md         Formate A–F mit Beat-Sheets, Serien, Stories, Hook-Baukasten
├── strategie.md       Content-Mix, Rhythmus, Wochenplan, Launch-Bogen, Funnel, KPIs, Recht
├── workflow.md        Ablauf pro Buch und pro Video (12 Schritte)
├── genres/            Genre-Kits (Ressort, Palette, Look, Musik, Formatgewichte, Hooks, Pflichten)
└── books/
    ├── _vorlage/      Vorlage für jedes neue Buch
    └── <buch>/        book.json · 01-buch · 02-zielgruppe · 03-strategie · 04-visuell
                       05-ideen · 06-plan · skripte/ · videos/<datum>-<format>-<thema>/ · performance.csv
```

## Schnellstart
```bash
python3 scripts/new_book.py --list
python3 scripts/new_book.py <slug> --titel "Buchtitel" --genre trading
python3 scripts/new_video.py <slug> D "Thema des Videos"
python3 scripts/build.py brands/ebook/books/<slug>/videos/<ordner> --qc
python3 scripts/performance.py
```

## Vererbung
`brand.json` (Dachmarke) → `genres/<genre>.json` (Ressort) → `books/<slug>/book.json` (Buch) → `videos/…/edit.json` (Video).
Jede Ebene überschreibt nur, was sie anders braucht. Neue Bücher oder Genres ändern nichts an bestehenden Kampagnen.
