"""Compositing: Blender-Frames (540x960, auf Zweien) + Buchpräsentation → 1080x1920, Texte, Ton → MP4.

  python3 comp.py [--out output/2026-12-13-grandma_9x16.mp4] [--preview 0.5,3.2,…]
"""
import argparse
import math
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
FRAMES = HERE / "build" / "frames"
BOOK = HERE / "build" / "bookshot"
BOOK_MP4 = ROOT / "remotion/public/jobs/2026-12-12-striker/bookshot.mp4"
FPS = 30
CUT_BOOK = 22.6  # ab hier Buchpräsentation (Blender, echtes Cover)
LENGTH = 29.2
BOOK_OFF = 1.0  # Buchpräsentation ab 1,0 s (Licht schon an)
W, H = 1080, 1920
BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
WHITE = (255, 255, 255)
YEL = (255, 214, 80)
RED = (255, 70, 80)
GOLD = (236, 200, 120)
_f = {}

# Schnittgrenzen (wie scene.py) – Frames werden nur innerhalb einer Einstellung gehalten
SHOT_STARTS = [0.0, 2.4, 4.8, 7.4, 8.7, 10.0, 11.2, 12.1, 13.4, 16.4, 17.3, 18.0, 19.6]


def font(path, s):
    k = (path, s)
    if k not in _f:
        _f[k] = ImageFont.truetype(path, s)
    return _f[k]


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def back(x):
    x = clamp(x)
    c = 2.2
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


# ---------------------------------------------------------------- Text
def caption(layer, lines, y, t0, t, t1=None, size=96, dur=0.22):
    """Untertitel-Pop: weiß, fette Kontur, leichte Schattenkante. lines = [[(wort, farbe), …], …]"""
    if t < t0 or (t1 is not None and t >= t1):
        return
    k = back((t - t0) / dur)
    out = 1.0 if t1 is None else clamp((t1 - t) / 0.08)
    sc = 0.55 + 0.45 * k
    f = font(BLACK, size)
    st = max(6, size // 11)
    lh = int(size * 1.08)
    tmp = Image.new("RGBA", (W, lh * len(lines) + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    for li, words in enumerate(lines):
        full = " ".join(w for w, _ in words)
        x = W / 2 - d.textlength(full, font=f) / 2
        yy = 40 + li * lh + lh / 2
        for w, col in words:
            d.text((x + 5, yy + 7), w, font=f, fill=(0, 0, 0, 150), anchor="lm", stroke_width=st, stroke_fill=(0, 0, 0, 150))
            d.text((x, yy), w, font=f, fill=col, anchor="lm", stroke_width=st, stroke_fill=(12, 12, 16))
            x += d.textlength(w + " ", font=f)
    if sc != 1.0:
        nw, nh = max(1, int(tmp.width * sc)), max(1, int(tmp.height * sc))
        tmp = tmp.resize((nw, nh), Image.LANCZOS)
    if out < 1:
        a = np.asarray(tmp).copy()
        a[..., 3] = (a[..., 3] * out).astype(np.uint8)
        tmp = Image.fromarray(a)
    layer.alpha_composite(tmp, (int(W / 2 - tmp.width / 2), int(y - tmp.height / 2)))


def L(s, col=WHITE):
    return [(w, col) for w in s.split()]


def cta(layer, t, t0):
    """Dezenter CTA: Pille „LINK IN BIO“ + Zeile darüber."""
    if t < t0:
        return
    k = ease((t - t0) / 0.5)
    y = 1180 + int(40 * (1 - k))
    a = int(255 * k)
    tmp = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    f1 = font(SEMI, 40)
    d.text((W / 2, 40), "THE E-BOOK", font=f1, fill=GOLD + (a,), anchor="mm")
    pulse = 1 + 0.025 * math.sin((t - t0) * 2 * math.pi * 0.9)
    bw, bh = int(430 * pulse), int(104 * pulse)
    d.rounded_rectangle([W / 2 - bw / 2, 140 - bh / 2, W / 2 + bw / 2, 140 + bh / 2], radius=bh // 2,
                        fill=(245, 245, 245, a))
    d.text((W / 2, 140), "LINK IN BIO", font=font(BLACK, 50), fill=(12, 12, 16, a), anchor="mm")
    layer.alpha_composite(tmp, (0, y - 40))


def overlay(t):
    Lr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    Y_LOW, Y_TOP = 1330, 420
    # Hook
    caption(Lr, [L("TRADE") + [("#47", RED)], L("TODAY.")], Y_TOP + 40, 0.05, t, 2.4, size=118)
    caption(Lr, [L("ONE MORE"), L("INDICATOR...", YEL)], Y_LOW, 2.95, t, 4.8)
    caption(Lr, [L("GRANDMA WAS"), L("WATCHING.", YEL)], Y_LOW, 5.6, t, 7.4)
    caption(Lr, [L("NO.", WHITE)], 560, 7.9, t, 8.7, size=210, dur=0.18)
    for i, at in enumerate((10.05, 10.4, 10.75)):
        caption(Lr, [L("DELETE.", RED if i == 2 else WHITE)], Y_LOW - 120 + i * 120, at, t, 11.2, size=104, dur=0.16)
    caption(Lr, [L("STRUCTURE"), L("FIRST.", YEL)], Y_LOW, 12.15, t, 13.4)
    caption(Lr, [L("SHE"), L("WAITED.", YEL)], Y_LOW, 13.6, t, 15.0)
    caption(Lr, [L("AND"), L("WAITED.", YEL)], Y_LOW, 15.0, t, 16.4, dur=0.15)
    caption(Lr, [L("ONE TRADE.")], Y_LOW, 16.76, t, 17.3, dur=0.15)
    caption(Lr, [L("ONE TRADE.")], Y_LOW, 17.3, t, 18.0, dur=0.0001)
    caption(Lr, [L("THEN"), L("KNITTING.", YEL)], Y_LOW, 18.2, t, 19.6)
    caption(Lr, [L("GRANDMA, WHERE"), L("DID YOU LEARN"), L("THAT?!", YEL)], 1200, 19.7, t, 21.25, size=84)
    caption(Lr, [L("FROM") + [("THIS.", YEL)]], 990, 21.35, t, CUT_BOOK, size=100)
    # Buch
    caption(Lr, [L("STRUCTURE.", WHITE)], 1290, 23.1, t, 25.6, size=60, dur=0.2)
    caption(Lr, [L("PATIENCE.", WHITE)], 1290 + 72, 23.45, t, 25.6, size=60, dur=0.2)
    caption(Lr, [L("ONE PLAN.", YEL)], 1290 + 144, 23.8, t, 25.6, size=60, dur=0.2)
    if t >= 26.2:
        # Leitworte weichen dem CTA
        pass
    cta(Lr, t, 26.6)
    d = ImageDraw.Draw(Lr)
    # Kennzeichnung (ganze Länge) und Risikohinweis am Ende
    d.text((60, 282), "WERBUNG", font=font(SEMI, 26), fill=(240, 240, 240, 210), anchor="lm", stroke_width=3,
           stroke_fill=(0, 0, 0, 180))
    if t >= CUT_BOOK + 0.8:
        d.text((W / 2, 1482), "No financial advice. Trading involves risk of loss.", font=font(SEMI, 24),
               fill=(200, 200, 205, 190), anchor="mm")
    return Lr


# ---------------------------------------------------------------- Bild
VIGN = None


def vignette():
    global VIGN
    if VIGN is None:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        VIGN = np.clip(1.0 - 0.35 * np.clip(r - 0.55, 0, 1) ** 1.6, 0, 1)[..., None].astype(np.float32)
    return VIGN


RNG = np.random.default_rng(7)


def grade(im, t):
    a = np.asarray(im).astype(np.float32)
    a *= vignette()
    g = RNG.normal(0, 2.2, (H // 2, W // 2, 1)).astype(np.float32)
    a += np.repeat(np.repeat(g, 2, 0), 2, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def blender_frame(t):
    f = int(round(t * FPS))
    s0 = max(int(math.ceil(s * FPS - 1e-6)) for s in SHOT_STARTS if s * FPS <= f + 1e-6)
    # gerenderte Frames: s0, s0+2, … → letzter vorhandener ≤ f
    g = s0 + ((f - s0) // 2) * 2
    p = FRAMES / f"{g:04d}.png"
    if not p.exists():
        have = sorted(FRAMES.glob("*.png"), key=lambda q: abs(int(q.stem) - f))
        p = have[0]
    im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))


def book_frame(t):
    n = int(round((t - CUT_BOOK + BOOK_OFF) * FPS)) + 1
    n = max(1, min(n, len(list(BOOK.glob("*.png")))))
    return Image.open(BOOK / f"{n:04d}.png").convert("RGB")


def shake(im, t):
    """Kurzer Kamerastoß beim Schock und beim Klick."""
    amp = 0
    for t0, a_, d_ in ((8.7, 22, 0.35), (16.78, 8, 0.2)):
        if t0 <= t < t0 + d_:
            amp = a_ * (1 - (t - t0) / d_)
    if not amp:
        return im
    dx = int(amp * math.sin(t * 97))
    dy = int(amp * math.cos(t * 83))
    big = im.resize((int(W * 1.04), int(H * 1.04)), Image.BILINEAR)
    x0 = (big.width - W) // 2 + dx
    y0 = (big.height - H) // 2 + dy
    return big.crop((x0, y0, x0 + W, y0 + H))


def frame(t):
    if t < CUT_BOOK:
        im = blender_frame(t)
        im = shake(im, t)
    else:
        im = book_frame(t)
    im = grade(im, t).convert("RGBA")
    # weicher Blitz beim Schnitt auf das Buch
    if CUT_BOOK <= t < CUT_BOOK + 0.12:
        a = int(140 * (1 - (t - CUT_BOOK) / 0.12))
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 220, a)))
    # Abblende am Ende (Loop zurück auf das dunkle Auge)
    if t > LENGTH - 0.35:
        a = int(255 * clamp((t - (LENGTH - 0.35)) / 0.35))
        im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, a)))
    im.alpha_composite(overlay(t))
    return im.convert("RGB")


# ---------------------------------------------------------------- Ton
def load(p, sr=48000):
    a, s = sf.read(str(p), always_2d=True)
    if s != sr:
        idx = np.arange(0, len(a), s / sr)
        a = np.stack([np.interp(idx, np.arange(len(a)), a[:, c]) for c in range(a.shape[1])], 1)
    if a.shape[1] == 1:
        a = np.repeat(a, 2, 1)
    return a[:, :2]


def fade(a, fi=0.0, fo=0.0, sr=48000):
    a = a.copy()
    if fi:
        n = int(fi * sr)
        a[:n] *= np.linspace(0, 1, n)[:, None]
    if fo:
        n = int(fo * sr)
        a[-n:] *= np.linspace(1, 0, n)[:, None]
    return a


def mix(out_wav):
    sr = 48000
    n = int(LENGTH * sr)
    bus = np.zeros((n, 2))
    M = ROOT / "assets/music"
    S = ROOT / "assets/sfx/es"
    cache = {}

    def src(name):
        if name not in cache:
            cache[name] = load(S / f"{name}.wav")
        return cache[name]

    def put(a, at, db):
        i = int(at * sr)
        j = min(n, i + len(a))
        if j > i:
            bus[i:j] += a[:j - i] * 10 ** (db / 20)

    def seg(name, s0, s1):
        a = src(name)
        return a[int(s0 * sr):int(s1 * sr)]

    # Musik 1: komische Spannung bis die Nadeln stoppen (5,6 s), harter Stopp unter dem Scratch
    pet = load(M / "es_pet-detective.wav")
    put(fade(pet[: int(5.62 * sr)], 0.0, 0.04), 0.0, -4)
    # Musik 2: warmer Lo-Fi-Beat ab „DELETE“ (10,0 s) bis zum Ende
    fire = load(M / "es_by-the-fireplace.wav")
    seglen = LENGTH - 10.0
    put(fade(fire[: int(seglen * sr)], 0.12, 1.4), 10.0, -5)
    # Klick-Gewitter
    put(fade(seg("mouse-clicks", 0.0, 4.7), 0.02, 0.1), 0.0, 2)
    put(seg("mouse-click", 0.0, 0.25), 3.28, 0)
    put(seg("record-scratch", 0.0, 0.92), 5.5, -2)
    # Uhr tickt in der Stille
    for k in range(5):
        put(seg("clock-tick", 1.0, 2.0), 5.95 + k, 5)
    put(seg("boom-dark-lowhit", 0.0, 1.6), 7.88, -8)
    put(seg("whoosh-impact", 1.0, 2.4), 8.45, -6)
    # Löschen: schnelle Klicks
    put(fade(seg("mouse-clicks", 22.0, 23.2), 0.01, 0.1), 10.0, 2)
    for k in range(4):
        put(seg("clock-tick", 1.0, 2.0), 13.45 + k, -3)
    put(seg("teacup", 0.9, 1.7), 13.95, 2)
    put(seg("teacup", 3.3, 4.1), 15.35, 2)
    put(seg("mouse-click", 0.0, 0.25), 16.76, 6)
    put(seg("boom-dark-lowhit", 0.0, 1.2), 17.75, -12)
    put(seg("shimmer", 0.0, 3.0), 21.25, -6)
    put(seg("whoosh-impact", 0.3, 2.0), 21.9, -10)
    sf.write(out_wav, bus, sr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "output/2026-12-13-grandma_9x16.mp4"))
    ap.add_argument("--preview", default="")
    ap.add_argument("--gain", type=float, default=4.0, help="dB vor dem Limiter")
    a = ap.parse_args()
    if not BOOK.exists() or not any(BOOK.glob("*.png")):
        BOOK.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(BOOK_MP4), str(BOOK / "%04d.png")], check=True)
    if a.preview:
        out = HERE / "build" / "preview"
        out.mkdir(parents=True, exist_ok=True)
        for s in a.preview.split(","):
            t = float(s)
            frame(t).save(out / f"p_{t:05.2f}.png")
        return
    wav = HERE / "build/mix.wav"
    mix(wav)
    norm = wav.with_name("mix_norm.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af",
                    f"volume={a.gain}dB,aresample=192000,alimiter=limit=0.75:attack=1:release=60:level=0,aresample=48000",
                    str(norm)], check=True)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    total = int(round(LENGTH * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(norm),
           "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(total):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close()
    p.wait()
    print("ok", a.out)


if __name__ == "__main__":
    main()
