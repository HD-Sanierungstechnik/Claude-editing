export type Word = {text: string; start: number; end: number};

/** Fakten-Label (z. B. „85 % Feuchte“), erscheint zur Sekunde start */
export type Label = {text: string; start: number; durationSec: number; x: number; y: number; color: string | null};

export type ReelProps = {
  /** Pfad relativ zu remotion/public, z. B. "jobs/2026-12-08-bad/cut.mp4" */
  video: string;
  durationInFrames: number;
  fps: number;
  width: number;
  height: number;
  /** Wort-Zeitstempel in Sekunden (aus Whisper) */
  words: Word[];
  /** Wörter, die farbig hervorgehoben werden (klein geschrieben) */
  highlight: string[];
  hook: {text: string; durationSec: number} | null;
  cta: {title: string; subtitle: string; durationSec: number} | null;
  brand: {primary: string; accent: string; textColor: string; logo: string | null; name: string};
  captions: {wordsPerChunk: number; position: number; fontSize?: number};
  labels?: Label[];
  /** Layout je Format (von build.py gesetzt) */
  layout?: {hookTop: number; hookSize: number};
  /** Kinetische Titel / Bauchbinden: Zeit in Sekunden */
  titles?: Title[];
};

export type Title = {
  text: string;
  sub?: string;
  from: number;
  to: number;
  /** center = großer Kapiteltitel, lower = Bauchbinde unten links, kicker = kleine Zeile oben */
  style?: 'center' | 'lower' | 'kicker';
};
