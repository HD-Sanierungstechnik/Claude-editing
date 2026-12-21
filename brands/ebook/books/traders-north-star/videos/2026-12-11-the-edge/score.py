"""Eigene Filmmusik für das Reel „the edge" (THE TRADER'S NORTH STAR), komplett synthetisiert.

80 BPM (Schlag = 0,75 s), d-Moll. Dramaturgie folgt dem Schnitt (build/timeline_9x16.json):
  0,0–7,5   Spannung: Sub-Drone, Uhr-Ticken (Motiv statt Uhren-Szene), Herzschlag, einzelne Klaviertöne;
            ab 4,5 Chaos-Montage: Ticken verdoppelt, Riser
  7,5       Aufprall, danach fast Stille (Tiefpunkt, Zeitlupe)
  10,125    Klavier tastet sich zurück
  12,0      Wendepunkt (er schreibt Regeln): warmes Pad, Klavier-Arpeggio, ruhiges Ticken = Struktur
  18,75     Höhepunkt: tiefer Schlag + offener Akkord
  21,0      Buch-Reveal: Glitzern, Akkord trägt
  24,75     CTA: Auflösung, ein letzter Tick
Foley: Tastaturklicks (Tastatur-Shot), Stiftkratzen (Schreiben), Luftzug am Abblenden.

Nutzung: python3 score.py [--len 28.5] → ../../../../../../assets/music/tns-the-edge.wav
Keine fremden Rechte: alles aus Sinus und Rauschen erzeugt.
"""
import argparse
import wave
from pathlib import Path

import numpy as np

SR = 48000
ROOT = Path(__file__).resolve().parents[6]
rng = np.random.default_rng(11)
B = 0.75  # Sekunden pro Schlag


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lp(x, fc):
    """Einpoliger Tiefpass, vektorisiert über FFT-freies IIR ist langsam → einfache FFT-Maske."""
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / np.sqrt(1 + (f / fc) ** 2)
    if X.ndim == 2:
        g = g[:, None]
    return np.fft.irfft(X * g, n=len(x), axis=0)


def hp(x, fc):
    X = np.fft.rfft(x, axis=0)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = (f / fc) / np.sqrt(1 + (f / fc) ** 2)
    if X.ndim == 2:
        g = g[:, None]
    return np.fft.irfft(X * g, n=len(x), axis=0)


def conv(x, ir):
    n = len(x) + len(ir) - 1
    N = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:n]


def make_ir(sec, damp=4000, seed=0):
    r = np.random.default_rng(seed)
    n = int(sec * SR)
    ir = r.standard_normal(n) * np.exp(-np.linspace(0, 7, n))
    ir = lp(ir, damp)
    ir[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))  # Pre-Delay-Gefühl
    return ir / np.sqrt(np.sum(ir ** 2))  # Energie normieren (sonst Rauschteppich)


IR_L, IR_R = make_ir(3.2, 3500, 1), make_ir(3.2, 3500, 2)
IR_S_L, IR_S_R = make_ir(0.9, 6000, 3), make_ir(0.9, 6000, 4)


def verb(x, big=True):
    a, b = (IR_L, IR_R) if big else (IR_S_L, IR_S_R)
    m = x.mean(1) if x.ndim == 2 else x
    return np.stack([conv(m, a)[: len(m)], conv(m, b)[: len(m)]], 1)


class Track:
    def __init__(self, sec):
        self.n = int(sec * SR)
        self.dry = np.zeros((self.n, 2))
        self.wet = np.zeros((self.n, 2))   # großer Hall (Klavier, Pad)
        self.room = np.zeros((self.n, 2))  # kleiner Raum (Foley, Ticken)

    def add(self, at, sig, gain=1.0, panv=0.0, send=0.0, room=0.0):
        if sig.ndim == 1:
            ang = (panv + 1) * np.pi / 4
            sig = np.stack([sig * np.cos(ang), sig * np.sin(ang)], 1) * np.sqrt(2)
        i = int(at * SR)
        if i >= self.n:
            return
        k = min(len(sig), self.n - i)
        s = sig[:k] * gain
        self.dry[i:i + k] += s
        if send:
            self.wet[i:i + k] += s * send
        if room:
            self.room[i:i + k] += s * room

    def render(self):
        return self.dry + verb(self.wet, True) * 1.0 + verb(self.room, False) * 1.0


def t_(sec):
    return np.arange(int(sec * SR)) / SR


def piano(m, dur=3.0, vel=1.0):
    """Gedämpftes Klavier („felt piano"): leicht inharmonische Teiltöne, weicher Anschlag."""
    t = t_(dur)
    f0 = hz(m)
    x = np.zeros_like(t)
    for k in range(1, 9):
        fk = f0 * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 9000:
            break
        amp = (1 / k ** 1.6) * vel
        x += amp * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6)) * np.exp(-t * (1.1 + 0.9 * k) * (0.6 + f0 / 900))
    att = np.minimum(t / 0.006, 1)
    hammer = lp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 90) * 0.08
    x = (x * att + hammer) * np.minimum((dur - t) / 0.05, 1)
    return lp(x, 2600 + 1200 * vel)


def pad(notes, dur, bright=1500, fade=1.2):
    """Warmes Pad aus verstimmten Sägezähnen, gefiltert."""
    t = t_(dur)
    x = np.zeros((len(t), 2))
    for m in notes:
        for d, p in ((-0.09, -0.6), (0.0, 0.0), (0.1, 0.6)):
            f = hz(m + d)
            ph = 2 * np.pi * f * t + rng.uniform(0, 6)
            saw = sum(np.sin(k * ph) / k for k in range(1, 7))
            ang = (p + 1) * np.pi / 4
            x[:, 0] += saw * np.cos(ang)
            x[:, 1] += saw * np.sin(ang)
    x = lp(x, bright)
    env = np.minimum(t / fade, 1) * np.minimum((dur - t) / fade, 1)
    return x * env[:, None] / (len(notes) * 3)


def drone(dur, m=26):
    t = t_(dur)
    f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t + 0.3) + 0.2 * np.sin(2 * np.pi * 3.01 * f * t)
    x *= 1 + 0.15 * np.sin(2 * np.pi * 0.13 * t)
    return x * np.minimum(t / 1.5, 1) * np.minimum((dur - t) / 0.8, 1)


def tick(hi=True):
    t = t_(0.09)
    f = 3200 if hi else 2500
    body = np.sin(2 * np.pi * f * t) * np.exp(-t * 160)
    click = hp(rng.standard_normal(len(t)), 4000) * np.exp(-t * 400) * 0.6
    return body * 0.5 + click


def heartbeat():
    out = np.zeros(int(0.6 * SR))
    for at, g in ((0.0, 1.0), (0.22, 0.7)):
        t = t_(0.3)
        f = 55 + 40 * np.exp(-t * 30)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * g
        i = int(at * SR)
        out[i:i + len(s)] += s[: len(out) - i]
    return lp(out, 300)


def boom(dur=4.0, big=1.0):
    t = t_(dur)
    f = 32 + 80 * np.exp(-t * 14)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.3)
    noise = lp(rng.standard_normal(len(t)), 700) * np.exp(-t * 5) * 0.35
    crack = hp(rng.standard_normal(len(t)), 2000) * np.exp(-t * 60) * 0.25 * big
    return np.tanh((body + noise + crack) * 1.8)


def riser(dur):
    t = t_(dur)
    n = len(t)
    x = rng.standard_normal(n)
    # Rauschen, dessen Helligkeit steigt: in Blöcken filtern
    out = np.zeros(n)
    blocks = 24
    for b in range(blocks):
        a, e = b * n // blocks, (b + 1) * n // blocks
        out[a:e] = lp(x[a:e], 300 * (40 ** (b / blocks)))
    tone = np.sin(2 * np.pi * np.cumsum(np.geomspace(hz(50), hz(74), n)) / SR) * 0.3
    env = (t / dur) ** 2.5
    return (out * 0.8 + tone) * env


def reverse_swell(dur):
    t = t_(dur)
    x = lp(rng.standard_normal(len(t)), 5000) * (t / dur) ** 3
    return x


def keyclicks(dur, rate=11):
    out = np.zeros(int(dur * SR))
    at = 0.0
    while at < dur - 0.05:
        t = t_(0.04)
        c = hp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 220) * rng.uniform(0.5, 1)
        c += np.sin(2 * np.pi * rng.uniform(900, 1400) * t) * np.exp(-t * 300) * 0.4
        i = int(at * SR)
        out[i:i + len(c)] += c[: len(out) - i]
        at += rng.uniform(0.6, 1.4) / rate
    return out


def pen(dur):
    t = t_(dur)
    n = len(t)
    x = hp(lp(rng.standard_normal(n), 6500), 1800)
    strokes = np.clip(np.sin(2 * np.pi * 2.6 * t + rng.uniform(0, 3)) + 0.3 * np.sin(2 * np.pi * 7.1 * t), 0, None)
    return x * strokes * np.minimum(t / 0.05, 1) * np.minimum((dur - t) / 0.1, 1)


def shimmer(dur):
    t = t_(dur)
    x = np.zeros_like(t)
    for m, at in ((86, 0.0), (93, 0.18), (98, 0.36), (101, 0.55)):
        tt = np.clip(t - at, 0, None)
        x += np.sin(2 * np.pi * hz(m) * tt) * np.exp(-tt * 2.2) * (t >= at) * 0.25
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--len", type=float, default=28.5)
    ap.add_argument("--out", default=str(ROOT / "assets" / "music" / "tns-the-edge.wav"))
    a = ap.parse_args()
    L = a.len
    T = Track(L + 0.5)

    # ── 1. Spannung 0 – 7,5 ───────────────────────────────────────────────
    T.add(0, drone(10.2, 26), 0.30)                                   # D1 Sub
    T.add(0, pad([50, 53, 57], 10.0, bright=700, fade=2.0), 0.35, send=0.4)  # d-Moll dunkel
    for b in range(10):                                               # Uhr: tick – tack
        T.add(b * B, tick(b % 2 == 0), 0.22, panv=0.25, room=0.5)
    for b in range(12, 20):                                           # Chaos: Achtel
        T.add(b * B / 2, tick(b % 2 == 0), 0.16, panv=-0.25, room=0.5)
    for b in (0, 2, 4, 6, 8):                                         # Herzschlag
        T.add(b * B, heartbeat(), 0.55 + 0.05 * b)
    for at, m in ((0.0, 62), (1.875, 65), (3.375, 61)):              # D – F – Cis: unruhig
        T.add(at, piano(m, 3.5, 0.8), 0.38, send=0.55)
    T.add(4.5, riser(3.0), 0.32, send=0.2)
    T.add(4.5, keyclicks(0.75), 0.22, panv=0.2, room=0.6)             # Tastatur-Shot

    # ── 2. Aufprall + Tiefpunkt 7,5 – 12,0 ───────────────────────────────
    T.add(7.5, boom(4.5), 0.42, send=0.35)
    T.add(7.15, reverse_swell(0.35), 0.18)                            # Luftzug in die Abblende
    T.add(8.25, piano(74, 5.0, 0.55), 0.30, send=0.9)                 # einsamer hoher Ton
    T.add(10.125, piano(57, 3.0, 0.6), 0.32, send=0.6)                # Klavier kommt zurück
    T.add(10.875, piano(62, 3.0, 0.6), 0.30, send=0.6)
    T.add(11.25, piano(65, 3.0, 0.65), 0.30, send=0.6)
    T.add(10.125, drone(2.2, 33), 0.12)

    # ── 3. Wendepunkt / Struktur 12,0 – 18,75 ─────────────────────────────
    prog = [([50, 57, 62, 65], 46, 3.0), ([46, 53, 58, 62], 46, 3.0), ([53, 57, 60, 65], 41, 0.75)]
    at = 12.0
    for notes, bass, d in ((prog[0][0], 38, 3.0), (prog[1][0], 34, 3.0)):
        T.add(at, pad(notes, d + 0.8, bright=1800, fade=0.6), 0.7, send=0.45)
        T.add(at, drone(d + 0.5, bass), 0.18)
        at += d
    T.add(18.0, pad([53, 57, 60, 65], 1.6, bright=2200, fade=0.4), 0.7, send=0.5)  # F-Dur vor dem Höhepunkt
    arp = [62, 65, 69, 74, 69, 65, 62, 65, 58, 62, 65, 70, 65, 62, 58, 62, 60, 65, 69, 72]
    for k, m in enumerate(arp[:18]):
        T.add(12.0 + k * B / 2, piano(m, 2.2, 0.55 + 0.02 * (k % 4 == 0)), 0.42, panv=0.15 * np.sin(k), send=0.5)
    for b in range(9):                                                # ruhiges Ticken = Struktur
        T.add(12.0 + b * B, tick(b % 2 == 0), 0.12, panv=0.3, room=0.5)
    for b in range(0, 9, 2):                                          # weicher Puls
        T.add(12.0 + b * B, heartbeat(), 0.35)
    T.add(12.0, pen(1.4), 0.25, panv=-0.1, room=0.4)                  # Stift (Schreiben)
    T.add(13.5, pen(1.4), 0.3, panv=0.1, room=0.4)
    T.add(16.875, riser(1.875), 0.28, send=0.3)

    # ── 4. Höhepunkt 18,75 – 21,0 ─────────────────────────────────────────
    T.add(18.75, boom(5.0, 0.6), 0.45, send=0.4)
    T.add(18.75, pad([38, 50, 57, 62, 65, 69], 10.5, bright=2600, fade=0.25), 0.55, send=0.5)  # d-Moll offen
    for k, m in enumerate([74, 69, 65, 62]):
        T.add(18.75 + k * B, piano(m, 3.5, 0.75), 0.34, send=0.7)

    # ── 5. Buch-Reveal 21,0 – 24,75 und CTA 24,75 – Ende ──────────────────
    T.add(21.0, shimmer(3.0), 0.5, send=0.8)
    T.add(21.0, piano(62, 4.0, 0.6), 0.45, send=0.8)
    T.add(22.5, piano(69, 4.0, 0.55), 0.4, send=0.8)
    T.add(24.75, pad([41, 53, 57, 60, 65], L - 24.75 + 0.4, bright=2000, fade=0.5), 0.6, send=0.6)  # F-Dur: Auflösung
    T.add(24.75, piano(65, 4.0, 0.7), 0.32, send=0.8)
    T.add(25.5, piano(72, 3.5, 0.55), 0.24, send=0.8)
    T.add(L - 0.75, tick(True), 0.2, room=0.6)                        # letzter Tick → Loop zum Anfang

    x = T.render()[: int(L * SR)]
    fo = int(0.6 * SR)
    x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    x = x / (np.max(np.abs(x)) or 1) * 0.89
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    print(f"✓ {out}")


if __name__ == "__main__":
    main()
