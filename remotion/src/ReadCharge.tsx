import {AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {MONO, SERIF, TEXT} from './fonts';
import {ReelProps, Word} from './types';

// READCHARGE – Vorlage der E-Book-Dachmarke. Die 5 Anker (brands/ebook/identitaet.md):
// Ladebalken · Kicker · Serif-Hook mit Unterstreichung · Papier-Endcard „100 % geladen“ · Sound-Logo (kommt aus build.py).
// Maße für 1080 px Breite; bei 4K skaliert Remotion mit --scale.

const ease = Easing.bezier(0.16, 1, 0.3, 1);
const PAPER = '#F2EDE4';
const INK = '#141414';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const signal = (b: ReelProps['brand']) => b.colors?.signal ?? '#E5432D';

/** Layout je Format: x des Ladebalkens, Textstart, oberer/unterer Rand (Safe Zones). */
export const rcLayout = (width: number, height: number) => {
  const tall = height > width;
  return {
    barX: Math.round(width * 0.067),
    textX: Math.round(width * 0.067) + 38,
    top: tall ? 250 : Math.round(height * 0.08),
    bottom: tall ? height - 420 : Math.round(height * 0.9),
    right: tall ? 140 : Math.round(width * 0.08),
  };
};

// 1 – Ladebalken: füllt sich über die Inhaltslänge, auf der Endcard voll.
export const ChargeBar: React.FC<{brand: ReelProps['brand']; contentSec: number; onPaper?: boolean}> = ({brand, contentSec, onPaper}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const L = rcLayout(width, height);
  const p = onPaper ? 1 : Math.min(frame / Math.max(contentSec * fps, 1), 1);
  const intro = interpolate(frame, [0, 10], [0, 1], {...clamp, easing: ease});
  const h = L.bottom - L.top;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: L.barX, top: L.top, width: 8, height: h * intro, borderRadius: 4,
        background: onPaper ? 'rgba(20,20,20,0.12)' : 'rgba(255,255,255,0.22)'}} />
      <div style={{position: 'absolute', left: L.barX, top: L.top, width: 8, height: h * p * intro, borderRadius: 4,
        background: signal(brand), boxShadow: `0 0 18px ${signal(brand)}88`}} />
    </AbsoluteFill>
  );
};

// 2 – Kicker oben links (Mono), steht die ersten Sekunden.
export const Kicker: React.FC<{text: string; onPaper?: boolean; holdSec?: number}> = ({text, onPaper, holdSec = 2.6}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const L = rcLayout(width, height);
  const f1 = Math.max((holdSec ?? 2.6) * fps, 20);
  const op = interpolate(frame, [2, 10, f1 - 8, f1], [0, 1, 1, onPaper ? 1 : 0], clamp);
  return (
    <div style={{position: 'absolute', left: L.textX, top: L.top + 6, fontFamily: MONO, fontSize: 30, letterSpacing: '0.06em',
      color: onPaper ? 'rgba(20,20,20,0.62)' : 'rgba(255,255,255,0.78)', opacity: op, textShadow: onPaper ? 'none' : '0 2px 10px rgba(0,0,0,0.5)'}}>
      {text}
    </div>
  );
};

// 3 – Serif-Hook links am Ladebalken; das Schlüsselwort wird live unterstrichen (Ressort-Akzent).
export const SerifHook: React.FC<{text: string; underline?: string | null; brand: ReelProps['brand']; durationInFrames: number; size?: number}> = ({
  text, underline, brand, durationInFrames, size = 86,
}) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const L = rcLayout(width, height);
  const inP = interpolate(frame, [0, 9], [0, 1], {...clamp, easing: ease});
  const outP = interpolate(frame, [durationInFrames - 7, durationInFrames], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
  const line = interpolate(frame, [10, 22], [0, 1], {...clamp, easing: ease});
  const key = (underline ?? '').toLowerCase();
  const parts = key ? text.split(new RegExp(`(${key.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'i')) : [text];
  return (
    <div style={{position: 'absolute', left: L.textX, right: L.right, top: L.top + 60, overflow: 'hidden', paddingBottom: 20}}>
      <div style={{transform: `translateY(${(1 - inP) * 60 - outP * 30}%)`, opacity: 1 - outP, fontFamily: SERIF, fontSize: size,
        lineHeight: 1.06, letterSpacing: '-0.015em', color: '#fff', textShadow: '0 4px 28px rgba(0,0,0,0.55)', textWrap: 'balance' as never}}>
        {parts.map((pt, i) =>
          pt.toLowerCase() === key && key ? (
            <span key={i} style={{backgroundImage: `linear-gradient(${brand.accent}, ${brand.accent})`, backgroundRepeat: 'no-repeat',
              backgroundPosition: '0 94%', backgroundSize: `${line * 100}% ${Math.round(size * 0.09)}px`}}>{pt}</span>
          ) : (
            <span key={i}>{pt}</span>
          ),
        )}
      </div>
    </div>
  );
};

// Untertitel: Inter SemiBold, normale Schreibung, 2 Wörter, Schlüsselwörter im Akzent.
const cleanW = (w: string) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
const chunk = (words: Word[], max: number): Word[][] => {
  const out: Word[][] = [];
  let cur: Word[] = [];
  words.forEach((w, i) => {
    cur.push(w);
    const next = words[i + 1];
    if (cur.length >= max || !next || next.start - w.end > 0.35 || /[.,!?;:]$/.test(w.text)) {
      out.push(cur);
      cur = [];
    }
  });
  return out;
};

export const RcCaptions: React.FC<ReelProps> = ({words, highlight, brand, captions}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const t = frame / fps;
  const chunks = chunk(words, captions.wordsPerChunk);
  const cur = chunks.find((c, i) => {
    const end = chunks[i + 1] ? Math.min(chunks[i + 1][0].start, c[c.length - 1].end + 0.5) : c[c.length - 1].end + 0.5;
    return t >= c[0].start && t < end;
  });
  if (!cur) return null;
  const s = spring({frame: frame - Math.round(cur[0].start * fps), fps, config: {damping: 14, stiffness: 240}, from: 0.9, to: 1});
  const hl = new Set(highlight.map(cleanW));
  const size = Math.round((captions.fontSize ?? 92) * 1.0);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: height * captions.position, transform: `translateY(-50%) scale(${s})`,
      textAlign: 'center', padding: `0 ${Math.round(width * 0.1)}px`, fontFamily: TEXT, fontSize: size, lineHeight: 1.12, color: '#fff',
      WebkitTextStroke: `${Math.round(size * 0.1)}px rgba(0,0,0,0.85)`, paintOrder: 'stroke fill', textShadow: '0 6px 22px rgba(0,0,0,0.55)'}}>
      {cur.map((w, i) => (
        <span key={i} style={{color: hl.has(cleanW(w.text)) || /\d/.test(w.text) ? brand.accent : '#fff', margin: '0 0.14em'}}>
          {w.text.replace(/[.,;:]+$/, '')}
        </span>
      ))}
    </div>
  );
};

// 4 – Papier-Endcard: „100 % geladen“, Cover (falls vorhanden), ein Satz, ein CTA, Handle.
export const RcEndCard: React.FC<{title: string; subtitle: string; brand: ReelProps['brand']; cover?: string | null; kicker?: string | null}> = ({
  title, subtitle, brand, cover, kicker,
}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const L = rcLayout(width, height);
  const bg = interpolate(frame, [0, 7], [0, 1], {...clamp, easing: ease});
  const up = (d: number) => spring({frame: frame - d, fps, config: {damping: 16, stiffness: 140}});
  const tall = height > width;
  const coverW = tall ? 470 : Math.round(height * 0.42);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{backgroundColor: PAPER, opacity: bg}} />
      {/* feine Papierstruktur */}
      <AbsoluteFill style={{opacity: bg * 0.5, backgroundImage: 'radial-gradient(rgba(20,20,20,0.05) 1px, transparent 1.2px)', backgroundSize: '6px 6px'}} />
      <ChargeBar brand={brand} contentSec={1} onPaper />
      <div style={{position: 'absolute', left: L.textX, top: L.top + 6, fontFamily: MONO, fontSize: 30, letterSpacing: '0.06em', color: signal(brand), opacity: up(2)}}>
        100 % GELADEN
      </div>
      <div style={{position: 'absolute', left: L.textX, right: L.right, top: L.top + 90, bottom: height - L.bottom,
        display: 'flex', flexDirection: tall ? 'column' : 'row', alignItems: tall ? 'flex-start' : 'center', justifyContent: cover ? 'flex-start' : 'center', gap: tall ? 56 : 70}}>
        {cover ? (
          <Img src={staticFile(cover)} style={{width: coverW, borderRadius: 6, transform: `translateY(${(1 - up(4)) * 80}px) rotate(-3deg)`,
            opacity: up(4), boxShadow: '0 30px 60px -20px rgba(0,0,0,0.45), 0 2px 0 rgba(0,0,0,0.08)'}} />
        ) : null}
        <div style={{display: 'flex', flexDirection: 'column', gap: 40, opacity: up(8), transform: `translateY(${(1 - up(8)) * 60}px)`}}>
          <div style={{fontFamily: SERIF, fontSize: tall ? (cover ? 70 : 112) : 64, lineHeight: 1.04, color: INK, letterSpacing: '-0.02em', maxWidth: 820, textWrap: 'balance' as never}}>{title}</div>
          <div style={{alignSelf: 'flex-start', background: INK, color: PAPER, fontFamily: TEXT, fontSize: 44, padding: '20px 40px', borderRadius: 999,
            transform: `scale(${1 + 0.03 * Math.sin((frame / fps) * Math.PI * 2)})`}}>{subtitle} →</div>
        </div>
      </div>
      <div style={{position: 'absolute', left: L.textX, top: L.bottom - 40, fontFamily: MONO, fontSize: 30, letterSpacing: '0.06em', color: 'rgba(20,20,20,0.55)', opacity: up(12)}}>
        {brand.handle ?? brand.name}{kicker ? `  ·  ${kicker.split('·').slice(-1)[0].trim()}` : ''}
      </div>
    </AbsoluteFill>
  );
};
