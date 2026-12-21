import Link from "next/link";
import { Suspense } from "react";
import { FileUp, Link2 } from "lucide-react";
import { listTranscripts } from "@/lib/queries";
import { categoryName, CATEGORIES, DIFFICULTY_LABELS } from "@/lib/categories";
import { getSettings } from "@/lib/settings";
import { formatDate, formatNumber, spokenMinutes } from "@/lib/format";
import { StatusBadge } from "@/components/StatusBadge";
import { AutoRefresh } from "@/components/AutoRefresh";
import { FilterBar } from "@/components/FilterBar";

export const dynamic = "force-dynamic";

const SOURCE_LABEL: Record<string, string> = { paste: "Eingefügt", txt: "TXT", md: "Markdown", pdf: "PDF", docx: "DOCX", srt: "SRT", vtt: "VTT" };

export default async function LibraryPage({ searchParams }: { searchParams: Promise<Record<string, string | undefined>> }) {
  const sp = await searchParams;
  const rows = listTranscripts({ q: sp.q, category: sp.category, status: sp.status });
  const all = listTranscripts();
  const hasKey = !!getSettings().apiKey || !!process.env.STUDIO_FAKE_AI;
  const live = all.some((t) => t.status === "queued" || t.status === "processing");
  const count = (s: string) => all.filter((t) => t.status === s).length;

  return (
    <div className="page">
      <AutoRefresh active={live && hasKey} />
      <div className="page-head">
        <div>
          <div className="eyebrow">Transkript-Bibliothek</div>
          <h1 className="title">Deine Lernquellen</h1>
          <p className="lead">{all.length} Transkripte · {formatNumber(all.reduce((a, t) => a + t.word_count, 0))} Wörter. Jede Quelle mit Analyse, Originaltext und Belegstellen.</p>
        </div>
        <Link href="/import" className="btn btn-primary btn-lg"><FileUp /> Importieren</Link>
      </div>

      <Suspense>
        <FilterBar
          placeholder="Titel, Thema oder Inhalt durchsuchen …"
          groups={[
            { param: "category", select: true, label: "Alle Kategorien", options: CATEGORIES.map((c) => ({ value: c.slug, label: c.name })) },
            { param: "status", options: [
              { value: "done", label: "Analysiert", count: count("done") },
              { value: "processing", label: "In Analyse", count: count("processing") },
              { value: "queued", label: "Warteschlange", count: count("queued") },
              { value: "error", label: "Fehler", count: count("error") },
            ] },
          ]}
        />
      </Suspense>

      <div className="card">
        {rows.length === 0 ? (
          <div className="empty">
            <h3>{all.length ? "Keine Treffer" : "Deine Bibliothek ist noch leer"}</h3>
            <p className="small">{all.length ? "Passe Suche oder Filter an." : "Importiere dein erstes YouTube-Transkript."}</p>
            {!all.length && <Link href="/import" className="btn btn-primary">Transkript importieren</Link>}
          </div>
        ) : (
          <div className="list stagger">
            {rows.map((t, i) => (
              <Link key={t.id} href={`/library/${t.id}`} className="list-row" style={{ ["--i" as string]: Math.min(i, 12) }}>
                <div style={{ minWidth: 0 }}>
                  <div className="list-title">{t.title}</div>
                  <div className="list-meta">
                    <span>{formatDate(t.created_at)}</span>
                    <span className="sep" /><span>{SOURCE_LABEL[t.source_type]}</span>
                    <span className="sep" /><span>~{spokenMinutes(t.word_count)} Min.</span>
                    {t.youtube_id && <><span className="sep" /><span className="row" style={{ gap: 4 }}><Link2 size={12} />{t.channel || "YouTube"}</span></>}
                    {t.topic && <><span className="sep" /><span>{t.topic}</span></>}
                  </div>
                  {t.status === "error" && <div className="small" style={{ color: "var(--err)", marginTop: 6 }}>{t.error}</div>}
                  {t.status === "processing" && <div className="progress-line" />}
                </div>
                <div className="row">
                  {t.primary_category && <span className="badge">{categoryName(t.primary_category)}</span>}
                  {t.difficulty && t.difficulty !== "unknown" && <span className="badge">{DIFFICULTY_LABELS[t.difficulty]}</span>}
                  {t.item_count > 0 && <span className="badge badge-violet">{t.item_count} Erkenntnisse</span>}
                  <StatusBadge status={t.status} progress={t.progress} waiting={!hasKey} />
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
