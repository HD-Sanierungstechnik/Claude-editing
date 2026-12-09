"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Layers, Loader2, RefreshCw } from "lucide-react";
import { Markdown } from "@/components/Markdown";
import type { Source } from "@/lib/assistant";
import { formatDate } from "@/lib/format";

interface Synth { content: string; item_count: number; source_count: number; created_at: string; sources: Source[] }

export function SynthesisPanel({ category, itemCount, synthesis, hasKey }: { category: string; itemCount: number; synthesis: Synth | null; hasKey: boolean }) {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const stale = synthesis && synthesis.item_count !== itemCount;

  async function generate() {
    setBusy(true); setErr(null);
    const res = await fetch(`/api/synthesis/${category}`, { method: "POST" });
    setBusy(false);
    if (!res.ok) setErr((await res.json()).error ?? "Fehler");
    else router.refresh();
  }

  if (!synthesis) {
    return (
      <div className="card card-pad row" style={{ gap: 18 }}>
        <div className="drop-icon" style={{ margin: 0 }}><Layers /></div>
        <div style={{ flex: 1 }}>
          <h3>Konsolidierte Wissensseite</h3>
          <div className="small muted">Fasst alle Quellen dieser Kategorie zusammen: gemeinsame Techniken, unterschiedliche Vorgehensweisen, wiederkehrende Empfehlungen und Widersprüche – mit Quellenangaben.</div>
          {err && <div className="small" style={{ color: "var(--err)", marginTop: 6 }}>{err}</div>}
        </div>
        <button className="btn btn-primary" onClick={generate} disabled={busy || itemCount < 2 || !hasKey} title={itemCount < 2 ? "Mindestens 2 Erkenntnisse nötig" : undefined}>
          {busy ? <><Loader2 className="spin" /> Claude verknüpft Wissen …</> : "Wissensseite erstellen"}
        </button>
      </div>
    );
  }
  return (
    <div className="card card-pad">
      <div className="row between" style={{ marginBottom: 18 }}>
        <div>
          <div className="eyebrow">Konsolidierte Wissensseite</div>
          <div className="small muted" style={{ marginTop: 4 }}>{synthesis.item_count} Erkenntnisse aus {synthesis.source_count} Quellen · erstellt {formatDate(synthesis.created_at)}{stale && " · neue Erkenntnisse seitdem"}</div>
        </div>
        <button className={`btn btn-sm ${stale ? "btn-primary" : ""}`} onClick={generate} disabled={busy || !hasKey}>
          {busy ? <Loader2 className="spin" /> : <RefreshCw />} Aktualisieren
        </button>
      </div>
      {err && <div className="note note-err" style={{ marginBottom: 12 }}>{err}</div>}
      <Markdown text={synthesis.content} sources={synthesis.sources} />
    </div>
  );
}
