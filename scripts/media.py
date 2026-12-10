"""Gemeinsame Helfer: ffprobe, Pfade, Formate."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FORMATS = {
    "9:16": (1080, 1920),
    "4:5": (1080, 1350),
    "1:1": (1080, 1080),
    "16:9": (1920, 1080),
}
FPS = 30

# Export-Presets (H.264, yuv420p, BT.709). Remotion rendert das Endbild mit diesen Werten.
EXPORT = {
    "social": {"crf": 17, "preset": "slow", "audio": "320k"},     # Reels/TikTok/YouTube: Plattform komprimiert neu
    "master": {"crf": 12, "preset": "slower", "audio": "320k"},   # Archiv/Kunde, große Datei
    "draft": {"crf": 23, "preset": "veryfast", "audio": "192k"},  # schnelle Vorschau
}


def run(cmd, **kw):
    print("$", " ".join(str(c) for c in cmd)[:400])
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    ).stdout
    data = json.loads(out)
    v = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    info = {
        "duration": float(data["format"].get("duration", 0)),
        "format": data["format"].get("format_name", ""),
        "has_video": v is not None,
        "has_audio": a is not None,
    }
    if v:
        w, h = int(v["width"]), int(v["height"])
        rot = 0
        for sd in v.get("side_data_list", []):
            if "rotation" in sd:
                rot = abs(int(sd["rotation"]))
        rot = rot or abs(int(v.get("tags", {}).get("rotate", 0)))
        if rot in (90, 270):
            w, h = h, w
        info.update(width=w, height=h)
    return info
