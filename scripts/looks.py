"""Farblooks (Color Grading) als ffmpeg-Filterketten.

Jeder Look ist bewusst dezent: Ziel ist eine eigene Atmosphäre, kein Instagram-Filter.
Hauttöne bleiben natürlich, weil die Verschiebungen vor allem in Tiefen und Lichtern liegen.

In edit.json:
  "look": {"name": "cinematic", "strength": 0.8}
  "look": {"lut": "assets/luts/mein_look.cube", "strength": 0.6}     # eigene .cube-LUT
Pro Segment zum Angleichen (vor dem Look):
  "correct": {"exposure": 0.04, "contrast": 1.0, "saturation": 1.0, "temp": -0.05}

Vergleich aller Looks auf einem Standbild: python3 scripts/lookbook.py VIDEO --at 2.0
"""
from media import ROOT

LOOKS = {
    # Teal & Orange, sanfte S-Kurve, leichte Vignette und Korn: Kino-Gefühl
    "cinematic": (
        "colorbalance=rs=-0.05:gs=-0.01:bs=0.06:rm=0.02:gm=0:bm=-0.02:rh=0.06:gh=0.02:bh=-0.05,"
        "curves=master='0/0.03 0.25/0.21 0.5/0.5 0.75/0.79 1/0.97',"
        "eq=contrast=1.04:saturation=1.04,"
        "vignette=angle=PI/5,noise=alls=4:allf=t"
    ),
    # Dunkel, edel, entsättigt mit warmen Lichtern: Premium, hochwertige Sanierung
    "dark_luxury": (
        "eq=brightness=-0.035:contrast=1.08:saturation=0.82,"
        "colorbalance=rs=-0.02:bs=0.04:rh=0.05:gh=0.03:bh=-0.03,"
        "curves=master='0/0.02 0.3/0.2 0.7/0.66 1/0.95',"
        "vignette=angle=PI/4,noise=alls=3:allf=t"
    ),
    # Nacht-Noir (Trading-Reels): tiefe Schwarzwerte, Teal-Schatten, neutrale Lichter,
    # entsättigt, feines Luma-Korn (kein Farbrauschen, siehe projekt-learnings)
    "noir": (
        "colorbalance=rs=-0.07:gs=-0.01:bs=0.06:rm=-0.03:gm=0.0:bm=0.03:rh=0.02:gh=0.01:bh=-0.01,"
        "eq=saturation=0.72:contrast=1.06,"
        "curves=master='0/0.012 0.12/0.07 0.45/0.42 0.8/0.8 1/0.94',"
        "vignette=angle=PI/4.2,noise=c0s=7:c0f=t+u"
    ),
    # Hell, neutral, weich: Clean & Minimalistic
    "clean": (
        "eq=brightness=0.025:contrast=0.97:saturation=1.03,"
        "curves=master='0/0.02 0.5/0.54 1/1'"
    ),
    # Natürlich, leicht entsättigt, weiche Kontraste, feines Korn: echte Baustelle, Vertrauen
    "documentary": (
        "eq=contrast=1.02:saturation=0.9,"
        "curves=master='0/0.04 0.5/0.51 1/0.97',"
        "noise=alls=5:allf=t"
    ),
    # Knackig, satte Farben, saubere Weißtöne: Werbung, Ergebnis zeigen
    "commercial": (
        "vibrance=intensity=0.22,"
        "eq=contrast=1.07:saturation=1.08,"
        "curves=master='0/0 0.25/0.22 0.75/0.79 1/1'"
    ),
    # Kühl-neutral, klar, präzise: Modern Corporate
    "corporate": (
        "colorbalance=bs=0.03:bm=0.02:rh=-0.01:bh=0.01,"
        "eq=contrast=1.04:saturation=0.94,"
        "unsharp=5:5:0.4"
    ),
    # Ausgeblichene Schwarztöne, warm, Korn: Vintage Film
    "vintage": (
        "curves=r='0/0.07 0.5/0.53 1/0.96':g='0/0.05 0.5/0.5 1/0.93':b='0/0.11 0.5/0.46 1/0.84',"
        "eq=saturation=0.78:contrast=0.96,"
        "vignette=angle=PI/4.5,noise=alls=9:allf=t"
    ),
}


def correct_filter(c):
    """Clip-Korrektur zum Angleichen verschiedener Kameras/Lichtsituationen."""
    if not c:
        return ""
    parts = []
    eq = []
    if "exposure" in c:
        eq.append(f"brightness={float(c['exposure']):.3f}")
    if "contrast" in c:
        eq.append(f"contrast={float(c['contrast']):.3f}")
    if "saturation" in c:
        eq.append(f"saturation={float(c['saturation']):.3f}")
    if "gamma" in c:
        eq.append(f"gamma={float(c['gamma']):.3f}")
    if eq:
        parts.append("eq=" + ":".join(eq))
    t = float(c.get("temp", 0))  # + wärmer, − kühler
    if t:
        parts.append(f"colorbalance=rs={t / 2:.3f}:bs={-t / 2:.3f}:rm={t:.3f}:bm={-t:.3f}:rh={t / 2:.3f}:bh={-t / 2:.3f}")
    return ",".join(parts)


def look_chain(look):
    """Filterkette für einen Look (ohne Ein-/Ausgangslabels)."""
    if not look:
        return ""
    if isinstance(look, str):
        look = {"name": look}
    if look.get("lut"):
        return f"lut3d=file='{ROOT / look['lut']}'"
    name = look.get("name", "none")
    if name in ("none", "", None):
        return ""
    if name not in LOOKS:
        raise SystemExit(f"Unbekannter Look '{name}'. Verfügbar: {', '.join(LOOKS)}")
    return LOOKS[name]


def look_graph(look, src, dst):
    """Look mit Stärke (0–1) als filter_complex-Teil: [src] → [dst]."""
    chain = look_chain(look)
    if not chain:
        return f"[{src}]null[{dst}]"
    strength = float(look.get("strength", 1.0)) if isinstance(look, dict) else 1.0
    if strength >= 0.999:
        return f"[{src}]{chain}[{dst}]"
    return (
        f"[{src}]split[{dst}_o][{dst}_g];[{dst}_g]{chain}[{dst}_gg];"
        f"[{dst}_o][{dst}_gg]blend=all_mode=normal:all_opacity={strength:.2f},format=yuv420p[{dst}]"
    )
