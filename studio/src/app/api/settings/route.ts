import { NextResponse } from "next/server";
import Anthropic from "@anthropic-ai/sdk";
import { getSettings, setSetting, MODELS } from "@/lib/settings";
import { kickWorker } from "@/lib/worker";

export const dynamic = "force-dynamic";

const MODEL_IDS: string[] = MODELS.map((m) => m.id);
const EFFORTS = ["low", "medium", "high", "xhigh"];

export async function POST(req: Request) {
  const body = (await req.json()) as Record<string, string | undefined>;
  if (body.apiKey !== undefined) {
    const key = body.apiKey.trim();
    if (key) {
      // Schlüssel vor dem Speichern prüfen
      try {
        const c = new Anthropic({ apiKey: key, baseURL: process.env.STUDIO_ANTHROPIC_BASE_URL || "https://api.anthropic.com", maxRetries: 1 });
        await c.models.list({ limit: 1 });
      } catch (e) {
        const status = (e as { status?: number }).status;
        return NextResponse.json(
          { error: status === 401 ? "Der Schlüssel wurde von Anthropic abgelehnt." : "Schlüssel konnte nicht geprüft werden (keine Verbindung zur Claude API)." },
          { status: 400 },
        );
      }
    }
    setSetting("anthropic_api_key", key || null);
  }
  if (body.analysisModel && MODEL_IDS.includes(body.analysisModel)) setSetting("analysis_model", body.analysisModel);
  if (body.assistantModel && MODEL_IDS.includes(body.assistantModel)) setSetting("assistant_model", body.assistantModel);
  if (body.effort && EFFORTS.includes(body.effort)) setSetting("effort", body.effort);
  if (body.outputLanguage && body.outputLanguage.length < 40) setSetting("output_language", body.outputLanguage);
  kickWorker();
  const s = getSettings();
  return NextResponse.json({ ok: true, hasKey: !!s.apiKey });
}
