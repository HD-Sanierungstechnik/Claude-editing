import Link from "next/link";
import { CircleHelp, GitCompareArrows, Waypoints } from "lucide-react";
import type { ItemSummary } from "@/lib/queries";
import { categoryName, DIFFICULTY_LABELS, KIND_LABELS } from "@/lib/categories";

export function ItemList({ items, showCategory }: { items: ItemSummary[]; showCategory?: boolean }) {
  if (!items.length) return <div className="card empty"><h3>Keine Erkenntnisse gefunden</h3><p className="small">Importiere passende Transkripte oder ändere die Filter.</p></div>;
  return (
    <div className="card list stagger">
      {items.map((it, i) => (
        <Link key={it.id} href={`/knowledge/item/${it.id}`} className="list-row" style={{ ["--i" as string]: Math.min(i, 14) }}>
          <div style={{ minWidth: 0 }}>
            <div className="list-title">{it.title}</div>
            <div className="small" style={{ color: "var(--text-2)", marginTop: 3, overflow: "hidden", textOverflow: "ellipsis", display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical" }}>{it.summary}</div>
          </div>
          <div className="row wrap" style={{ justifyContent: "flex-end", maxWidth: 360, gap: 6 }}>
            {showCategory && <span className="badge">{categoryName(it.category)}</span>}
            <span className="badge">{KIND_LABELS[it.kind] ?? it.kind}</span>
            {it.difficulty !== "unknown" && <span className="badge">{DIFFICULTY_LABELS[it.difficulty]}</span>}
            {it.sources > 1 && <span className="badge badge-violet"><Waypoints /> {it.sources}</span>}
            {it.contradictions > 0 && <span className="badge badge-err" title="Widersprüchliche Empfehlungen"><GitCompareArrows /> Widerspruch</span>}
            {it.variants > 0 && <span className="badge badge-violet" title="Unterschiedliche Ansätze"><GitCompareArrows /> {it.variants} Ansätze</span>}
            {it.unclear > 0 && <span className="badge badge-accent"><CircleHelp /> unklar</span>}
          </div>
        </Link>
      ))}
    </div>
  );
}
