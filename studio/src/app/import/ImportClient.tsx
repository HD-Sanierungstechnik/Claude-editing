"use client";
import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { ArrowUpRight, CheckCircle2, CopyCheck, FileText, Link2, Loader2, UploadCloud, Wand2, X } from "lucide-react";
import { StatusBadge } from "@/components/StatusBadge";

const ACCEPT = ".txt,.md,.markdown,.pdf,.docx,.srt,.vtt";
const MAX_MB = 50;

interface Staged { key: string; file: File; youtubeUrl: string }
interface Job {
  key: string;
  label: string;
  state: "uploading" | "created" | "duplicate" | "failed";
  id?: number;
  title?: string;
  message?: string;
  status?: string;
  progress?: string | null;
  error?: string | null;
}

function ext(name: string) { return name.split(".").pop()?.toUpperCase().slice(0, 4) ?? ""; }
function looksTimed(text: string) { return (text.match(/^\s*\[?(\d{1,2}:)?\d{1,2}:\d{2}\]?/gm) ?? []).length >= 3; }

export function ImportClient({ hasKey }: { hasKey: boolean }) {
  const [text, setText] = useState("");
  const [title, setTitle] = useState("");
  const [yt, setYt] = useState("");
  const [staged, setStaged] = useState<Staged[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [over, setOver] = useState(false);
  const [busy, setBusy] = useState(false);
  const [toast, setToast] = useState<string | null>(null);
  const fileInput = useRef<HTMLInputElement>(null);

  const words = text.trim() ? text.trim().split(/\s+/).length : 0;

  const updateJob = (key: string, patch: Partial<Job>) => setJobs((js) => js.map((j) => (j.key === key ? { ...j, ...patch } : j)));

  async function send(form: FormData, key: string) {
    try {
      const res = await fetch("/api/transcripts", { method: "POST", body: form });
      const data = await res.json();
      if (!res.ok) return updateJob(key, { state: "failed", message: data.error ?? "Fehler beim Import" });
      updateJob(key, {
        state: data.status === "duplicate" ? "duplicate" : "created",
        id: data.id, title: data.title, status: data.status === "duplicate" ? undefined : "queued",
      });
    } catch {
      updateJob(key, { state: "failed", message: "Keine Verbindung zum Server." });
    }
  }

  async function analyzePaste() {
    if (words < 30 || busy) return;
    setBusy(true);
    const key = crypto.randomUUID();
    setJobs((js) => [{ key, label: title || text.trim().slice(0, 70) + "…", state: "uploading" }, ...js]);
    const form = new FormData();
    form.set("text", text);
    if (title.trim()) form.set("title", title.trim());
    if (yt.trim()) form.set("youtubeUrl", yt.trim());
    await send(form, key);
    setText(""); setTitle(""); setYt("");
    setBusy(false);
  }

  function addFiles(list: FileList | File[]) {
    const accepted: Staged[] = [];
    const rejected: string[] = [];
    for (const f of Array.from(list)) {
      const ok = ACCEPT.split(",").some((e) => f.name.toLowerCase().endsWith(e));
      if (!ok) rejected.push(`${f.name} (Format)`);
      else if (f.size > MAX_MB * 1024 * 1024) rejected.push(`${f.name} (> ${MAX_MB} MB)`);
      else accepted.push({ key: crypto.randomUUID(), file: f, youtubeUrl: "" });
    }
    if (rejected.length) setToast(`Nicht übernommen: ${rejected.join(", ")}`);
    setStaged((s) => [...s, ...accepted]);
  }

  async function importFiles() {
    if (!staged.length || busy) return;
    setBusy(true);
    const batch = staged;
    setStaged([]);
    setJobs((js) => [...batch.map((s) => ({ key: s.key, label: s.file.name, state: "uploading" as const })), ...js]);
    // nacheinander hochladen, damit große Dateien den Server nicht überlasten
    for (const s of batch) {
      const form = new FormData();
      form.set("file", s.file);
      if (s.youtubeUrl.trim()) form.set("youtubeUrl", s.youtubeUrl.trim());
      await send(form, s.key);
    }
    setBusy(false);
  }

  // Status der Analysen live verfolgen
  const poll = useCallback(async () => {
    const ids = jobs.filter((j) => j.id && j.state === "created" && (j.status === "queued" || j.status === "processing")).map((j) => j.id);
    if (!ids.length) return;
    const res = await fetch(`/api/status?ids=${ids.join(",")}`);
    if (!res.ok) return;
    const rows = (await res.json()) as { id: number; status: string; progress: string | null; error: string | null; title: string }[];
    setJobs((js) => js.map((j) => {
      const r = rows.find((x) => x.id === j.id);
      return r && j.state === "created" ? { ...j, status: r.status, progress: r.progress, error: r.error, title: r.title } : j;
    }));
  }, [jobs]);

  useEffect(() => {
    const t = setInterval(poll, 2500);
    return () => clearInterval(t);
  }, [poll]);

  useEffect(() => {
    if (!toast) return;
    const t = setTimeout(() => setToast(null), 5000);
    return () => clearTimeout(t);
  }, [toast]);

  return (
    <>
      <div className="import-grid">
        {/* Einfügen */}
        <div className="card paste">
          <div className="paste-head row between">
            <div>
              <h2>Transkript einfügen</h2>
              <div className="small muted" style={{ marginTop: 2 }}>Auf YouTube: „…mehr“ → „Transkript anzeigen“ → alles markieren und kopieren.</div>
            </div>
            {looksTimed(text) && <span className="badge badge-accent"><CheckCircle2 /> Zeitmarken erkannt</span>}
          </div>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            onKeyDown={(e) => { if ((e.metaKey || e.ctrlKey) && e.key === "Enter") analyzePaste(); }}
            placeholder={"0:00\nHey, heute zeige ich euch, wie ihr einen sauberen Speed Ramp baut …"}
            aria-label="Transkript-Text"
          />
          <div className="paste-meta">
            <input className="input" placeholder="Titel (optional – wird sonst erkannt)" value={title} onChange={(e) => setTitle(e.target.value)} />
            <div className="search" style={{ minWidth: 0 }}>
              <Link2 />
              <input className="input" style={{ height: "auto" }} placeholder="YouTube-Link (optional)" value={yt} onChange={(e) => setYt(e.target.value)} />
            </div>
          </div>
          <div className="paste-foot">
            <span className="small muted mono">{words.toLocaleString("de-DE")} Wörter</span>
            <span className="small faint" style={{ marginLeft: "auto" }}><span className="kbd">⌘</span> <span className="kbd">Enter</span></span>
            <button className="btn btn-primary" onClick={analyzePaste} disabled={words < 30 || busy}>
              {busy ? <Loader2 className="spin" /> : <Wand2 />} Analysieren
            </button>
          </div>
        </div>

        {/* Dateien */}
        <div className="stack" style={{ gap: 14 }}>
          <label
            className={`drop ${over ? "over" : ""}`}
            onDragOver={(e) => { e.preventDefault(); setOver(true); }}
            onDragLeave={() => setOver(false)}
            onDrop={(e) => { e.preventDefault(); setOver(false); addFiles(e.dataTransfer.files); }}
          >
            <input ref={fileInput} type="file" multiple accept={ACCEPT} hidden onChange={(e) => { if (e.target.files) addFiles(e.target.files); e.target.value = ""; }} />
            <div className="drop-icon"><UploadCloud /></div>
            <div style={{ fontWeight: 500 }}>Dateien hierher ziehen</div>
            <div className="small muted" style={{ marginTop: 4 }}>oder klicken · mehrere gleichzeitig · bis {MAX_MB} MB je Datei</div>
            <div className="formats">{["TXT", "PDF", "DOCX", "MD", "SRT", "VTT"].map((f) => <span key={f}>{f}</span>)}</div>
          </label>

          {staged.length > 0 && (
            <div className="card card-pad" style={{ paddingTop: 8, paddingBottom: 14 }}>
              {staged.map((s) => (
                <div key={s.key} className="file-row">
                  <div className="file-ico">{ext(s.file.name)}</div>
                  <div style={{ minWidth: 0 }}>
                    <div className="list-title" style={{ fontSize: 13.5 }}>{s.file.name}</div>
                    <input
                      className="input" style={{ marginTop: 6, padding: "6px 10px", fontSize: 12.5 }}
                      placeholder="YouTube-Link (optional)" value={s.youtubeUrl}
                      onChange={(e) => setStaged((st) => st.map((x) => (x.key === s.key ? { ...x, youtubeUrl: e.target.value } : x)))}
                    />
                  </div>
                  <button className="btn btn-ghost btn-sm" aria-label="Entfernen" onClick={() => setStaged((st) => st.filter((x) => x.key !== s.key))}><X /></button>
                </div>
              ))}
              <button className="btn btn-primary" style={{ width: "100%", marginTop: 14 }} onClick={importFiles} disabled={busy}>
                <Wand2 /> {staged.length} {staged.length === 1 ? "Datei" : "Dateien"} importieren & analysieren
              </button>
            </div>
          )}

          <div className="card card-pad small muted">
            <div className="row" style={{ gap: 8, color: "var(--text-2)", fontWeight: 500, marginBottom: 6 }}><FileText size={15} /> Was passiert nach dem Klick?</div>
            Der Text wird bereinigt (Zeitmarken bleiben als Sprungpunkte erhalten), auf Duplikate geprüft und dauerhaft gespeichert.
            Claude extrahiert dann Techniken, Arbeitsschritte, Tipps und Fachbegriffe – jede Erkenntnis mit wörtlichem Zitat als Beleg.
            {!hasKey && <div className="note" style={{ marginTop: 12 }}>Noch kein API-Schlüssel: Import funktioniert, die Analyse startet, sobald du ihn in den <Link href="/settings" style={{ textDecoration: "underline" }}>Einstellungen</Link> hinterlegst.</div>}
          </div>
        </div>
      </div>

      {jobs.length > 0 && (
        <div className="section">
          <div className="section-head"><h2>Diese Sitzung</h2><Link href="/library">Zur Bibliothek →</Link></div>
          <div className="card list">
            {jobs.map((j) => (
              <div key={j.key} className="list-row">
                <div style={{ minWidth: 0 }}>
                  <div className="list-title">{j.title ?? j.label}</div>
                  <div className="list-meta">
                    {j.state === "uploading" && <span>Wird hochgeladen und gelesen …</span>}
                    {j.state === "failed" && <span style={{ color: "var(--err)" }}>{j.message}</span>}
                    {j.state === "duplicate" && <span className="row" style={{ gap: 6 }}><CopyCheck size={13} /> Bereits in deiner Bibliothek – nicht doppelt gespeichert.</span>}
                    {j.state === "created" && j.status === "error" && <span style={{ color: "var(--err)" }}>{j.error}</span>}
                    {j.state === "created" && j.status === "done" && <span>Analyse abgeschlossen</span>}
                    {j.state === "created" && (j.status === "queued" || j.status === "processing") && <span>Gespeichert · Analyse läuft im Hintergrund, du kannst weiter importieren.</span>}
                  </div>
                  {j.state === "created" && j.status === "processing" && <div className="progress-line" />}
                </div>
                <div className="row">
                  {j.state === "uploading" && <span className="badge"><Loader2 className="spin" /> Upload</span>}
                  {j.state === "created" && j.status && <StatusBadge status={j.status} progress={j.progress} waiting={!hasKey} />}
                  {j.id && <Link className="btn btn-sm" href={`/library/${j.id}`}>Öffnen <ArrowUpRight /></Link>}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
      {toast && <div className="toast">{toast}</div>}
    </>
  );
}
