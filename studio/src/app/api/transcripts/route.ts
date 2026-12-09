import { NextResponse } from "next/server";
import { ingestTranscript, extractText, sourceTypeFor, IngestError, MAX_FILE_BYTES } from "@/lib/ingest";
import { kickWorker } from "@/lib/worker";
import { getSettings } from "@/lib/settings";

export const dynamic = "force-dynamic";

// Ein Transkript pro Anfrage (Datei ODER eingefügter Text) → klare Rückmeldung je Datei.
export async function POST(req: Request) {
  try {
    const form = await req.formData();
    const file = form.get("file");
    const text = form.get("text");
    const title = (form.get("title") as string | null) || null;
    const youtubeUrl = (form.get("youtubeUrl") as string | null) || null;

    let result;
    if (file instanceof File) {
      if (file.size > MAX_FILE_BYTES) throw new IngestError(`„${file.name}“ ist größer als 50 MB.`);
      if (file.size === 0) throw new IngestError(`„${file.name}“ ist leer.`);
      const type = sourceTypeFor(file.name);
      const buf = Buffer.from(await file.arrayBuffer());
      let raw: string;
      try {
        raw = await extractText(buf, type);
      } catch (e) {
        if (e instanceof IngestError) throw e;
        throw new IngestError(`„${file.name}“ konnte nicht gelesen werden (beschädigt oder passwortgeschützt?).`);
      }
      result = await ingestTranscript({ raw, sourceType: type, title, fileName: file.name, youtubeUrl, originalFile: buf });
    } else if (typeof text === "string" && text.trim()) {
      result = await ingestTranscript({ raw: text, sourceType: "paste", title, youtubeUrl });
    } else {
      throw new IngestError("Kein Text und keine Datei übergeben.");
    }
    kickWorker();
    return NextResponse.json({ ...result, waitingForKey: !getSettings().apiKey && !process.env.STUDIO_FAKE_AI });
  } catch (e) {
    const known = e instanceof IngestError;
    if (!known) console.error(e);
    return NextResponse.json({ error: known ? e.message : "Import fehlgeschlagen. Details im Server-Log." }, { status: known ? 400 : 500 });
  }
}
