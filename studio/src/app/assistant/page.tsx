import { db, parseJson } from "@/lib/db";
import { getSettings } from "@/lib/settings";
import type { Source } from "@/lib/assistant";
import { AssistantClient } from "./AssistantClient";

export const dynamic = "force-dynamic";

export default async function AssistantPage({ searchParams }: { searchParams: Promise<{ chat?: string }> }) {
  const sp = await searchParams;
  const d = db();
  const chats = d.prepare(`SELECT id, title FROM chats ORDER BY updated_at DESC LIMIT 50`).all() as { id: number; title: string }[];
  const chatId = sp.chat ? Number(sp.chat) : null;
  const messages = chatId
    ? (d.prepare(`SELECT id, role, content, sources FROM chat_messages WHERE chat_id = ? ORDER BY id`).all(chatId) as { id: number; role: "user" | "assistant"; content: string; sources: string }[])
        .map((m) => ({ ...m, sources: parseJson<Source[]>(m.sources, []) }))
    : [];
  const itemCount = (d.prepare(`SELECT COUNT(*) AS n FROM knowledge_items`).get() as { n: number }).n;
  return (
    <div className="page" style={{ maxWidth: 1240, paddingBottom: 24 }}>
      <AssistantClient key={chatId ?? "new"} chats={chats} chatId={chatId} initial={messages} hasKey={!!getSettings().apiKey} itemCount={itemCount} />
    </div>
  );
}
