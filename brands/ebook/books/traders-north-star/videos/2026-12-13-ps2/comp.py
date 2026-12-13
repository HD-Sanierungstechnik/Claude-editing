"""Compositing: Blender-Frames (360x640) → PS2-Look (Dither, Pixel-Upscale ×3) + Spiel-HUD + Ton → MP4.

  python3 comp.py FRAMES_DIR [--out output/2026-12-13-ps2_9x16.mp4] [--preview 0.5,3.2,…]
"""
import argparse
import math
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from shots import FPS, LENGTH

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
PX = str(ROOT / "assets/fonts/game/PressStart2P.ttf")
W, H = 1080, 1920
GOLD = (232, 196, 110)
WHITE = (250, 250, 250)
RED = (255, 72, 80)
GREEN = (90, 235, 140)
_f = {}


def font(s):
    if s not in _f:
        _f[s] = ImageFont.truetype(PX, s)
    return _f[s]


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def back(x):
    """Überschwingen (Pop-in)."""
    x = clamp(x)
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


# ---------------------------------------------------------------- Bild-Look
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.5)


def ps2(im):
    """16-Bit-Farbtiefe mit geordnetem Dither (wie PS2-Framebuffer), dann Pixel-Upscale ×3."""
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    d = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None]
    lv = 31.0
    a = np.clip(np.round(a / 255 * lv + d * 0.9) / lv * 255, 0, 255).astype(np.uint8)
    im = Image.fromarray(a).resize((W, H), Image.NEAREST)
    # leichte Zeilenstruktur (CRT), nur jede dritte Zeile minimal dunkler
    b = np.asarray(im).astype(np.float32)
    b[2::3] *= 0.93
    return Image.fromarray(b.astype(np.uint8))


# ---------------------------------------------------------------- Text
def text(d, xy, s, size, fill=WHITE, anchor="mm", stroke=None, shadow=True):
    st = stroke if stroke is not None else max(4, size // 9)
    f = font(size)
    if shadow:
        d.text((xy[0] + st + 2, xy[1] + st + 2), s, font=f, fill=(0, 0, 0, 170), anchor=anchor,
               stroke_width=st, stroke_fill=(0, 0, 0, 170))
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=st, stroke_fill=(10, 10, 14))


def pop_text(layer, xy, s, size, t0, t, fill=WHITE, dur=0.28):
    """Text springt mit Überschwingen ein (eigene Ebene, skaliert)."""
    if t < t0:
        return
    k = back((t - t0) / dur)
    sz = max(4, int(size * (0.4 + 0.6 * k)))
    tmp = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    text(ImageDraw.Draw(tmp), (W // 2, 150), s, sz, fill)
    layer.alpha_composite(tmp, (0, int(xy[1] - 150)))


def typewriter(s, t0, t, cps=22):
    n = int(max(0, t - t0) * cps)
    return s[:n]


def dialog(layer, name, body, t0, t, color=GOLD):
    """PS2-Dialogbox unten (über der UI-Safe-Zone)."""
    k = ease((t - t0) / 0.18)
    if k <= 0:
        return
    box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(box)
    y0 = int(1180 + (1 - k) * 60)
    x0, x1, y1 = 70, W - 70, y0 + 300
    for i in range(y1 - y0):  # Verlauf
        c = int(20 + 26 * i / (y1 - y0))
        d.line([x0, y0 + i, x1, y0 + i], fill=(10, 18, c + 40, int(225 * k)))
    d.rounded_rectangle([x0, y0, x1, y1], radius=18, outline=(235, 235, 240, int(255 * k)), width=6)
    d.rounded_rectangle([x0 + 30, y0 - 34, x0 + 30 + 40 + 26 * len(name), y0 + 22], radius=10,
                        fill=(12, 14, 26, int(240 * k)), outline=color + (int(255 * k),), width=4)
    d.text((x0 + 50, y0 - 6), name, font=font(28), fill=color, anchor="lm")
    lines = []
    for raw in body.split("\n"):
        lines.append(raw)
    shown = typewriter(body, t0 + 0.2, t)
    yy = y0 + 70
    cnt = 0
    for ln in lines:
        part = shown[cnt:cnt + len(ln)]
        cnt += len(ln) + 1
        d.text((x0 + 44, yy), part, font=font(38), fill=WHITE, anchor="lm")
        yy += 64
    if len(shown) >= len(body) and int(t * 3) % 2 == 0:
        d.polygon([(x1 - 70, y1 - 50), (x1 - 40, y1 - 50), (x1 - 55, y1 - 30)], fill=WHITE)
    layer.alpha_composite(box)


def bar(layer, label, value, t, y=1060, blink=False):
    d = ImageDraw.Draw(layer)
    x0, x1 = 150, W - 150
    d.text((x0, y - 46), label, font=font(30), fill=WHITE, anchor="lm", stroke_width=4, stroke_fill=(0, 0, 0))
    d.rectangle([x0 - 6, y - 6, x1 + 6, y + 46], fill=(0, 0, 0, 220), outline=(240, 240, 240), width=5)
    v = clamp(value)
    col = RED if v < 0.3 else (255, 190, 60) if v < 0.6 else GREEN
    if not (blink and int(t * 8) % 2):
        d.rectangle([x0 + 4, y + 4, x0 + 4 + int((x1 - x0 - 8) * v), y + 36], fill=col)
    d.text((x1, y - 46), f"{int(v * 100)}%", font=font(30), fill=col, anchor="rm", stroke_width=4, stroke_fill=(0, 0, 0))


def float_up(layer, s, t0, t, y, fill, size=58, dur=1.2):
    if not (t0 <= t < t0 + dur):
        return
    u = (t - t0) / dur
    a = 1 if u < 0.75 else 1 - (u - 0.75) / 0.25
    tmp = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    k = back(u / 0.25)
    text(ImageDraw.Draw(tmp), (W // 2, 130), s, max(4, int(size * (0.5 + 0.5 * k))), fill)
    if a < 1:
        tmp.putalpha(tmp.getchannel("A").point(lambda p: int(p * a)))
    layer.alpha_composite(tmp, (0, int(y - 130 - u * 120)))


# ---------------------------------------------------------------- Zeitleiste der Overlays
def overlay(t):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    if t < 2.6:
        pop_text(L, (0, 560), "IF MY TRADING", 54, 0.05, t)
        pop_text(L, (0, 650), "JOURNEY WAS A", 54, 0.35, t)
        pop_text(L, (0, 790), "PS2 GAME", 104, 0.7, t, GOLD, dur=0.35)
    elif t < 4.5:
        pop_text(L, (0, 400), "LEVEL 1", 40, 2.62, t, GOLD)
        pop_text(L, (0, 480), "THE BLOWN ACCOUNT", 50, 2.75, t)
        bar(L, "ACCOUNT HP", 0.62 - 0.22 * ease((t - 2.9) / 1.2), t, y=1260)
    elif t < 6.3:
        dialog(L, "YOU", "just one more\ntrade...", 4.55, t)
    elif t < 8.1:
        for i, (t0, s) in enumerate(((6.45, "REVENGE TRADE x1"), (6.95, "REVENGE TRADE x2"), (7.45, "REVENGE TRADE x3"))):
            if t >= t0 and (i == 2 or t < t0 + 0.5):
                pop_text(L, (0, 470), s, 52, t0, t, RED, dur=0.18)
        bar(L, "ACCOUNT HP", 0.40 - 0.34 * ease((t - 6.4) / 1.5), t, y=1260, blink=t > 7.4)
    elif t < 10.0:
        if t < 9.3:
            k = ease((t - 8.15) / 0.25)
            g = int(10 * math.sin(t * 90)) if t < 8.6 else 0
            tmp = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
            text(ImageDraw.Draw(tmp), (W // 2 + g, 150), "GAME OVER?", int(92 * (0.6 + 0.4 * k)), RED)
            if t >= 8.15:
                L.alpha_composite(tmp, (0, 760 - 150))
            if t > 8.5:
                d.text((W // 2, 900), "CONTINUE?  9", font=font(36), fill=WHITE, anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
        else:
            k = back((t - 9.35) / 0.3)
            y = int(300 + 40 * (1 - k))
            d.rounded_rectangle([140, y, W - 140, y + 150], radius=24, fill=(16, 18, 28, 235), outline=GOLD, width=5)
            d.ellipse([175, y + 35, 255, y + 115], fill=GOLD)
            d.text((215, y + 76), "*", font=font(40), fill=(20, 20, 30), anchor="mm")
            d.text((290, y + 52), "anon *", font=font(30), fill=GOLD, anchor="lm")
            d.text((290, y + 104), "sent you a file", font=font(28), fill=WHITE, anchor="lm")
    elif t < 12.6:
        dialog(L, "ANON *", "stop chasing every\nsetup. read this.", 10.1, t)
        if t > 11.7:
            pop_text(L, (0, 470), "[ PDF RECEIVED ]", 40, 11.7, t, GOLD)
    elif t < 15.6:
        pop_text(L, (0, 380), "NEW ITEM", 64, 12.65, t, GOLD)
        pop_text(L, (0, 470), "ACQUIRED!", 64, 12.8, t, GOLD)
        pop_text(L, (0, 1330), "THE TRADER'S", 52, 13.3, t)
        pop_text(L, (0, 1410), "NORTH STAR", 52, 13.45, t)
    elif t < 17.1:
        float_up(L, "+1 PATIENCE", 15.7, t, 520, GREEN, dur=1.4)
    elif t < 18.6:
        pop_text(L, (0, 420), "SKILL UNLOCKED", 48, 17.15, t, GOLD)
        pop_text(L, (0, 500), "TRADING PLAN", 56, 17.3, t)
    elif t < 20.1:
        pop_text(L, (0, 420), "BAD SETUP", 54, 18.65, t)
        pop_text(L, (0, 500), "SKIPPED", 54, 18.8, t, GREEN)
        float_up(L, "+1 DISCIPLINE", 19.2, t, 640, GREEN, size=44, dur=0.9)
    elif t < 21.6:
        day = 1 + int(19 * ease((t - 20.15) / 0.9))
        pop_text(L, (0, 330), "RULES FOLLOWED", 46, 20.12, t)
        pop_text(L, (0, 430), f"DAY {day}", 80, 20.2, t, GREEN)
        if t > 21.0:
            float_up(L, "DISCIPLINE LV.2", 21.0, t, 640, GOLD, size=44, dur=0.8)
    elif t < 24.6:
        pop_text(L, (0, 1130), "LEVEL", 92, 22.0, t, GOLD, dur=0.35)
        pop_text(L, (0, 1250), "COMPLETE", 92, 22.15, t, GOLD, dur=0.35)
        pop_text(L, (0, 1370), "THE CALM TRADER", 44, 22.6, t)
    else:
        pop_text(L, (0, 1130), "THE TRADER'S", 56, 24.7, t)
        pop_text(L, (0, 1215), "NORTH STAR", 56, 24.85, t)
        if t < 27.5:
            if int((t - 25.2) * 2.5) % 2 == 0 and t > 25.2:
                d.text((W // 2, 1370), "PRESS START", font=font(44), fill=GOLD, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        else:
            pop_text(L, (0, 1360), "LINK IN BIO", 72, 27.5, t, GOLD, dur=0.3)
            if t > 27.9:
                d.text((W // 2, 1460), "the e-book", font=font(28), fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    # Kennzeichnung (ganze Länge)
    d.text((60, 282), "WERBUNG", font=font(20), fill=(235, 235, 235, 200), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    return L


def frame(frames, t):
    n = int(round(t * FPS)) + 1
    p = frames / f"{n:04d}.png"
    if not p.exists():  # Vorschau: nächstgelegenen vorhandenen Frame nehmen
        have = sorted(frames.glob("*.png"), key=lambda q: abs(int(q.stem) - n))
        p = have[0]
    base = ps2(Image.open(p)).convert("RGBA")
    # Weißblitz auf dem Drop / beim Level-Complete
    for tf, dur in ((12.6, 0.12), (21.6, 0.1)):
        if tf <= t < tf + dur:
            a = int(255 * (1 - (t - tf) / dur))
            base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, a)))
    # Rot-Puls bei Revenge-Trades
    if 6.4 <= t < 8.1:
        a = int(70 * max(0, math.sin((t - 6.4) * 2 * math.pi * 2)))
        base.alpha_composite(Image.new("RGBA", (W, H), (255, 0, 0, a)))
    base.alpha_composite(overlay(t))
    return base.convert("RGB")


# ---------------------------------------------------------------- Ton
def load(p, sr=48000):
    a, s = sf.read(str(p), always_2d=True)
    if s != sr:
        idx = np.arange(0, len(a), s / sr)
        a = np.stack([np.interp(idx, np.arange(len(a)), a[:, c]) for c in range(a.shape[1])], 1)
    if a.shape[1] == 1:
        a = np.repeat(a, 2, 1)
    return a[:, :2]


def mix(out_wav):
    sr = 48000
    n = int(LENGTH * sr)
    bus = np.zeros((n, 2))
    music = load(ROOT / "assets/music/es_heartbit_cut-31s.wav")[:n]
    bus[:len(music)] += music * 10 ** (-3 / 20)
    S = ROOT / "assets/sfx/es"

    def put(name, at, db, rate=1.0):
        a = load(S / f"{name}.wav")
        if rate != 1.0:
            idx = np.arange(0, len(a), rate)
            a = np.stack([np.interp(idx, np.arange(len(a)), a[:, c]) for c in range(2)], 1)
        i = int(at * sr)
        j = min(n, i + len(a))
        bus[i:j] += a[:j - i] * 10 ** (db / 20)

    put("menu-select", 0.7, -8)
    put("fail", 2.65, -9)
    put("fail", 8.15, -6, 0.85)
    for i, at in enumerate((6.45, 6.95, 7.45)):
        put("menu-select", at, -6, 1.0 - 0.12 * i)
    # Tipp-Blips der Dialogboxen
    for (t0, s) in ((4.75, "just one more trade..."), (10.3, "stop chasing every setup. read this.")):
        for k, ch in enumerate(s):
            if ch != " " and k % 2 == 0:
                put("menu-select", t0 + k / 22, -22, 1.5)
    put("notification", 9.35, -6)
    put("item-collect", 12.6, -3)
    put("menu-select", 11.7, -10)
    put("levelup", 15.7, -8)
    put("levelup", 17.15, -8, 1.06)
    put("menu-select", 18.65, -8)
    put("levelup", 19.2, -10, 1.12)
    for k in range(10):
        put("menu-select", 20.15 + k * 0.09, -16, 1.0 + k * 0.04)
    put("levelup", 21.0, -9, 1.2)
    put("victory", 21.65, -6)
    put("menu-select", 27.5, -5, 0.9)
    sf.write(out_wav, bus, sr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frames")
    ap.add_argument("--out", default=str(ROOT / "output/2026-12-13-ps2_9x16.mp4"))
    ap.add_argument("--preview", default="")
    a = ap.parse_args()
    frames = Path(a.frames)
    if a.preview:
        for s in a.preview.split(","):
            t = float(s)
            frame(frames, t).save(f"/home/user/ps2/prev_{t:05.2f}.png")
        return
    wav = HERE / "build/mix.wav"
    wav.parent.mkdir(exist_ok=True, parents=True)
    mix(wav)
    # Pegel: Mischung liegt bei ca. −13,7 LUFS → −0,6 dB, dann True-Peak-Limiter (level=0: keine Auto-Anhebung)
    norm = wav.with_name("mix_norm.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af",
                    "volume=-0.6dB,aresample=192000,alimiter=limit=0.8:attack=1:release=60:level=0,aresample=48000",
                    str(norm)], check=True)
    wav = norm
    total = int(LENGTH * FPS)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(wav),
           "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(total):
        p.stdin.write(frame(frames, i / FPS).tobytes())
    p.stdin.close()
    p.wait()
    print("ok", a.out)


if __name__ == "__main__":
    main()
