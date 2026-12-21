import Anthropic from "@anthropic-ai/sdk";
import { z } from "zod";
import { CATEGORIES, CATEGORY_SLUGS } from "./categories";
import type { Settings } from "./settings";

// Claude API: strukturierte Ausgabe (JSON-Schema) für die Wissensextraktion,
// Streaming gegen Zeitüberschreitungen bei langen Transkripten.

export function claude(settings: Settings): Anthropic {
  if (!settings.apiKey) throw new Error("Kein Claude-API-Schlüssel hinterlegt (Einstellungen).");
  return new Anthropic({
    apiKey: settings.apiKey,
    // Bewusst fest: verhindert, dass eine fremde ANTHROPIC_BASE_URL aus der Umgebung greift
    baseURL: process.env.STUDIO_ANTHROPIC_BASE_URL || "https://api.anthropic.com",
    maxRetries: 3,
  });
}

/** Server-seitiger Ersatz bei Ablehnung – nur für Modelle, die ihn unterstützen. */
export function fallbackParams(model: string) {
  if (model === "claude-opus-5-5" || model === "claude-sonnet-5-5") {
    return { betas: ["server-side-fallback-2026-07-01"] as Anthropic.Beta.AnthropicBeta[], fallbacks: "default" as const };
  }
  return { betas: [] as Anthropic.Beta.AnthropicBeta[] };
}

// ---------- Schema der Analyse ----------

export const ItemSchema = z.object({
  category: z.enum(CATEGORY_SLUGS),
  kind: z.enum(["technique", "workflow", "tip", "concept", "tool", "warning"]),
  title: z.string(),
  summary: z.string(),
  steps: z.array(z.string()),
  difficulty: z.enum(["beginner", "intermediate", "advanced", "unknown"]),
  tools: z.array(z.string()),
  certainty: z.enum(["clear", "unclear"]),
  unclear_note: z.string(),
  quotes: z.array(z.string()),
  relation_to_existing: z.enum(["new", "same", "variant", "contradicts"]),
  existing_item_id: z.number().int().nullable(),
  relation_note: z.string(),
  related_item_ids: z.array(z.number().int()),
});

export const AnalysisSchema = z.object({
  title: z.string(),
  topic: z.string(),
  summary: z.string(),
  primary_category: z.enum(CATEGORY_SLUGS),
  overall_difficulty: z.enum(["beginner", "intermediate", "advanced", "unknown"]),
  techniques: z.array(z.string()),
  software: z.array(z.string()),
  items: z.array(ItemSchema),
  terms: z.array(z.object({ term: z.string(), kind: z.enum(["term", "tool", "software"]), explanation: z.string(), quote: z.string() })),
  unclear_points: z.array(z.string()),
});

export type Analysis = z.infer<typeof AnalysisSchema>;
export type AnalysisItem = z.infer<typeof ItemSchema>;

/** JSON-Schema für Structured Outputs (ohne nicht unterstützte Zahlen-Grenzen). */
export function toOutputSchema(schema: z.ZodType): Record<string, unknown> {
  const strip = (node: unknown): unknown => {
    if (Array.isArray(node)) return node.map(strip);
    if (node && typeof node === "object") {
      const out: Record<string, unknown> = {};
      for (const [k, v] of Object.entries(node)) {
        if (k === "$schema" || k === "minimum" || k === "maximum") continue;
        out[k] = strip(v);
      }
      return out;
    }
    return node;
  };
  return strip(z.toJSONSchema(schema, { target: "draft-7" })) as Record<string, unknown>;
}

const jsonSchema = toOutputSchema(AnalysisSchema);

function systemPrompt(lang: string): string {
  const cats = CATEGORIES.map((c) => `- ${c.slug}: ${c.name} – ${c.description}`).join("\n");
  return `Du bist Wissensredakteur für ein persönliches Fachwissen-Archiv über professionellen Videoschnitt.
Du bekommst das Transkript eines Lernvideos (meist YouTube-Tutorial) und extrahierst daraus verwertbares Fachwissen.

OBERSTE REGEL – QUELLENTREUE
- Extrahiere ausschließlich, was im Transkript tatsächlich gesagt wird. Ergänze kein Wissen aus deinem Training, auch wenn es naheliegt oder „fehlt“.
- Ist eine Aussage vage, widersprüchlich, offensichtlich durch Transkriptionsfehler verstümmelt oder nur angedeutet (z. B. „macht das wie im letzten Video“), setze certainty = "unclear" und beschreibe in unclear_note genau, was unklar ist. Bei klaren Aussagen ist unclear_note ein leerer String.
- Beziehen sich Aussagen auf Bildschirminhalte, die im Text nicht beschrieben sind („klickt hier“), notiere das als unklar statt zu raten.
- Werte, Einstellungen und Zahlen (Prozent, Frames, fps, Shortcuts) nur übernehmen, wenn sie wörtlich genannt werden.

ZITATE
- quotes: 1–3 wörtliche, zusammenhängende Ausschnitte aus dem Transkript (je 8–40 Wörter), die die Erkenntnis belegen. Exakt so kopieren, wie sie im Transkript stehen, in Originalsprache, nichts umformulieren, nichts auslassen, keine Auslassungspunkte.

WAS IST EINE ERKENNTNIS (items)
- Eine konkrete, wiederverwendbare Technik, ein Arbeitsablauf, ein Tipp/Best Practice, ein Konzept, ein Werkzeug-Einsatz oder ein typischer Fehler (kind = warning).
- Lieber 8–25 substanzielle Erkenntnisse als viele Kleinstpunkte. Smalltalk, Werbung, Sponsoren und „Abonniert den Kanal“ ignorieren.
- title: kurz und eindeutig, wie ein Lexikon-Stichwort (z. B. „Speed Ramp mit Bezier-Kurve“, nicht „Tipp 3“).
- summary: 1–3 Sätze, was die Technik ist und wozu sie dient – nur aus dem Transkript.
- steps: konkrete Arbeitsschritte in Reihenfolge, sofern im Video erklärt, sonst leeres Array.
- difficulty: beginner / intermediate / advanced nach Komplexität der Technik; unknown, wenn nicht einschätzbar.
- tools: genannte Programme, Plugins, Effekte, Werkzeuge (z. B. „DaVinci Resolve“, „Optical Flow“).
- category: genau eine passende Kategorie:
${cats}

ABGLEICH MIT VORHANDENEM WISSEN
Du bekommst eine Liste bereits gespeicherter Erkenntnisse (id | Kategorie | Titel). Für jede neue Erkenntnis:
- "same": beschreibt dieselbe Technik/Aussage wie ein vorhandener Eintrag → existing_item_id = dessen id.
- "variant": dieselbe Technik, aber ein anderer Ansatz/andere Vorgehensweise → existing_item_id = dessen id, relation_note erklärt den Unterschied.
- "contradicts": widerspricht einer vorhandenen Empfehlung → existing_item_id = dessen id, relation_note benennt den Widerspruch sachlich. Niemals Widersprüche glätten oder zusammenführen.
- "new": nichts Passendes vorhanden → existing_item_id = null.
- related_item_ids: ids thematisch eng verwandter vorhandener Einträge (z. B. Voraussetzung, ergänzende Technik), sonst leer.
Nutze nur ids aus der Liste. Im Zweifel "new".

TRANSKRIPT-EBENE
- title: prägnanter Titel des Videos (falls der übergebene Titel nur ein Dateiname ist, verbessere ihn).
- topic: Hauptthema in wenigen Worten. summary: 2–4 Sätze Überblick.
- techniques: Liste der behandelten Techniken (Stichworte).
- terms: Fachbegriffe und Werkzeuge mit kurzer Erklärung, wie sie im Video verwendet/erklärt werden; quote = wörtliche Fundstelle oder leer.
- unclear_points: Stellen, die im Transkript unverständlich, widersprüchlich oder unvollständig sind.

SPRACHE
Alle eigenen Texte (title, summary, steps, notes, explanation) auf ${lang}. Fachbegriffe aus dem Englischen dürfen englisch bleiben, wenn sie im Schnitt so üblich sind. Zitate bleiben in Originalsprache.`;
}

export interface ExistingItem { id: number; category: string; title: string }

export interface AnalyzeOutput {
  analysis: Analysis;
  raw: string;
  inputTokens: number;
  outputTokens: number;
  model: string;
}

export async function analyzeChunk(params: {
  settings: Settings;
  title: string;
  text: string;
  part?: { index: number; total: number };
  existing: ExistingItem[];
}): Promise<AnalyzeOutput> {
  const { settings, title, text, part, existing } = params;
  const client = claude(settings);
  const model = settings.analysisModel;
  const existingList = existing.length
    ? existing.map((e) => `${e.id} | ${e.category} | ${e.title}`).join("\n")
    : "(noch keine Einträge – alles ist neu)";
  const partNote = part && part.total > 1
    ? `\nHinweis: Dies ist Teil ${part.index} von ${part.total} eines langen Transkripts. Analysiere nur diesen Teil.`
    : "";

  const stream = client.beta.messages.stream({
    model,
    max_tokens: 64000,
    system: systemPrompt(settings.outputLanguage),
    output_config: { effort: settings.effort, format: { type: "json_schema", schema: jsonSchema } },
    messages: [
      {
        role: "user",
        content: [
          { type: "text", text: `<vorhandenes_wissen>\n${existingList}\n</vorhandenes_wissen>` },
          { type: "text", text: `<titel>${title}</titel>${partNote}\n<transkript>\n${text}\n</transkript>` },
        ],
      },
    ],
    ...fallbackParams(model),
  });
  const msg = await stream.finalMessage();

  if (msg.stop_reason === "refusal") throw new Error("Claude hat die Analyse abgelehnt (Sicherheitsfilter).");
  if (msg.stop_reason === "max_tokens") throw new Error("Antwort wurde abgeschnitten (zu lang). Bitte erneut analysieren.");
  const raw = msg.content.map((b) => (b.type === "text" ? b.text : "")).join("");
  let parsed: unknown;
  try { parsed = JSON.parse(raw); } catch { throw new Error("Claude hat kein gültiges JSON geliefert."); }
  const res = AnalysisSchema.safeParse(parsed);
  if (!res.success) throw new Error("Antwort passt nicht zum Schema: " + res.error.issues[0]?.message);
  return {
    analysis: res.data,
    raw,
    inputTokens: msg.usage.input_tokens + (msg.usage.cache_read_input_tokens ?? 0) + (msg.usage.cache_creation_input_tokens ?? 0),
    outputTokens: msg.usage.output_tokens,
    model: msg.model,
  };
}

/** Fügt Teil-Analysen eines langen Transkripts zusammen. */
export function mergeAnalyses(parts: Analysis[]): Analysis {
  if (parts.length === 1) return parts[0];
  const uniq = (xs: string[]) => [...new Map(xs.map((x) => [x.toLowerCase(), x])).values()];
  const items: AnalysisItem[] = [];
  for (const p of parts) {
    for (const it of p.items) {
      const dup = items.find((x) => x.category === it.category && x.title.toLowerCase() === it.title.toLowerCase());
      if (dup) {
        dup.quotes = [...dup.quotes, ...it.quotes].slice(0, 4);
        dup.steps = dup.steps.length ? dup.steps : it.steps;
      } else items.push({ ...it });
    }
  }
  const counts = new Map<string, number>();
  items.forEach((i) => counts.set(i.category, (counts.get(i.category) ?? 0) + 1));
  const primary = [...counts.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] ?? parts[0].primary_category;
  return {
    title: parts[0].title,
    topic: parts[0].topic,
    summary: parts.map((p) => p.summary).join(" "),
    primary_category: primary,
    overall_difficulty: parts[0].overall_difficulty,
    techniques: uniq(parts.flatMap((p) => p.techniques)),
    software: uniq(parts.flatMap((p) => p.software)),
    items,
    terms: [...new Map(parts.flatMap((p) => p.terms).map((t) => [t.term.toLowerCase(), t])).values()],
    unclear_points: parts.flatMap((p) => p.unclear_points),
  };
}
