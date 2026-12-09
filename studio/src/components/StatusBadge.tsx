import { STATUS_LABELS } from "@/lib/categories";

export function StatusBadge({ status, progress, waiting }: { status: string; progress?: string | null; waiting?: boolean }) {
  if (status === "queued" && waiting) return <span className="badge"><span className="status-dot" />Wartet auf API-Schlüssel</span>;
  const cls = status === "done" ? "badge-ok" : status === "error" ? "badge-err" : status === "processing" ? "badge-accent" : "";
  return (
    <span className={`badge ${cls}`} title={progress ?? undefined}>
      <span className={`status-dot ${status === "processing" || status === "queued" ? "live" : ""}`} />
      {status === "processing" && progress ? progress : STATUS_LABELS[status] ?? status}
    </span>
  );
}
