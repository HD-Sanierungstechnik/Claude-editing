import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, CircleHelp, GitCompareArrows, PlayCircle, Waypoints } from "lucide-react";
import { getItem } from "@/lib/queries";
import { categoryName, DIFFICULTY_LABELS, KIND_LABELS } from "@/lib/categories";
import { formatSeconds, youtubeLink } from "@/lib/format";

export const dynamic = "force-dynamic";

const REL: Record<string, string> = { contradicts: "Widerspruch", variant: "Anderer Ansatz", related: "Verwandt" };

export default async function ItemPage({ params }: { params: Promise<{ id: string }> }) {
  const item = getItem(Number((await params).id));
  if (!item) notFound();
  return (
    <div className="page page-narrow">
      <Link href={`/knowledge/${item.category}`} className="row small muted" style={{ gap: 6, marginBottom: 18 }}><ArrowLeft size={14} /> {categoryName(item.category)}</Link>
      <div className="row wrap" style={{ gap: 8 }}>
        <span className="badge">{KIND_LABELS[item.kind] ?? item.kind}</span>
        {item.difficulty !== "unknown" && <span className="badge">{DIFFICULTY_LABELS[item.difficulty]}</span>}
        <span className="badge badge-violet"><Waypoints /> {item.sources} {item.sources === 1 ? "Quelle" : "Quellen"}</span>
      </div>
      <h1 className="title">{item.title}</h1>
      <p className="lead">{item.summary}</p>

      {item.relations.length > 0 && (
        <div className="section">
          <div className="section-head"><h2>Verknüpfungen</h2></div>
          <div className="card list">
            {item.relations.map((r) => (
              <Link key={`${r.id}-${r.type}`} href={`/knowledge/item/${r.id}`} className="list-row">
                <div style={{ minWidth: 0 }}>
                  <div className="list-title">{r.title}</div>
                  <div className="list-meta">{r.note ?? categoryName(r.category)}{r.transcript_title && <><span className="sep" />erkannt in „{r.transcript_title}“</>}</div>
                </div>
                <span className={`badge ${r.type === "contradicts" ? "badge-err" : "badge-violet"}`}><GitCompareArrows /> {REL[r.type]}</span>
              </Link>
            ))}
          </div>
        </div>
      )}

      <div className="section">
        <div className="section-head"><h2>{item.evidence.length > 1 ? "Was die Quellen sagen" : "Was die Quelle sagt"}</h2></div>
        <div className="stack" style={{ gap: 14 }}>
          {item.evidence.map((e) => (
            <div key={e.id} className="card card-pad">
              <div className="row between">
                <Link href={`/library/${e.transcript_id}?ev=${e.id}#ev-${e.id}`} className="eyebrow" style={{ color: "var(--text-2)" }}>{e.transcript_title} ↗</Link>
                {e.difficulty !== "unknown" && <span className="badge">{DIFFICULTY_LABELS[e.difficulty]}</span>}
              </div>
              <p style={{ margin: "10px 0 0", color: "var(--text)" }}>{e.statement}</p>
              {e.steps.length > 0 && <ol className="steps">{e.steps.map((s, i) => <li key={i}>{s}</li>)}</ol>}
              {e.tools.length > 0 && <div className="tags" style={{ marginTop: 10 }}>{e.tools.map((x) => <span key={x} className="badge">{x}</span>)}</div>}
              {e.certainty === "unclear" && <div className="note"><CircleHelp /><span><b>Unklar:</b> {e.unclear_note || "Nicht eindeutig im Transkript."}</span></div>}
              {e.quotes.map((q, i) => (
                <Link key={i} href={`/library/${e.transcript_id}?ev=${e.id}#ev-${e.id}`} className={`quote ${q.verified ? "" : "unverified"}`}>
                  „{q.text}“
                  <span className="quote-meta">
                    {q.verified ? "Im Transkript belegt" : <span style={{ color: "var(--err)" }}>Nicht im Transkript gefunden</span>}
                    {q.seconds != null && <span className="mono">{formatSeconds(q.seconds)}</span>}
                  </span>
                </Link>
              ))}
              {e.youtube_id && e.quotes.some((q) => q.seconds != null) && (
                <a className="btn btn-sm" style={{ marginTop: 12 }} href={youtubeLink(e.youtube_id, e.quotes.find((q) => q.seconds != null)?.seconds)} target="_blank" rel="noreferrer"><PlayCircle /> Stelle im Video ansehen</a>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
