# Formate & Export

| Format | Auflösung | Einsatz |
|---|---|---|
| 9:16 | 1080×1920 | Reels, TikTok, Shorts |
| 1:1 | 1080×1080 | Feed |
| 4:5 | 1080×1350 | Feed |
| 16:9 | 1920×1080 | YouTube, Website |

- `build.py --format all` rendert 9:16, 16:9 und 1:1 in einem Lauf; `by_format` in edit.json für formatspezifische Werte.
- Hochkant-Material in 16:9: unscharfer Hintergrund (`reframe: blur`) statt schwarzer Balken. Wirkt aber klein → für 16:9 möglichst Querformat drehen.
- 4K: `"resolution": "4k"` (Schnitt in 4K, Remotion rendert mit Scale 2, Text bleibt proportional).
- Export-Presets: `social` (CRF 17, slow), `master` (CRF 12), `draft`. Immer H.264, yuv420p, BT.709, 30 fps, AAC 48 kHz.
- QC-Hinweis „Bitrate niedrig“ ist bei flächigem Material (Grafik, Testbilder) normal; bei echten Aufnahmen ernst nehmen.
