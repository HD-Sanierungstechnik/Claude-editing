import type Anthropic from "@anthropic-ai/sdk";
import { db, parseJson } from "./db";
import { CATEGORIES, categoryName } from "./categories";
import { claude, fallbackParams } from "./ai";
import { ftsQuery } from "./queries";
import type { StoredQuote } from "./knowledge";
import { formatSeconds } from "./format";
import type { Settings } from "./settings";

// Wissensassistent & konsolidierte Wissensseiten: beide antworten nur aus der
// eigenen Datenbank und zitieren Quellen als [n] → Transkript + Textstelle.

export interface Source {
  n: number;
  evidence_id: number;
  item_id: number;
  item_title: string;
  category: string;
  transcript_id: number;
  transcript_title: string;
  youtube_id: string | null;
  seconds: number | null;
  quote: string | null;
}

interface EvRow {
  id: number; item_id: number; title: string; category: string; kind: string; transcript_id: number;
  transcript_title: string; youtube_id: string | null; statement: string; steps: string; tools: string;
  certainty: string; unclear_note: string | null; quotes: string; created_at: string;
}

const EV_SQL = `SELECT e.id, e.item_id, k.title, k.category, k.kind, e.transcript_id, t.title AS transcript_title, t.youtube_id,
  e.statement, e.steps, e.tools, e.certainty, e.unclear_note, e.quotes, t.created_at
  FROM evidence e JOIN knowledge_items k ON k.id = e.item_id JOIN transcripts t ON t.id = e.transcript_id`;

function buildContext(rows: EvRow[]): { context: string; sources: Source[] } {
  const sources: Source[] = [];
  const blocks: string[] = [];
  const relStmt = db().prepare(
    `SELECT r.type, r.note, k.title FROM item_relations r JOIN knowledge_items k ON k.id = r.to_item WHERE r.from_item = ? AND r.type != 'related'`,
  );
  rows.forEach((r, i) => {
    const quotes = parseJson<StoredQuote[]>(r.quotes, []).filter((q) => q.verified);
    const q = quotes[0];
    sources.push({
      n: i + 1, evidence_id: r.id, item_id: r.item_id, item_title: r.title, category: r.category,
      transcript_id: r.transcript_id, transcript_title: r.transcript_title, youtube_id: r.youtube_id,
      seconds: q?.seconds ?? null, quote: q?.text ?? null,
    });
    const steps = parseJson<string[]>(r.steps, []);
    const rels = relStmt.all(r.item_id) as { type: string; note: string | null; title: string }[];
    blocks.push(
      [
        `[${i + 1}] ${r.title} · ${categoryName(r.category)} · Quelle: „${r.transcript_title}“ (importiert ${r.created_at.slice(0, 10)})`,
        `Aussage: ${r.statement}`,
        steps.length ? `Schritte: ${steps.map((s, j) => `${j + 1}. ${s}`).join(" ")}` : "",
        r.certainty === "unclear" ? `UNKLAR: ${r.unclear_note ?? "Aussage im Transkript nicht eindeutig"}` : "",
        ...rels.map((x) => `${x.type === "contradicts" ? "WIDERSPRICHT" : "VARIANTE VON"} „${x.title}“${x.note ? `: ${x.note}` : ""}`),
        ...quotes.slice(0, 2).map((qq) => `Zitat${qq.seconds != null ? ` (${formatSeconds(qq.seconds)})` : ""}: "${qq.text}"`),
      ].filter(Boolean).join("\n"),
    );
  });
  return { context: blocks.join("\n\n"), sources };
}

function recentTranscripts(limit = 12): string {
  const rows = db().prepare(
    `SELECT id, title, topic, summary, created_at, status FROM transcripts ORDER BY created_at DESC, id DESC LIMIT ?`,
  ).all(limit) as { id: number; title: string; topic: string | null; summary: string | null; created_at: string; status: string }[];
  if (!rows.length) return "(keine Transkripte importiert)";
  return rows.map((r, i) => `${i + 1}. „${r.title}“ – importiert ${r.created_at.slice(0, 16)}${r.topic ? ` – Thema: ${r.topic}` : ""}${r.status !== "done" ? " (noch nicht analysiert)" : ""}${r.summary ? `\n   ${r.summary}` : ""}`).join("\n");
}

export function retrieveForQuestion(question: string, limit = 40): { context: string; sources: Source[] } {
  const d = db();
  const total = (d.prepare(`SELECT COUNT(*) AS n FROM evidence`).get() as { n: number }).n;
  let rows: EvRow[];
  if (total <= limit) {
    rows = d.prepare(`${EV_SQL} ORDER BY k.category, k.title`).all() as EvRow[];
  } else {
    const ids = new Set<number>();
    const fts = ftsQuery(question, "OR");
    if (fts) {
      for (const r of d.prepare(`SELECT rowid FROM items_fts WHERE items_fts MATCH ? ORDER BY bm25(items_fts, 5.0, 1.0) LIMIT 25`).all(fts) as { rowid: number }[]) ids.add(r.rowid);
    }
    const ql = question.toLowerCase();
    const cats = CATEGORIES.filter((c) => ql.includes(c.name.toLowerCase()) || ql.includes(c.slug.replace("-", " ")) || c.name.toLowerCase().split(/[ &]+/).some((w) => w.length > 4 && ql.includes(w)));
    for (const c of cats) for (const r of d.prepare(`SELECT id FROM knowledge_items WHERE category = ? LIMIT 20`).all(c.slug) as { id: number }[]) ids.add(r.id);
    // Fragen wie „meine letzten drei Transkripte“
    const recent = ql.match(/letzten?\s+(\d+|zwei|drei|vier|fünf)\s+(transkript|video|tutorial)/);
    if (recent) {
      const n = ({ zwei: 2, drei: 3, vier: 4, "fünf": 5 } as Record<string, number>)[recent[1]] ?? parseInt(recent[1], 10);
      const ts = d.prepare(`SELECT id FROM transcripts WHERE status = 'done' ORDER BY created_at DESC, id DESC LIMIT ?`).all(n) as { id: number }[];
      for (const t of ts) for (const r of d.prepare(`SELECT item_id FROM evidence WHERE transcript_id = ?`).all(t.id) as { item_id: number }[]) ids.add(r.item_id);
    }
    const list = [...ids].slice(0, 60);
    rows = list.length
      ? (d.prepare(`${EV_SQL} WHERE e.item_id IN (${list.map(() => "?").join(",")}) ORDER BY k.category, k.title`).all(...list) as EvRow[])
      : [];
    rows = rows.slice(0, 80);
  }
  return buildContext(rows);
}

const ASSISTANT_SYSTEM = `Du bist der persönliche Wissensassistent eines Video-Editors. Du antwortest ausschließlich auf Basis seiner eigenen Wissensdatenbank, die aus analysierten Lernvideo-Transkripten besteht.

Regeln:
- Nutze nur die Einträge in <wissensdatenbank> und die Liste <transkripte>. Kein Allgemeinwissen aus deinem Training ergänzen.
- Belege jede inhaltliche Aussage mit der Quellennummer in eckigen Klammern, z. B. [3] oder [2][5].
- Steht etwas nicht in der Datenbank, sag das offen und konkret („Dazu habe ich in deinen Transkripten nichts gefunden.“). Du darfst dann vorschlagen, welches Thema er als Nächstes importieren könnte – ohne die Antwort selbst zu erfinden.
- Als UNKLAR markierte Aussagen auch als unsicher kennzeichnen.
- Unterschiedliche oder widersprüchliche Empfehlungen nebeneinanderstellen und die jeweilige Quelle nennen, nie zu einer Empfehlung verschmelzen.
- Antworte auf Deutsch, klar strukturiert (kurze Absätze, Listen, bei Vergleichen gern eine Tabelle). Keine Einleitungsfloskeln.`;

export async function streamAnswer(params: {
  settings: Settings;
  question: string;
  history: { role: "user" | "assistant"; content: string }[];
}) {
  const { settings, question, history } = params;
  const { context, sources } = retrieveForQuestion(question + " " + history.filter((h) => h.role === "user").slice(-2).map((h) => h.content).join(" "));
  const client = claude(settings);
  const model = settings.assistantModel;
  const messages: Anthropic.Beta.BetaMessageParam[] = [
    ...history.slice(-8).map((h) => ({ role: h.role, content: h.content })),
    {
      role: "user",
      content: `<transkripte>\n${recentTranscripts()}\n</transkripte>\n\n<wissensdatenbank>\n${context || "(leer – noch kein Wissen gespeichert)"}\n</wissensdatenbank>\n\nFrage: ${question}`,
    },
  ];
  const stream = client.beta.messages.stream({
    model,
    max_tokens: 16000,
    system: ASSISTANT_SYSTEM,
    output_config: { effort: "medium" },
    messages,
    ...fallbackParams(model),
  });
  return { stream, sources };
}

const SYNTH_SYSTEM = `Du erstellst eine konsolidierte Wissensseite zu einer Kategorie des Videoschnitt-Wissensarchivs. Grundlage sind ausschließlich die übergebenen Einträge aus mehreren Lernvideos.

Aufbau (Markdown, Überschriften mit ##):
## Überblick – 2–4 Sätze, worum es in dieser Kategorie in den Quellen geht.
## Gemeinsame Techniken – Techniken, die in mehreren Quellen vorkommen, mit Kernschritten.
## Unterschiedliche Vorgehensweisen – wo Quellen dieselbe Sache anders lösen; als Tabelle (Ansatz | Vorgehen | Quelle) wenn sinnvoll.
## Wiederkehrende Empfehlungen – Best Practices, die mehrfach genannt werden.
## Widersprüche – widersprüchliche Empfehlungen getrennt darstellen, jede mit Quelle. Nicht auflösen, nicht bewerten. Wenn keine: kurz sagen.
## Zusammenhänge – welche Techniken aufeinander aufbauen oder sich ergänzen.
## Offene Punkte – unklar markierte Aussagen und Lücken.

Regeln: Nur Inhalte aus den Einträgen. Jede Aussage mit Quellennummer [n] belegen. Deutsch, präzise, ohne Floskeln. Einzelne Quellen als Einzelmeinung kennzeichnen.`;

export async function generateSynthesis(settings: Settings, category: string) {
  const d = db();
  const rows = d.prepare(`${EV_SQL} WHERE k.category = ? ORDER BY k.title`).all(category) as EvRow[];
  if (!rows.length) throw new Error("In dieser Kategorie gibt es noch kein Wissen.");
  const { context, sources } = buildContext(rows.slice(0, 150));
  const client = claude(settings);
  const model = settings.analysisModel;
  const msg = await client.beta.messages.stream({
    model,
    max_tokens: 32000,
    system: SYNTH_SYSTEM,
    output_config: { effort: settings.effort },
    messages: [{ role: "user", content: `Kategorie: ${categoryName(category)}\n\n<eintraege>\n${context}\n</eintraege>` }],
    ...fallbackParams(model),
  }).finalMessage();
  if (msg.stop_reason === "refusal") throw new Error("Claude hat die Anfrage abgelehnt.");
  const content = msg.content.map((b) => (b.type === "text" ? b.text : "")).join("");
  const transcriptCount = new Set(rows.map((r) => r.transcript_id)).size;
  d.prepare(
    `INSERT INTO syntheses (category, content, sources, item_count, source_count, model) VALUES (?, ?, ?, ?, ?, ?)
     ON CONFLICT(category) DO UPDATE SET content = excluded.content, sources = excluded.sources, item_count = excluded.item_count,
       source_count = excluded.source_count, model = excluded.model, created_at = datetime('now')`,
  ).run(category, content, JSON.stringify(sources), new Set(rows.map((r) => r.item_id)).size, transcriptCount, msg.model);
}

export function getSynthesisSources(category: string): Source[] {
  const r = db().prepare(`SELECT sources FROM syntheses WHERE category = ?`).get(category) as { sources: string } | undefined;
  return parseJson<Source[]>(r?.sources, []);
}
