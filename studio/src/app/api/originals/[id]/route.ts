import fs from "node:fs";
import path from "node:path";
import { db, ORIGINALS_DIR } from "@/lib/db";

export const dynamic = "force-dynamic";

const TYPES: Record<string, string> = {
  ".pdf": "application/pdf",
  ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
};

export async function GET(_req: Request, ctx: { params: Promise<{ id: string }> }) {
  const row = db().prepare(`SELECT original_path, file_name FROM transcripts WHERE id = ?`).get(Number((await ctx.params).id)) as
    | { original_path: string | null; file_name: string | null } | undefined;
  if (!row?.original_path) return new Response("Nicht gefunden", { status: 404 });
  const file = path.join(ORIGINALS_DIR, path.basename(row.original_path));
  if (!fs.existsSync(file)) return new Response("Nicht gefunden", { status: 404 });
  const ext = path.extname(file).toLowerCase();
  return new Response(fs.readFileSync(file), {
    headers: {
      "Content-Type": TYPES[ext] ?? "text/plain; charset=utf-8",
      "Content-Disposition": `attachment; filename*=UTF-8''${encodeURIComponent(row.file_name ?? "original" + ext)}`,
      "X-Content-Type-Options": "nosniff",
    },
  });
}
