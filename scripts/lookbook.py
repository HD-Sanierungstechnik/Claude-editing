"""Alle Farblooks auf einem Standbild vergleichen, um den Look eines Projekts zu wählen.

Nutzung: python3 scripts/lookbook.py VIDEO [--at 2.0] [--out output/lookbook.png]
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from looks import LOOKS  # noqa: E402
from media import ROOT  # noqa: E402

FONT = ROOT / "remotion" / "public" / "fonts" / "Inter-Bold.otf"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--at", type=float, default=1.0)
    ap.add_argument("--out", default=str(ROOT / "output" / "lookbook.png"))
    a = ap.parse_args()
    names = ["original", *LOOKS]
    parts = [f"[0:v]scale=360:-2,split={len(names)}" + "".join(f"[s{i}]" for i in range(len(names)))]
    for i, n in enumerate(names):
        chain = "null" if n == "original" else LOOKS[n]
        parts.append(f"[s{i}]{chain},drawtext=fontfile={FONT}:text='{n}':x=10:y=h-40:fontsize=24:fontcolor=white:"
                     f"box=1:boxcolor=black@0.6:boxborderw=6[l{i}]")
    cols = 4
    layout = "|".join(("0" if i % cols == 0 else "+".join(["w0"] * (i % cols))) + "_" +
                      ("0" if i // cols == 0 else "+".join(["h0"] * (i // cols))) for i in range(len(names)))
    parts.append("".join(f"[l{i}]" for i in range(len(names))) + f"xstack=inputs={len(names)}:layout={layout}:fill=gray[o]")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", str(a.at), "-i", a.video,
                    "-filter_complex", ";".join(parts), "-map", "[o]", "-frames:v", "1", a.out], check=True)
    print(f"✓ {a.out}")


if __name__ == "__main__":
    main()
