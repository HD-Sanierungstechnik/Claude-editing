import { NextResponse } from "next/server";
import { requeue } from "@/lib/worker";
import { getSettings } from "@/lib/settings";

export const dynamic = "force-dynamic";

export async function POST(_req: Request, ctx: { params: Promise<{ id: string }> }) {
  const id = Number((await ctx.params).id);
  requeue(id);
  return NextResponse.json({ ok: true, waitingForKey: !getSettings().apiKey && !process.env.STUDIO_FAKE_AI });
}
