"""Eigenes, lizenzfreies Sound-Kit synthetisieren (Fallback, wenn keine Library-Downloads möglich sind).

Nutzung:
  python3 scripts/soundkit.py sfx                                  # whoosh, impact, riser, tick, chargelogo → assets/sfx/
  python3 scripts/soundkit.py bed --len 13 --drop 6.4 --bpm 122 --out assets/music/bed.wav
      Musikbett: Spannung (Puls, Drone, steigender Filter) → Drop auf --drop → warmes, hoffnungsvolles Thema.

Alles wird hier aus Rauschen und Sinus erzeugt: keine fremden Rechte, sofort verwendbar.
Für Kundenproduktionen bleibt lizenzierte Musik (Epidemic Sound) erste Wahl.
"""
import argparse
import wave
from pathlib import Path

import numpy as np

SR = 48000
ROOT = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(7)


def save(path, x):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    peak = np.max(np.abs(x)) or 1
    x = x / peak * 0.89
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    print(f"✓ {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")


def t_(sec):
    return np.arange(int(sec * SR)) / SR


def onepole_lp(x, cutoff):
    """Tiefpass mit zeitlich veränderlicher Grenzfrequenz (Array oder Zahl)."""
    cutoff = np.broadcast_to(np.asarray(cutoff, dtype=float), x.shape)
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s
        y[i] = s
    return y


def bandsweep(n, f0, f1, q=2.0):
    """Rauschen durch zwei Tiefpässe als grobes Bandpass-Sweep (für Whoosh/Riser)."""
    noise = rng.standard_normal(n)
    f = np.geomspace(f0, f1, n)
    lo = onepole_lp(onepole_lp(noise, f * q), f * q)
    hi = onepole_lp(noise, f / q)
    return lo - hi


def env_ad(n, attack, curve=3.0):
    t = np.linspace(0, 1, n)
    a = max(int(attack * n), 1)
    e = np.ones(n)
    e[:a] = np.linspace(0, 1, a) ** 2
    e[a:] = (1 - np.linspace(0, 1, n - a)) ** curve
    return e


def pan(x, p):
    """p: −1 links … +1 rechts (Array oder Zahl), gleichlaut."""
    p = np.broadcast_to(np.asarray(p, dtype=float), x.shape)
    ang = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(ang), x * np.sin(ang)], 1)


def reverb(x, sec=1.2, mix=0.25):
    n = int(sec * SR)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 6, n))
    ir = onepole_lp(ir, 4000)
    ir /= np.sqrt(np.sum(ir ** 2))  # Energie normieren: Hall klingt nach Raum, nicht nach Rauschen
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    out = np.zeros((len(x) + n - 1, 2))
    for ch in range(2):
        irc = np.roll(ir, ch * 37)
        out[:, ch] = np.convolve(x[:, ch], irc)
    out[: len(x)] = out[: len(x)] * mix + x * (1 - mix)
    out[len(x):] *= mix
    return out


def whoosh(dur=0.9):
    n = int(dur * SR)
    x = bandsweep(n, 300, 5000, 2.5) * env_ad(n, 0.62, 2.5)
    return reverb(pan(x, np.linspace(-0.8, 0.8, n)), 0.6, 0.2)


def impact(dur=2.2):
    t = t_(dur)
    f = 38 + 90 * np.exp(-t * 18)  # Pitch-Drop: tiefer Schlag
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.4)
    click = onepole_lp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 45) * 0.6
    tail = onepole_lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 4) * 0.25
    return reverb(np.tanh((body + click + tail) * 1.6), 1.8, 0.3)


def riser(dur=1.6):
    n = int(dur * SR)
    t = t_(dur)
    x = bandsweep(n, 200, 9000, 2.0) * (np.linspace(0, 1, n) ** 2.2)
    tone = np.sin(2 * np.pi * np.cumsum(np.geomspace(110, 880, n)) / SR) * (np.linspace(0, 1, n) ** 3) * 0.25
    x = x + tone
    x[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    return reverb(x, 0.8, 0.15)


def tick(dur=0.12):
    t = t_(dur)
    return onepole_lp(rng.standard_normal(len(t)), 7000) * np.exp(-t * 60)


def chargelogo(dur=1.1):
    """READCHARGE Sound-Logo: Seite blättert (zwei weiche Rauschwischer) + aufsteigender Zwei-Ton (laden → voll)."""
    t = t_(dur)
    n = len(t)
    out = np.zeros(n)
    for at, ln in ((0.0, 0.16), (0.09, 0.2)):
        k = int(ln * SR)
        sw = bandsweep(k, 1800, 5200, 1.6) * env_ad(k, 0.35, 2.0) * 0.55
        i = int(at * SR)
        out[i:i + k] += sw[: n - i]
    for at, f, ln in ((0.28, hz(76), 0.5), (0.46, hz(83), 0.64)):
        k = int(ln * SR)
        tt = np.arange(k) / SR
        tone = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 5.5) * np.minimum(tt / 0.006, 1)
        i = int(at * SR)
        out[i:i + k] += tone[: n - i] * 0.5
    return reverb(out, 1.0, 0.22)


def note(freq, dur, kind="pad"):
    t = t_(dur)
    if kind == "pad":  # weiche Fläche: leicht verstimmte Sägezähne, gefiltert
        x = sum(2 * ((freq * d * t) % 1) - 1 for d in (0.997, 1.0, 1.004))
        x = onepole_lp(x / 3, 1800)
        e = np.minimum(t / 0.35, 1) * np.minimum((dur - t) / 0.5, 1).clip(0)
        return x * e
    if kind == "pluck":
        x = np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(4 * np.pi * freq * t) + 0.15 * np.sin(6 * np.pi * freq * t)
        return x * np.exp(-t * 7)
    if kind == "sub":
        return np.sin(2 * np.pi * freq * t) * np.minimum(t / 0.02, 1) * np.exp(-t * 2.5)
    raise ValueError(kind)


def kick():
    t = t_(0.45)
    f = 45 + 120 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)


def clap():
    t = t_(0.25)
    n = onepole_lp(rng.standard_normal(len(t)), 5000) - onepole_lp(rng.standard_normal(len(t)), 900)
    e = sum(np.exp(-np.maximum(t - o, 0) * 40) * (t >= o) for o in (0, 0.011, 0.022))
    return n * e * 0.6


def add(buf, x, at, gain=1.0, p=0.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    x = pan(x, p) if x.ndim == 1 else x
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i] * gain


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def bed(length, drop, bpm):
    """Spannung bis zum Drop, danach hoffnungsvoll (Moll → Dur, Sorge → Erleichterung)."""
    beat = 60 / bpm
    buf = np.zeros((int((length + 2) * SR), 2))
    # Teil 1: Spannung. Tiefer Drone (A-Moll), Puls auf Achteln, Herzschlag-Kick, steigender Filter
    pre = drop
    t = t_(pre)
    drone = (2 * ((hz(33) * t) % 1) - 1) + 0.6 * (2 * ((hz(40) * 1.003 * t) % 1) - 1)
    drone = onepole_lp(drone, np.geomspace(180, 1400, len(t))) * np.minimum(t / 0.6, 1) * 0.35
    add(buf, drone, 0, 1.0)
    k = 0
    while k * beat / 2 < pre - 0.05:
        at = k * beat / 2
        add(buf, tick(), at, 0.18 + 0.25 * at / pre, p=0.35 if k % 2 else -0.35)
        if k % 2 == 0:
            add(buf, kick(), at, 0.55 if k % 4 == 0 else 0.3)
        k += 1
    # Pluck-Motiv in Moll (A C E) – Frage
    for i, m in enumerate([57, 60, 64, 60] * 8):
        at = i * beat
        if at > pre - beat:
            break
        add(buf, note(hz(m + 12), beat * 1.5, "pluck"), at, 0.12, p=-0.2)
    # Drop: Dur-Fläche (F – C – G – Am → hier F, C, G als Erleichterung), Kick + Clap, Pluck in Dur
    post = length + 1.5 - drop
    chords = [[53, 57, 60, 64], [48, 55, 60, 64], [55, 59, 62, 67], [53, 57, 60, 65]]
    bar = beat * 4
    c = 0
    while c * bar < post:
        at = drop + c * bar
        for m in chords[c % 4]:
            add(buf, note(hz(m), bar + 0.3, "pad"), at, 0.11)
        add(buf, note(hz(chords[c % 4][0] - 24), bar, "sub"), at, 0.5)
        c += 1
    b = 0
    while b * beat < post:
        at = drop + b * beat
        add(buf, kick(), at, 0.7)
        if b % 2 == 1:
            add(buf, clap(), at, 0.35)
        add(buf, tick(), at + beat / 2, 0.22, p=0.4)
        b += 1
    arp = [72, 76, 79, 84, 79, 76]
    for i in range(int(post / (beat / 2))):
        add(buf, note(hz(arp[i % len(arp)]), beat, "pluck"), drop + i * beat / 2, 0.09, p=0.3 if i % 2 else -0.3)
    # Dynamik-Dramaturgie: Spannung leiser und dünner, Drop mit vollem Pegel (Kontrast ≈ 6 dB)
    d0 = int(drop * SR)
    buf[:d0] *= np.linspace(0.35, 0.6, d0)[:, None]
    out = reverb(buf, 1.6, 0.18)[: int(length * SR)]
    fade = int(1.2 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return np.tanh(out * 1.3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["sfx", "bed"])
    ap.add_argument("--len", type=float, default=15)
    ap.add_argument("--drop", type=float, default=6.0)
    ap.add_argument("--bpm", type=float, default=122)
    ap.add_argument("--out", default="assets/music/bed.wav")
    a = ap.parse_args()
    if a.what == "sfx":
        d = ROOT / "assets" / "sfx"
        save(d / "whoosh.wav", whoosh())
        save(d / "impact.wav", impact())
        save(d / "riser.wav", riser())
        save(d / "tick.wav", tick())
        save(d / "chargelogo.wav", chargelogo())
    else:
        save(ROOT / a.out, bed(a.len, a.drop, a.bpm))


if __name__ == "__main__":
    main()
