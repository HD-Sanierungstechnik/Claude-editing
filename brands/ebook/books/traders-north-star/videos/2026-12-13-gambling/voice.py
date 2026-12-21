"""Sprecher (Kokoro ONNX, lokal) → assets/voice/tns-gambling/vo_XX.wav + vo.json (Wortzeiten)."""
import json, re, sys
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

OUT = Path(__file__).resolve().parents[6] / "assets/voice/tns-gambling"
K = Path("/home/user/kokoro")
k = Kokoro(str(K / "kokoro-v1.0.onnx"), str(K / "voices-v1.0.bin"))
st = k.get_voice_style("am_michael") * 0.7 + k.get_voice_style("am_puck") * 0.3
SP = 0.95
L = ["Our teacher asked about our dreams.", "Doctor.", "Engineer.", "Then me. Trader.",
     "He laughed. Trading is gambling.", "So I tried it alone.", "And I lost. A lot.",
     "Then I stopped guessing.", "Structure. Risk. Patience.", "One plan. Every single day.",
     "Years later, he asked how.", "I gave him the book.", "He's on chapter three.",
     "The Trader's North Star. Link in bio."]


def trim(s, sr, th=0.01):
    idx = np.where(np.abs(s) > th)[0]
    return s[max(idx[0] - int(0.02 * sr), 0):min(idx[-1] + int(0.06 * sr), len(s))]


res = []
for i, t in enumerate(L):
    s, sr = k.create(t, voice=st, speed=SP, lang="en-us")
    s = trim(s, sr)
    sf.write(OUT / f"vo_{i:02d}.wav", s, sr)
    D = len(s) / sr
    words = t.split()
    ends = []
    for j in range(1, len(words)):
        p = re.sub(r"[.,]$", "", " ".join(words[:j]))
        q, _ = k.create(p, voice=st, speed=SP, lang="en-us")
        ends.append(len(trim(q, sr)) / sr * 0.93)
    ends.append(D)
    ends = [min(e, D) for e in ends]
    for j in range(1, len(ends)):
        ends[j] = max(ends[j], ends[j - 1] + 0.08)
    starts = [0.0] + ends[:-1]
    res.append({"text": t, "dur": round(D, 3), "words": [{"w": w, "s": round(a, 3), "e": round(b, 3)} for w, a, b in zip(words, starts, ends)]})
    print(i, t, round(D, 2))
json.dump(res, open(OUT / "vo.json", "w"), indent=1)
