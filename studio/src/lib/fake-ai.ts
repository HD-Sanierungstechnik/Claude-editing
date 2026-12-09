// Nur für automatisierte Tests (STUDIO_FAKE_AI=1): liefert eine deterministische
// Analyse aus echten Sätzen des Transkripts, ohne die Claude API aufzurufen.
import type { Analysis, AnalyzeOutput, ExistingItem } from "./ai";

import fs from "node:fs";

export function fakeAnalyze(title: string, text: string, existing: ExistingItem[]): AnalyzeOutput {
  // Optional: vorbereitete Analyse aus Datei (Prompt-/Pipeline-Tests mit echten Transkripten)
  if (process.env.STUDIO_FAKE_AI_FILE) {
    const raw = fs.readFileSync(process.env.STUDIO_FAKE_AI_FILE, "utf8");
    return { analysis: JSON.parse(raw) as Analysis, raw, inputTokens: 0, outputTokens: 0, model: "fixture" };
  }
  const sentences = text.split(/(?<=[.!?])\s+/).filter((s) => s.split(" ").length >= 8);
  const pick = (i: number) => sentences[i % Math.max(sentences.length, 1)] ?? text.slice(0, 200);
  const sameTarget = existing.find((e) => e.title === "Speed Ramp mit Keyframes");
  const analysis: Analysis = {
    title: title + " (analysiert)",
    topic: "Speed Ramping",
    summary: "Testanalyse: " + pick(0),
    primary_category: "speed-ramping",
    overall_difficulty: "intermediate",
    techniques: ["Speed Ramping", "Keyframes"],
    software: ["DaVinci Resolve"],
    items: [
      {
        category: "speed-ramping", kind: "technique", title: "Speed Ramp mit Keyframes",
        summary: "Geschwindigkeit über Keyframes verändern.", steps: ["Keyframe setzen", "Kurve glätten"],
        difficulty: "intermediate", tools: ["DaVinci Resolve"], certainty: "clear", unclear_note: "",
        quotes: [pick(1)], relation_to_existing: sameTarget ? "same" : "new", existing_item_id: sameTarget?.id ?? null,
        relation_note: "", related_item_ids: [],
      },
      {
        category: "sound-design", kind: "tip", title: "Whoosh auf den Ramp legen",
        summary: "Sound unterstützt den Geschwindigkeitswechsel.", steps: [], difficulty: "beginner", tools: [],
        certainty: "unclear", unclear_note: "Welcher Sound genau gemeint ist, bleibt offen.",
        quotes: [pick(2), "Dieses Zitat existiert nicht im Transkript und muss als unbestätigt markiert werden."],
        relation_to_existing: "new", existing_item_id: null, relation_note: "", related_item_ids: [],
      },
    ],
    terms: [{ term: "Optical Flow", kind: "tool", explanation: "Interpolation für Zeitlupe.", quote: "" }],
    unclear_points: ["Testlauf ohne echte KI"],
  };
  return { analysis, raw: JSON.stringify(analysis), inputTokens: 0, outputTokens: 0, model: "fake" };
}
