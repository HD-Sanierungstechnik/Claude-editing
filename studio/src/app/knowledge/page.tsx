import Link from "next/link";
import { Suspense } from "react";
import { categoryOverview, listItems, listTerms } from "@/lib/queries";
import { DIFFICULTY_LABELS, KIND_LABELS } from "@/lib/categories";
import { FilterBar } from "@/components/FilterBar";
import { ItemList } from "@/components/ItemList";

export const dynamic = "force-dynamic";

export default async function KnowledgePage({ searchParams }: { searchParams: Promise<Record<string, string | undefined>> }) {
  const sp = await searchParams;
  const cats = categoryOverview();
  const max = Math.max(1, ...cats.map((c) => c.items));
  const filtering = !!(sp.q || sp.kind || sp.difficulty);
  const items = filtering ? listItems({ q: sp.q, kind: sp.kind, difficulty: sp.difficulty }) : [];
  const terms = listTerms();

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <div className="eyebrow">Wissensdatenbank</div>
          <h1 className="title">Alles, was du gelernt hast</h1>
          <p className="lead">Quellenübergreifend geordnet. Gleiche Techniken werden zusammengeführt, abweichende Ansätze und Widersprüche bleiben getrennt sichtbar.</p>
        </div>
      </div>

      <Suspense>
        <FilterBar
          placeholder="Wissen durchsuchen – z. B. „Speed Ramp“, „LUT“, „J-Cut“ …"
          groups={[
            { param: "kind", options: Object.entries(KIND_LABELS).map(([value, label]) => ({ value, label })) },
            { param: "difficulty", select: true, label: "Jeder Schwierigkeitsgrad", options: Object.entries(DIFFICULTY_LABELS).filter(([k]) => k !== "unknown").map(([value, label]) => ({ value, label })) },
          ]}
        />
      </Suspense>

      {filtering ? (
        <ItemList items={items} showCategory />
      ) : (
        <>
          <div className="grid grid-3 stagger">
            {cats.map((c, i) => (
              <Link key={c.slug} href={`/knowledge/${c.slug}`} className="card card-link cat-card" style={{ ["--i" as string]: i, opacity: c.items ? 1 : 0.6 }}>
                <div className="row between">
                  <h3>{c.name}</h3>
                  <span className="count">{c.items}</span>
                </div>
                <div className="small muted" style={{ marginTop: 4, minHeight: 38 }}>{c.description}</div>
                <div className="bar"><span style={{ width: `${(c.items / max) * 100}%` }} /></div>
                <div className="small faint" style={{ marginTop: 8 }}>{c.sources} {c.sources === 1 ? "Quelle" : "Quellen"}</div>
              </Link>
            ))}
          </div>

          {terms.length > 0 && (
            <div className="section">
              <div className="section-head"><h2>Glossar · Fachbegriffe & Werkzeuge</h2><span className="small muted">{terms.length}</span></div>
              <div className="card card-pad">
                <div className="grid grid-3" style={{ gap: "16px 28px" }}>
                  {terms.map((t) => (
                    <div key={t.id} style={{ minWidth: 0 }}>
                      <div className="row" style={{ gap: 8 }}>
                        <b style={{ fontWeight: 600 }}>{t.name}</b>
                        {t.sources > 1 && <span className="small faint mono">×{t.sources}</span>}
                      </div>
                      <div className="small muted">{t.explanation}</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
