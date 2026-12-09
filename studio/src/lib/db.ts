import Database from "better-sqlite3";
import fs from "node:fs";
import path from "node:path";
import { CATEGORIES } from "./categories";

// SQLite-Datei auf der Festplatte: überlebt Neustarts, ist per Kopie gesichert
// und läuft ohne separaten Datenbankserver. Alle Zugriffe laufen über diese
// Datei (Repository-Schicht), damit später ein Umzug auf Postgres möglich bleibt.

export const DATA_DIR = path.resolve(process.env.STUDIO_DATA_DIR || path.join(/* turbopackIgnore: true */ process.cwd(), "data"));
export const ORIGINALS_DIR = path.join(DATA_DIR, "originals");

const MIGRATIONS: string[] = [
  // 1 – Grundschema
  `
  CREATE TABLE categories (
    slug TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    sort INTEGER NOT NULL DEFAULT 0
  );

  CREATE TABLE transcripts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    title_locked INTEGER NOT NULL DEFAULT 0,
    source_type TEXT NOT NULL CHECK (source_type IN ('paste','txt','md','pdf','docx','srt','vtt')),
    file_name TEXT,
    original_path TEXT,
    youtube_url TEXT,
    youtube_id TEXT,
    channel TEXT,
    raw_content TEXT NOT NULL,
    content TEXT NOT NULL,
    content_hash TEXT NOT NULL UNIQUE,
    segments TEXT NOT NULL DEFAULT '[]',
    has_timestamps INTEGER NOT NULL DEFAULT 0,
    word_count INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'queued' CHECK (status IN ('queued','processing','done','error')),
    progress TEXT,
    error TEXT,
    topic TEXT,
    summary TEXT,
    techniques TEXT NOT NULL DEFAULT '[]',
    software TEXT NOT NULL DEFAULT '[]',
    unclear_points TEXT NOT NULL DEFAULT '[]',
    difficulty TEXT,
    primary_category TEXT REFERENCES categories(slug),
    analysis_model TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    analyzed_at TEXT
  );
  CREATE INDEX idx_transcripts_status ON transcripts(status, created_at);
  CREATE INDEX idx_transcripts_youtube ON transcripts(youtube_id);

  -- Protokoll jeder Analyse (Rohantwort, Tokens) – Nachvollziehbarkeit & Kosten
  CREATE TABLE analysis_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transcript_id INTEGER NOT NULL REFERENCES transcripts(id) ON DELETE CASCADE,
    model TEXT NOT NULL,
    raw_json TEXT,
    input_tokens INTEGER,
    output_tokens INTEGER,
    duration_ms INTEGER,
    error TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
  );

  -- Eine Erkenntnis (Technik, Tipp, Ablauf …) – quellenübergreifend
  CREATE TABLE knowledge_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL REFERENCES categories(slug),
    kind TEXT NOT NULL,
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    difficulty TEXT NOT NULL DEFAULT 'unknown',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
  );
  CREATE INDEX idx_items_category ON knowledge_items(category);

  -- Was eine bestimmte Quelle zu einer Erkenntnis sagt (inkl. Originalzitaten)
  CREATE TABLE evidence (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL REFERENCES knowledge_items(id) ON DELETE CASCADE,
    transcript_id INTEGER NOT NULL REFERENCES transcripts(id) ON DELETE CASCADE,
    statement TEXT NOT NULL,
    steps TEXT NOT NULL DEFAULT '[]',
    tools TEXT NOT NULL DEFAULT '[]',
    difficulty TEXT NOT NULL DEFAULT 'unknown',
    certainty TEXT NOT NULL DEFAULT 'clear' CHECK (certainty IN ('clear','unclear')),
    unclear_note TEXT,
    quotes TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (item_id, transcript_id)
  );
  CREATE INDEX idx_evidence_transcript ON evidence(transcript_id);

  -- Verknüpfungen: verwandt, Variante, Widerspruch
  CREATE TABLE item_relations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_item INTEGER NOT NULL REFERENCES knowledge_items(id) ON DELETE CASCADE,
    to_item INTEGER NOT NULL REFERENCES knowledge_items(id) ON DELETE CASCADE,
    type TEXT NOT NULL CHECK (type IN ('related','variant','contradicts')),
    note TEXT,
    transcript_id INTEGER REFERENCES transcripts(id) ON DELETE CASCADE,
    UNIQUE (from_item, to_item, type)
  );

  -- Fachbegriffe & Werkzeuge
  CREATE TABLE terms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    kind TEXT NOT NULL DEFAULT 'term'
  );
  CREATE TABLE term_sources (
    term_id INTEGER NOT NULL REFERENCES terms(id) ON DELETE CASCADE,
    transcript_id INTEGER NOT NULL REFERENCES transcripts(id) ON DELETE CASCADE,
    explanation TEXT NOT NULL,
    quote TEXT,
    PRIMARY KEY (term_id, transcript_id)
  );

  -- Konsolidierte Wissensseiten pro Kategorie
  CREATE TABLE syntheses (
    category TEXT PRIMARY KEY REFERENCES categories(slug),
    content TEXT NOT NULL,
    sources TEXT NOT NULL DEFAULT '[]',
    item_count INTEGER NOT NULL,
    source_count INTEGER NOT NULL,
    model TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
  );

  -- KI-Assistent
  CREATE TABLE chats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
  );
  CREATE TABLE chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL REFERENCES chats(id) ON DELETE CASCADE,
    role TEXT NOT NULL CHECK (role IN ('user','assistant')),
    content TEXT NOT NULL,
    sources TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
  );

  CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);

  -- Volltextsuche
  CREATE VIRTUAL TABLE transcripts_fts USING fts5(title, topic, summary, content, tokenize='unicode61 remove_diacritics 2');
  CREATE VIRTUAL TABLE items_fts USING fts5(title, body, tokenize='unicode61 remove_diacritics 2');
  `,
];

function migrate(db: Database.Database) {
  const current = db.pragma("user_version", { simple: true }) as number;
  for (let v = current; v < MIGRATIONS.length; v++) {
    db.transaction(() => {
      db.exec(MIGRATIONS[v]);
      db.pragma(`user_version = ${v + 1}`);
    })();
  }
}

function seedCategories(db: Database.Database) {
  const up = db.prepare(
    `INSERT INTO categories (slug, name, description, sort) VALUES (?, ?, ?, ?)
     ON CONFLICT(slug) DO UPDATE SET name = excluded.name, description = excluded.description, sort = excluded.sort`,
  );
  CATEGORIES.forEach((c, i) => up.run(c.slug, c.name, c.description, i));
}

function open(): Database.Database {
  fs.mkdirSync(ORIGINALS_DIR, { recursive: true });
  const db = new Database(path.join(DATA_DIR, "studio.db"));
  db.pragma("journal_mode = WAL");
  db.pragma("foreign_keys = ON");
  db.pragma("busy_timeout = 5000");
  migrate(db);
  seedCategories(db);
  // Nach einem Neustart abgebrochene Analysen wieder einreihen
  db.prepare(`UPDATE transcripts SET status = 'queued', progress = NULL WHERE status = 'processing'`).run();
  return db;
}

const g = globalThis as unknown as { __studioDb?: Database.Database };

export function db(): Database.Database {
  if (!g.__studioDb) g.__studioDb = open();
  return g.__studioDb;
}

export function parseJson<T>(s: string | null | undefined, fallback: T): T {
  if (!s) return fallback;
  try { return JSON.parse(s) as T; } catch { return fallback; }
}
