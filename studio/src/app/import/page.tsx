import { ImportClient } from "./ImportClient";
import { getSettings } from "@/lib/settings";

export const dynamic = "force-dynamic";

export default function ImportPage() {
  return (
    <div className="page">
      <div className="page-head">
        <div>
          <div className="eyebrow">Transkript-Import</div>
          <h1 className="title">Neues Wissen aufnehmen</h1>
          <p className="lead">Transkript einfügen oder Dateien ablegen. Alles Weitere – Bereinigung, Analyse, Einordnung in deine Wissensdatenbank – läuft automatisch.</p>
        </div>
      </div>
      <ImportClient hasKey={!!getSettings().apiKey || !!process.env.STUDIO_FAKE_AI} />
    </div>
  );
}
