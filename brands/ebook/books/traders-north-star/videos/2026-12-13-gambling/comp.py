"""Compositing: Blender-Frames (540x960, auf Zweien) + Buchpräsentation → 1080x1920, Texte, Ton → MP4.

  python3 comp.py [--out output/2026-12-13-gambling_9x16.mp4] [--preview 0.5,3.2,…]
"""
import argparse
import json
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
CUT_BOOK = 23.4  # ab hier Buchpräsentation (Blender, echtes Cover)
LENGTH = 30.0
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
SHOT_STARTS = [0.0, 2.3, 3.35, 4.35, 5.9, 8.0, 9.7, 10.55, 11.45, 13.3, 15.35, 17.7, 19.65, 21.35]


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
    _d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    wmax = max(_d.textlength(" ".join(w for w, _ in ws), font=f) for ws in lines)
    if wmax > 940:  # nie über den Bildrand
        size = int(size * 940 / wmax)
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


VO_AT = [0.15, 2.45, 3.5, 4.45, 6.05, 8.15, 9.85, 11.65, 13.45, 15.5, 17.9, 19.8, 21.5, 23.75]
VO = json.loads((ROOT / "assets/voice/tns-gambling/vo.json").read_text())
HOT = {"dreams.": YEL, "trader.": YEL, "gambling.": RED, "lost.": RED, "lot.": RED, "guessing.": YEL,
       "structure.": YEL, "risk.": YEL, "patience.": YEL, "every": YEL, "single": YEL, "day.": YEL, "how.": YEL,
       "book.": YEL, "chapter": YEL, "three.": YEL}
# Wortgruppen je Zeile (Indizes der Wörter), 1–3 Wörter pro Einblendung
GROUPS = {0: [[0, 1], [2, 3], [4, 5]], 3: [[0, 1], [2]], 4: [[0, 1], [2, 3], [4]], 5: [[0, 1], [2, 3, 4]],
          6: [[0, 1], [2], [3, 4]], 7: [[0, 1], [2, 3]], 8: [[0], [1], [2]], 9: [[0, 1], [2, 3, 4]],
          10: [[0, 1], [2, 3], [4]], 11: [[0, 1], [2, 3, 4]], 12: [[0, 1], [2, 3]]}


def chunks():
    out = []
    for i, line in enumerate(VO[:13]):
        ws = line["words"]
        gs = GROUPS.get(i, [list(range(len(ws)))])
        for k, g in enumerate(gs):
            t0 = VO_AT[i] + (ws[g[0]]["s"] if not (i == 0 and k == 0) else 0.1)
            if k + 1 < len(gs):
                t1 = VO_AT[i] + ws[gs[k + 1][0]]["s"]
            else:
                t1 = VO_AT[i] + line["dur"] + 0.35
            words = [(ws[j]["w"].upper(), HOT.get(ws[j]["w"].lower(), WHITE)) for j in g]
            out.append((t0, t1, words))
    # Ende einer Gruppe nie über den Anfang der nächsten
    for n in range(len(out) - 1):
        if out[n][1] > out[n + 1][0]:
            out[n] = (out[n][0], out[n + 1][0], out[n][2])
    return out


CHUNKS = chunks()


def overlay(t):
    Lr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    Y_LOW = 1300
    # Hook oben: offene Schleife
    caption(Lr, [L("THEY SAID TRADING"), [("IS", WHITE), ("GAMBLING...", RED)]], 440, 0.0, t, 2.3, size=92, dur=0.0001)
    for t0, t1, words in CHUNKS:
        y = 860 if 15.35 <= t0 < 17.7 else Y_LOW  # Kalender-Einstellung: Gesicht unten frei lassen
        caption(Lr, [words], y, t0, t, t1, size=104, dur=0.16)
    # Buch
    caption(Lr, [L("THE TRADER'S"), L("NORTH STAR", YEL)], 1330, 23.75, t, 26.45, size=84, dur=0.2)
    cta(Lr, t, 26.6)
    d = ImageDraw.Draw(Lr)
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
    for t0, a_, d_ in ((9.75, 20, 0.35), (10.55, 10, 0.25)):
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
    # Abblende am Ende (Loop)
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

    # Sprecher
    V_ = ROOT / "assets/voice/tns-gambling"
    voice = np.zeros((n, 2))
    for i, at in enumerate(VO_AT):
        a_ = load(V_ / f"vo_{i:02d}.wav")
        j = int(at * sr)
        voice[j:j + len(a_)] += a_[: n - j]
    # Musik: Teil 1 nachdenklich bis zum Verlust, Stille, Teil 2 (Aufbau) ab „stopped guessing“
    mus = load(M / "es_your-greatest-adversary.wav")
    m1 = fade(mus[: int(9.8 * sr)], 0.3, 0.12)
    p2 = int(44.0 * sr)
    m2 = fade(mus[p2: p2 + int((LENGTH - 11.45) * sr)], 0.25, 1.2)
    music = np.zeros((n, 2))
    music[: len(m1)] += m1 * 10 ** (-2 / 20)
    i2 = int(11.45 * sr)
    music[i2: i2 + len(m2)] += m2[: n - i2]
    # Ducking unter Sprache (~ −9 dB), weich
    env = np.abs(voice).max(1)
    k = int(0.12 * sr)
    act = np.convolve((env > 0.01).astype(float), np.ones(k) / k, mode="same")
    duck = 10 ** (-9 * np.clip(act * 3, 0, 1) / 20)
    bus += music * duck[:, None]
    bus += voice * 10 ** (6 / 20)
    # Geräusche
    put(fade(seg("class-laugh", 0.0, 2.2), 0.02, 0.5), 6.0, 2)
    put(fade(seg("mouse-clicks", 0.0, 1.7), 0.02, 0.1), 8.0, -2)
    for q in range(2):
        put(seg("clock-tick", 1.0, 2.0), 8.2 + q, -2)
    put(seg("boom-dark-lowhit", 0.0, 1.8), 9.72, -4)
    put(seg("fail", 0.0, 1.2), 10.55, -10)
    put(seg("page-turn", 0.0, 0.97), 11.55, 4)
    put(seg("whoosh-impact", 1.0, 2.4), 13.25, -12)
    for q, at in enumerate((15.75, 16.25, 16.75, 17.2)):
        put(seg("pen-check", 0.0, 0.5), at, 0)
    put(seg("whoosh-impact", 0.3, 1.6), 17.6, -12)
    put(seg("page-turn", 0.0, 0.97), 21.55, 2)
    put(seg("whoosh-impact", 0.3, 2.0), 23.25, -8)
    put(seg("shimmer", 0.0, 3.0), 23.4, -8)
    sf.write(out_wav, bus, sr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "output/2026-12-13-gambling_9x16.mp4"))
    ap.add_argument("--preview", default="")
    ap.add_argument("--gain", type=float, default=-1.0, help="dB vor dem Limiter")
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
