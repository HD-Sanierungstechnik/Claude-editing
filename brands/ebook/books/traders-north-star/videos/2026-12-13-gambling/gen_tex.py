"""Zusätzliche Texturen: Tafel, Crash-Chart, Kalender mit Haken, Uhr. Ausgabe build/screens/."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path(__file__).resolve().parent / "build" / "screens"
OUT.mkdir(parents=True, exist_ok=True)
HAND = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

# Tafel
W, H = 2048, 940
im = Image.new("RGB", (W, H), (28, 52, 42))
d = ImageDraw.Draw(im)
r = random.Random(4)
for _ in range(2500):  # Kreidestaub
    x, y = r.randrange(W), r.randrange(H)
    c = 40 + r.randrange(25)
    d.point((x, y), fill=(c, c + 20, c + 10))
f = ImageFont.truetype(HAND, 150)
txt = "WHAT'S YOUR DREAM?"
tw = d.textlength(txt, font=f)
d.text(((W - tw) / 2, 300), txt, font=f, fill=(232, 236, 228))
d.line([(W / 2 - tw / 2, 490), (W / 2 + tw / 2, 500)], fill=(232, 236, 228), width=8)
f2 = ImageFont.truetype(HAND, 60)
d.text((120, 640), "career day", font=f2, fill=(200, 205, 195))
im = im.filter(ImageFilter.GaussianBlur(0.8))
im.save(OUT / "board.png")

# Crash-Chart (rot)
W, H = 1280, 720
im = Image.new("RGB", (W, H), (22, 6, 8))
d = ImageDraw.Draw(im)
for gx in range(40, 1240, 95):
    d.line([(gx, 60), (gx, 640)], fill=(50, 20, 24))
p = 140
pts = []
r = random.Random(2)
for i in range(100):
    p += r.gauss(4.6, 9)
    pts.append((40 + i * 12, min(620, p)))
poly = pts + [(pts[-1][0], 660), (40, 660)]
d.polygon(poly, fill=(120, 15, 25))
d.line(pts, fill=(255, 60, 70), width=6)
fb = ImageFont.truetype(BOLD, 64)
d.rectangle([780, 60, 1220, 160], fill=(220, 20, 40))
d.text((800, 75), "STOPPED OUT", font=fb, fill=(255, 255, 255))
im.save(OUT / "crash.png")

# Kalender mit grünen Haken (0..20)
for n in range(0, 21):
    W, H = 700, 800
    im = Image.new("RGB", (W, H), (245, 242, 235))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 130], fill=(200, 60, 50))
    d.text((W / 2, 65), "MY PLAN", font=ImageFont.truetype(BOLD, 64), fill=(255, 255, 255), anchor="mm")
    fs = ImageFont.truetype(BOLD, 26)
    for k in range(28):
        cx, cy = 50 + (k % 7) * 100, 190 + (k // 7) * 150
        d.rectangle([cx - 44, cy - 50, cx + 44, cy + 90], outline=(190, 185, 175), width=2)
        d.text((cx - 36, cy - 44), str(k + 1), font=fs, fill=(90, 90, 90))
        if k < n:
            d.line([(cx - 20, cy + 22), (cx - 2, cy + 44), (cx + 30, cy - 4)], fill=(40, 170, 80), width=12)
    im.save(OUT / f"cal_{n:02d}.png")

# Zifferblatt
im = Image.new("RGB", (512, 512), (242, 236, 222)); d = ImageDraw.Draw(im)
d.ellipse([6, 6, 506, 506], outline=(40, 30, 25), width=14)
f = ImageFont.truetype(SERIF, 52)
for h in range(1, 13):
    a = math.radians(h * 30 - 90); x = 256 + 190 * math.cos(a); y = 256 + 190 * math.sin(a)
    t = str(h); w = d.textlength(t, font=f); d.text((x - w / 2, y - 30), t, font=f, fill=(40, 30, 25))
im.save(OUT / "clockface.png")
print("ok")
