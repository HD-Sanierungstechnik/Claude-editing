"""Gemeinsame Zeitleiste für Blender-Render und Compositing (Sekunden, 30 fps).
Takt der Musik: 160 BPM → 1,5 s pro Takt, Drop bei 12,6 s."""
FPS = 30
LENGTH = 31.5
SHOTS = [
    # name, start, end
    ("title", 0.0, 2.6),
    ("loss_screen", 2.6, 4.5),
    ("face_stress", 4.5, 6.3),
    ("revenge", 6.3, 8.1),
    ("slump", 8.1, 10.0),
    ("dm", 10.0, 12.6),
    ("item", 12.6, 15.6),
    ("read", 15.6, 17.1),
    ("write", 17.1, 18.6),
    ("skip", 18.6, 20.1),
    ("streak", 20.1, 21.6),
    ("victory", 21.6, 24.6),
    ("cta", 24.6, 31.5),
]


def shot_at(t):
    for name, a, b in SHOTS:
        if a <= t < b:
            return name, a, b
    return SHOTS[-1]
