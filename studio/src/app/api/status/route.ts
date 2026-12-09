import { NextResponse } from "next/server";
import { transcriptStatuses } from "@/lib/queries";
import { kickWorker } from "@/lib/worker";

export const dynamic = "force-dynamic";

export async function GET(req: Request) {
  const ids = (new URL(req.url).searchParams.get("ids") ?? "").split(",").map(Number).filter((n) => n > 0).slice(0, 200);
  kickWorker(); // nimmt nach einem Neustart liegengebliebene Aufträge wieder auf
  return NextResponse.json(transcriptStatuses(ids));
}
