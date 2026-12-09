import { NextResponse } from "next/server";
import { generateSynthesis } from "@/lib/assistant";
import { getSettings } from "@/lib/settings";
import { CATEGORY_SLUGS } from "@/lib/categories";

export const dynamic = "force-dynamic";
export const maxDuration = 300;

export async function POST(_req: Request, ctx: { params: Promise<{ category: string }> }) {
  const { category } = await ctx.params;
  if (!CATEGORY_SLUGS.includes(category)) return NextResponse.json({ error: "Unbekannte Kategorie" }, { status: 404 });
  try {
    await generateSynthesis(getSettings(), category);
    return NextResponse.json({ ok: true });
  } catch (e) {
    return NextResponse.json({ error: e instanceof Error ? e.message : "Fehler" }, { status: 400 });
  }
}
