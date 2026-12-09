"""Hochgeladene Clips (ohne Endung) nach input/raw/ übernehmen.

Nutzung:
  python3 scripts/ingest.py                      # alle neuen Uploads
  python3 scripts/ingest.py DATEI [NAME]         # eine Datei mit Wunschnamen
"""
import shutil
import sys
from pathlib import Path

from media import ROOT, probe

UPLOADS = Path("/mnt/project-files/uploads/hearth")
RAW = ROOT / "input" / "raw"


def ext_for(info):
    f = info["format"]
    if info["has_video"] and "image" not in f and info["duration"] > 0.5:
        return ".mp4" if "mp4" in f else ".mov" if "mov" in f else ".mkv"
    if info["has_video"]:
        return ".png" if "png" in f else ".jpg"
    if info["has_audio"]:
        return ".mp3" if "mp3" in f else ".wav" if "wav" in f else ".m4a"
    return ""


def ingest(src: Path, name: str | None = None):
    try:
        info = probe(src)
    except Exception:
        print(f"übersprungen (keine Mediendatei): {src}")
        return None
    dest = RAW / f"{name or src.stem}{ext_for(info)}"
    if dest.exists():
        print(f"existiert schon: {dest.name}")
        return dest
    shutil.copy2(src, dest)
    desc = f"{info.get('width', '-')}x{info.get('height', '-')}, {info['duration']:.1f}s, Ton: {'ja' if info['has_audio'] else 'nein'}"
    print(f"✓ {src.name} → {dest.relative_to(ROOT)}  ({desc})")
    return dest


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1:
        ingest(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        for f in sorted(UPLOADS.glob("*")):
            if f.is_file():
                ingest(f)
