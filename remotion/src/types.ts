export type Word = {text: string; start: number; end: number};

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
  brand: {primary: string; accent: string; textColor: string; logo: string | null; name: string; handle?: string; colors?: Record<string, string>};
  captions: {wordsPerChunk: number; position: number; fontSize?: number};
  /** Layout je Format (von build.py gesetzt) */
  layout?: {hookTop: number; hookSize: number};
  /** Kinetische Titel / Bauchbinden: Zeit in Sekunden */
  titles?: Title[];
  /** 'readcharge' = Vorlage der E-Book-Dachmarke (Ladebalken, Kicker, Serif-Hook, Papier-Endcard) */
  template?: 'default' | 'readcharge';
  /** Kicker oben links, z. B. "READCHARGE · Nº 014 · GELD" */
  kicker?: string | null;
  /** Wort im Hook, das live unterstrichen wird */
  underline?: string | null;
  /** Buchcover für die Endcard (Pfad relativ zu remotion/public) */
  cover?: string | null;
  /** Sekunden bis zur Endcard (Ladebalken erreicht dort 100 %) */
  contentSec?: number;
  /** Grafik-Bausteine (RcGraphics.tsx) */
  graphics?: {type: string; from: number; to: number; [k: string]: unknown}[];
  /** Sekunden, die der Kicker steht */
  kickerHold?: number;
};

export type Title = {
  text: string;
  sub?: string;
  from: number;
  to: number;
  /** center = großer Kapiteltitel, lower = Bauchbinde unten links, kicker = kleine Zeile oben */
  style?: 'center' | 'lower' | 'kicker';
};
