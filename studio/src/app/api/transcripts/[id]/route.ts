import { NextResponse } from "next/server";
import { deleteTranscript } from "@/lib/knowledge";
import { db } from "@/lib/db";

export const dynamic = "force-dynamic";

export async function DELETE(_req: Request, ctx: { params: Promise<{ id: string }> }) {
  const id = Number((await ctx.params).id);
  const row = db().prepare(`SELECT status FROM transcripts WHERE id = ?`).get(id) as { status: string } | undefined;
  if (!row) return NextResponse.json({ error: "Nicht gefunden" }, { status: 404 });
  if (row.status === "processing") return NextResponse.json({ error: "Wird gerade analysiert – bitte kurz warten." }, { status: 409 });
  deleteTranscript(id);
  return NextResponse.json({ ok: true });
}

export async function PATCH(req: Request, ctx: { params: Promise<{ id: string }> }) {
  const id = Number((await ctx.params).id);
  const body = (await req.json()) as { title?: string; youtubeUrl?: string };
  const d = db();
  if (typeof body.title === "string" && body.title.trim()) {
    d.prepare(`UPDATE transcripts SET title = ?, title_locked = 1 WHERE id = ?`).run(body.title.trim().slice(0, 200), id);
    d.prepare(`UPDATE transcripts_fts SET title = ? WHERE rowid = ?`).run(body.title.trim().slice(0, 200), id);
  }
  return NextResponse.json({ ok: true });
}
