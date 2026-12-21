"""Ein Video komplett bauen: Schnitt → Übergänge → Grading → Ton → Untertitel → Branding → Export.

Nutzung:
  python3 scripts/build.py projects/2026-12-08-bad-schimmel            # fertiges Video (Format aus edit.json)
  python3 scripts/build.py projects/... --draft                         # nur Schnitt + Look + Ton (schnell)
  python3 scripts/build.py projects/... --format 16:9                   # anderes Format
  python3 scripts/build.py projects/... --format all                    # 9:16, 16:9 und 1:1 nacheinander
  python3 scripts/build.py projects/... --quality master                # höchste Qualität (Archiv/Kunde)
  python3 scripts/build.py projects/... --retranscribe                  # Untertitel neu erkennen
  python3 scripts/build.py projects/... --qc                            # danach automatisch Qualitätskontrolle

Steuerdatei: <projekt>/edit.json (alle Felder in projects/_vorlage/edit.json und docs/STUDIO.md)
Ergebnis:    output/<projekt>_<format>.mp4  (+ build/timeline_<format>.json mit allen Schnittzeiten)
"""
import argparse
import copy
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from looks import correct_filter, look_graph
from media import EXPORT, FORMATS, FPS, ROOT, probe, run

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
REMOTION = ROOT / "remotion"

# Kurznamen → ffmpeg-xfade. Rohe xfade-Namen (z. B. "circleopen") gehen auch.
TRANSITIONS = {
    "dissolve": "fade",        # weiche Blende: Zeitsprung, ruhige Stimmung
    "dip": "fadeblack",        # Abblende über Schwarz: Kapitelwechsel
    "flash": "fadewhite",      # Weißblitz: Enthüllung, Beat-Drop
    "whip": "smoothleft",      # schneller Wisch: Energie, Ortswechsel
    "whipright": "smoothright",
    "slide": "slideleft",
    "push": "slideup",
    "zoom": "zoomin",          # Zoom-Übergang: hinein ins Detail
    "blur": "hblur",
    "circle": "circleopen",    # Masken-Übergang: Fokus/Enthüllung
    "wipe": "wipeleft",
    "reveal": "revealleft",
    "pixel": "pixelize",
}

DEFAULT_SFX = {"whip": "whoosh", "whipright": "whoosh", "slide": "whoosh", "push": "whoosh",
               "zoom": "whoosh", "flash": "impact", "circle": "whoosh"}


def merged(obj, fmt):
    """Formatspezifische Überschreibungen anwenden: "by_format": {"16:9": {...}}."""
    out = {k: v for k, v in obj.items() if k != "by_format"}
    out.update(obj.get("by_format", {}).get(fmt, {}))
    return out


def seg_dur(seg):
    if "duration" in seg:
        return float(seg["duration"])
    raw = float(seg["out"]) - float(seg["in"])
    if seg.get("ramp"):
        s0, s1 = (float(x) for x in seg["ramp"])
        if abs(s1 - s0) < 1e-6:
            return raw / s0
        import math
        return raw / (s1 - s0) * math.log(s1 / s0)
    return raw / float(seg.get("speed", 1.0))


def segment_video(i, seg, W, H, reframe):
    """Filterkette für ein Segment: Tempo → Reframe → Kamerabewegung → Korrektur → exakte Länge."""
    is_img = Path(seg["src"]).suffix.lower() in IMAGE_EXT
    speed = float(seg.get("speed", 1.0))
    d = seg_dur(seg)
    raw = d if is_img else float(seg["out"]) - float(seg["in"])
    v = f"[{i}:v]setpts=PTS-STARTPTS,"
    # Bewegungsunschärfe: beim Beschleunigen die übersprungenen Frames mitteln (echte Verschlusszeit-Optik)
    fast = max(speed, *(seg.get("ramp") or [1]))
    if seg.get("motionBlur") and fast > 1.2:
        v += f"tmix=frames={min(int(round(fast)), 6)},"
    if seg.get("ramp"):
        s0, s1 = (float(x) for x in seg["ramp"])
        if abs(s1 - s0) < 1e-6:
            v += f"setpts=PTS/{s0},"
        else:
            k = raw / (s1 - s0)
            # Ausgabezeit = ∫ 1/speed(t) dt bei linear wechselndem Tempo
            v += f"setpts='{k:.6f}*log(({s0}+({s1 - s0:.6f})*T/{raw:.6f})/{s0})/TB',"
    elif speed != 1.0:
        v += f"setpts=PTS/{speed},"
    # Zeitlupe mit Zwischenbildern statt doppelter Frames
    slow = min(speed, *(seg.get("ramp") or [1]))
    if seg.get("smooth") and slow < 0.95 and not is_img:
        v += f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
    mode = seg.get("reframe", reframe)
    fx, fy = seg.get("focus", [0.5, 0.5])
    if mode == "blur":
        v += (
            f"split[bg{i}][fg{i}];"
            f"[bg{i}]scale={W // 4}:{H // 4}:force_original_aspect_ratio=increase,crop={W // 4}:{H // 4},"
            f"gblur=sigma=12,eq=brightness=-0.12:saturation=0.8,scale={W}:{H}[bgb{i}];"
            f"[fg{i}]scale={W}:{H}:force_original_aspect_ratio=decrease[fgs{i}];"
            f"[bgb{i}][fgs{i}]overlay=(W-w)/2:(H-h)/2"
        )
    else:  # crop
        v += (
            f"scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H}:(iw-{W})*{fx}:(ih-{H})*{fy}"
        )
    # Kamerabewegung: "zoom": [von, bis] (Push-in / Pull-out), Fotos bekommen automatisch Ken Burns
    zoom = seg.get("zoom")
    if zoom is None and is_img and seg.get("kenburns", True):
        zoom = [1.0, 1.08]
    if zoom:
        z0, z1 = (float(z) for z in zoom)
        frames = max(int(round(d * FPS)), 1)
        # auf doppelte Größe skalieren, damit der Zoom subpixelgenau und ruckelfrei läuft
        v += (
            f",fps={FPS},scale={W * 2}:{H * 2}:flags=bicubic,"
            f"zoompan=z='{z0}+({z1 - z0:.5f})*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih*{fy}-(ih/zoom*{fy})':"
            f"d=1:s={W}x{H}:fps={FPS}"
        )
    cf = correct_filter(seg.get("correct"))
    if cf:
        v += "," + cf
    v += f",fps={FPS},setsar=1,format=yuv420p,trim=duration={d:.4f},tpad=stop_mode=clone:stop_duration=1,trim=duration={d:.4f},setpts=PTS-STARTPTS,settb=1/{FPS}[v{i}]"
    return v, d


def segment_audio(i, seg, d, has_audio, voice):
    speed = float(seg.get("speed", 1.0))
    if has_audio and not seg.get("mute") and not seg.get("ramp"):
        a = f"[{i}:a]asetpts=PTS-STARTPTS"
        if speed != 1.0:
            a += f",atempo={speed}" if 0.5 <= speed <= 2 else f",atempo={speed ** 0.5},atempo={speed ** 0.5}"
        if voice.get("clean"):
            # Sprache säubern: Rumpeln weg, leichtes Entrauschen, gleichmäßiger Pegel
            a += ",highpass=f=80,afftdn=nf=-25,acompressor=threshold=-18dB:ratio=3:attack=10:release=200:makeup=2"
        vol = seg.get("volume")
        if vol is not None:
            a += f",volume={float(vol)}"
        a += f",aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,apad,atrim=0:{d:.4f},asetpts=PTS-STARTPTS[a{i}]"
    else:  # Speed-Ramps und stumme Segmente: Stille, Sound kommt aus SFX/Musik
        a = f"anullsrc=r=48000:cl=stereo,atrim=0:{d:.4f},aformat=sample_fmts=fltp:channel_layouts=stereo[a{i}]"
    return a


def build_cut(edit, W, H, out, cta_sec, preset):
    """Pass 1: Segmente → Format → Übergänge → Look. Ton = Originalton. Gibt Datei + Zeitleiste zurück."""
    args, filters = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"], []
    reframe = edit.get("reframe", "blur")
    voice = edit.get("voice", {})
    durs = []
    for i, seg in enumerate(edit["segments"]):
        src = ROOT / seg["src"]
        if Path(seg["src"]).suffix.lower() in IMAGE_EXT:
            args += ["-loop", "1", "-framerate", FPS, "-t", f"{seg_dur(seg) + 0.5:.3f}", "-i", src]
            has_audio = False
        else:
            raw = float(seg["out"]) - float(seg["in"])
            args += ["-ss", f"{float(seg['in']):.3f}", "-t", f"{raw:.3f}", "-i", src]
            has_audio = probe(src)["has_audio"]
        vf, d = segment_video(i, seg, W, H, reframe)
        filters.append(vf)
        filters.append(segment_audio(i, seg, d, has_audio, voice))
        durs.append(d)

    # Übergänge: Segment i definiert, wie es HEREINkommt ("transition": {"type": "whip", "dur": 0.3})
    timeline = [{"seg": 0, "start": 0.0, "end": durs[0], "note": edit["segments"][0].get("_warum", "")}]
    cur_v, cur_a, length = "v0", "a0", durs[0]
    for i in range(1, len(durs)):
        t = edit["segments"][i].get("transition")
        if isinstance(t, str):
            t = {"type": t}
        nv, na = f"vx{i}", f"ax{i}"
        if t and t.get("type", "cut") != "cut":
            td = min(float(t.get("dur", 0.4)), durs[i] * 0.5, length * 0.5)
            name = TRANSITIONS.get(t["type"], t["type"])
            off = length - td
            filters.append(f"[{cur_v}][v{i}]xfade=transition={name}:duration={td:.3f}:offset={off:.3f}[{nv}]")
            filters.append(f"[{cur_a}][a{i}]acrossfade=d={td:.3f}:c1=tri:c2=tri[{na}]")
            at = off + td / 2
            length += durs[i] - td
        else:
            filters.append(f"[{cur_v}][{cur_a}][v{i}][a{i}]concat=n=2:v=1:a=1[{nv}c][{na}];[{nv}c]settb=1/{FPS}[{nv}]")
            at, td = length, 0
            length += durs[i]
        timeline.append({
            "seg": i, "transition": (t or {}).get("type", "cut"), "at": round(at, 3), "dur": round(td, 3),
            "sfx": (t or {}).get("sfx", DEFAULT_SFX.get((t or {}).get("type"))),
            "start": round(length - durs[i], 3), "end": round(length, 3),
            "note": edit["segments"][i].get("_warum", ""),
        })
        cur_v, cur_a = nv, na

    filters.append(look_graph(edit.get("look"), cur_v, "vg"))
    filters.append(f"[vg]tpad=stop_mode=clone:stop_duration={cta_sec}[vout]")
    filters.append(f"[{cur_a}]apad=pad_dur={cta_sec}[aout]")
    args += [
        "-filter_complex", ";".join(filters), "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "veryfast" if preset == "draft" else "medium", "-crf", "14",
        "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", out.with_suffix(".mov"),
    ]
    run(args)
    return out.with_suffix(".mov"), timeline, length


def sfx_path(name):
    """SFX per Pfad oder Kurzname (sucht assets/sfx/<name>.*)."""
    p = ROOT / name
    if p.exists():
        return p
    hits = sorted((ROOT / "assets" / "sfx").glob(f"{name}*"))
    return hits[0] if hits else None


def build_mix(edit, cut, out, timeline, content_len):
    """Pass 2: Musik (geduckt unter Sprache) + Atmo + Soundeffekte + Lautheit −14 LUFS."""
    T = probe(cut)["duration"]
    audio = edit.get("audio", {})
    if audio.get("silent"):
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", cut, "-map", "0:v", "-c:v", "copy", "-an", out])
        return out
    args = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", cut]
    f = ["[0:a]volume=" + str(audio.get("originalVolume", 1.0)) + ",asplit=2[voice][sc]"]
    mix = ["[voice]"]
    k = 1
    music = edit.get("music")
    if music and music.get("file"):
        start = float(music.get("start", 0))
        if music.get("alignDrop"):  # Beat-Drop der Musik auf einen Bildmoment legen
            start = float(music["alignDrop"]["musicSec"]) - float(music["alignDrop"]["videoSec"])
        args += ["-stream_loop", "-1", "-ss", f"{max(start, 0):.3f}", "-i", ROOT / music["file"]]
        vol = music.get("volume", 0.35)
        fade_out = float(music.get("fadeOut", min(1.5, T / 4)))
        fade_in = float(music.get("fadeIn", 0.05))
        pre = f"adelay={int(-start * 1000)}|{int(-start * 1000)}," if start < 0 else ""
        f.append(
            f"[{k}:a]{pre}aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:{T:.3f},"
            f"volume={vol},afade=t=in:d={fade_in},afade=t=out:st={T - fade_out:.3f}:d={fade_out:.3f}[m]"
        )
        if music.get("duck", True):
            # Musik weicht der Sprache: ca. −8 bis −10 dB, wenn gesprochen wird
            f.append("[m][sc]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=450:makeup=1[md]")
            mix.append("[md]")
        else:
            f.append("[sc]anullsink")
            mix.append("[m]")
        k += 1
    else:
        f.append("[sc]anullsink")
    atmo = edit.get("atmo")
    if atmo and atmo.get("file"):
        args += ["-stream_loop", "-1", "-i", ROOT / atmo["file"]]
        f.append(f"[{k}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:{content_len:.3f},"
                 f"volume={atmo.get('volume', 0.12)},afade=t=in:d=0.4,afade=t=out:st={max(content_len - 0.6, 0):.3f}:d=0.6[atmo]")
        mix.append("[atmo]")
        k += 1
    sfx = list(edit.get("sfx", []))
    if edit.get("soundLogo") and edit.get("cta"):
        # Sound-Logo der Marke genau auf den Start der Endcard (Ende des Inhalts)
        sfx.append({"file": edit["soundLogo"], "at": content_len, "volume": 0.7})
    if audio.get("transitionSfx", True):
        for tl in timeline[1:]:
            if tl.get("sfx"):
                p = sfx_path(tl["sfx"])
                if p:
                    lead = float(edit.get("sfxLead", {}).get(tl["sfx"], 0.15 if "whoosh" in tl["sfx"] else 0.0))
                    sfx.append({"file": str(p.relative_to(ROOT)), "at": max(tl["at"] - lead, 0), "volume": 0.6})
    for j, s in enumerate(sfx):
        p = sfx_path(s["file"])
        if not p:
            print(f"⚠ SFX fehlt: {s['file']}")
            continue
        args += ["-i", p]
        ms = int(float(s["at"]) * 1000)
        f.append(f"[{k}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume={s.get('volume', 0.8)},adelay={ms}|{ms}[s{j}]")
        mix.append(f"[s{j}]")
        k += 1
    tp = float(audio.get("truePeak", -1.5))
    lufs = float(audio.get("lufs", -14))
    base = ";".join(f) + f";{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.89:level=false,"
    # Lautheit in zwei Durchgängen: erst messen, dann exakt auf Ziel bringen
    ln = f"loudnorm=I={lufs}:TP={tp}:LRA=11"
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
        "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", out,
    ]
    run(args)
    return out


def get_words(proj, edit, voice_track, force):
    if not edit.get("captions", {}).get("enabled", True):
        return []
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


def layout_for(fmt):
    """Typo-Layout je Format: Safe Zones von Reels/TikTok, Proportionen für Feed und YouTube."""
    return {
        "9:16": {"captionPos": 0.68, "captionSize": 92, "hookTop": 300, "hookSize": 78},
        "4:5": {"captionPos": 0.74, "captionSize": 84, "hookTop": 110, "hookSize": 70},
        "1:1": {"captionPos": 0.76, "captionSize": 80, "hookTop": 90, "hookSize": 66},
        "16:9": {"captionPos": 0.80, "captionSize": 72, "hookTop": 80, "hookSize": 62},
    }[fmt]


def load_brand(edit):
    """Marke fürs Video: Standard assets/brand/brand.json, überschreibbar per edit.json
    "brand": "pfad/brand.json" oder {"file": "pfad/brand.json", "accent": "#…", …} (z. B. E-Book-Dachmarke + Ressort-Akzent)."""
    brand = json.loads((ROOT / "assets" / "brand" / "brand.json").read_text())
    spec = edit.get("brand")
    if isinstance(spec, str):
        spec = {"file": spec}
    if spec:
        if spec.get("file"):
            brand.update(json.loads((ROOT / spec["file"]).read_text()))
        brand.update({k: v for k, v in spec.items() if k != "file"})
    return brand


def render_remotion(proj, edit, fmt, W, H, scale, mixed, words, out, exp, silent, content_len=None):
    job = REMOTION / "public" / "jobs" / proj.name
    job.mkdir(parents=True, exist_ok=True)
    clip = f"cut_{fmt.replace(':', 'x')}.mp4"
    shutil.copy2(mixed, job / clip)
    brand = load_brand(edit)
    logo = brand.get("logo")
    if logo:
        (REMOTION / "public" / "brand").mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / logo, REMOTION / "public" / "brand" / Path(logo).name)
        brand["logo"] = f"brand/{Path(logo).name}"
    lay = layout_for(fmt)
    caps = {"wordsPerChunk": 3, "position": lay["captionPos"], "fontSize": lay["captionSize"], **edit.get("captions", {})}
    props = {
        "video": f"jobs/{proj.name}/{clip}",
        "durationInFrames": int(round(probe(mixed)["duration"] * FPS)),
        "fps": FPS, "width": W, "height": H,
        "words": words if caps.get("enabled", True) else [],
        "highlight": [h.lower() for h in edit.get("highlight", [])],
        "hook": edit.get("hook"),
        "cta": edit.get("cta"),
        "brand": brand,
        "labels": resolve_labels(edit, words),
        "captions": {"wordsPerChunk": caps["wordsPerChunk"], "position": caps["position"], "fontSize": caps["fontSize"]},
        "layout": {"hookTop": lay["hookTop"], "hookSize": lay["hookSize"]},
        "titles": edit.get("titles", []),
        "template": edit.get("template") or brand.get("template") or "default",
        "kicker": edit.get("kicker"),
        "underline": edit.get("underline"),
        "cover": None,
        "contentSec": content_len,
    }
    if edit.get("cover"):
        (REMOTION / "public" / "brand").mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / edit["cover"], REMOTION / "public" / "brand" / Path(edit["cover"]).name)
        props["cover"] = f"brand/{Path(edit['cover']).name}"
    props_file = job / f"props_{fmt.replace(':', 'x')}.json"
    props_file.write_text(json.dumps(props, ensure_ascii=False, indent=1))
    env = dict(os.environ)
    b = find_browser()
    if b:
        env["REMOTION_BROWSER"] = b
    cmd = [
        "npx", "remotion", "render", "src/index.ts", "Reel", out, f"--props={props_file}", "--log=error",
        f"--crf={exp['crf']}", f"--x264-preset={exp['preset']}", "--color-space=bt709",
        "--pixel-format=yuv420p", "--jpeg-quality=95", f"--audio-bitrate={exp['audio']}", f"--scale={scale}",
    ]
    if silent:
        cmd.append("--muted")
    run(cmd, cwd=REMOTION, env=env)


def build_one(proj, edit_all, fmt, a):
    edit = merged(edit_all, fmt)
    edit["segments"] = [merged(s, fmt) for s in edit_all["segments"]]
    W, H = FORMATS[fmt]
    scale = 2 if edit.get("resolution") == "4k" else 1
    work = proj / "build"
    work.mkdir(exist_ok=True)
    (ROOT / "output").mkdir(exist_ok=True)
    tag = fmt.replace(":", "x")
    quality = "draft" if a.draft else a.quality or edit.get("quality", "social")
    exp = EXPORT[quality]
    cta_sec = 0 if a.draft or not edit.get("cta") else float(edit["cta"]["durationSec"])
    silent = bool(edit.get("audio", {}).get("silent"))

    cut, timeline, content_len = build_cut(edit, W * scale, H * scale, work / f"cut_{tag}", cta_sec, quality)
    (work / f"timeline_{tag}.json").write_text(json.dumps(
        {"format": fmt, "contentSec": round(content_len, 3), "ctaSec": cta_sec, "cuts": timeline}, ensure_ascii=False, indent=1))
    mixed = build_mix(edit, cut, work / f"mixed_{tag}.mp4", timeline, content_len)
    if a.draft:
        out = ROOT / "output" / f"{proj.name}_{tag}_entwurf.mp4"
        shutil.copy2(mixed, out)
    else:
        words = get_words(proj, edit, cut, a.retranscribe)
        out = ROOT / "output" / f"{proj.name}_{tag}.mp4"
        render_remotion(proj, edit, fmt, W, H, scale, mixed, words, out, exp, silent, content_len)
    info = probe(out)
    print(f"\n✓ Fertig: {out.relative_to(ROOT)}  ({info['width']}x{info['height']}, {info['duration']:.1f}s)")
    if a.qc:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "qc.py"), str(out), "--format", fmt,
                        "--timeline", str(work / f"timeline_{tag}.json")] + (["--silent"] if silent else []))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--format", help="9:16 | 4:5 | 1:1 | 16:9 | all (= 9:16,16:9,1:1) | Liste mit Komma")
    ap.add_argument("--draft", action="store_true", help="nur Schnitt + Look + Ton, ohne Untertitel/Branding")
    ap.add_argument("--quality", choices=list(EXPORT), help="social (Standard) | master | draft")
    ap.add_argument("--retranscribe", action="store_true")
    ap.add_argument("--qc", action="store_true", help="nach dem Rendern Qualitätskontrolle ausführen")
    a = ap.parse_args()

    proj = (ROOT / a.project).resolve() if not Path(a.project).is_absolute() else Path(a.project)
    edit = json.loads((proj / "edit.json").read_text())
    fmts = a.format or edit.get("format", "9:16")
    fmts = ["9:16", "16:9", "1:1"] if fmts == "all" else [f.strip() for f in fmts.split(",")]
    for fmt in fmts:
        build_one(proj, copy.deepcopy(edit), fmt, a)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    main()
