"""Rohmaterial sichten, bevor geschnitten wird (Pflichtschritt laut Master Prompt).

Nutzung:
  python3 scripts/analyze.py projects/<p> [DATEIEN...]       # ohne Dateien: alles aus input/raw + input/broll
Ergebnis in projects/<p>/analyse/:
  analyse.md        – pro Clip: Technik, Szenenwechsel, Helligkeit/Sättigung, Ton, Sprache/Pausen
  <clip>.png        – Kontaktbogen (2 Bilder/s mit Zeitstempel) zum Ansehen
Daraus entstehen Konzept, Szenenfolge und Look in brief.md.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from media import ROOT, probe  # noqa: E402

VIDEO_EXT = {".mp4", ".mov", ".mkv", ".m4v", ".webm"}
FONT = ROOT / "remotion" / "public" / "fonts" / "Inter-Bold.otf"


def ff(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *map(str, args)], capture_output=True, text=True).stderr


def analyse(path, outdir):
    info = probe(path)
    dur = info["duration"]
    fr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate,codec_name,color_transfer",
                         "-of", "default=nw=1", str(path)], capture_output=True, text=True).stdout
    err = ff(["-i", path, "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-"])
    scenes = sorted({round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", err)})
    err = ff(["-i", path, "-vf", "fps=2,signalstats,metadata=print", "-an", "-f", "null", "-"])
    yavg = [float(x) for x in re.findall(r"lavfi.signalstats.YAVG=([\d.]+)", err)]
    sat = [float(x) for x in re.findall(r"lavfi.signalstats.SATAVG=([\d.]+)", err)]
    row = {
        "Datei": path.name, "Länge": f"{dur:.1f}s", "Auflösung": f"{info.get('width')}x{info.get('height')}",
        "Technik": " ".join(fr.split()),
        "Helligkeit Ø (0–255)": f"{sum(yavg) / len(yavg):.0f} (min {min(yavg):.0f}, max {max(yavg):.0f})" if yavg else "–",
        "Sättigung Ø": f"{sum(sat) / len(sat):.0f}" if sat else "–",
        "Szenenwechsel": ", ".join(f"{s:.1f}" for s in scenes) or "keine (eine Einstellung)",
    }
    if info["has_audio"]:
        err = ff(["-i", path, "-af", "ebur128", "-f", "null", "-"])
        m = re.search(r"I:\s+(-?[\d.]+) LUFS", err[err.rfind("Summary:"):])
        err2 = ff(["-i", path, "-af", "silencedetect=n=-35dB:d=0.4", "-f", "null", "-"])
        sil = sum(float(x) for x in re.findall(r"silence_duration: ([\d.]+)", err2))
        row["Ton"] = f"{m.group(1) if m else '?'} LUFS, Pausen {sil:.1f}s ({sil / dur * 100:.0f} %)"
    else:
        row["Ton"] = "kein Ton"
    tw = 160 if (info.get("height") or 0) > (info.get("width") or 1) else 240
    n = max(int(dur * 2), 1)
    cols = 10
    lbl = f"drawtext=fontfile={FONT}:text='%{{pts\\:hms}}':x=4:y=4:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.6"
    ff(["-y", "-i", path, "-vf", f"fps=2,scale={tw}:-2,{lbl},tile={cols}x{(n + cols - 1) // cols}:padding=3:color=gray",
        "-frames:v", "1", outdir / f"{path.stem}.png"])
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("files", nargs="*")
    a = ap.parse_args()
    proj = ROOT / a.project
    outdir = proj / "analyse"
    outdir.mkdir(parents=True, exist_ok=True)
    files = [Path(f).resolve() for f in a.files] or sorted(
        p for d in ("input/raw", "input/broll") for p in (ROOT / d).glob("*") if p.suffix.lower() in VIDEO_EXT)
    lines = [f"# Materialanalyse – {proj.name}", ""]
    for f in files:
        row = analyse(f, outdir)
        lines += [f"## {row.pop('Datei')}", ""] + [f"- **{k}:** {v}" for k, v in row.items()]
        lines += [f"- Kontaktbogen: `analyse/{f.stem}.png`", ""]
        print(f"✓ {f.name}")
    lines += ["## Nächster Schritt", "Kontaktbögen ansehen, dann in brief.md: Idee, Dramaturgie, Look, Szenenfolge, Rhythmus."]
    (outdir / "analyse.md").write_text("\n".join(lines) + "\n")
    print(f"→ {(outdir / 'analyse.md').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
