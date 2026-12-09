"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { ArrowUp, Plus, Square, Trash2 } from "lucide-react";
import { Markdown, sourceHref } from "@/components/Markdown";
import type { Source } from "@/lib/assistant";
import { formatSeconds } from "@/lib/format";

interface Msg { id?: number; role: "user" | "assistant"; content: string; sources: Source[]; streaming?: boolean }

const SUGGESTIONS = [
  "Wie funktioniert professionelles Speed Ramping?",
  "Welche Übergänge wurden in meinen Tutorials erklärt?",
  "Welche Techniken eignen sich für cinematic Werbevideos?",
  "Vergleiche die Techniken aus meinen letzten drei Transkripten.",
];

export function AssistantClient({ chats, chatId, initial, hasKey, itemCount }: {
  chats: { id: number; title: string }[]; chatId: number | null; initial: Msg[]; hasKey: boolean; itemCount: number;
}) {
  const router = useRouter();
  const [msgs, setMsgs] = useState<Msg[]>(initial);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [current, setCurrent] = useState<number | null>(chatId);
  const abort = useRef<AbortController | null>(null);
  const scroller = useRef<HTMLDivElement>(null);

  useEffect(() => { scroller.current?.scrollTo({ top: scroller.current.scrollHeight }); }, [msgs]);

  async function ask(q: string) {
    const question = q.trim();
    if (!question || busy) return;
    setInput("");
    setBusy(true);
    setMsgs((m) => [...m, { role: "user", content: question, sources: [] }, { role: "assistant", content: "", sources: [], streaming: true }]);
    const ctrl = new AbortController();
    abort.current = ctrl;
    const patchLast = (p: Partial<Msg>) => setMsgs((m) => m.map((x, i) => (i === m.length - 1 ? { ...x, ...p } : x)));
    try {
      const res = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question, chatId: current }), signal: ctrl.signal });
      if (!res.ok || !res.body) {
        const err = await res.json().catch(() => ({ error: "Fehler" }));
        patchLast({ content: `_${err.error}_`, streaming: false });
        return;
      }
      const reader = res.body.getReader();
      const dec = new TextDecoder();
      let buf = "", head = false, text = "";
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        if (!head) {
          const nl = buf.indexOf("\n");
          if (nl < 0) continue;
          const meta = JSON.parse(buf.slice(0, nl)) as { chatId: number; sources: Source[] };
          head = true;
          setCurrent(meta.chatId);
          patchLast({ sources: meta.sources });
          if (!current) window.history.replaceState(null, "", `/assistant?chat=${meta.chatId}`);
          text = buf.slice(nl + 1);
        } else text = buf.slice(buf.indexOf("\n") + 1);
        patchLast({ content: text });
      }
      patchLast({ streaming: false });
    } catch {
      patchLast({ streaming: false });
    } finally {
      setBusy(false);
      router.refresh();
    }
  }

  async function removeChat(id: number) {
    await fetch(`/api/chats/${id}`, { method: "DELETE" });
    if (id === current) router.push("/assistant");
    router.refresh();
  }

  const used = (m: Msg) => m.sources.filter((s) => new RegExp(`\\[${s.n}\\]`).test(m.content));

  return (
    <div className="chat-layout">
      <div className="chat-list">
        <Link href="/assistant" className="btn" style={{ width: "100%", marginBottom: 14 }}><Plus /> Neue Frage</Link>
        <div className="nav-label" style={{ paddingLeft: 12 }}>Verlauf</div>
        {chats.map((c) => (
          <div key={c.id} className="row" style={{ gap: 0 }}>
            <Link href={`/assistant?chat=${c.id}`} className={c.id === current ? "on" : ""} style={{ flex: 1, minWidth: 0 }}>{c.title}</Link>
            {c.id === current && <button className="btn btn-ghost btn-sm" aria-label="Verlauf löschen" onClick={() => removeChat(c.id)}><Trash2 /></button>}
          </div>
        ))}
        {!chats.length && <div className="small faint" style={{ padding: "4px 12px" }}>Noch keine Fragen gestellt.</div>}
      </div>

      <div className="chat-main">
        <div className="chat-scroll" ref={scroller}>
          {msgs.length === 0 ? (
            <div style={{ paddingTop: "8vh", maxWidth: 760 }}>
              <div className="eyebrow">Wissensassistent</div>
              <h1 className="title">Frag dein eigenes Archiv.</h1>
              <p className="lead">Antworten stammen ausschließlich aus deinen {itemCount} gespeicherten Erkenntnissen – jede Aussage mit Quelle und Sprung zur Textstelle. Was nicht drinsteht, wird offen gesagt.</p>
              {!hasKey && <div className="note" style={{ marginTop: 18 }}>Hinterlege zuerst einen Claude-API-Schlüssel in den <Link href="/settings" style={{ textDecoration: "underline" }}>Einstellungen</Link>.</div>}
              <div className="suggestions">
                {SUGGESTIONS.map((s) => <button key={s} className="suggestion" onClick={() => ask(s)} disabled={!hasKey}>{s}</button>)}
              </div>
            </div>
          ) : (
            <div style={{ maxWidth: 820 }}>
              {msgs.map((m, i) => m.role === "user" ? (
                <div key={i} className="msg-user">{m.content}</div>
              ) : (
                <div key={i} className={m.streaming && !m.content ? "muted cursor" : ""}>
                  {m.streaming && !m.content ? "Durchsucht deine Wissensdatenbank " : <div className={m.streaming ? "cursor" : ""}><Markdown text={m.content} sources={m.sources} /></div>}
                  {!m.streaming && used(m).length > 0 && (
                    <div className="sources">
                      {used(m).map((s) => (
                        <Link key={s.n} href={sourceHref(s)} className="source">
                          <span className="cite" style={{ marginRight: 6 }}>{s.n}</span>
                          <b style={{ display: "inline" }}>{s.item_title}</b>
                          <div className="muted" style={{ marginTop: 4, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{s.transcript_title}{s.seconds != null ? ` · ${formatSeconds(s.seconds)}` : ""}</div>
                        </Link>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
        <form className="composer" style={{ maxWidth: 820 }} onSubmit={(e) => { e.preventDefault(); ask(input); }}>
          <textarea
            rows={1} value={input} placeholder="Frage zu deinen Transkripten …" disabled={!hasKey}
            onChange={(e) => { setInput(e.target.value); e.target.style.height = "auto"; e.target.style.height = e.target.scrollHeight + "px"; }}
            onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); ask(input); } }}
          />
          {busy
            ? <button type="button" className="btn" onClick={() => abort.current?.abort()} aria-label="Stoppen"><Square /></button>
            : <button className="btn btn-primary" disabled={!input.trim() || !hasKey} aria-label="Senden"><ArrowUp /></button>}
        </form>
      </div>
    </div>
  );
}
