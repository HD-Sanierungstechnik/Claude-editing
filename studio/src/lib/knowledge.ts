import fs from "node:fs";
import path from "node:path";
import { db, parseJson, ORIGINALS_DIR } from "./db";
import type { Analysis } from "./ai";
import { locateQuote, makeQuoteIndex, secondsAt, type Segment } from "./transcript";

// Schreibt eine Analyse in die Wissensdatenbank:
// - gleiche Erkenntnis → neue Quelle am bestehenden Eintrag (keine Duplikate)
// - Variante / Widerspruch → eigener Eintrag + Verknüpfung (nie zusammengeführt)
// - jedes Zitat wird im Transkript gesucht und mit Position/Zeitmarke gespeichert

export interface StoredQuote {
  text: string;
  start: number | null;
  end: number | null;
  exact: boolean;
  verified: boolean;
  seconds: number | null;
}

export function clearTranscriptKnowledge(transcriptId: number) {
  const d = db();
  const affected = d.prepare(`SELECT item_id FROM evidence WHERE transcript_id = ?`).all(transcriptId) as { item_id: number }[];
  d.prepare(`DELETE FROM item_relations WHERE transcript_id = ?`).run(transcriptId);
  d.prepare(`DELETE FROM evidence WHERE transcript_id = ?`).run(transcriptId);
  d.prepare(`DELETE FROM term_sources WHERE transcript_id = ?`).run(transcriptId);
  const orphans = d.prepare(`SELECT id FROM knowledge_items WHERE id NOT IN (SELECT DISTINCT item_id FROM evidence)`).all() as { id: number }[];
  for (const o of orphans) d.prepare(`DELETE FROM items_fts WHERE rowid = ?`).run(o.id);
  d.prepare(`DELETE FROM knowledge_items WHERE id NOT IN (SELECT DISTINCT item_id FROM evidence)`).run();
  d.prepare(`DELETE FROM terms WHERE id NOT IN (SELECT DISTINCT term_id FROM term_sources)`).run();
  for (const a of affected) refreshItemIndex(a.item_id);
}

export function refreshItemIndex(itemId: number) {
  const d = db();
  const item = d.prepare(`SELECT title, summary FROM knowledge_items WHERE id = ?`).get(itemId) as
    | { title: string; summary: string } | undefined;
  d.prepare(`DELETE FROM items_fts WHERE rowid = ?`).run(itemId);
  if (!item) return;
  const ev = d.prepare(`SELECT statement, steps, tools, quotes FROM evidence WHERE item_id = ?`).all(itemId) as {
    statement: string; steps: string; tools: string; quotes: string;
  }[];
  const body = [
    item.summary,
    ...ev.flatMap((e) => [
      e.statement,
      ...parseJson<string[]>(e.steps, []),
      ...parseJson<string[]>(e.tools, []),
      ...parseJson<StoredQuote[]>(e.quotes, []).map((q) => q.text),
    ]),
  ].join("\n");
  d.prepare(`INSERT INTO items_fts (rowid, title, body) VALUES (?, ?, ?)`).run(itemId, item.title, body);
}

export function existingItemsForPrompt(limit = 600) {
  return db()
    .prepare(`SELECT id, category, title FROM knowledge_items ORDER BY updated_at DESC LIMIT ?`)
    .all(limit) as { id: number; category: string; title: string }[];
}

export function saveAnalysis(transcriptId: number, a: Analysis, model: string) {
  const d = db();
  const t = d.prepare(`SELECT content, segments FROM transcripts WHERE id = ?`).get(transcriptId) as {
    content: string; segments: string;
  };
  const segments = parseJson<Segment[]>(t.segments, []);
  const qIndex = makeQuoteIndex(t.content);

  const resolveQuotes = (quotes: string[]): StoredQuote[] =>
    quotes.filter((q) => q.trim()).slice(0, 4).map((q) => {
      const m = locateQuote(t.content, q, qIndex);
      return m
        ? { text: t.content.slice(m.start, m.end), start: m.start, end: m.end, exact: m.exact, verified: true, seconds: secondsAt(segments, m.start) }
        : { text: q, start: null, end: null, exact: false, verified: false, seconds: null };
    });

  const itemExists = d.prepare(`SELECT id, category FROM knowledge_items WHERE id = ?`);
  const findByTitle = d.prepare(`SELECT id FROM knowledge_items WHERE category = ? AND lower(title) = lower(?)`);
  const insItem = d.prepare(
    `INSERT INTO knowledge_items (category, kind, title, summary, difficulty) VALUES (?, ?, ?, ?, ?)`,
  );
  const touchItem = d.prepare(`UPDATE knowledge_items SET updated_at = datetime('now') WHERE id = ?`);
  const hasEvidence = d.prepare(`SELECT id FROM evidence WHERE item_id = ? AND transcript_id = ?`);
  const insEvidence = d.prepare(
    `INSERT INTO evidence (item_id, transcript_id, statement, steps, tools, difficulty, certainty, unclear_note, quotes)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`,
  );
  const insRelation = d.prepare(
    `INSERT OR IGNORE INTO item_relations (from_item, to_item, type, note, transcript_id) VALUES (?, ?, ?, ?, ?)`,
  );

  const touched = new Set<number>();
  d.transaction(() => {
    clearTranscriptKnowledge(transcriptId);

    for (const it of a.items) {
      const quotes = resolveQuotes(it.quotes);
      const target = it.existing_item_id != null
        ? (itemExists.get(it.existing_item_id) as { id: number; category: string } | undefined)
        : undefined;

      let itemId: number | null = null;
      if (it.relation_to_existing === "same" && target) itemId = target.id;
      if (itemId == null) {
        const byTitle = findByTitle.get(it.category, it.title) as { id: number } | undefined;
        if (byTitle && it.relation_to_existing !== "contradicts" && it.relation_to_existing !== "variant") itemId = byTitle.id;
      }
      if (itemId == null) {
        itemId = Number(insItem.run(it.category, it.kind, it.title, it.summary, it.difficulty).lastInsertRowid);
      }
      if (itemId != null && hasEvidence.get(itemId, transcriptId)) {
        // Dieselbe Quelle nennt dieselbe Erkenntnis doppelt – Zitate nicht verlieren, aber kein Duplikat
        const ev = d.prepare(`SELECT id, quotes FROM evidence WHERE item_id = ? AND transcript_id = ?`).get(itemId, transcriptId) as { id: number; quotes: string };
        const merged = [...parseJson<StoredQuote[]>(ev.quotes, []), ...quotes].slice(0, 5);
        d.prepare(`UPDATE evidence SET quotes = ? WHERE id = ?`).run(JSON.stringify(merged), ev.id);
      } else {
        insEvidence.run(
          itemId, transcriptId, it.summary, JSON.stringify(it.steps), JSON.stringify(it.tools), it.difficulty,
          it.certainty, it.unclear_note || null, JSON.stringify(quotes),
        );
      }
      touchItem.run(itemId);
      touched.add(itemId);

      if (target && target.id !== itemId && (it.relation_to_existing === "variant" || it.relation_to_existing === "contradicts")) {
        insRelation.run(itemId, target.id, it.relation_to_existing, it.relation_note || null, transcriptId);
      }
      for (const rid of it.related_item_ids) {
        if (rid !== itemId && itemExists.get(rid)) insRelation.run(itemId, rid, "related", null, transcriptId);
      }
    }

    // Fachbegriffe
    const upTerm = d.prepare(`INSERT INTO terms (name, kind) VALUES (?, ?) ON CONFLICT(name) DO UPDATE SET kind = kind RETURNING id`);
    const insTermSrc = d.prepare(
      `INSERT OR REPLACE INTO term_sources (term_id, transcript_id, explanation, quote) VALUES (?, ?, ?, ?)`,
    );
    for (const term of a.terms) {
      if (!term.term.trim()) continue;
      const row = upTerm.get(term.term.trim(), term.kind) as { id: number };
      insTermSrc.run(row.id, transcriptId, term.explanation, term.quote || null);
    }

    d.prepare(
      `UPDATE transcripts SET title = CASE WHEN title_locked = 1 THEN title ELSE ? END,
         topic = ?, summary = ?, techniques = ?, software = ?, unclear_points = ?, difficulty = ?, primary_category = ?,
         analysis_model = ?, status = 'done', progress = NULL, error = NULL, analyzed_at = datetime('now')
       WHERE id = ?`,
    ).run(
      a.title.slice(0, 200), a.topic, a.summary, JSON.stringify(a.techniques), JSON.stringify(a.software),
      JSON.stringify(a.unclear_points), a.overall_difficulty, a.primary_category, model, transcriptId,
    );
    const tr = d.prepare(`SELECT title, topic, summary, content FROM transcripts WHERE id = ?`).get(transcriptId) as {
      title: string; topic: string; summary: string; content: string;
    };
    d.prepare(`DELETE FROM transcripts_fts WHERE rowid = ?`).run(transcriptId);
    d.prepare(`INSERT INTO transcripts_fts (rowid, title, topic, summary, content) VALUES (?, ?, ?, ?, ?)`).run(
      transcriptId, tr.title, tr.topic ?? "", tr.summary ?? "", tr.content,
    );
    for (const id of touched) refreshItemIndex(id);
  })();
  return { items: touched.size };
}

export function deleteTranscript(id: number) {
  const d = db();
  const row = d.prepare(`SELECT original_path FROM transcripts WHERE id = ?`).get(id) as { original_path: string | null } | undefined;
  if (row?.original_path) fs.rmSync(path.join(ORIGINALS_DIR, path.basename(row.original_path)), { force: true });
  d.transaction(() => {
    clearTranscriptKnowledge(id);
    d.prepare(`DELETE FROM transcripts_fts WHERE rowid = ?`).run(id);
    d.prepare(`DELETE FROM transcripts WHERE id = ?`).run(id);
  })();
}
