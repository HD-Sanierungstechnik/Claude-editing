import fs from "node:fs";
import path from "node:path";
import { db, ORIGINALS_DIR } from "./db";
import { contentHash, normalizeTranscript, youtubeId } from "./transcript";

// Upload-Verarbeitung: Datei prüfen → Text extrahieren → bereinigen →
// Duplikat prüfen → speichern → in die Analyse-Warteschlange stellen.

export const MAX_FILE_BYTES = 50 * 1024 * 1024; // 50 MB pro Datei
export const MAX_TEXT_CHARS = 3_000_000; // ~ 50 Stunden Video

export type SourceType = "paste" | "txt" | "md" | "pdf" | "docx" | "srt" | "vtt";

const EXT_MAP: Record<string, SourceType> = {
  ".txt": "txt", ".text": "txt", ".md": "md", ".markdown": "md",
  ".pdf": "pdf", ".docx": "docx", ".srt": "srt", ".vtt": "vtt",
};

export class IngestError extends Error {}

export function sourceTypeFor(fileName: string): SourceType {
  const t = EXT_MAP[path.extname(fileName).toLowerCase()];
  if (!t) throw new IngestError(`Dateityp nicht unterstützt: ${fileName}. Erlaubt: TXT, MD, PDF, DOCX, SRT, VTT.`);
  return t;
}

function decodeText(buf: Buffer): string {
  // UTF-8 bevorzugen; bei kaputten Zeichen auf Windows-1252 zurückfallen
  const utf8 = buf.toString("utf8");
  if (!utf8.includes("�")) return utf8;
  return new TextDecoder("windows-1252").decode(buf);
}

function stripMarkdown(md: string): string {
  return md
    .replace(/^---\n[\s\S]*?\n---\n/, "") // Front-Matter
    .replace(/```[\s\S]*?```/g, (m) => m.replace(/```\w*/g, ""))
    .replace(/!\[[^\]]*\]\([^)]*\)/g, "")
    .replace(/\[([^\]]+)\]\([^)]*\)/g, "$1")
    .replace(/^#{1,6}\s+/gm, "")
    .replace(/^\s*[-*+]\s+/gm, "")
    .replace(/(\*\*|__|\*|_|`)/g, "");
}

export async function extractText(buf: Buffer, type: SourceType): Promise<string> {
  if (type === "pdf") {
    if (buf.subarray(0, 5).toString("latin1") !== "%PDF-") throw new IngestError("Die Datei ist kein gültiges PDF.");
    const { extractText: pdfText, getDocumentProxy } = await import("unpdf");
    const pdf = await getDocumentProxy(new Uint8Array(buf));
    const { text } = await pdfText(pdf, { mergePages: false });
    return (text as string[]).join("\n\n");
  }
  if (type === "docx") {
    if (buf[0] !== 0x50 || buf[1] !== 0x4b) throw new IngestError("Die Datei ist kein gültiges Word-Dokument (DOCX).");
    const mammoth = await import("mammoth");
    const res = await mammoth.extractRawText({ buffer: buf });
    return res.value;
  }
  if (buf.includes(0)) throw new IngestError("Die Datei enthält Binärdaten und ist keine Textdatei.");
  const text = decodeText(buf);
  return type === "md" ? stripMarkdown(text) : text;
}

export interface NewTranscript {
  raw: string;
  sourceType: SourceType;
  title?: string | null;
  fileName?: string | null;
  youtubeUrl?: string | null;
  originalFile?: Buffer | null;
}

export type IngestResult =
  | { status: "created"; id: number; title: string }
  | { status: "duplicate"; id: number; title: string };

function guessTitle(text: string, fileName?: string | null): string {
  if (fileName) return path.basename(fileName, path.extname(fileName)).replace(/[_-]+/g, " ").trim();
  const first = text.split(/(?<=[.!?])\s/)[0] ?? text;
  return first.length > 70 ? first.slice(0, 67).trimEnd() + "…" : first;
}

async function youtubeTitle(url: string): Promise<{ title: string; channel: string } | null> {
  try {
    const res = await fetch(`https://www.youtube.com/oembed?format=json&url=${encodeURIComponent(url)}`, {
      signal: AbortSignal.timeout(4000),
    });
    if (!res.ok) return null;
    const j = (await res.json()) as { title?: string; author_name?: string };
    return j.title ? { title: j.title, channel: j.author_name ?? "" } : null;
  } catch {
    return null;
  }
}

export async function ingestTranscript(input: NewTranscript): Promise<IngestResult> {
  const raw = input.raw.slice(0, MAX_TEXT_CHARS + 1);
  if (raw.length > MAX_TEXT_CHARS) throw new IngestError("Das Transkript ist zu lang (über 3 Mio. Zeichen).");
  const norm = normalizeTranscript(raw);
  if (norm.wordCount < 30) throw new IngestError("Zu wenig Text gefunden (unter 30 Wörter). Ist das wirklich ein Transkript?");

  const hash = contentHash(norm.text);
  const existing = db().prepare(`SELECT id, title FROM transcripts WHERE content_hash = ?`).get(hash) as
    | { id: number; title: string } | undefined;
  if (existing) return { status: "duplicate", ...existing };

  let ytUrl = input.youtubeUrl?.trim() || null;
  if (ytUrl && !/^https?:\/\//i.test(ytUrl)) ytUrl = "https://" + ytUrl;
  const ytId = youtubeId(ytUrl);
  if (ytUrl && !ytId) throw new IngestError("Der YouTube-Link ist ungültig.");
  const meta = ytUrl && !input.title ? await youtubeTitle(ytUrl) : null;

  const title = (input.title?.trim() || meta?.title || guessTitle(norm.text, input.fileName)).slice(0, 200);

  let originalPath: string | null = null;
  if (input.originalFile && input.fileName) {
    const ext = path.extname(input.fileName).toLowerCase();
    originalPath = `${hash.slice(0, 16)}${ext}`;
    fs.writeFileSync(path.join(/* turbopackIgnore: true */ ORIGINALS_DIR, originalPath), input.originalFile);
  }

  const d = db();
  const id = d.transaction(() => {
    const r = d.prepare(
      `INSERT INTO transcripts (title, title_locked, source_type, file_name, original_path, youtube_url, youtube_id, channel,
         raw_content, content, content_hash, segments, has_timestamps, word_count, status)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'queued')`,
    ).run(
      title, input.title?.trim() || meta?.title ? 1 : 0, input.sourceType, input.fileName ?? null, originalPath, ytUrl, ytId, meta?.channel ?? null,
      raw, norm.text, hash, JSON.stringify(norm.segments), norm.hasTimestamps ? 1 : 0, norm.wordCount,
    );
    const newId = Number(r.lastInsertRowid);
    d.prepare(`INSERT INTO transcripts_fts (rowid, title, topic, summary, content) VALUES (?, ?, '', '', ?)`).run(newId, title, norm.text);
    return newId;
  })();
  return { status: "created", id, title };
}
