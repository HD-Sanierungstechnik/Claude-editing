import { db, parseJson } from "./db";
import { CATEGORIES } from "./categories";
import type { StoredQuote } from "./knowledge";

// Lesende Abfragen für die Oberfläche.

export interface TranscriptRow {
  id: number;
  title: string;
  source_type: string;
  file_name: string | null;
  youtube_url: string | null;
  youtube_id: string | null;
  channel: string | null;
  word_count: number;
  has_timestamps: number;
  status: string;
  progress: string | null;
  error: string | null;
  topic: string | null;
  summary: string | null;
  difficulty: string | null;
  primary_category: string | null;
  created_at: string;
  analyzed_at: string | null;
  item_count: number;
}

const T_COLS = `t.id, t.title, t.source_type, t.file_name, t.youtube_url, t.youtube_id, t.channel, t.word_count, t.has_timestamps,
  t.status, t.progress, t.error, t.topic, t.summary, t.difficulty, t.primary_category, t.created_at, t.analyzed_at,
  (SELECT COUNT(*) FROM evidence e WHERE e.transcript_id = t.id) AS item_count`;

/** Freitext in eine sichere FTS5-Abfrage umwandeln (Präfixsuche je Wort). */
export function ftsQuery(q: string, mode: "AND" | "OR" = "AND"): string | null {
  const words = q.toLowerCase().match(/[\p{L}\p{N}]+/gu)?.filter((w) => w.length > 1) ?? [];
  if (!words.length) return null;
  return words.slice(0, 12).map((w) => `"${w}"*`).join(` ${mode} `);
}

export function listTranscripts(opts: { q?: string; category?: string; status?: string } = {}): TranscriptRow[] {
  const where: string[] = [];
  const args: unknown[] = [];
  const fts = opts.q ? ftsQuery(opts.q) : null;
  if (fts) {
    where.push(`t.id IN (SELECT rowid FROM transcripts_fts WHERE transcripts_fts MATCH ?)`);
    args.push(fts);
  }
  if (opts.category) {
    where.push(`(t.primary_category = ? OR t.id IN (SELECT e.transcript_id FROM evidence e JOIN knowledge_items k ON k.id = e.item_id WHERE k.category = ?))`);
    args.push(opts.category, opts.category);
  }
  if (opts.status) { where.push(`t.status = ?`); args.push(opts.status); }
  return db()
    .prepare(`SELECT ${T_COLS} FROM transcripts t ${where.length ? "WHERE " + where.join(" AND ") : ""} ORDER BY t.created_at DESC, t.id DESC`)
    .all(...args) as TranscriptRow[];
}

export function transcriptStatuses(ids: number[]) {
  if (!ids.length) return [];
  return db()
    .prepare(`SELECT id, status, progress, error, title FROM transcripts WHERE id IN (${ids.map(() => "?").join(",")})`)
    .all(...ids) as { id: number; status: string; progress: string | null; error: string | null; title: string }[];
}

export interface EvidenceView {
  id: number;
  item_id: number;
  transcript_id: number;
  transcript_title: string;
  youtube_id: string | null;
  statement: string;
  steps: string[];
  tools: string[];
  difficulty: string;
  certainty: string;
  unclear_note: string | null;
  quotes: StoredQuote[];
}

function mapEvidence(r: Record<string, unknown>): EvidenceView {
  return {
    ...(r as unknown as EvidenceView),
    steps: parseJson<string[]>(r.steps as string, []),
    tools: parseJson<string[]>(r.tools as string, []),
    quotes: parseJson<StoredQuote[]>(r.quotes as string, []),
  };
}

const E_COLS = `e.id, e.item_id, e.transcript_id, t.title AS transcript_title, t.youtube_id, e.statement, e.steps, e.tools,
  e.difficulty, e.certainty, e.unclear_note, e.quotes`;

export function getTranscript(id: number) {
  const d = db();
  const t = d.prepare(`SELECT ${T_COLS}, t.content, t.raw_content, t.segments, t.techniques, t.software, t.unclear_points,
      t.analysis_model, t.original_path FROM transcripts t WHERE t.id = ?`).get(id) as
    | (TranscriptRow & { content: string; raw_content: string; segments: string; techniques: string; software: string;
        unclear_points: string; analysis_model: string | null; original_path: string | null })
    | undefined;
  if (!t) return null;
  const items = d.prepare(
    `SELECT k.id, k.title, k.kind, k.category, k.difficulty,
       (SELECT COUNT(*) FROM evidence x WHERE x.item_id = k.id) AS source_count, ${E_COLS}
     FROM evidence e JOIN knowledge_items k ON k.id = e.item_id JOIN transcripts t ON t.id = e.transcript_id
     WHERE e.transcript_id = ? ORDER BY k.category, k.title`,
  ).all(id) as Record<string, unknown>[];
  const relations = d.prepare(
    `SELECT r.from_item, r.to_item, r.type, r.note, k.title AS to_title FROM item_relations r
     JOIN knowledge_items k ON k.id = r.to_item WHERE r.transcript_id = ? AND r.type != 'related'`,
  ).all(id) as { from_item: number; to_item: number; type: string; note: string | null; to_title: string }[];
  const terms = d.prepare(
    `SELECT tm.name, tm.kind, ts.explanation FROM term_sources ts JOIN terms tm ON tm.id = ts.term_id WHERE ts.transcript_id = ? ORDER BY tm.name`,
  ).all(id) as { name: string; kind: string; explanation: string }[];
  const runs = d.prepare(
    `SELECT model, input_tokens, output_tokens, duration_ms, error, created_at FROM analysis_runs WHERE transcript_id = ? ORDER BY id DESC LIMIT 5`,
  ).all(id) as { model: string; input_tokens: number | null; output_tokens: number | null; duration_ms: number | null; error: string | null; created_at: string }[];
  return {
    ...t,
    techniques: parseJson<string[]>(t.techniques, []),
    software: parseJson<string[]>(t.software, []),
    unclear_points: parseJson<string[]>(t.unclear_points, []),
    items: items.map((r) => ({
      item: { id: r.item_id as number, title: r.title as string, kind: r.kind as string, category: r.category as string, source_count: r.source_count as number },
      evidence: mapEvidence(r),
    })),
    relations,
    terms,
    runs,
  };
}

export function dashboardStats() {
  const d = db();
  const one = (sql: string) => (d.prepare(sql).get() as { n: number }).n;
  const byCategory = d.prepare(
    `SELECT c.slug, c.name, COUNT(DISTINCT k.id) AS items, COUNT(DISTINCT e.transcript_id) AS sources
     FROM categories c LEFT JOIN knowledge_items k ON k.category = c.slug LEFT JOIN evidence e ON e.item_id = k.id
     GROUP BY c.slug ORDER BY c.sort`,
  ).all() as { slug: string; name: string; items: number; sources: number }[];
  return {
    transcripts: one(`SELECT COUNT(*) AS n FROM transcripts`),
    analyzed: one(`SELECT COUNT(*) AS n FROM transcripts WHERE status = 'done'`),
    pending: one(`SELECT COUNT(*) AS n FROM transcripts WHERE status IN ('queued','processing')`),
    errors: one(`SELECT COUNT(*) AS n FROM transcripts WHERE status = 'error'`),
    items: one(`SELECT COUNT(*) AS n FROM knowledge_items`),
    multiSource: one(`SELECT COUNT(*) AS n FROM (SELECT item_id FROM evidence GROUP BY item_id HAVING COUNT(*) > 1)`),
    contradictions: one(`SELECT COUNT(*) AS n FROM item_relations WHERE type = 'contradicts'`),
    terms: one(`SELECT COUNT(*) AS n FROM terms`),
    words: one(`SELECT COALESCE(SUM(word_count), 0) AS n FROM transcripts`),
    byCategory,
    recentItems: d.prepare(
      `SELECT k.id, k.title, k.category, k.kind, (SELECT COUNT(*) FROM evidence e WHERE e.item_id = k.id) AS sources
       FROM knowledge_items k ORDER BY k.updated_at DESC, k.id DESC LIMIT 8`,
    ).all() as { id: number; title: string; category: string; kind: string; sources: number }[],
  };
}

export interface ItemSummary {
  id: number;
  title: string;
  kind: string;
  category: string;
  summary: string;
  difficulty: string;
  sources: number;
  unclear: number;
  contradictions: number;
  variants: number;
}

const ITEM_COLS = `k.id, k.title, k.kind, k.category, k.summary, k.difficulty,
  (SELECT COUNT(*) FROM evidence e WHERE e.item_id = k.id) AS sources,
  (SELECT COUNT(*) FROM evidence e WHERE e.item_id = k.id AND e.certainty = 'unclear') AS unclear,
  (SELECT COUNT(*) FROM item_relations r WHERE (r.from_item = k.id OR r.to_item = k.id) AND r.type = 'contradicts') AS contradictions,
  (SELECT COUNT(*) FROM item_relations r WHERE (r.from_item = k.id OR r.to_item = k.id) AND r.type = 'variant') AS variants`;

export function listItems(opts: { category?: string; q?: string; kind?: string; difficulty?: string } = {}): ItemSummary[] {
  const where: string[] = [];
  const args: unknown[] = [];
  if (opts.category) { where.push(`k.category = ?`); args.push(opts.category); }
  if (opts.kind) { where.push(`k.kind = ?`); args.push(opts.kind); }
  if (opts.difficulty) { where.push(`k.difficulty = ?`); args.push(opts.difficulty); }
  const fts = opts.q ? ftsQuery(opts.q) : null;
  if (fts) { where.push(`k.id IN (SELECT rowid FROM items_fts WHERE items_fts MATCH ?)`); args.push(fts); }
  return db()
    .prepare(`SELECT ${ITEM_COLS} FROM knowledge_items k ${where.length ? "WHERE " + where.join(" AND ") : ""}
      ORDER BY sources DESC, k.updated_at DESC`)
    .all(...args) as ItemSummary[];
}

export function categoryOverview() {
  const stats = dashboardStats().byCategory;
  return CATEGORIES.map((c) => ({ ...c, ...(stats.find((s) => s.slug === c.slug) ?? { items: 0, sources: 0 }) }));
}

export function getSynthesis(category: string) {
  return db().prepare(`SELECT content, item_count, source_count, model, created_at FROM syntheses WHERE category = ?`).get(category) as
    | { content: string; item_count: number; source_count: number; model: string | null; created_at: string } | undefined;
}

export function getItem(id: number) {
  const d = db();
  const item = d.prepare(`SELECT ${ITEM_COLS}, k.created_at, k.updated_at FROM knowledge_items k WHERE k.id = ?`).get(id) as
    | (ItemSummary & { created_at: string; updated_at: string }) | undefined;
  if (!item) return null;
  const evidence = (d.prepare(
    `SELECT ${E_COLS} FROM evidence e JOIN transcripts t ON t.id = e.transcript_id WHERE e.item_id = ? ORDER BY e.created_at`,
  ).all(id) as Record<string, unknown>[]).map(mapEvidence);
  const relations = d.prepare(
    `SELECT r.type, r.note, k.id, k.title, k.category, t.title AS transcript_title,
       CASE WHEN r.from_item = ? THEN 'out' ELSE 'in' END AS direction
     FROM item_relations r JOIN knowledge_items k ON k.id = CASE WHEN r.from_item = ? THEN r.to_item ELSE r.from_item END
     LEFT JOIN transcripts t ON t.id = r.transcript_id
     WHERE r.from_item = ? OR r.to_item = ?`,
  ).all(id, id, id, id) as { type: string; note: string | null; id: number; title: string; category: string; transcript_title: string | null; direction: string }[];
  return { ...item, evidence, relations };
}

export function listTerms() {
  return db().prepare(
    `SELECT tm.id, tm.name, tm.kind, COUNT(ts.transcript_id) AS sources,
       (SELECT explanation FROM term_sources x WHERE x.term_id = tm.id LIMIT 1) AS explanation
     FROM terms tm JOIN term_sources ts ON ts.term_id = tm.id GROUP BY tm.id ORDER BY sources DESC, tm.name COLLATE NOCASE`,
  ).all() as { id: number; name: string; kind: string; sources: number; explanation: string }[];
}
