import { NextResponse } from "next/server";
import { db } from "@/lib/db";

export const dynamic = "force-dynamic";

export async function DELETE(_req: Request, ctx: { params: Promise<{ id: string }> }) {
  db().prepare(`DELETE FROM chats WHERE id = ?`).run(Number((await ctx.params).id));
  return NextResponse.json({ ok: true });
}
