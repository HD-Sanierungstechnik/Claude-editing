"""Ein Video komplett bauen: Schnitt → Ton → Untertitel → Branding → Export.

Nutzung:
  python3 scripts/build.py projects/2026-12-08-bad-schimmel            # fertiges Video
  python3 scripts/build.py projects/... --draft                         # nur Rohschnitt mit Ton (schnell)
  python3 scripts/build.py projects/... --format 16:9                   # anderes Format als in edit.json
  python3 scripts/build.py projects/... --retranscribe                  # Untertitel neu erkennen

Steuerdatei: <projekt>/edit.json (Aufbau siehe projects/_vorlage/edit.json)
Ergebnis:    output/<projekt>_<format>.mp4
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from media import FORMATS, FPS, ROOT, probe, run

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
REMOTION = ROOT / "remotion"


def segment_filters(i, seg, W, H, reframe):
    """Filterkette für ein Segment: Reframe aufs Zielformat, Tempo, Ton."""
    speed = float(seg.get("speed", 1.0))
    is_img = Path(seg["src"]).suffix.lower() in IMAGE_EXT
    fx, fy = seg.get("focus", [0.5, 0.5])
    mode = seg.get("reframe", reframe)
    v = f"[{i}:v]setpts=(PTS-STARTPTS)/{speed},"
    if mode == "blur":
        v += (
            f"split[bg{i}][fg{i}];"
            f"[bg{i}]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=40:6,eq=brightness=-0.10[bgb{i}];"
            f"[fg{i}]scale={W}:{H}:force_original_aspect_ratio=decrease[fgs{i}];"
            f"[bgb{i}][fgs{i}]overlay=(W-w)/2:(H-h)/2"
        )
    else:  # crop
        v += (
            f"scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H}:(iw-{W})*{fx}:(ih-{H})*{fy}"
        )
    if is_img and seg.get("kenburns", True):
        # Langsamer Zoom, damit Fotos lebendig wirken
        frames = int(seg_dur(seg) * FPS)
        v += f",zoompan=z='1+0.08*on/{max(frames, 1)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"
    v += f",fps={FPS},setsar=1,format=yuv420p[v{i}]"
    return v, speed


def seg_dur(seg):
    if "duration" in seg:
        return float(seg["duration"])
    return (float(seg["out"]) - float(seg["in"])) / float(seg.get("speed", 1.0))


def build_cut(edit, W, H, out, cta_sec):
    """Pass 1: Segmente schneiden, aufs Format bringen, zusammenfügen. Ton = Originalton."""
    args, filters, labels = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"], [], []
    reframe = edit.get("reframe", "blur")
    for i, seg in enumerate(edit["segments"]):
        src = ROOT / seg["src"]
        if Path(seg["src"]).suffix.lower() in IMAGE_EXT:
            args += ["-loop", "1", "-framerate", FPS, "-t", f"{seg_dur(seg):.3f}", "-i", src]
            info = {"has_audio": False}
        else:
            raw = float(seg["out"]) - float(seg["in"])
            args += ["-ss", f"{float(seg['in']):.3f}", "-t", f"{raw:.3f}", "-i", src]
            info = probe(src)
        vf, speed = segment_filters(i, seg, W, H, reframe)
        filters.append(vf)
        d = seg_dur(seg)
        if info["has_audio"] and not seg.get("mute"):
            a = f"[{i}:a]asetpts=PTS-STARTPTS"
            if speed != 1.0:
                a += f",atempo={speed}"
            a += f",aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{d:.3f}[a{i}]"
        else:
            a = f"anullsrc=r=48000:cl=stereo,atrim=0:{d:.3f}[a{i}]"
        filters.append(a)
        labels.append(f"[v{i}][a{i}]")
    n = len(edit["segments"])
    filters.append(f"{''.join(labels)}concat=n={n}:v=1:a=1[vc][ac]")
    filters.append(f"[vc]tpad=stop_mode=clone:stop_duration={cta_sec}[vout]")
    filters.append(f"[ac]apad=pad_dur={cta_sec}[aout]")
    args += [
        "-filter_complex", ";".join(filters), "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "pcm_s16le", out.with_suffix(".mov"),
    ]
    run(args)
    return out.with_suffix(".mov")


def build_mix(edit, cut, out):
    """Pass 2: Musik (geduckt unter Sprache) + Soundeffekte + Lautheit −14 LUFS."""
    T = probe(cut)["duration"]
    args = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", cut]
    f = ["[0:a]asplit=2[voice][sc]"]
    mix = ["[voice]"]
    k = 1
    music = edit.get("music")
    if music and music.get("file"):
        args += ["-stream_loop", "-1", "-ss", str(music.get("start", 0)), "-i", ROOT / music["file"]]
        vol = music.get("volume", 0.35)
        fade = min(1.5, T / 4)
        f.append(
            f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T:.3f},"
            f"volume={vol},afade=t=in:d=0.3,afade=t=out:st={T - fade:.3f}:d={fade:.3f}[m]"
        )
        if music.get("duck", True):
            f.append("[m][sc]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=450:makeup=1[md]")
            mix.append("[md]")
        else:
            f.append("[sc]anullsink")
            mix.append("[m]")
        k += 1
    else:
        f.append("[sc]anullsink")
    for j, s in enumerate(edit.get("sfx", [])):
        args += ["-i", ROOT / s["file"]]
        ms = int(float(s["at"]) * 1000)
        f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={s.get('volume', 0.8)},adelay={ms}|{ms}[s{j}]")
        mix.append(f"[s{j}]")
        k += 1
    base = ";".join(f) + f";{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,"
    # Lautheit in zwei Durchgängen: erst messen, dann exakt auf −14 LUFS bringen
    ln = "loudnorm=I=-14:TP=-1.5:LRA=11"
    measure = subprocess.run(
        [str(x) for x in args] + ["-filter_complex", base + ln + ":print_format=json[aout]", "-map", "[aout]", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    try:
        m = json.loads(measure[measure.rindex("{"):measure.rindex("}") + 1])
        ln += (
            f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
            f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
        )
    except (ValueError, KeyError):
        print("⚠ Lautheitsmessung fehlgeschlagen, nutze Einzeldurchgang")
    args += [
        "-filter_complex", base + ln + ",aresample=48000[aout]", "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out,
    ]
    run(args)
    return out


def get_words(proj, edit, voice_track, force):
    words_file = proj / "words.json"
    if words_file.exists() and not force:
        print(f"Untertitel aus {words_file.relative_to(ROOT)} (manuell korrigierbar)")
        return json.loads(words_file.read_text())
    try:
        from transcribe import transcribe

        return transcribe(voice_track, proj, edit.get("whisperModel", "small"))
    except Exception as e:  # Modell fehlt / kein Netz
        print(f"⚠ Keine automatische Transkription möglich ({e.__class__.__name__}: {e}). Video ohne Untertitel.")
        return []


def resolve_labels(edit, words):
    """Fakten-Labels: Zeitpunkt aus `at` (Sekunden) oder aus dem gesprochenen `word`."""
    norm = lambda w: re.sub(r"[^\w]", "", w.lower())
    out = []
    for l in edit.get("labels", []):
        start = l.get("at")
        if start is None and l.get("word"):
            hits = [w["start"] for w in words if norm(w["text"]) == norm(l["word"])]
            n = int(l.get("occurrence", 1))
            if len(hits) < n:
                print(f"⚠ Label „{l['text']}“: Wort „{l['word']}“ ({n}. Vorkommen) nicht in words.json, übersprungen")
                continue
            start = hits[n - 1]
        if start is None:
            print(f"⚠ Label „{l.get('text')}“ ohne `word` oder `at`, übersprungen")
            continue
        out.append({
            "text": l["text"], "start": float(start), "durationSec": float(l.get("durationSec", 2.0)),
            "x": float(l.get("x", 0.5)), "y": float(l.get("y", 0.38)), "color": l.get("color"),
        })
    return out


def find_browser():
    if os.environ.get("REMOTION_BROWSER"):
        return os.environ["REMOTION_BROWSER"]
    for p in ("/opt/pw-browsers/chromium_headless_shell", "/opt/pw-browsers/chromium"):
        if Path(p).exists():
            return p
    return None


def render_remotion(proj, edit, fmt, W, H, mixed, words, out):
    job = REMOTION / "public" / "jobs" / proj.name
    job.mkdir(parents=True, exist_ok=True)
    shutil.copy2(mixed, job / "cut.mp4")
    brand = json.loads((ROOT / "assets" / "brand" / "brand.json").read_text())
    logo = brand.get("logo")
    if logo:
        (REMOTION / "public" / "brand").mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / logo, REMOTION / "public" / "brand" / Path(logo).name)
        brand["logo"] = f"brand/{Path(logo).name}"
    caps = {"wordsPerChunk": 3, "position": 0.68 if fmt == "9:16" else 0.78, **edit.get("captions", {})}
    props = {
        "video": f"jobs/{proj.name}/cut.mp4",
        "durationInFrames": int(round(probe(mixed)["duration"] * FPS)),
        "fps": FPS, "width": W, "height": H,
        "words": words if caps.get("enabled", True) else [],
        "highlight": [h.lower() for h in edit.get("highlight", [])],
        "hook": edit.get("hook"),
        "cta": edit.get("cta"),
        "brand": brand,
        "captions": {"wordsPerChunk": caps["wordsPerChunk"], "position": caps["position"]},
        "labels": resolve_labels(edit, words),
    }
    props_file = job / "props.json"
    props_file.write_text(json.dumps(props, ensure_ascii=False, indent=1))
    env = dict(os.environ)
    b = find_browser()
    if b:
        env["REMOTION_BROWSER"] = b
    run(
        ["npx", "remotion", "render", "src/index.ts", "Reel", out, f"--props={props_file}", "--log=error"],
        cwd=REMOTION, env=env,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--format", help="9:16 | 4:5 | 1:1 | 16:9")
    ap.add_argument("--draft", action="store_true", help="nur Schnitt + Ton, ohne Untertitel/Branding")
    ap.add_argument("--retranscribe", action="store_true")
    a = ap.parse_args()

    proj = (ROOT / a.project).resolve() if not Path(a.project).is_absolute() else Path(a.project)
    edit = json.loads((proj / "edit.json").read_text())
    fmt = a.format or edit.get("format", "9:16")
    W, H = FORMATS[fmt]
    work = proj / "build"
    work.mkdir(exist_ok=True)
    (ROOT / "output").mkdir(exist_ok=True)
    tag = fmt.replace(":", "x")
    cta_sec = 0 if a.draft or not edit.get("cta") else float(edit["cta"]["durationSec"])

    cut = build_cut(edit, W, H, work / f"cut_{tag}", cta_sec)
    mixed = build_mix(edit, cut, work / f"mixed_{tag}.mp4")
    if a.draft:
        out = ROOT / "output" / f"{proj.name}_{tag}_entwurf.mp4"
        shutil.copy2(mixed, out)
    else:
        words = get_words(proj, edit, cut, a.retranscribe)
        out = ROOT / "output" / f"{proj.name}_{tag}.mp4"
        render_remotion(proj, edit, fmt, W, H, mixed, words, out)
    info = probe(out)
    print(f"\n✓ Fertig: {out.relative_to(ROOT)}  ({info['width']}x{info['height']}, {info['duration']:.1f}s)")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    main()
