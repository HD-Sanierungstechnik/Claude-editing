"""Sprache transkribieren (Deutsch) mit Wort-Zeitstempeln → words.json + .srt

Nutzung: python3 scripts/transcribe.py VIDEO OUT_DIR [--model small]
Braucht: pip install faster-whisper (Modell wird beim ersten Mal geladen).
"""
import argparse
import json
from pathlib import Path


def fmt(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02}:{int(m):02}:{s:06.3f}".replace(".", ",")


def transcribe(video, out_dir, model="small", lang="de"):
    from faster_whisper import WhisperModel

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segments, _ = m.transcribe(str(video), language=lang, word_timestamps=True, vad_filter=True)
    words, srt = [], []
    for i, seg in enumerate(segments, 1):
        srt.append(f"{i}\n{fmt(seg.start)} --> {fmt(seg.end)}\n{seg.text.strip()}\n")
        for w in seg.words or []:
            words.append({"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
    (out_dir / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1))
    (out_dir / "subtitles.srt").write_text("\n".join(srt))
    print(f"✓ {len(words)} Wörter → {out_dir}/words.json, subtitles.srt")
    return words


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out_dir")
    ap.add_argument("--model", default="small")
    ap.add_argument("--lang", default="de")
    a = ap.parse_args()
    transcribe(a.video, a.out_dir, a.model, a.lang)
