"""PS2-Texturen (klein, harte Pixel): Gesichter, Bildschirme, Regelzettel, Poster.
Schreibt nach build/tex/. Cover kommt aus remotion/public/book/cover.png."""
from pathlib import Path
import random
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
OUT = HERE / "build/tex"
OUT.mkdir(parents=True, exist_ok=True)
PX = str(ROOT / "assets/fonts/game/PressStart2P.ttf")
VT = str(ROOT / "assets/fonts/game/VT323.ttf")
random.seed(7)


def font(p, s):
    return ImageFont.truetype(p, s)


# ---------- Gesichter (64x64, transparent; auf Kopf-Vorderseite) ----------
SKIN = (196, 140, 104)
EYE = (24, 20, 22)
BROW = (40, 28, 24)
MOUTH = (110, 52, 48)


def face(name, brows, mouth, extra=None):
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Augen: weiß + Pupille
    for cx in (20, 44):
        d.rectangle([cx - 6, 26, cx + 5, 33], fill=(236, 232, 226, 255))
        d.rectangle([cx - 3, 27, cx + 2, 33], fill=EYE + (255,))
        d.rectangle([cx - 2, 28, cx - 1, 29], fill=(255, 255, 255, 255))
    # Brauen
    for (x0, y0, x1, y1) in brows:
        d.line([x0, y0, x1, y1], fill=BROW + (255,), width=3)
    # Nase
    d.rectangle([30, 36, 33, 42], fill=(170, 112, 82, 255))
    # Mund
    d.line(mouth, fill=MOUTH + (255,), width=3)
    if extra:
        extra(d)
    im.save(OUT / f"face_{name}.png")


face("neutral", [(13, 21, 26, 21), (38, 21, 51, 21)], [(24, 50), (40, 50)])
face("stress", [(13, 18, 26, 23), (38, 23, 51, 18)], [(23, 52), (27, 49), (32, 52), (37, 49), (41, 52)],
     lambda d: d.polygon([(54, 10), (51, 18), (57, 18)], fill=(150, 200, 255, 255)))
face("sad", [(13, 23, 26, 19), (38, 19, 51, 23)], [(24, 53), (32, 49), (40, 53)])
face("focus", [(13, 21, 26, 22), (38, 22, 51, 21)], [(26, 51), (38, 51)])
face("smile", [(13, 20, 26, 19), (38, 19, 51, 20)], [(22, 48), (27, 52), (37, 52), (42, 48)])

# ---------- Bildschirme (320x200) ----------
W, H = 320, 200
BG = (10, 14, 22)


def grid(d):
    for x in range(0, W, 32):
        d.line([x, 0, x, H], fill=(22, 28, 40))
    for y in range(0, H, 25):
        d.line([0, y, W, y], fill=(22, 28, 40))


def candles(d, n, start, drift, vol, x0=8, x1=W - 8, y0=30, y1=H - 10, seed=1):
    r = random.Random(seed)
    v = start
    vals = []
    for i in range(n):
        o = v
        c = o + drift + r.uniform(-vol, vol)
        hi = max(o, c) + r.uniform(0, vol * .6)
        lo = min(o, c) - r.uniform(0, vol * .6)
        vals.append((o, c, hi, lo))
        v = c
    mn = min(x[3] for x in vals)
    mx = max(x[2] for x in vals)
    sx = (x1 - x0) / n
    for i, (o, c, hi, lo) in enumerate(vals):
        def y(p):
            return y1 - (p - mn) / (mx - mn + 1e-6) * (y1 - y0)
        col = (40, 210, 120) if c >= o else (235, 60, 70)
        cx = x0 + i * sx + sx / 2
        d.line([cx, y(hi), cx, y(lo)], fill=col)
        d.rectangle([cx - sx * .3, min(y(o), y(c)), cx + sx * .3, max(y(o), y(c)) + 1], fill=col)


def screen(name, fn):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    fn(im, d)
    im.save(OUT / f"scr_{name}.png")


def red_big(im, d):
    grid(d)
    candles(d, 26, 100, -1.6, 3, seed=3)
    d.rectangle([0, 0, W, 22], fill=(26, 10, 14))
    d.text((8, 6), "BTC/USD  15m", font=font(PX, 8), fill=(200, 200, 210))
    t = "-1,840"
    f = font(PX, 34)
    d.rectangle([60, 58, 260, 124], fill=(16, 8, 12), outline=(120, 30, 40))
    d.text((W // 2 + 3, 82 + 3), t, font=f, fill=(0, 0, 0), anchor="mm")
    d.text((W // 2, 82), t, font=f, fill=(255, 64, 72), anchor="mm")
    d.text((W // 2, 112), "P/L TODAY", font=font(PX, 8), fill=(255, 140, 140), anchor="mm")


def red_side(im, d):
    grid(d)
    candles(d, 34, 100, -1.1, 3.5, seed=9)


def red_side2(im, d):
    grid(d)
    candles(d, 22, 60, -0.9, 4, seed=21)
    d.text((8, 8), "-4.2%", font=font(PX, 12), fill=(255, 70, 80))


def dm(im, d):
    d.rectangle([0, 0, W, H], fill=(30, 32, 40))
    d.rectangle([0, 0, 64, H], fill=(22, 23, 30))
    for i in range(5):
        d.ellipse([16, 14 + i * 36, 48, 46 + i * 36], fill=(52, 56, 70))
    d.ellipse([16, 14, 48, 46], fill=(214, 184, 120))
    d.text((32, 30), "*", font=font(PX, 14), fill=(30, 30, 40), anchor="mm")
    d.rectangle([64, 0, W, 24], fill=(36, 38, 48))
    d.text((74, 8), "@anon *", font=font(PX, 8), fill=(230, 230, 240))
    d.text((74, 34), "anon *", font=font(PX, 8), fill=(214, 184, 120))
    d.text((74, 50), "stop chasing every", font=font(PX, 8), fill=(225, 225, 232))
    d.text((74, 62), "setup. read this.", font=font(PX, 8), fill=(225, 225, 232))
    # PDF-Karte
    d.rectangle([74, 80, 300, 176], fill=(40, 43, 55), outline=(70, 74, 92))
    cov = Image.open(ROOT / "remotion/public/book/cover.png").convert("RGB").resize((56, 84), Image.NEAREST)
    im.paste(cov, (82, 86))
    d.text((146, 96), "the-traders-", font=font(PX, 8), fill=(235, 235, 240))
    d.text((146, 108), "north-star.pdf", font=font(PX, 8), fill=(235, 235, 240))
    d.text((146, 126), "PDF  2.4 MB", font=font(PX, 7), fill=(150, 154, 170))
    d.rectangle([146, 146, 226, 164], fill=(214, 184, 120))
    d.text((186, 155), "OPEN", font=font(PX, 8), fill=(20, 20, 28), anchor="mm")


def notif(im, d):
    red_side(im, d)
    d.rectangle([40, 70, 280, 130], fill=(30, 32, 40), outline=(214, 184, 120), width=2)
    d.text((W // 2, 88), "1 NEW MESSAGE", font=font(PX, 10), fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 110), "from anon *", font=font(PX, 8), fill=(214, 184, 120), anchor="mm")


def calm(im, d):
    grid(d)
    candles(d, 30, 100, 0.0, 2.2, seed=12)
    d.rectangle([0, 0, W, 22], fill=(14, 20, 30))
    d.text((8, 6), "NO SETUP = NO TRADE", font=font(PX, 8), fill=(214, 184, 120))


def skip(im, d):
    calm(im, d)
    d.rectangle([90, 70, 230, 130], fill=(20, 24, 34), outline=(120, 124, 140), width=2)
    d.text((W // 2, 88), "SETUP?", font=font(PX, 12), fill=(230, 230, 236), anchor="mm")
    d.text((W // 2, 112), "NOT MY PLAN", font=font(PX, 8), fill=(255, 110, 110), anchor="mm")


def streak(im, d):
    d.rectangle([0, 0, W, H], fill=(16, 20, 28))
    d.text((W // 2, 16), "TRADING JOURNAL", font=font(PX, 10), fill=(214, 184, 120), anchor="mm")
    for i in range(28):
        x = 22 + (i % 7) * 40
        y = 36 + (i // 7) * 38
        on = i < 20
        d.rectangle([x, y, x + 34, y + 32], fill=(26, 40, 34) if on else (26, 28, 36), outline=(60, 66, 80))
        d.text((x + 3, y + 3), str(i + 1), font=font(PX, 6), fill=(150, 154, 170))
        if on:
            d.line([x + 9, y + 19, x + 15, y + 25, x + 27, y + 11], fill=(60, 220, 130), width=3)


def off(im, d):
    d.rectangle([0, 0, W, H], fill=(6, 7, 9))


def blue(im, d):
    d.rectangle([0, 0, W, H], fill=(18, 30, 60))


for n, f in [("red_big", red_big), ("red_side", red_side), ("red_side2", red_side2), ("dm", dm), ("notif", notif),
             ("calm", calm), ("skip", skip), ("streak", streak), ("off", off)]:
    screen(n, f)

# ---------- Regelzettel (160x220) ----------
p = Image.new("RGB", (160, 220), (232, 226, 206))
d = ImageDraw.Draw(p)
for y in range(30, 220, 18):
    d.line([0, y, 160, y], fill=(170, 190, 215))
d.line([22, 0, 22, 220], fill=(220, 120, 120))
f = font(VT, 18)
for i, t in enumerate(["MY RULES", "1 no revenge", "2 max 2 trades", "3 no setup =", "  no trade", "4 journal it"]):
    d.text((28, 12 + i * 18), t, font=f, fill=(30, 40, 90))
p.save(OUT / "paper.png")

# ---------- Poster (Stern) ----------
p = Image.new("RGB", (96, 128), (14, 16, 30))
d = ImageDraw.Draw(p)
for _ in range(40):
    x, y = random.randint(0, 95), random.randint(0, 127)
    d.point((x, y), fill=(200, 200, 230))
d.polygon([(48, 30), (52, 58), (78, 62), (52, 66), (48, 94), (44, 66), (18, 62), (44, 58)], fill=(240, 220, 160))
p.save(OUT / "poster.png")

# Holzboden / Wand
p = Image.new("RGB", (64, 64), (92, 64, 44))
d = ImageDraw.Draw(p)
for y in range(0, 64, 8):
    d.line([0, y, 64, y], fill=(70, 48, 32))
    off_ = (y // 8) * 17 % 64
    d.line([off_, y, off_, y + 8], fill=(70, 48, 32))
p.save(OUT / "floor.png")
print("ok", sorted(x.name for x in OUT.iterdir()))
