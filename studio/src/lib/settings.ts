import { db } from "./db";

export const MODELS = [
  { id: "claude-opus-5-5", label: "Claude Opus 5.5", note: "Beste Qualität (Standard) · ca. 4 $ / 20 $ pro Mio. Tokens" },
  { id: "claude-sonnet-5-5", label: "Claude Sonnet 5.5", note: "Schnell & günstiger · ca. 2 $ / 10 $ pro Mio. Tokens" },
  { id: "claude-haiku-5-5", label: "Claude Haiku 5.5", note: "Sehr günstig, für große Mengen · ca. 0,10 $ / 0,50 $" },
] as const;

export type Effort = "low" | "medium" | "high" | "xhigh";

export interface Settings {
  apiKey: string | null;
  apiKeySource: "env" | "app" | null;
  analysisModel: string;
  assistantModel: string;
  effort: Effort;
  outputLanguage: string;
}

function get(key: string): string | null {
  const row = db().prepare(`SELECT value FROM settings WHERE key = ?`).get(key) as { value: string } | undefined;
  return row?.value ?? null;
}

export function setSetting(key: string, value: string | null) {
  if (value === null || value === "") db().prepare(`DELETE FROM settings WHERE key = ?`).run(key);
  else db().prepare(`INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value`).run(key, value);
}

export function getSettings(): Settings {
  const envKey = process.env.ANTHROPIC_API_KEY?.trim() || null;
  const appKey = get("anthropic_api_key");
  return {
    apiKey: appKey || envKey,
    apiKeySource: appKey ? "app" : envKey ? "env" : null,
    analysisModel: get("analysis_model") || "claude-opus-5-5",
    assistantModel: get("assistant_model") || "claude-opus-5-5",
    effort: (get("effort") as Effort) || "high",
    outputLanguage: get("output_language") || "Deutsch",
  };
}

export function maskKey(key: string | null): string | null {
  if (!key) return null;
  return key.slice(0, 7) + "…" + key.slice(-4);
}
