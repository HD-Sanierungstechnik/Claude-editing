import { db } from "./db";
import { analyzeChunk, mergeAnalyses, type Analysis } from "./ai";
import { existingItemsForPrompt, saveAnalysis } from "./knowledge";
import { getSettings } from "./settings";
import { chunkText } from "./transcript";

// Hintergrund-Verarbeitung im Server-Prozess. Der Status steht in der Datenbank,
// daher gehen Aufträge bei einem Neustart nicht verloren (db.ts reiht sie neu ein).

const CHUNK_CHARS = 250_000; // ~ 4 h Video pro Anfrage

const g = globalThis as unknown as { __studioWorker?: boolean };

export function kickWorker() {
  if (g.__studioWorker) return;
  if (!getSettings().apiKey && !process.env.STUDIO_FAKE_AI) return; // wartet auf API-Schlüssel
  g.__studioWorker = true;
  void loop().finally(() => { g.__studioWorker = false; });
}

function claimNext(): { id: number } | undefined {
  return db()
    .prepare(
      `UPDATE transcripts SET status = 'processing', progress = 'Wird vorbereitet', error = NULL
       WHERE id = (SELECT id FROM transcripts WHERE status = 'queued' ORDER BY created_at, id LIMIT 1)
       RETURNING id`,
    )
    .get() as { id: number } | undefined;
}

function setProgress(id: number, progress: string) {
  db().prepare(`UPDATE transcripts SET progress = ? WHERE id = ?`).run(progress, id);
}

async function loop() {
  for (;;) {
    const job = claimNext();
    if (!job) return;
    await processTranscript(job.id);
  }
}

export async function processTranscript(id: number) {
  const d = db();
  const t = d.prepare(`SELECT title, content FROM transcripts WHERE id = ?`).get(id) as { title: string; content: string } | undefined;
  if (!t) return;
  const settings = getSettings();
  const started = Date.now();
  try {
    const chunks = chunkText(t.content, CHUNK_CHARS);
    const existing = existingItemsForPrompt();
    const parts: Analysis[] = [];
    let model = settings.analysisModel;
    for (let i = 0; i < chunks.length; i++) {
      setProgress(id, chunks.length > 1 ? `Claude analysiert Teil ${i + 1} von ${chunks.length}` : "Claude analysiert das Transkript");
      const out = process.env.STUDIO_FAKE_AI
        ? (await import("./fake-ai")).fakeAnalyze(t.title, chunks[i].text, existing)
        : await analyzeChunk({ settings, title: t.title, text: chunks[i].text, part: { index: i + 1, total: chunks.length }, existing });
      model = out.model;
      parts.push(out.analysis);
      d.prepare(
        `INSERT INTO analysis_runs (transcript_id, model, raw_json, input_tokens, output_tokens, duration_ms) VALUES (?, ?, ?, ?, ?, ?)`,
      ).run(id, out.model, out.raw, out.inputTokens, out.outputTokens, Date.now() - started);
    }
    setProgress(id, "Gleicht mit der Wissensdatenbank ab");
    saveAnalysis(id, mergeAnalyses(parts), model);
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    d.prepare(`UPDATE transcripts SET status = 'error', progress = NULL, error = ? WHERE id = ?`).run(friendlyError(msg), id);
    d.prepare(`INSERT INTO analysis_runs (transcript_id, model, error, duration_ms) VALUES (?, ?, ?, ?)`).run(
      id, settings.analysisModel, msg, Date.now() - started,
    );
  }
}

function friendlyError(msg: string): string {
  if (/401|authentication|invalid x-api-key/i.test(msg)) return "API-Schlüssel ungültig. Bitte in den Einstellungen prüfen.";
  if (/credit balance|billing/i.test(msg)) return "Kein Guthaben im Claude-Konto (console.anthropic.com → Billing).";
  if (/429|rate.?limit/i.test(msg)) return "Zu viele Anfragen gleichzeitig. Bitte gleich erneut analysieren.";
  if (/ENOTFOUND|ECONNREFUSED|fetch failed|Connection error/i.test(msg)) return "Keine Verbindung zur Claude API.";
  return msg.slice(0, 400);
}

export function requeue(id: number) {
  db().prepare(`UPDATE transcripts SET status = 'queued', error = NULL, progress = NULL WHERE id = ? AND status != 'processing'`).run(id);
  kickWorker();
}
