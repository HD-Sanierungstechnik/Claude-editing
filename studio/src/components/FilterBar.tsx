"use client";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { Search } from "lucide-react";
import { useEffect, useState, useTransition } from "react";

export interface FilterOption { value: string; label: string; count?: number }

/** Suche + Filter-Chips, Zustand steht in der URL (teil- und verlinkbar). */
export function FilterBar({ placeholder, groups }: { placeholder: string; groups: { param: string; options: FilterOption[]; select?: boolean; label?: string }[] }) {
  const router = useRouter();
  const path = usePathname();
  const params = useSearchParams();
  const [q, setQ] = useState(params.get("q") ?? "");
  const [, start] = useTransition();

  const set = (key: string, value: string | null) => {
    const p = new URLSearchParams(params.toString());
    if (value) p.set(key, value); else p.delete(key);
    start(() => router.replace(`${path}${p.toString() ? `?${p}` : ""}`, { scroll: false }));
  };

  useEffect(() => {
    const t = setTimeout(() => { if ((params.get("q") ?? "") !== q) set("q", q.trim() || null); }, 250);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q]);

  return (
    <div className="stack" style={{ gap: 12, marginBottom: 18 }}>
      <div className="toolbar" style={{ marginBottom: 0 }}>
        <div className="search">
          <Search />
          <input className="input" value={q} onChange={(e) => setQ(e.target.value)} placeholder={placeholder} aria-label="Suchen" />
        </div>
        {groups.filter((g) => g.select).map((g) => (
          <select key={g.param} className="select" style={{ width: 220, height: 40 }} value={params.get(g.param) ?? ""} onChange={(e) => set(g.param, e.target.value || null)} aria-label={g.label}>
            <option value="">{g.label ?? "Alle"}</option>
            {g.options.map((o) => <option key={o.value} value={o.value}>{o.label}{o.count != null ? ` (${o.count})` : ""}</option>)}
          </select>
        ))}
      </div>
      {groups.filter((g) => !g.select).map((g) => (
        <div key={g.param} className="chips">
          <button className={`chip ${!params.get(g.param) ? "on" : ""}`} onClick={() => set(g.param, null)}>Alle</button>
          {g.options.map((o) => (
            <button key={o.value} className={`chip ${params.get(g.param) === o.value ? "on" : ""}`} onClick={() => set(g.param, params.get(g.param) === o.value ? null : o.value)}>
              {o.label}{o.count != null && <span className="n">{o.count}</span>}
            </button>
          ))}
        </div>
      ))}
    </div>
  );
}
