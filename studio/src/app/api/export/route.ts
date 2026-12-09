import { db } from "@/lib/db";

export const dynamic = "force-dynamic";

// Vollständige Sicherung der Wissensdatenbank als JSON
export async function GET() {
  const d = db();
  const all = (t: string) => d.prepare(`SELECT * FROM ${t}`).all();
  const data = {
    exported_at: new Date().toISOString(),
    transcripts: all("transcripts"),
    knowledge_items: all("knowledge_items"),
    evidence: all("evidence"),
    item_relations: all("item_relations"),
    terms: all("terms"),
    term_sources: all("term_sources"),
    syntheses: all("syntheses"),
  };
  return new Response(JSON.stringify(data, null, 2), {
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Content-Disposition": `attachment; filename="knowledge-studio-${new Date().toISOString().slice(0, 10)}.json"`,
    },
  });
}
