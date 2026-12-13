"""Bildschirm-Texturen für die Monitore (PIL): Indikator-Chaos, Aufräumen, zwei saubere Linien, aus.

Ausgabe: build/screens/*.png (1280x720). Aufruf: python3 gen_screens.py
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "build" / "screens"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1280, 720
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
f_s = ImageFont.truetype(MONO, 18)
f_m = ImageFont.truetype(BOLD, 26)
f_l = ImageFont.truetype(BOLD, 44)

random.seed(47)
N = 80
# Preisreihe: Seitwärtsbereich zwischen Unterstützung und Widerstand, am Ende Rücklauf zur Unterstützung
SUP, RES = 0.30, 0.72
px = []
p = 0.55
for i in range(N):
    target = RES - 0.05 if (i // 14) % 2 == 0 else SUP + 0.05
    if i > N - 10:
        target = SUP + 0.015
    p += (target - p) * 0.12 + random.gauss(0, 0.025)
    p = min(RES + 0.03, max(SUP - 0.03, p))
    px.append(p)
candles = []
prev = px[0]
for v in px:
    o, c = prev, v
    hi = max(o, c) + abs(random.gauss(0, 0.02))
    lo = min(o, c) - abs(random.gauss(0, 0.02))
    candles.append((o, hi, lo, c))
    prev = v

X0, X1, Y0, Y1 = 40, 1180, 70, 560  # Hauptchart


def yy(v):
    return Y1 - (v - 0.15) / 0.75 * (Y1 - Y0)


def xx(i, n=N):
    return X0 + (i + 0.5) * (X1 - X0) / n


def base(dark=(9, 12, 18)):
    im = Image.new("RGB", (W, H), dark)
    d = ImageDraw.Draw(im)
    for gx in range(X0, X1, 95):
        d.line([(gx, Y0), (gx, Y1)], fill=(22, 27, 36), width=1)
    for gy in range(Y0, Y1, 70):
        d.line([(X0, gy), (X1, gy)], fill=(22, 27, 36), width=1)
    return im, d


def draw_candles(d, upto=N, mute=False):
    for i, (o, hi, lo, c) in enumerate(candles[:upto]):
        up = c >= o
        if mute:
            col = (120, 200, 190) if up else (200, 110, 110)
        else:
            col = (40, 220, 120) if up else (255, 45, 60)
        x = xx(i)
        d.line([(x, yy(hi)), (x, yy(lo))], fill=col, width=2)
        a, b = sorted((yy(o), yy(c)))
        d.rectangle([x - 5, a, x + 5, max(b, a + 2)], fill=col)


IND = ["EMA 9", "EMA 21", "EMA 50", "EMA 200", "BOLL", "ICHIMOKU", "SUPERTREND", "VWAP", "PSAR",
       "KELTNER", "HMA", "ALMA", "DONCHIAN", "ZIGZAG", "PIVOTS", "T3"]
COLS = [(255, 60, 200), (255, 220, 0), (0, 220, 255), (255, 120, 0), (160, 90, 255), (0, 255, 120),
        (255, 255, 255), (255, 80, 80), (80, 140, 255), (255, 0, 120), (200, 255, 0), (0, 255, 220),
        (255, 170, 210), (120, 255, 255), (255, 200, 120), (190, 120, 255)]


def ind_curve(k):
    r = random.Random(100 + k)
    ph, fr, am, off = r.uniform(0, 6), r.uniform(0.05, 0.4), r.uniform(0.03, 0.14), r.uniform(-0.08, 0.08)
    pts = []
    for i in range(N):
        v = px[i] + off + am * math.sin(i * fr + ph) + r.gauss(0, 0.008)
        pts.append((xx(i), yy(v)))
    return pts


def spaghetti(n, blink=0):
    im, d = base()
    draw_candles(d)
    for k in range(n):
        d.line(ind_curve(k), fill=COLS[k % len(COLS)], width=4 if k == n - 1 else 3)
    # Oszillatoren unten
    d.rectangle([X0, 585, X1, 700], fill=(13, 16, 24))
    for k in range(min(n, 6)):
        r = random.Random(200 + k)
        pts = [(xx(i), 640 + 45 * math.sin(i * r.uniform(0.2, 0.7) + r.uniform(0, 6))) for i in range(N)]
        d.line(pts, fill=COLS[(k + 5) % len(COLS)], width=2)
    d.text((X0 + 8, 590), "RSI  MACD  STOCH  OBV  CCI  ADX"[: 6 * max(1, min(n, 6))], font=f_s, fill=(200, 200, 210))
    # Indikator-Legende oben links
    for k in range(n):
        d.text((X0 + 8 + (k % 4) * 150, 10 + (k // 4) * 22), IND[k % len(IND)], font=f_s, fill=COLS[k % len(COLS)])
    if blink:
        for (bx, by, t) in ((820, 120, "ALERT"), (930, 300, "SIGNAL?!"), (700, 420, "ALERT")):
            d.rectangle([bx, by, bx + 170, by + 44], fill=(220, 20, 40))
            d.text((bx + 12, by + 8), t, font=f_m, fill=(255, 255, 255))
    return im


def clean(k=0.0, upto=N, entry=False):
    im, d = base((10, 13, 19))
    draw_candles(d, upto, mute=True)
    # zwei Linien von links nach rechts gezogen
    for lvl, lab in ((RES, "RESISTANCE"), (SUP, "SUPPORT")):
        xe = X0 + (X1 - X0) * k
        if k > 0:
            d.line([(X0, yy(lvl)), (xe, yy(lvl))], fill=(255, 214, 120), width=6)
        if k > 0.95:
            d.text((X0 + 10, yy(lvl) - 36), lab, font=f_m, fill=(255, 214, 120))
    if entry:
        x = xx(upto - 1)
        y = yy(candles[upto - 1][2]) + 26
        d.polygon([(x, y - 18), (x - 16, y + 10), (x + 16, y + 10)], fill=(255, 255, 255))
        d.text((x - 165, y + 16), "ONE TRADE", font=f_m, fill=(255, 255, 255))
    return im


def side(seed, on=True):
    """Nebenmonitor: Orderbuch, Mini-Charts, rote Kacheln."""
    if not on:
        return Image.new("RGB", (W, H), (3, 4, 6))
    r = random.Random(seed)
    im = Image.new("RGB", (W, H), (10, 12, 18))
    d = ImageDraw.Draw(im)
    for gx in range(3):
        for gy in range(3):
            x0, y0 = 20 + gx * 420, 20 + gy * 230
            d.rectangle([x0, y0, x0 + 400, y0 + 215], outline=(40, 46, 60), width=2)
            v = 110
            pts = []
            for i in range(40):
                v += r.gauss(0.6, 9)
                pts.append((x0 + 10 + i * 9.5, y0 + min(200, max(15, v))))
            col = (255, 50, 60) if r.random() < 0.75 else (40, 220, 120)
            d.line(pts, fill=col, width=3)
            d.text((x0 + 10, y0 + 6), r.choice(["1m", "3m", "5m", "15s", "1s"]) + "  " + r.choice(IND), font=f_s,
                   fill=(220, 220, 230))
    return im


if __name__ == "__main__":
    for n in range(0, 17):
        spaghetti(n).save(OUT / f"spag_{n:02d}.png")
        spaghetti(n, blink=1).save(OUT / f"spagb_{n:02d}.png")
    for i in range(0, 41):
        clean(i / 40).save(OUT / f"clean_{i:02d}.png")
    for u in range(60, N + 1):
        clean(1.0, u).save(OUT / f"wait_{u:02d}.png")
    clean(1.0, N, entry=True).save(OUT / "entry.png")
    Image.new("RGB", (W, H), (3, 4, 6)).save(OUT / "off.png")
    for s in range(4):
        side(s).save(OUT / f"side_{s}.png")
    print("ok", len(list(OUT.glob("*.png"))))
