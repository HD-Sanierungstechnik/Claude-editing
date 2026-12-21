"use client";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import { ArrowLeft, CircleHelp, GitCompareArrows, Link2, PlayCircle, RefreshCw, ShieldAlert, Trash2, Waypoints } from "lucide-react";
import type { getTranscript } from "@/lib/queries";
import { categoryName, DIFFICULTY_LABELS, KIND_LABELS } from "@/lib/categories";
import { formatDate, formatNumber, formatSeconds, spokenMinutes, youtubeLink } from "@/lib/format";
import { StatusBadge } from "@/components/StatusBadge";
import { AutoRefresh } from "@/components/AutoRefresh";

type T = Omit<NonNullable<ReturnType<typeof getTranscript>>, "raw_content" | "segments">;

interface Mark { start: number; end: number; ev: number; idx: number }

export function TranscriptDetail({ t, hasKey }: { t: T; hasKey: boolean }) {
  const router = useRouter();
  const params = useSearchParams();
  const [tab, setTab] = useState<"knowledge" | "terms" | "details">("knowledge");
  const [busy, setBusy] = useState(false);
  const [active, setActive] = useState<string | null>(null);

  // Markierungen im Transkript (nicht überlappend)
  const marks = useMemo(() => {
    const all: Mark[] = [];
    for (const { evidence } of t.items) evidence.quotes.forEach((q, idx) => {
      if (q.verified && q.start != null && q.end != null) all.push({ start: q.start, end: q.end, ev: evidence.id, idx });
    });
    all.sort((a, b) => a.start - b.start);
    const out: Mark[] = [];
    for (const m of all) if (!out.length || m.start >= out[out.length - 1].end) out.push(m);
    return out;
  }, [t.items]);

  const jump = (ev: number, idx: number) => {
    const id = `q-${ev}-${idx}`;
    const el = document.getElementById(id) ?? document.querySelector(`[data-ev="${ev}"]`);
    if (!el) return;
    el.scrollIntoView({ behavior: "smooth", block: "center" });
    el.classList.remove("flash");
    void (el as HTMLElement).offsetWidth;
    el.classList.add("flash");
    setActive(id);
  };

  useEffect(() => {
    const ev = Number(params.get("ev"));
    if (!ev) return;
    const card = document.getElementById(`ev-${ev}`);
    card?.scrollIntoView({ block: "center" });
    setTimeout(() => jump(ev, 0), 350);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function reanalyze() {
    setBusy(true);
    await fetch(`/api/transcripts/${t.id}/reanalyze`, { method: "POST" });
    setBusy(false);
    router.refresh();
  }
  async function remove() {
    if (!confirm(`„${t.title}“ und das daraus gewonnene Wissen endgültig löschen? Erkenntnisse, die auch andere Quellen belegen, bleiben erhalten.`)) return;
    setBusy(true);
    const res = await fetch(`/api/transcripts/${t.id}`, { method: "DELETE" });
    if (res.ok) { router.push("/library"); router.refresh(); }
    else { setBusy(false); alert((await res.json()).error); }
  }

  const grouped = useMemo(() => {
    const m = new Map<string, T["items"]>();
    for (const it of t.items) m.set(it.item.category, [...(m.get(it.item.category) ?? []), it]);
    return [...m.entries()];
  }, [t.items]);

  const live = t.status === "queued" || t.status === "processing";
  const unclearCount = t.items.filter((i) => i.evidence.certainty === "unclear").length;

  return (
    <>
      <AutoRefresh active={live && hasKey} />
      <Link href="/library" className="row small muted" style={{ gap: 6, marginBottom: 18 }}><ArrowLeft size={14} /> Bibliothek</Link>
      <div className="detail">
        <div>
          <div className="row wrap" style={{ gap: 8 }}>
            <StatusBadge status={t.status} progress={t.progress} waiting={!hasKey} />
            {t.primary_category && <span className="badge">{categoryName(t.primary_category)}</span>}
            {t.difficulty && t.difficulty !== "unknown" && <span className="badge">{DIFFICULTY_LABELS[t.difficulty]}</span>}
          </div>
          <h1 className="title" style={{ fontSize: 30 }}>{t.title}</h1>
          <div className="list-meta" style={{ marginBottom: 18 }}>
            <span>Importiert {formatDate(t.created_at)}</span><span className="sep" />
            <span>{formatNumber(t.word_count)} Wörter · ~{spokenMinutes(t.word_count)} Min.</span>
            {t.youtube_id && <><span className="sep" /><a className="row" style={{ gap: 4, color: "var(--text-2)" }} href={youtubeLink(t.youtube_id)} target="_blank" rel="noreferrer"><Link2 size={12} /> {t.channel || "YouTube"}</a></>}
          </div>
          {live && <div className="progress-line" style={{ marginBottom: 18 }} />}
          {t.status === "error" && <div className="note note-err" style={{ marginBottom: 18 }}><ShieldAlert /> {t.error}</div>}
          {t.summary && <p className="lead" style={{ fontSize: 15, marginBottom: 18 }}>{t.summary}</p>}
          {t.techniques.length > 0 && <div className="tags" style={{ marginBottom: 22 }}>{t.techniques.map((x) => <span key={x} className="badge">{x}</span>)}</div>}

          <div className="row" style={{ marginBottom: 26 }}>
            <button className="btn btn-sm" onClick={reanalyze} disabled={busy || live}><RefreshCw /> Erneut analysieren</button>
            <button className="btn btn-sm btn-danger" onClick={remove} disabled={busy}><Trash2 /> Löschen</button>
          </div>

          <div className="tabs" role="tablist">
            <button className={`tab ${tab === "knowledge" ? "on" : ""}`} onClick={() => setTab("knowledge")}>Wissen · {t.items.length}</button>
            <button className={`tab ${tab === "terms" ? "on" : ""}`} onClick={() => setTab("terms")}>Begriffe · {t.terms.length}</button>
            <button className={`tab ${tab === "details" ? "on" : ""}`} onClick={() => setTab("details")}>Details</button>
          </div>

          {tab === "knowledge" && (
            t.items.length === 0 ? (
              <div className="card empty">
                <h3>{live ? "Analyse läuft …" : t.status === "error" ? "Analyse fehlgeschlagen" : "Noch kein Wissen extrahiert"}</h3>
                <p className="small">{live ? "Claude liest das Transkript. Die Seite aktualisiert sich von selbst." : "Starte die Analyse mit „Erneut analysieren“."}</p>
              </div>
            ) : (
              <div className="stack" style={{ gap: 18 }}>
                {unclearCount > 0 && <div className="note"><CircleHelp /> {unclearCount} Aussage(n) sind im Transkript nicht eindeutig und entsprechend markiert.</div>}
                {grouped.map(([cat, items]) => (
                  <div key={cat}>
                    <div className="eyebrow" style={{ margin: "6px 0 10px" }}>{categoryName(cat)}</div>
                    <div className="card">
                      {items.map(({ item, evidence: e }) => {
                        const rel = t.relations.filter((r) => r.from_item === item.id);
                        return (
                          <div key={e.id} id={`ev-${e.id}`} className="knowledge-card">
                            <div className="row between" style={{ alignItems: "flex-start" }}>
                              <div className="k-title"><Link href={`/knowledge/item/${item.id}`}>{item.title}</Link></div>
                              <div className="row" style={{ gap: 6 }}>
                                <span className="badge">{KIND_LABELS[item.kind] ?? item.kind}</span>
                                {item.source_count > 1 && <span className="badge badge-violet" title="Auch in anderen Transkripten belegt"><Waypoints /> {item.source_count} Quellen</span>}
                              </div>
                            </div>
                            <p style={{ margin: "6px 0 0", color: "var(--text-2)" }}>{e.statement}</p>
                            {e.steps.length > 0 && <ol className="steps">{e.steps.map((s, i) => <li key={i}>{s}</li>)}</ol>}
                            {e.tools.length > 0 && <div className="tags" style={{ marginTop: 10 }}>{e.tools.map((x) => <span key={x} className="badge">{x}</span>)}</div>}
                            {e.certainty === "unclear" && <div className="note"><CircleHelp /> <span><b>Unklar:</b> {e.unclear_note || "Die Aussage ist im Transkript nicht eindeutig."}</span></div>}
                            {rel.map((r) => (
                              <div key={r.to_item + r.type} className={`note ${r.type === "contradicts" ? "note-err" : "note-violet"}`}>
                                <GitCompareArrows />
                                <span>{r.type === "contradicts" ? "Widerspricht" : "Anderer Ansatz als"} <Link href={`/knowledge/item/${r.to_item}`} style={{ textDecoration: "underline" }}>{r.to_title}</Link>{r.note ? ` – ${r.note}` : ""}</span>
                              </div>
                            ))}
                            {e.quotes.map((q, i) => (
                              <button key={i} className={`quote ${q.verified ? "" : "unverified"}`} onClick={() => q.verified && jump(e.id, i)}>
                                „{q.text}“
                                <span className="quote-meta">
                                  {q.verified ? <span>{q.exact ? "Wörtlich belegt" : "Sinngemäß verortet"} · im Transkript zeigen</span> : <span style={{ color: "var(--err)" }}>Nicht im Transkript gefunden – mit Vorsicht behandeln</span>}
                                  {q.seconds != null && t.youtube_id && (
                                    <a href={youtubeLink(t.youtube_id, q.seconds)} target="_blank" rel="noreferrer" onClick={(ev) => ev.stopPropagation()} className="row" style={{ gap: 4, color: "var(--accent)" }}>
                                      <PlayCircle size={12} /> {formatSeconds(q.seconds)}
                                    </a>
                                  )}
                                  {q.seconds != null && !t.youtube_id && <span className="mono">{formatSeconds(q.seconds)}</span>}
                                </span>
                              </button>
                            ))}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                ))}
              </div>
            )
          )}

          {tab === "terms" && (
            <div className="card">
              {t.terms.length === 0 ? <div className="empty small">Keine Fachbegriffe erkannt.</div> : t.terms.map((x) => (
                <div key={x.name} className="knowledge-card">
                  <div className="row"><span className="k-title">{x.name}</span><span className="badge">{x.kind === "term" ? "Begriff" : x.kind === "tool" ? "Werkzeug" : "Software"}</span></div>
                  <div className="small" style={{ color: "var(--text-2)", marginTop: 4 }}>{x.explanation}</div>
                </div>
              ))}
            </div>
          )}

          {tab === "details" && (
            <div className="card card-pad">
              <dl className="kv">
                <dt>Thema</dt><dd>{t.topic ?? "–"}</dd>
                <dt>Quelle</dt><dd>{t.file_name ?? "Eingefügter Text"}{t.original_path && <> · <a href={`/api/originals/${t.id}`} style={{ textDecoration: "underline" }}>Original herunterladen</a></>}</dd>
                <dt>YouTube</dt><dd>{t.youtube_url ? <a href={t.youtube_url} target="_blank" rel="noreferrer" style={{ textDecoration: "underline" }}>{t.youtube_url}</a> : "–"}</dd>
                <dt>Zeitmarken</dt><dd>{t.has_timestamps ? "Ja – Zitate springen zur Videostelle" : "Nein"}</dd>
                <dt>Software</dt><dd>{t.software.length ? t.software.join(", ") : "–"}</dd>
                <dt>Analysiert</dt><dd>{t.analyzed_at ? `${formatDate(t.analyzed_at)} · ${t.analysis_model}` : "–"}</dd>
              </dl>
              {t.unclear_points.length > 0 && (<>
                <div className="divider" />
                <div className="eyebrow" style={{ marginBottom: 8 }}>Unklare Stellen im Transkript</div>
                <ul className="small" style={{ color: "var(--text-2)", margin: 0, paddingLeft: 18 }}>{t.unclear_points.map((u, i) => <li key={i}>{u}</li>)}</ul>
              </>)}
              {t.runs.length > 0 && (<>
                <div className="divider" />
                <div className="eyebrow" style={{ marginBottom: 8 }}>Analyse-Protokoll</div>
                {t.runs.map((r, i) => (
                  <div key={i} className="small muted mono">{r.created_at} · {r.model} · {r.error ? `Fehler: ${r.error.slice(0, 80)}` : `${formatNumber(r.input_tokens ?? 0)} in / ${formatNumber(r.output_tokens ?? 0)} out · ${Math.round((r.duration_ms ?? 0) / 1000)} s`}</div>
                ))}
              </>)}
            </div>
          )}
        </div>

        <div className="sticky">
          <div className="card">
            <div className="row between" style={{ padding: "14px 20px", borderBottom: "1px solid var(--line)" }}>
              <h3>Originaltranskript</h3>
              <span className="small muted">{marks.length} Belegstellen markiert</span>
            </div>
            <div className="transcript-view" data-active={active ?? ""}>
              {renderMarked(t.content, marks)}
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

function renderMarked(text: string, marks: Mark[]) {
  const out: React.ReactNode[] = [];
  let pos = 0;
  marks.forEach((m, i) => {
    if (m.start > pos) out.push(text.slice(pos, m.start));
    out.push(<mark key={i} id={`q-${m.ev}-${m.idx}`} data-ev={m.ev}>{text.slice(m.start, m.end)}</mark>);
    pos = m.end;
  });
  out.push(text.slice(pos));
  return out;
}
