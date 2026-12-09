// Feste Wissenskategorien. Neue Kategorien hier ergänzen – die Datenbank
// übernimmt sie beim nächsten Start automatisch (siehe db.ts → seedCategories).

export interface Category {
  slug: string;
  name: string;
  description: string;
}

export const CATEGORIES: Category[] = [
  { slug: "cutting", name: "Cutting Techniques", description: "Schnittarten, Timing, J-/L-Cuts, Jump-Cuts, Match-Cuts, Rhythmus" },
  { slug: "cinematic", name: "Cinematic Editing", description: "Filmischer Look, Bildsprache, Pacing, Kamera-Feeling" },
  { slug: "storytelling", name: "Storytelling", description: "Dramaturgie, Hook, Spannungsbogen, Struktur, Emotion" },
  { slug: "transitions", name: "Transitions", description: "Übergänge zwischen Clips und Szenen" },
  { slug: "speed-ramping", name: "Speed Ramping", description: "Geschwindigkeitsrampen, Time Remapping" },
  { slug: "slow-motion", name: "Slow Motion", description: "Zeitlupe, Frameraten, Optical Flow, Interpolation" },
  { slug: "color-grading", name: "Color Grading", description: "Farbkorrektur, Looks, LUTs, Kontrast, Hauttöne" },
  { slug: "sound-design", name: "Sound Design", description: "Musik, SFX, Mix, Ducking, Atmo, Lautheit" },
  { slug: "motion-graphics", name: "Motion Graphics", description: "Animierte Grafiken, Keyframes, Easing, Templates" },
  { slug: "text-animation", name: "Text Animation", description: "Titel, Untertitel, Kinetic Typography" },
  { slug: "vfx", name: "Visual Effects", description: "Compositing, Tracking, Effekte, Cleanup" },
  { slug: "masking", name: "Masking", description: "Masken, Rotoscoping, Freistellen" },
  { slug: "social-media", name: "Social Media Editing", description: "Reels, Shorts, TikTok, Retention, Formate" },
  { slug: "commercial", name: "Commercial Editing", description: "Werbung, Produktvideos, Kundenprojekte, CTA" },
  { slug: "workflow", name: "Workflow & Productivity", description: "Organisation, Shortcuts, Export, Proxy, Effizienz" },
];

export const CATEGORY_SLUGS = CATEGORIES.map((c) => c.slug) as [string, ...string[]];

export function categoryName(slug: string | null | undefined): string {
  return CATEGORIES.find((c) => c.slug === slug)?.name ?? "Ohne Kategorie";
}

export const KIND_LABELS: Record<string, string> = {
  technique: "Technik",
  workflow: "Arbeitsablauf",
  tip: "Tipp",
  concept: "Konzept",
  tool: "Werkzeug",
  warning: "Fehler vermeiden",
};

export const DIFFICULTY_LABELS: Record<string, string> = {
  beginner: "Einsteiger",
  intermediate: "Fortgeschritten",
  advanced: "Profi",
  unknown: "Nicht eingestuft",
};

export const STATUS_LABELS: Record<string, string> = {
  queued: "In Warteschlange",
  processing: "Wird analysiert",
  done: "Analysiert",
  error: "Fehler",
};
