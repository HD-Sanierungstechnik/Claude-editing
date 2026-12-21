"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { Check, Download, HardDrive, KeyRound, Loader2 } from "lucide-react";

interface Props {
  initial: { keyMasked: string | null; keySource: "env" | "app" | null; analysisModel: string; assistantModel: string; effort: string; outputLanguage: string };
  models: { id: string; label: string; note: string }[];
  dataDir: string;
  stats: { transcripts: number; items: number };
}

export function SettingsClient({ initial, models, dataDir, stats }: Props) {
  const router = useRouter();
  const [key, setKey] = useState("");
  const [cfg, setCfg] = useState(initial);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  async function save(body: Record<string, string>) {
    setBusy(true); setMsg(null);
    const res = await fetch("/api/settings", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const data = await res.json();
    setBusy(false);
    setMsg(res.ok ? { ok: true, text: "Gespeichert." } : { ok: false, text: data.error });
    if (res.ok) { setKey(""); router.refresh(); }
  }

  return (
    <div className="stack" style={{ gap: 16 }}>
      <div className="card card-pad">
        <div className="row" style={{ gap: 10, marginBottom: 6 }}><KeyRound size={17} color="var(--accent)" /><h2>Claude API</h2></div>
        <p className="small muted" style={{ marginTop: 0 }}>
          Für Analyse und Assistent wird die Claude API von Anthropic genutzt. Schlüssel erstellen unter console.anthropic.com → API Keys (Abrechnung nach Verbrauch).
        </p>
        <div className="row" style={{ margin: "14px 0" }}>
          {cfg.keyMasked
            ? <span className="badge badge-ok"><Check /> Verbunden · <span className="mono">{initial.keyMasked}</span>{initial.keySource === "env" ? " · aus .env" : ""}</span>
            : <span className="badge badge-err">Kein Schlüssel hinterlegt</span>}
        </div>
        <div className="row">
          <input className="input mono" type="password" autoComplete="off" placeholder="sk-ant-…" value={key} onChange={(e) => setKey(e.target.value)} />
          <button className="btn btn-primary" disabled={!key.trim() || busy} onClick={() => save({ apiKey: key })}>{busy ? <Loader2 className="spin" /> : null} Prüfen & speichern</button>
          {initial.keySource === "app" && <button className="btn btn-ghost" disabled={busy} onClick={() => save({ apiKey: "" })}>Entfernen</button>}
        </div>
        <div className="hint">Der Schlüssel wird nur lokal in deiner Datenbank gespeichert und nie an den Browser zurückgegeben.</div>
      </div>

      <div className="card card-pad">
        <h2 style={{ marginBottom: 16 }}>Modelle & Qualität</h2>
        <div className="grid grid-2">
          <div className="field">
            <label className="label">Analyse & Wissensseiten</label>
            <select className="select" value={cfg.analysisModel} onChange={(e) => setCfg({ ...cfg, analysisModel: e.target.value })}>
              {models.map((m) => <option key={m.id} value={m.id}>{m.label}</option>)}
            </select>
            <div className="hint">{models.find((m) => m.id === cfg.analysisModel)?.note}</div>
          </div>
          <div className="field">
            <label className="label">Wissensassistent</label>
            <select className="select" value={cfg.assistantModel} onChange={(e) => setCfg({ ...cfg, assistantModel: e.target.value })}>
              {models.map((m) => <option key={m.id} value={m.id}>{m.label}</option>)}
            </select>
            <div className="hint">{models.find((m) => m.id === cfg.assistantModel)?.note}</div>
          </div>
          <div className="field">
            <label className="label">Analyse-Gründlichkeit</label>
            <select className="select" value={cfg.effort} onChange={(e) => setCfg({ ...cfg, effort: e.target.value })}>
              <option value="medium">Zügig</option>
              <option value="high">Gründlich (empfohlen)</option>
              <option value="xhigh">Maximal gründlich</option>
            </select>
          </div>
          <div className="field">
            <label className="label">Sprache des extrahierten Wissens</label>
            <select className="select" value={cfg.outputLanguage} onChange={(e) => setCfg({ ...cfg, outputLanguage: e.target.value })}>
              <option>Deutsch</option><option>Englisch</option>
            </select>
            <div className="hint">Zitate bleiben immer in der Originalsprache.</div>
          </div>
        </div>
        <button className="btn" disabled={busy} onClick={() => save({ analysisModel: cfg.analysisModel, assistantModel: cfg.assistantModel, effort: cfg.effort, outputLanguage: cfg.outputLanguage })}>Speichern</button>
      </div>

      <div className="card card-pad">
        <div className="row" style={{ gap: 10, marginBottom: 6 }}><HardDrive size={17} color="var(--accent)" /><h2>Daten & Sicherung</h2></div>
        <p className="small muted" style={{ marginTop: 0 }}>{stats.transcripts} Transkripte und {stats.items} Erkenntnisse dauerhaft gespeichert in <span className="mono">{dataDir}</span> (SQLite + Originaldateien).</p>
        <a className="btn" href="/api/export"><Download /> Komplette Wissensdatenbank exportieren (JSON)</a>
      </div>

      {msg && <div className="toast" style={{ borderColor: msg.ok ? "rgba(95,211,154,.4)" : "rgba(255,122,107,.4)" }}>{msg.text}</div>}
    </div>
  );
}
