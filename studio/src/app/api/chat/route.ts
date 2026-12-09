import { db } from "@/lib/db";
import { streamAnswer } from "@/lib/assistant";
import { getSettings } from "@/lib/settings";

export const dynamic = "force-dynamic";
export const maxDuration = 300;

// Antwort als Stream: 1. Zeile = JSON-Kopf (chatId, Quellen), danach Text.
export async function POST(req: Request) {
  const { question, chatId } = (await req.json()) as { question?: string; chatId?: number };
  const q = question?.trim();
  if (!q) return Response.json({ error: "Leere Frage" }, { status: 400 });
  const settings = getSettings();
  if (!settings.apiKey) return Response.json({ error: "Bitte zuerst in den Einstellungen einen Claude-API-Schlüssel hinterlegen." }, { status: 400 });

  const d = db();
  let id = chatId && d.prepare(`SELECT id FROM chats WHERE id = ?`).get(chatId) ? chatId : null;
  if (!id) id = Number(d.prepare(`INSERT INTO chats (title) VALUES (?)`).run(q.slice(0, 80)).lastInsertRowid);
  const history = d.prepare(`SELECT role, content FROM chat_messages WHERE chat_id = ? ORDER BY id`).all(id) as {
    role: "user" | "assistant"; content: string;
  }[];
  d.prepare(`INSERT INTO chat_messages (chat_id, role, content) VALUES (?, 'user', ?)`).run(id, q);

  let answer: Awaited<ReturnType<typeof streamAnswer>>;
  try {
    answer = await streamAnswer({ settings, question: q, history });
  } catch (e) {
    return Response.json({ error: e instanceof Error ? e.message : "Fehler" }, { status: 500 });
  }
  const { stream, sources } = answer;
  const chat = id;
  const enc = new TextEncoder();
  const body = new ReadableStream<Uint8Array>({
    start(controller) {
      controller.enqueue(enc.encode(JSON.stringify({ chatId: chat, sources }) + "\n"));
      let text = "";
      stream.on("text", (delta) => { text += delta; controller.enqueue(enc.encode(delta)); });
      stream.finalMessage().then(
        (msg) => {
          if (msg.stop_reason === "refusal") {
            const note = "\n\n_Claude hat diese Anfrage abgelehnt._";
            text += note; controller.enqueue(enc.encode(note));
          }
          d.prepare(`INSERT INTO chat_messages (chat_id, role, content, sources) VALUES (?, 'assistant', ?, ?)`).run(chat, text, JSON.stringify(sources));
          d.prepare(`UPDATE chats SET updated_at = datetime('now') WHERE id = ?`).run(chat);
          controller.close();
        },
        (err) => {
          const note = `\n\n_Fehler: ${err instanceof Error ? err.message : "Verbindung abgebrochen"}_`;
          controller.enqueue(enc.encode(note));
          if (text) d.prepare(`INSERT INTO chat_messages (chat_id, role, content, sources) VALUES (?, 'assistant', ?, ?)`).run(chat, text + note, JSON.stringify(sources));
          controller.close();
        },
      );
    },
    cancel() { stream.abort(); },
  });
  return new Response(body, { headers: { "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store" } });
}
