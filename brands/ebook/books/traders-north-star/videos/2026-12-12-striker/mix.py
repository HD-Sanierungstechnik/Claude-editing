"""Tonspur für „striker": Epidemic-Musik (geduckt unter der Stimme) + Voiceover + Epidemic-SFX.
Schreibt außerdem words.json (Wort-Zeitstempel für die Ein-Wort-Untertitel).

  python3 mix.py   → assets/music/tns-striker-mix.wav + words.json

Voiceover vorher mit voice.py erzeugen (assets/voice/tns-striker/vo_XX.wav + vo.json).
"""
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
SR = 48000
L = 34.0

# Startzeit jeder VO-Zeile im Video (Sekunden), passend zu Schnitt und Musik (Break 16,0–17,75)
VO_AT = [0.3, 2.5, 4.4, 6.6, 8.9, 10.6, 13.2, 15.5, 18.2, 19.7, 21.8, 23.5, 25.4, 27.6, 29.8]

# (Datei, Start im Video, Pegel dB, Ausschnitt [von, bis] in der Datei oder None)
SFX = [
    ("assets/sfx/es/crowd-walla.wav", 0.0, -20, [10.0, 12.6]),          # Stadion im Hook
    ("assets/sfx/es/kick-ball.wav", 11.2, -8, [0.0, 1.5]),             # der eine Schuss
    ("assets/sfx/es/crowd-walla.wav", 16.5, -15, [30.0, 31.5]),        # das Stadion schreit
    ("assets/sfx/es/clock-tick.wav", 18.0, -24, [4.0, 7.5]),            # Routine
    ("assets/sfx/es/boom-dark-lowhit.wav", 23.5 - 0.10, -6, None),      # „That's discipline."
    ("assets/sfx/es/whoosh-impact.wav", 25.2 - 0.95, -16, None),        # Buch erscheint
    ("assets/sfx/es/shimmer.wav", 29.6, -20, None),                     # CTA
]


def load(path, seg=None):
    x, sr = sf.read(ROOT / path, always_2d=True)
    if sr != SR:
        tmp = Path("/tmp") / (Path(path).stem + "_48k.wav")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(ROOT / path), "-ar", str(SR), str(tmp)], check=True)
        x, sr = sf.read(tmp, always_2d=True)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    if seg:
        a, b = int(seg[0] * SR), int(seg[1] * SR)
        x = x[a:b].copy()
        f = min(int(0.03 * SR), len(x) // 4)
        x[:f] *= np.linspace(0, 1, f)[:, None]
        x[-f:] *= np.linspace(1, 0, f)[:, None]
    return x


def place(buf, x, at, db):
    i = int(round(at * SR))
    if i < 0:
        x, i = x[-i:], 0
    k = min(len(x), len(buf) - i)
    buf[i:i + k] += x[:k] * 10 ** (db / 20)


def voice_chain(src, dst):
    """Stimme veredeln: Rumpeln weg, Wärme, Präsenz, sanfte Kompression, Hauch Raum."""
    af = ("aresample=48000,highpass=f=70,equalizer=f=130:t=q:w=1:g=2.5,equalizer=f=320:t=q:w=1.4:g=-1.5,"
          "equalizer=f=3400:t=q:w=1.2:g=1.8,acompressor=threshold=-22dB:ratio=3:attack=4:release=140:makeup=4,"
          "aecho=0.8:0.85:28|47:0.10|0.06")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(src), "-af", af, "-ac", "2", str(dst)], check=True)


def main():
    n = int(L * SR)
    music = load("assets/music/es_our-last-stand_edit-36s.wav")[:n]
    music = np.pad(music, ((0, n - len(music)), (0, 0)))
    fo = int(1.8 * SR)
    music[-fo:] *= np.linspace(1, 0, fo)[:, None]
    vo = np.zeros((n, 2))
    sfx = np.zeros((n, 2))
    meta = json.loads((ROOT / "assets/voice/tns-striker/vo_aligned.json").read_text())
    words = []
    for i, (line, at) in enumerate(zip(meta, VO_AT)):
        src = ROOT / f"assets/voice/tns-striker/vo_{i:02d}.wav"
        dst = Path(f"/tmp/vo_proc_{i:02d}.wav")
        voice_chain(src, dst)
        x, _ = sf.read(dst, always_2d=True)
        place(vo, x, at, 0)
        # Wortgrenzen aus align.py (DTW gegen einzeln gesprochene Wörter)
        ws = line["words"]
        bounds = [w["s"] for w in ws] + [ws[-1]["e"]]
        for j, w in enumerate(ws):
            words.append({"text": w["w"], "start": round(at + bounds[j], 3), "end": round(at + bounds[j + 1], 3), "line": i})
    for f, at, db, seg in SFX:
        place(sfx, load(f, seg), at, db)

    # Ducking: Hüllkurve der Stimme → Musik −9 dB unter Sprache, weich (Attack 60 ms, Release 350 ms)
    env = np.abs(vo).max(1)
    hop = SR // 100
    e = np.array([env[i:i + hop].max() for i in range(0, n, hop)])
    act = (e > 0.02).astype(float)
    sm = np.zeros_like(act)
    for i in range(len(act)):
        prev = sm[i - 1] if i else 0
        k = 0.45 if act[i] > prev else 0.03
        sm[i] = prev + (act[i] - prev) * k
    gain = 10 ** (-9 * np.repeat(sm, hop)[:n] / 20)
    music *= gain[:, None]

    mix = music * 10 ** (-3 / 20) + vo + sfx
    mix /= max(np.abs(mix).max(), 1e-9) / 0.89
    out = ROOT / "assets/music/tns-striker-mix.wav"
    sf.write(out, mix, SR)
    (HERE / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1))
    print(f"✓ {out}  ({len(words)} Wörter)")


if __name__ == "__main__":
    main()
