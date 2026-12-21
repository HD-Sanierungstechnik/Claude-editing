# Genre-Kits

Ein Kit pro Genre/Ressort. Es liefert Startwerte für jedes Buch dieses Genres; das Buch kann alles in `book.json` überschreiben.

| Feld | Bedeutung |
|---|---|
| `ressort`, `titel` | Name im Account (Kicker) und Langname |
| `stimmung` | Gefühl, das die Videos auslösen sollen |
| `palette` | `bg`, `ink`, `akzent` (Unterstreichung/Highlights), `akzent2`, `neutral` |
| `look`, `correct` | Farblook + Stärke und Grundkorrektur fürs Studio |
| `bildwelt`, `vermeiden` | Motive, die passen, und Klischees, die tabu sind |
| `musik`, `sfx` | Stimmung, BPM-Spanne, Suchbegriffe für Epidemic Sound, typische Sounds |
| `formate` | Gewichtung der Formate A–F (Summe 1) |
| `hooks` | Hook-Muster als Startpunkt (Zahlen nur mit Quelle) |
| `pflicht` | Rechtliche/ethische Pflichten des Genres |
| `tempo` | Schnittlänge in Sekunden, bevorzugte Übergänge |

**Neues Genre:** bestehendes Kit kopieren, Werte anpassen, Ressort und Akzent in `../marke.md` (Tabelle Ressorts) ergänzen. Akzent so wählen, dass er sich von den anderen Ressorts unterscheidet und auf Papier und dunklem Grund lesbar ist.
