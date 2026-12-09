"use client";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import Link from "next/link";
import type { Source } from "@/lib/assistant";
import { formatSeconds } from "@/lib/format";

export function sourceHref(s: Source) {
  return `/library/${s.transcript_id}?ev=${s.evidence_id}#ev-${s.evidence_id}`;
}

/** Markdown mit klickbaren Quellenangaben [n] → Transkript-Textstelle. */
export function Markdown({ text, sources = [] }: { text: string; sources?: Source[] }) {
  const linked = text.replace(/\[(\d{1,3})\](?!\()/g, (m, n) => (sources.some((s) => s.n === Number(n)) ? `[${n}](#cite-${n})` : m));
  return (
    <div className="md">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          a: ({ href, children }) => {
            const m = href?.match(/^#cite-(\d+)$/);
            if (m) {
              const s = sources.find((x) => x.n === Number(m[1]));
              if (s) {
                const tip = `${s.item_title} · ${s.transcript_title}${s.seconds != null ? ` · ${formatSeconds(s.seconds)}` : ""}${s.quote ? `\n„${s.quote.slice(0, 180)}“` : ""}`;
                return <Link className="cite" href={sourceHref(s)} title={tip}>{s.n}</Link>;
              }
            }
            const external = href?.startsWith("http");
            return <a href={href} target={external ? "_blank" : undefined} rel={external ? "noreferrer" : undefined}>{children}</a>;
          },
        }}
      >
        {linked}
      </ReactMarkdown>
    </div>
  );
}
