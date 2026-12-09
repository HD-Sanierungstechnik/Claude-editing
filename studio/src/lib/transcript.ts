// Reine Text-Funktionen ohne Abhängigkeiten (direkt testbar mit node --test).
// - normalizeTranscript: YouTube-/SRT-/VTT-Transkripte bereinigen, Zeitmarken als Segmente merken
// - contentHash: Duplikaterkennung unabhängig von Leerzeichen/Groß-Klein
// - locateQuote: Originalzitat im Transkript wiederfinden (Quellen-Nachweis)

import { createHash } from "node:crypto";

export interface Segment {
  start: number; // Zeichenindex im bereinigten Text
  end: number;
  seconds: number | null;
}

export interface NormalizedTranscript {
  text: string;
  segments: Segment[];
  hasTimestamps: boolean;
  wordCount: number;
}

const TS = String.raw`((?:\d{1,2}:)?\d{1,2}:\d{2})(?:[.,]\d{1,3})?`;
const TS_ONLY = new RegExp(String.raw`^\s*[\[(]?${TS}[\])]?\s*$`);
const TS_PREFIX = new RegExp(String.raw`^\s*[\[(]?${TS}[\])]?\s*[-–—:|]?\s+(.+)$`);
const CUE = new RegExp(String.raw`^\s*${TS}\s*-->\s*${TS}`);
const NOISE = /\[(?:musik|music|applaus|applause|gelächter|laughter|♪+)\]/gi;

export function parseTimestamp(ts: string): number {
  const parts = ts.split(":").map((p) => parseInt(p, 10));
  return parts.reduce((acc, n) => acc * 60 + n, 0);
}

function cleanLine(line: string): string {
  return line.replace(NOISE, " ").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
}

export function normalizeTranscript(raw: string): NormalizedTranscript {
  const input = raw.replace(/^﻿/, "").replace(/\r\n?/g, "\n");
  const lines = input.split("\n");

  // Zeitmarken erkennen: nur sinnvoll, wenn sie regelmäßig vorkommen
  let tsCount = 0;
  for (const l of lines) if (TS_ONLY.test(l) || TS_PREFIX.test(l) || CUE.test(l)) tsCount++;
  const nonEmpty = lines.filter((l) => l.trim()).length || 1;
  const timed = tsCount >= 3 && tsCount / nonEmpty > 0.15;

  if (!timed) {
    // Freitext: Absätze erhalten, Zeilen innerhalb eines Absatzes zusammenführen
    const paragraphs = input
      .split(/\n\s*\n/)
      .map((p) => p.split("\n").map(cleanLine).filter(Boolean).join(" "))
      .filter((p) => p && !/^WEBVTT/i.test(p));
    const text = paragraphs.join("\n\n");
    return { text, segments: [], hasTimestamps: false, wordCount: countWords(text) };
  }

  // Zeitcodiertes Transkript → (Sekunden, Text)-Paare
  const pieces: { seconds: number | null; text: string }[] = [];
  let current: number | null = null;
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (!line.trim() || /^WEBVTT/i.test(line) || /^(NOTE|STYLE)\b/.test(line)) continue;
    const cue = line.match(CUE);
    if (cue) { current = parseTimestamp(cue[1]); continue; }
    if (/^\s*\d+\s*$/.test(line) && i + 1 < lines.length && CUE.test(lines[i + 1])) continue; // SRT-Index
    const only = line.match(TS_ONLY);
    if (only) { current = parseTimestamp(only[1]); continue; }
    const pre = line.match(TS_PREFIX);
    if (pre) {
      const t = cleanLine(pre[2]);
      if (t) pieces.push({ seconds: parseTimestamp(pre[1]), text: t });
      current = parseTimestamp(pre[1]);
      continue;
    }
    const t = cleanLine(line);
    if (!t) continue;
    // YouTube kopiert oft "2 Minuten, 5 Sekunden" als Zusatzzeile – ignorieren
    if (/^\d+\s+(sekunden?|minuten?|stunden?|seconds?|minutes?|hours?)(,\s*\d+\s+\w+)*$/i.test(t)) continue;
    const last = pieces[pieces.length - 1];
    if (last && last.seconds === current) last.text += " " + t;
    else pieces.push({ seconds: current, text: t });
  }

  // Zu lesbaren Absätzen zusammensetzen, Segmentgrenzen merken
  let text = "";
  let paraLen = 0;
  const segments: Segment[] = [];
  for (const p of pieces) {
    if (text) {
      const endsSentence = /[.!?…]["»“)]?$/.test(text);
      if (endsSentence && paraLen > 500) { text += "\n\n"; paraLen = 0; }
      else text += " ";
    }
    const start = text.length;
    text += p.text;
    paraLen += p.text.length;
    segments.push({ start, end: text.length, seconds: p.seconds });
  }
  return { text, segments, hasTimestamps: true, wordCount: countWords(text) };
}

export function countWords(text: string): number {
  const m = text.match(/\S+/g);
  return m ? m.length : 0;
}

export function contentHash(text: string): string {
  const norm = text.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();
  return createHash("sha256").update(norm).digest("hex");
}

/** Sekundenwert für eine Textstelle (für YouTube-Deeplinks). */
export function secondsAt(segments: Segment[], charIndex: number): number | null {
  let lo = 0, hi = segments.length - 1, found: Segment | null = null;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    if (segments[mid].start <= charIndex) { found = segments[mid]; lo = mid + 1; } else hi = mid - 1;
  }
  return found?.seconds ?? null;
}

// ---------- Zitat-Suche ----------

interface NormIndex { norm: string; map: number[] }

function buildNorm(s: string): NormIndex {
  let norm = "";
  const map: number[] = [];
  for (let i = 0; i < s.length; i++) {
    const ch = s[i].toLowerCase();
    if (/[\p{L}\p{N}]/u.test(ch)) { norm += ch; map.push(i); }
    else if (norm.length && norm[norm.length - 1] !== " ") { norm += " "; map.push(i); }
  }
  return { norm, map };
}

export interface QuoteMatch { start: number; end: number; exact: boolean }

/**
 * Sucht ein (vom Modell geliefertes) Zitat im Transkript. Robust gegen
 * abweichende Satzzeichen, Groß-/Kleinschreibung und Zeilenumbrüche.
 * Findet es nur Anfang und Ende, gilt die Stelle als „ungefähr“ (exact=false).
 */
export function locateQuote(text: string, quote: string, index?: NormIndex): QuoteMatch | null {
  const idx = index ?? buildNorm(text);
  const q = buildNorm(quote).norm.trim();
  if (q.length < 8) return null;
  const toOrig = (ns: number, ne: number) => ({ start: idx.map[ns], end: idx.map[Math.min(ne, idx.map.length) - 1] + 1 });

  const pos = idx.norm.indexOf(q);
  if (pos >= 0) return { ...toOrig(pos, pos + q.length), exact: true };

  // Anker: erste und letzte 6 Wörter
  const words = q.split(" ");
  if (words.length < 10) return null;
  const head = words.slice(0, 6).join(" ");
  const tail = words.slice(-6).join(" ");
  const hs = idx.norm.indexOf(head);
  if (hs < 0) return null;
  const ts = idx.norm.indexOf(tail, hs + head.length);
  if (ts < 0 || ts - hs > q.length * 2) return null;
  return { ...toOrig(hs, ts + tail.length), exact: false };
}

export function makeQuoteIndex(text: string): NormIndex {
  return buildNorm(text);
}

/** Teilt sehr lange Transkripte an Absatzgrenzen in Stücke. */
export function chunkText(text: string, maxChars: number): { start: number; text: string }[] {
  if (text.length <= maxChars) return [{ start: 0, text }];
  const chunks: { start: number; text: string }[] = [];
  let start = 0;
  while (start < text.length) {
    let end = Math.min(start + maxChars, text.length);
    if (end < text.length) {
      const para = text.lastIndexOf("\n\n", end);
      const sent = text.lastIndexOf(". ", end);
      const cut = para > start + maxChars * 0.6 ? para : sent > start + maxChars * 0.6 ? sent + 1 : end;
      end = cut;
    }
    chunks.push({ start, text: text.slice(start, end) });
    start = end;
  }
  return chunks;
}

export function youtubeId(url: string | null | undefined): string | null {
  if (!url) return null;
  const m = url.match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?(?:.*&)?v=|shorts\/|embed\/|live\/))([A-Za-z0-9_-]{11})/);
  return m ? m[1] : null;
}

export { formatSeconds } from "./format.ts";
