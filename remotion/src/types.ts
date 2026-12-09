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
  brand: {primary: string; accent: string; textColor: string; logo: string | null; name: string};
  captions: {wordsPerChunk: number; position: number};
};
