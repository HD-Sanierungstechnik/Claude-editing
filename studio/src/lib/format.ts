// Reine Formatierungsfunktionen – auch im Browser nutzbar.

export function formatSeconds(s: number): string {
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = Math.floor(s % 60);
  const mm = h ? String(m).padStart(2, "0") : String(m);
  return (h ? `${h}:` : "") + `${mm}:${String(sec).padStart(2, "0")}`;
}

export function formatDate(iso: string | null | undefined): string {
  if (!iso) return "–";
  const d = new Date(iso.replace(" ", "T") + (iso.includes("Z") ? "" : "Z"));
  return d.toLocaleDateString("de-DE", { day: "2-digit", month: "short", year: "numeric" });
}

export function formatNumber(n: number): string {
  return n.toLocaleString("de-DE");
}

export function youtubeLink(id: string, seconds?: number | null): string {
  return `https://www.youtube.com/watch?v=${id}${seconds != null ? `&t=${Math.max(0, Math.floor(seconds))}s` : ""}`;
}

/** Lesedauer eines Videos grob aus der Wortzahl schätzen (~150 Wörter/Minute gesprochen). */
export function spokenMinutes(words: number): number {
  return Math.max(1, Math.round(words / 150));
}
