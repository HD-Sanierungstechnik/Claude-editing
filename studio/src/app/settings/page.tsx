import { getSettings, maskKey, MODELS } from "@/lib/settings";
import { DATA_DIR } from "@/lib/db";
import { dashboardStats } from "@/lib/queries";
import { SettingsClient } from "./SettingsClient";

export const dynamic = "force-dynamic";

export default function SettingsPage() {
  const s = getSettings();
  const stats = dashboardStats();
  return (
    <div className="page page-narrow">
      <div className="page-head">
        <div>
          <div className="eyebrow">Einstellungen</div>
          <h1 className="title">Studio konfigurieren</h1>
          <p className="lead">KI-Verbindung, Modelle und Datensicherung.</p>
        </div>
      </div>
      <SettingsClient
        initial={{ keyMasked: maskKey(s.apiKey), keySource: s.apiKeySource, analysisModel: s.analysisModel, assistantModel: s.assistantModel, effort: s.effort, outputLanguage: s.outputLanguage }}
        models={MODELS.map((m) => ({ ...m }))}
        dataDir={DATA_DIR}
        stats={{ transcripts: stats.transcripts, items: stats.items }}
      />
    </div>
  );
}
