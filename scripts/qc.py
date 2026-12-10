"""Qualitätskontrolle eines gerenderten Videos: technisch messen + Bilder zum Ansehen erzeugen.

Nutzung:
  python3 scripts/qc.py output/X_9x16.mp4 --format 9:16 [--timeline projects/<p>/build/timeline_9x16.json] [--silent]

Prüft automatisch:
  Codec/Pixelformat/Framerate/Auflösung/Seitenverhältnis, Bild- und Tonlänge (Sync),
  schwarze Frames, eingefrorene Bilder, schwarze Ränder, Lautheit (LUFS/True Peak),
  Tonlöcher, Clipping, Schnittrhythmus (Szenenwechsel, längste Einstellung).
Erzeugt in output/qc/<name>/ zum Ansehen (Pflicht, siehe CLAUDE.md):
  kontaktbogen.png    – 4 Bilder pro Sekunde, ganzes Video
  uebergaenge.png     – jede Schnittstelle: 5 Frames rund um den Schnitt
  erster_frame.png    – der Hook (muss in der 1. Sekunde tragen)
  letzter_frame.png   – Endcard / Loop-Ende
  ton.png             – Wellenform (L/R)
  bericht.md / bericht.json
Exit-Code 1, wenn ein Pflichtkriterium durchfällt.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from media import FORMATS, FPS, ROOT, probe  # noqa: E402

FONT = ROOT / "remotion" / "public" / "fonts" / "Inter-Bold.otf"


def ff(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *map(str, args)], capture_output=True, text=True).stderr


def streams(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), {})
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    return d, v, a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--format", default=None)
    ap.add_argument("--timeline")
    ap.add_argument("--silent", action="store_true", help="Video soll stumm sein")
    a = ap.parse_args()
    vid = Path(a.video).resolve()
    out = ROOT / "output" / "qc" / vid.stem
    out.mkdir(parents=True, exist_ok=True)
    checks = []

    def check(name, ok, detail, severity="FAIL"):
        checks.append({"check": name, "status": "OK" if ok else severity, "detail": detail})

    d, v, aud = streams(vid)
    info = probe(vid)
    dur = info["duration"]
    W, H = info["width"], info["height"]
    fr = v.get("avg_frame_rate", "0/1").split("/")
    fps = float(fr[0]) / float(fr[1] or 1)

    # 1) Technik
    check("Codec H.264", v.get("codec_name") == "h264", v.get("codec_name"))
    check("Pixelformat yuv420p", v.get("pix_fmt") in ("yuv420p", "yuvj420p"), v.get("pix_fmt"))
    check(f"Framerate {FPS} fps", abs(fps - FPS) < 0.05, f"{fps:.3f}")
    if a.format:
        ew, eh = FORMATS[a.format]
        ok = (W, H) in ((ew, eh), (ew * 2, eh * 2))
        check(f"Auflösung {a.format}", ok, f"{W}x{H} (erwartet {ew}x{eh} oder 4K)")
    if a.silent:
        check("Stumm (keine Tonspur)", aud is None, "Tonspur vorhanden" if aud else "keine Tonspur")
    else:
        check("Tonspur AAC 48 kHz Stereo", bool(aud) and aud.get("codec_name") == "aac" and aud.get("sample_rate") == "48000"
              and aud.get("channels") == 2, f"{aud and aud.get('codec_name')} {aud and aud.get('sample_rate')} {aud and aud.get('channels')}ch")
        if aud:
            vd, ad = float(v.get("duration", dur)), float(aud.get("duration", dur))
            check("Bild/Ton gleich lang (Sync)", abs(vd - ad) < 0.1, f"Bild {vd:.2f}s, Ton {ad:.2f}s")
    br = int(d["format"].get("bit_rate", 0)) / 1e6
    check("Bitrate ausreichend (≥ 4 Mbit/s bei 1080p)", br >= 4 * (W * H) / (1080 * 1920), f"{br:.1f} Mbit/s", "WARN")

    # 2) Bild: Schwarzbilder, Standbilder, Ränder
    err = ff(["-i", vid, "-vf", "blackdetect=d=0.08:pix_th=0.08", "-an", "-f", "null", "-"])
    blacks = [(float(s), float(e)) for s, e in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)]
    check("Keine Schwarzbilder", not blacks, ", ".join(f"{s:.2f}–{e:.2f}s" for s, e in blacks) or "keine")
    err = ff(["-i", vid, "-vf", "freezedetect=n=0.0008:d=1.2", "-an", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", err)] + [dur] * 5
    freezes = list(zip(starts, ends))
    check("Keine eingefrorenen Bilder > 1,2 s", not freezes, ", ".join(f"{s:.2f}–{e:.2f}s" for s, e in freezes) or "keine", "WARN")
    err = ff(["-i", vid, "-vf", "fps=2,cropdetect=limit=0.06:round=2:reset=1", "-an", "-f", "null", "-"])
    crops = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", err)
    worst = min(crops, key=lambda c: int(c[0]) * int(c[1])) if crops else None
    bars = bool(worst) and (int(worst[0]) < W - 8 or int(worst[1]) < H - 8)
    # Endcard/dunkle Szenen können Ränder vortäuschen → nur Warnung, Bild prüfen
    check("Keine schwarzen Ränder", not bars, f"kleinster Bildinhalt {worst[0]}x{worst[1]}" if worst else "–", "WARN")

    # 3) Schnittrhythmus
    err = ff(["-i", vid, "-vf", "select='gt(scene,0.28)',showinfo", "-an", "-f", "null", "-"])
    cuts = sorted({round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", err)})
    if a.timeline:
        tl = json.loads(Path(a.timeline).read_text())
        planned = [c["at"] for c in tl["cuts"][1:]]
        content = tl["contentSec"]
    else:
        planned, content = cuts, dur
    edges = [0, *planned, content]
    shots = [round(b - a_, 2) for a_, b in zip(edges, edges[1:])]
    longest = max(shots) if shots else 0
    check("Schnittrhythmus (längste Einstellung ≤ 4 s)", longest <= 4.0,
          f"{len(shots)} Einstellungen, Ø {sum(shots) / max(len(shots), 1):.1f}s, längste {longest:.1f}s", "WARN")

    # 4) Ton
    if aud:
        err = ff(["-i", vid, "-af", "ebur128=peak=true", "-f", "null", "-"])
        summ = err[err.rfind("Summary:"):]
        I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
        tp = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summ)
        TP = float(tp.group(1)) if tp and tp.group(1) != "-inf" else -99
        check("Lautheit −14 LUFS (±1)", -15.2 <= I <= -13.0, f"{I:.1f} LUFS")
        check("True Peak ≤ −1 dBTP", TP <= -1.0, f"{TP:.1f} dBTP")
        err = ff(["-i", vid, "-af", "silencedetect=n=-50dB:d=1.0", "-f", "null", "-"])
        sil = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
        check("Keine Tonlöcher > 1 s", not sil, ", ".join(f"ab {s:.2f}s" for s in sil) or "keine", "WARN")

    # 5) Bilder zum Ansehen
    cols = 8
    n = int(dur * 4)
    rows = (n + cols - 1) // cols
    tw = 180 if H > W else 240
    lbl = f"drawtext=fontfile={FONT}:text='%{{pts\\:hms}}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6"
    ff(["-y", "-i", vid, "-vf", f"fps=4,scale={tw}:-2,{lbl},tile={cols}x{rows}:padding=4:color=gray", "-frames:v", "1",
        out / "kontaktbogen.png"])
    ff(["-y", "-i", vid, "-vf", "scale=540:-2", "-frames:v", "1", out / "erster_frame.png"])
    ff(["-y", "-sseof", "-0.1", "-i", vid, "-vf", "scale=540:-2", "-frames:v", "1", "-update", "1", out / "letzter_frame.png"])
    if planned:
        # Pro Schnitt 5 Frames: −6, −2, 0, +2, +6 Frames um die Schnittmitte
        offs = [-6, -2, 0, 2, 6]
        times = [max(c + o / FPS, 0) for c in planned for o in offs]
        sel = "+".join(f"between(t,{t - 0.5 / FPS:.4f},{t + 0.5 / FPS:.4f})" for t in times)
        ff(["-y", "-i", vid, "-vf", f"select='{sel}',scale={tw}:-2,{lbl},tile=5x{len(planned)}:padding=4:color=gray",
            "-vsync", "vfr", "-frames:v", "1", out / "uebergaenge.png"])
    if aud:
        ff(["-y", "-i", vid, "-filter_complex", "showwavespic=s=1600x300:split_channels=1:colors=0x4FC3F7|0x81C784",
            "-frames:v", "1", out / "ton.png"])

    fails = [c for c in checks if c["status"] == "FAIL"]
    warns = [c for c in checks if c["status"] == "WARN"]
    verdict = "DURCHGEFALLEN" if fails else ("OK MIT HINWEISEN" if warns else "BESTANDEN")
    lines = [f"# QC: {vid.name}", "", f"**Ergebnis: {verdict}**  ({W}x{H}, {dur:.2f}s)", "",
             "| Prüfung | Status | Detail |", "|---|---|---|"]
    lines += [f"| {c['check']} | {c['status']} | {c['detail']} |" for c in checks]
    lines += ["", "## Jetzt ansehen (Pflicht)",
              "- kontaktbogen.png: Bild, Farben konsistent, Text lesbar und in der Safe Zone?",
              "- uebergaenge.png: jeder Schnitt sauber, kein Blitzframe, kein Sprung?",
              "- erster_frame.png: trägt der Hook ohne Ton?", "- letzter_frame.png: CTA + Marke sichtbar?",
              "- ton.png: keine Spitzen/Löcher, Dynamik passt zur Dramaturgie?"]
    (out / "bericht.md").write_text("\n".join(lines) + "\n")
    (out / "bericht.json").write_text(json.dumps({"verdict": verdict, "checks": checks, "shots": shots}, ensure_ascii=False, indent=1))
    print("\n".join(lines))
    print(f"\nBilder: {out.relative_to(ROOT)}/")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
