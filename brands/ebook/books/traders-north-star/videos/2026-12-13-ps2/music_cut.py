"""Schneidet „HeartBIT“ (Epidemic, Rocket Jr) taktgenau (160 BPM, Takt 1,5 s) auf 31,5 s:
0–8,1 s ruhiges Intro (Original 5,4–13,5) · 8,1–12,6 Aufbau (49,5–54,0) · ab 12,6 Drop (54,0–72,9)."""
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parents[6]
a, sr = sf.read(ROOT / "assets/music/ES_HeartBIT_Rocket-Jr.wav")
def seg(s, e): return a[int(s * sr):int(e * sr)].copy()
parts = [seg(5.4, 13.5), seg(49.5, 54.0), seg(54.0, 72.9)]
xf = int(0.012 * sr)  # 12 ms Überblendung gegen Klicks
out = parts[0]
for p in parts[1:]:
    r = np.linspace(0, 1, xf)[:, None]
    out = np.concatenate([out[:-xf], out[-xf:] * (1 - r) + p[:xf] * r, p[xf:]])
fi = int(0.4 * sr); out[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(2.5 * sr); out[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
sf.write(ROOT / "assets/music/es_heartbit_cut-31s.wav", out, sr)
print(len(out) / sr)
