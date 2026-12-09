"""Pausen und Stille finden und als Schnittliste ausgeben (für Jump-Cuts).

Nutzung: python3 scripts/silence.py input/raw/clip.mp4 [--db -32] [--min 0.4] [--pad 0.08]
Gibt JSON-Segmente aus, die direkt in edit.json unter "segments" passen.
"""
import argparse
import json
import re
import subprocess

from pathlib import Path

from media import ROOT, probe


def keep_segments(path, db=-32, min_sil=0.4, pad=0.08):
    dur = probe(path)["duration"]
    err = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=noise={db}dB:d={min_sil}", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    segs, cur = [], 0.0
    for s, e in zip(starts, ends + [dur] * (len(starts) - len(ends))):
        if s - cur > 0.15:
            segs.append((max(0, cur - pad), min(dur, s + pad)))
        cur = e
    if dur - cur > 0.15:
        segs.append((max(0, cur - pad), dur))
    try:
        rel = str(Path(path).resolve().relative_to(ROOT))
    except ValueError:
        rel = path
    return [{"src": rel, "in": round(a, 2), "out": round(b, 2)} for a, b in segs]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--db", type=float, default=-32)
    ap.add_argument("--min", type=float, default=0.4)
    ap.add_argument("--pad", type=float, default=0.08)
    a = ap.parse_args()
    segs = keep_segments(a.file, a.db, a.min, a.pad)
    kept = sum(s["out"] - s["in"] for s in segs)
    print(json.dumps(segs, indent=2, ensure_ascii=False))
    print(f"# {len(segs)} Segmente, {kept:.1f}s behalten von {probe(a.file)['duration']:.1f}s")
