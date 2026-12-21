import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft } from "lucide-react";
import { CATEGORIES } from "@/lib/categories";
import { getSynthesis, listItems } from "@/lib/queries";
import { getSynthesisSources } from "@/lib/assistant";
import { getSettings } from "@/lib/settings";
import { ItemList } from "@/components/ItemList";
import { SynthesisPanel } from "./SynthesisPanel";

export const dynamic = "force-dynamic";

export default async function CategoryPage({ params }: { params: Promise<{ category: string }> }) {
  const slug = (await params).category;
  const cat = CATEGORIES.find((c) => c.slug === slug);
  if (!cat) notFound();
  const items = listItems({ category: slug });
  const synthesis = getSynthesis(slug);

  return (
    <div className="page">
      <Link href="/knowledge" className="row small muted" style={{ gap: 6, marginBottom: 18 }}><ArrowLeft size={14} /> Wissensdatenbank</Link>
      <div className="page-head">
        <div>
          <div className="eyebrow">Kategorie</div>
          <h1 className="title">{cat.name}</h1>
          <p className="lead">{cat.description}</p>
        </div>
      </div>
      <SynthesisPanel
        category={slug}
        itemCount={items.length}
        synthesis={synthesis ? { ...synthesis, sources: getSynthesisSources(slug) } : null}
        hasKey={!!getSettings().apiKey}
      />
      <div className="section">
        <div className="section-head"><h2>Erkenntnisse</h2><span className="small muted">{items.length}</span></div>
        <ItemList items={items} />
      </div>
    </div>
  );
}
