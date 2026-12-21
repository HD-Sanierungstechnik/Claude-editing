import Link from "next/link";
import { ArrowRight, FileUp, KeyRound, Link2, Sparkles, TriangleAlert } from "lucide-react";
import { dashboardStats, listTranscripts } from "@/lib/queries";
import { getSettings } from "@/lib/settings";
import { categoryName, KIND_LABELS } from "@/lib/categories";
import { formatDate, formatNumber, spokenMinutes } from "@/lib/format";
import { StatusBadge } from "@/components/StatusBadge";
import { AutoRefresh } from "@/components/AutoRefresh";

export const dynamic = "force-dynamic";

export default function Dashboard() {
  const s = dashboardStats();
  const recent = listTranscripts().slice(0, 6);
  const hasKey = !!getSettings().apiKey;
  const maxItems = Math.max(1, ...s.byCategory.map((c) => c.items));
  const hours = Math.round((spokenMinutes(s.words) / 60) * 10) / 10;
  const covered = s.byCategory.filter((c) => c.items > 0).length;

  return (
    <div className="page">
      <AutoRefresh active={s.pending > 0} />
      {!hasKey && (
        <div className="banner">
          <KeyRound />
          <div style={{ flex: 1 }}>
            <strong>Noch ein Schritt bis zur ersten Analyse.</strong>{" "}
            <span className="muted">Hinterlege deinen Claude-API-Schlüssel. Importieren kannst du schon jetzt – die Analyse startet automatisch.</span>
          </div>
          <Link href="/settings" className="btn btn-sm btn-primary">Schlüssel hinterlegen</Link>
        </div>
      )}

      <div className="page-head">
        <div>
          <div className="eyebrow">Dashboard</div>
          <h1 className="title">Dein Schnittwissen</h1>
          <p className="lead">
            {s.transcripts === 0
              ? "Lade dein erstes Tutorial-Transkript – das Studio macht daraus durchsuchbares, belegtes Fachwissen."
              : `${formatNumber(s.items)} Erkenntnisse aus ${s.transcripts} Transkripten · ca. ${hours} h Lernmaterial · ${covered} von ${s.byCategory.length} Kategorien abgedeckt.`}
          </p>
        </div>
        <div className="row">
          <Link href="/assistant" className="btn btn-lg"><Sparkles /> Frage stellen</Link>
          <Link href="/import" className="btn btn-lg btn-primary"><FileUp /> Transkript importieren</Link>
        </div>
      </div>

      <div className="grid grid-4 stagger">
        <Stat i={0} label="Transkripte" value={s.transcripts} note={s.pending ? `${s.pending} in Analyse` : `${s.analyzed} analysiert`} />
        <Stat i={1} label="Erkenntnisse" value={s.items} note={`${s.multiSource} mehrfach belegt`} />
        <Stat i={2} label="Fachbegriffe" value={s.terms} note="Begriffe & Werkzeuge" />
        <Stat i={3} label="Widersprüche" value={s.contradictions} note="als eigene Ansätze dokumentiert" />
      </div>

      <div className="section grid" style={{ gridTemplateColumns: "minmax(0,1.25fr) minmax(0,1fr)", gap: 18 }}>
        <div>
          <div className="section-head">
            <h2>Wissenskarte</h2>
            <Link href="/knowledge">Alle Kategorien →</Link>
          </div>
          <div className="card card-pad">
            <div className="stack" style={{ gap: 12 }}>
              {s.byCategory.map((c) => (
                <Link key={c.slug} href={`/knowledge/${c.slug}`} className="row" style={{ gap: 14 }}>
                  <span style={{ width: 170, fontSize: 13, color: c.items ? "var(--text)" : "var(--faint)" }}>{c.name}</span>
                  <div className="bar" style={{ flex: 1, marginTop: 0 }}>
                    <span style={{ width: `${(c.items / maxItems) * 100}%` }} />
                  </div>
                  <span className="mono small muted" style={{ width: 28, textAlign: "right" }}>{c.items}</span>
                </Link>
              ))}
            </div>
          </div>
        </div>

        <div>
          <div className="section-head">
            <h2>Zuletzt importiert</h2>
            <Link href="/library">Bibliothek →</Link>
          </div>
          <div className="card">
            {recent.length === 0 ? (
              <div className="empty">
                <h3>Noch keine Transkripte</h3>
                <p className="small">Kopiere ein YouTube-Transkript, füge es ein, klick auf „Analysieren“.</p>
                <Link href="/import" className="btn btn-primary">Erstes Transkript importieren <ArrowRight /></Link>
              </div>
            ) : (
              <div className="list">
                {recent.map((t) => (
                  <Link key={t.id} href={`/library/${t.id}`} className="list-row">
                    <div style={{ minWidth: 0 }}>
                      <div className="list-title">{t.title}</div>
                      <div className="list-meta">
                        <span>{formatDate(t.created_at)}</span>
                        {t.youtube_id && <><span className="sep" /><span className="row" style={{ gap: 4 }}><Link2 size={12} /> YouTube</span></>}
                        {t.item_count > 0 && <><span className="sep" /><span>{t.item_count} Erkenntnisse</span></>}
                      </div>
                    </div>
                    <StatusBadge status={t.status} progress={t.progress} waiting={!hasKey} />
                  </Link>
                ))}
              </div>
            )}
          </div>
          {s.errors > 0 && (
            <div className="note note-err" style={{ marginTop: 12 }}>
              <TriangleAlert /> {s.errors} Transkript(e) mit Fehler – in der <Link href="/library?status=error" style={{ textDecoration: "underline" }}>Bibliothek</Link> erneut analysieren.
            </div>
          )}
        </div>
      </div>

      {s.recentItems.length > 0 && (
        <div className="section">
          <div className="section-head">
            <h2>Neu gelernt</h2>
            <Link href="/knowledge">Wissensdatenbank →</Link>
          </div>
          <div className="grid grid-4 stagger">
            {s.recentItems.map((it, i) => (
              <Link key={it.id} href={`/knowledge/item/${it.id}`} className="card card-link cat-card" style={{ ["--i" as string]: i }}>
                <div className="eyebrow" style={{ fontSize: 10 }}>{categoryName(it.category)}</div>
                <div style={{ fontWeight: 500, marginTop: 8, lineHeight: 1.35 }}>{it.title}</div>
                <div className="row small muted" style={{ marginTop: 10 }}>
                  <span>{KIND_LABELS[it.kind] ?? it.kind}</span>
                  <span className="faint">·</span>
                  <span>{it.sources} {it.sources === 1 ? "Quelle" : "Quellen"}</span>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function Stat({ label, value, note, i }: { label: string; value: number; note: string; i: number }) {
  return (
    <div className="card stat" style={{ ["--i" as string]: i }}>
      <div className="eyebrow">{label}</div>
      <div className="stat-value">{formatNumber(value)}</div>
      <div className="stat-note">{note}</div>
    </div>
  );
}
