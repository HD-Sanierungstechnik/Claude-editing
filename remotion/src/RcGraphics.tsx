import {AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {MONO, SERIF, TEXT} from './fonts';
import {rcLayout} from './ReadCharge';
import {ReelProps} from './types';

// Grafik-Bausteine für text-first Videos der Marke READCHARGE (ohne Gesicht, ohne Stimme).
// Gesteuert über edit.json → "graphics": [{type, from, to, ...}]. Zeiten in Sekunden.
// Typen: sky (Sternenhimmel + Nordstern), chart (Kerzenchart), text (Serif-Tafel), stat (Zähler),
// rows (Tabelle), bars (Vergleichsbalken), cover (Buchcover), note (Quelle/Hinweis).

export type Graphic = {type: string; from: number; to: number; [k: string]: unknown};

const ease = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// deterministischer Zufall (gleiche Sterne in jedem Render)
const rand = (seed: number) => {
  let s = seed % 2147483647;
  return () => (s = (s * 16807) % 2147483647) / 2147483647;
};

const useWindow = (g: Graphic, fadeIn = 9, fadeOut = 7) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const f0 = Math.round(g.from * fps);
  const f1 = Math.round(g.to * fps);
  const local = frame - f0;
  const inP = interpolate(local, [0, fadeIn], [0, 1], {...clamp, easing: ease});
  const outP = interpolate(frame, [f1 - fadeOut, f1], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});
  return {active: frame >= f0 && frame <= f1, local, inP, outP, fps, frame};
};

const Sky: React.FC<{g: Graphic}> = ({g}) => {
  const {active, local, inP, outP, fps} = useWindow(g, 12, 10);
  const {width, height} = useVideoConfig();
  if (!active) return null;
  const r = rand(7);
  const t = local / fps;
  const stars = Array.from({length: 170}, () => ({x: r() * width, y: r() * height, s: 0.6 + r() * 2.4, p: r() * 6.28, d: 0.4 + r()}));
  const sx = ((g.starX as number) ?? 0.72) * width;
  const sy = ((g.starY as number) ?? 0.2) * height;
  const showStar = g.star !== false;
  const starIn = interpolate(local, [Math.round(((g.starAt as number) ?? 0.2) * fps), Math.round(((g.starAt as number) ?? 0.2) * fps) + 18], [0, 1], {...clamp, easing: ease});
  const lineTo = (g.lineTo as number) ?? 0;
  const lineP = lineTo ? interpolate(t, [(g.lineAt as number) ?? 0, ((g.lineAt as number) ?? 0) + 1.2], [0, 1], {...clamp, easing: ease}) : 0;
  const R = 150 * starIn;
  return (
    <AbsoluteFill style={{opacity: inP * (1 - outP)}}>
      <svg width={width} height={height}>
        <defs>
          <radialGradient id="glow">
            <stop offset="0" stopColor="#3DDC97" stopOpacity="0.45" />
            <stop offset="1" stopColor="#3DDC97" stopOpacity="0" />
          </radialGradient>
        </defs>
        {stars.map((s, i) => (
          <circle key={i} cx={s.x} cy={(s.y - t * 6 * s.d + height) % height} r={s.s}
            fill="#E8E6E1" opacity={0.25 + 0.45 * (0.5 + 0.5 * Math.sin(t * 1.3 * s.d + s.p))} />
        ))}
        {showStar ? (
          <g>
            <circle cx={sx} cy={sy} r={R * 2.6} fill="url(#glow)" />
            {lineTo ? <line x1={sx} y1={sy} x2={sx} y2={sy + (lineTo * height - sy) * lineP} stroke="#3DDC97" strokeOpacity={0.7} strokeWidth={3} strokeDasharray="10 12" /> : null}
            <path d={`M ${sx} ${sy - R} Q ${sx} ${sy} ${sx + R} ${sy} Q ${sx} ${sy} ${sx} ${sy + R} Q ${sx} ${sy} ${sx - R} ${sy} Q ${sx} ${sy} ${sx} ${sy - R} Z`}
              fill="#F2EDE4" transform={`rotate(${Math.sin(t * 0.4) * 2} ${sx} ${sy})`} />
            <circle cx={sx} cy={sy} r={9 * starIn} fill="#fff" />
          </g>
        ) : null}
      </svg>
    </AbsoluteFill>
  );
};

const Chart: React.FC<{g: Graphic}> = ({g}) => {
  const {active, local, inP, outP, fps} = useWindow(g, 10, 10);
  const {width, height} = useVideoConfig();
  if (!active) return null;
  const r = rand((g.seed as number) ?? 3);
  const n = 46;
  const vol = (g.volatility as number) ?? 1;
  let v = 0;
  const pts = Array.from({length: n}, (_, i) => {
    v += (r() - 0.48) * 60 * vol;
    const o = v;
    const c = v + (r() - 0.5) * 70 * vol;
    v = c;
    return {x: (i / (n - 1)) * width * 1.05 - 20, o, c, hi: Math.max(o, c) + r() * 30 * vol, lo: Math.min(o, c) - r() * 30 * vol};
  });
  const base = ((g.y as number) ?? 0.66) * height;
  const draw = interpolate(local, [0, ((g.drawSec as number) ?? 2.4) * fps], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const shown = Math.max(1, Math.floor(n * draw));
  const y = (val: number) => base - val * 0.8;
  const line = pts.slice(0, shown).map((p, i) => `${i ? 'L' : 'M'} ${p.x} ${y((p.o + p.c) / 2)}`).join(' ');
  return (
    <AbsoluteFill style={{opacity: inP * (1 - outP) * ((g.opacity as number) ?? 0.8)}}>
      <svg width={width} height={height}>
        {pts.slice(0, shown).map((p, i) => {
          const up = p.c >= p.o;
          const col = up ? '#3DDC97' : '#FF4D4D';
          return (
            <g key={i} opacity={0.75}>
              <line x1={p.x} x2={p.x} y1={y(p.hi)} y2={y(p.lo)} stroke={col} strokeWidth={2} />
              <rect x={p.x - 7} y={y(Math.max(p.o, p.c))} width={14} height={Math.max(3, Math.abs(p.c - p.o) * 0.8)} fill={col} />
            </g>
          );
        })}
        <path d={line} fill="none" stroke="#E8E6E1" strokeOpacity={0.55} strokeWidth={3} />
      </svg>
    </AbsoluteFill>
  );
};

/** Serif-Tafel links am Ladebalken; optional ein Wort live unterstreichen. */
const TextBlock: React.FC<{g: Graphic; brand: ReelProps['brand']}> = ({g, brand}) => {
  const {active, local, inP, outP} = useWindow(g);
  const {width, height} = useVideoConfig();
  if (!active) return null;
  const L = rcLayout(width, height);
  const size = (g.size as number) ?? 84;
  const text = String(g.text ?? '');
  const key = String(g.underline ?? '').toLowerCase();
  const line = interpolate(local, [10, 22], [0, 1], {...clamp, easing: ease});
  const parts = key ? text.split(new RegExp(`(${key.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'i')) : [text];
  const color = g.color === 'accent' ? brand.accent : g.color === 'red' ? '#FF4D4D' : '#F2EDE4';
  return (
    <div style={{position: 'absolute', left: L.textX, right: L.right, top: ((g.y as number) ?? 0.3) * height, overflow: 'hidden', paddingBottom: 16}}>
      {g.label ? <div style={{fontFamily: MONO, fontSize: 30, letterSpacing: '0.06em', color: 'rgba(232,230,225,0.6)', marginBottom: 18, opacity: inP * (1 - outP)}}>{String(g.label)}</div> : null}
      <div style={{transform: `translateY(${(1 - inP) * 50 - outP * 25}%)`, opacity: 1 - outP, fontFamily: g.font === 'text' ? TEXT : SERIF, fontSize: size,
        lineHeight: 1.08, letterSpacing: '-0.015em', color, textShadow: '0 4px 28px rgba(0,0,0,0.5)', textWrap: 'balance' as never, whiteSpace: 'pre-line'}}>
        {parts.map((pt, i) => (pt.toLowerCase() === key && key ? (
          <span key={i} style={{backgroundImage: `linear-gradient(${brand.accent}, ${brand.accent})`, backgroundRepeat: 'no-repeat', backgroundPosition: '0 94%',
            backgroundSize: `${line * 100}% ${Math.round(size * 0.09)}px`}}>{pt}</span>
        ) : <span key={i}>{pt}</span>))}
      </div>
    </div>
  );
};

/** Großer Zähler, z. B. +0 % → +100 %. */
const Stat: React.FC<{g: Graphic; brand: ReelProps['brand']}> = ({g, brand}) => {
  const {active, local, inP, outP, fps} = useWindow(g);
  const {width, height} = useVideoConfig();
  if (!active) return null;
  const L = rcLayout(width, height);
  const p = interpolate(local, [4, 4 + ((g.countSec as number) ?? 1.2) * fps], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const val = Math.round(((g.start as number) ?? 0) + (((g.value as number) ?? 0) - ((g.start as number) ?? 0)) * p);
  const pop = spring({frame: local - Math.round(((g.countSec as number) ?? 1.2) * fps) - 4, fps, config: {damping: 9, stiffness: 200}, from: 1, to: 1.06});
  const color = g.color === 'red' ? '#FF4D4D' : brand.accent;
  return (
    <div style={{position: 'absolute', left: L.textX, right: L.right, top: ((g.y as number) ?? 0.36) * height, opacity: inP * (1 - outP)}}>
      <div style={{fontFamily: SERIF, fontSize: (g.size as number) ?? 260, lineHeight: 1, color, letterSpacing: '-0.03em', transform: `scale(${p >= 1 ? pop : 1})`, transformOrigin: 'left center',
        textShadow: `0 0 60px ${color}44`}}>
        {String(g.prefix ?? '')}{val.toLocaleString('de-DE')}{String(g.suffix ?? '')}
      </div>
      {g.label ? <div style={{fontFamily: TEXT, fontSize: 46, lineHeight: 1.2, color: '#E8E6E1', marginTop: 20, maxWidth: 780}}>{String(g.label)}</div> : null}
    </div>
  );
};

/** Tabelle: Zeilen erscheinen nacheinander; markierte Zeilen im Akzent. */
const Rows: React.FC<{g: Graphic; brand: ReelProps['brand']}> = ({g, brand}) => {
  const {active, local, inP, outP, fps} = useWindow(g);
  const {width, height} = useVideoConfig();
  if (!active) return null;
  const L = rcLayout(width, height);
  const rows = (g.rows as [string, string][]) ?? [];
  const hl = new Set((g.highlight as number[]) ?? []);
  const step = ((g.step as number) ?? 0.6) * fps;
  return (
    <div style={{position: 'absolute', left: L.textX, right: L.right, top: ((g.y as number) ?? 0.28) * height, opacity: 1 - outP}}>
      {g.title ? <div style={{fontFamily: MONO, fontSize: 32, letterSpacing: '0.06em', color: 'rgba(232,230,225,0.65)', marginBottom: 28, opacity: inP}}>{String(g.title)}</div> : null}
      {g.head ? (
        <div style={{display: 'flex', justifyContent: 'space-between', fontFamily: TEXT, fontSize: 32, color: 'rgba(232,230,225,0.55)', paddingBottom: 14, borderBottom: '2px solid rgba(232,230,225,0.18)', opacity: inP}}>
          <span>{(g.head as string[])[0]}</span><span>{(g.head as string[])[1]}</span>
        </div>
      ) : null}
      {rows.map(([a, b], i) => {
        const p = spring({frame: local - 6 - i * step, fps, config: {damping: 16, stiffness: 170}});
        const on = hl.has(i);
        return (
          <div key={i} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', padding: '20px 0', borderBottom: '2px solid rgba(232,230,225,0.12)',
            opacity: p, transform: `translateX(${(1 - p) * 60}px)`}}>
            <span style={{fontFamily: MONO, fontSize: 58, color: '#FF6B5E'}}>{a}</span>
            <span style={{fontFamily: SERIF, fontSize: on ? 84 : 64, color: on ? brand.accent : '#F2EDE4', textShadow: on ? `0 0 40px ${brand.accent}55` : 'none'}}>{b}</span>
          </div>
        );
      })}
    </div>
  );
};

/** Zwei (oder mehr) Balken, die auf ihren Wert wachsen. */
const Bars: React.FC<{g: Graphic; brand: ReelProps['brand']}> = ({g, brand}) => {
  const {active, local, inP, outP, fps} = useWindow(g);
  const {width, height} = useVideoConfig();
  if (!active) return null;
  const L = rcLayout(width, height);
  const items = (g.items as {label: string; value: number; text: string; color?: string}[]) ?? [];
  const W = width - L.textX - L.right;
  return (
    <div style={{position: 'absolute', left: L.textX, right: L.right, top: ((g.y as number) ?? 0.3) * height, opacity: inP * (1 - outP)}}>
      {g.title ? <div style={{fontFamily: TEXT, fontSize: 40, lineHeight: 1.25, color: 'rgba(232,230,225,0.8)', marginBottom: 46, maxWidth: W}}>{String(g.title)}</div> : null}
      {items.map((it, i) => {
        const p = interpolate(local, [8 + i * 22, 8 + i * 22 + 1.3 * fps], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
        const col = it.color === 'red' ? '#FF4D4D' : brand.accent;
        return (
          <div key={i} style={{marginBottom: 54}}>
            <div style={{fontFamily: MONO, fontSize: 34, color: '#E8E6E1', marginBottom: 16, letterSpacing: '0.03em'}}>{it.label}</div>
            <div style={{display: 'flex', alignItems: 'center', gap: 24}}>
              <div style={{height: 64, width: Math.max(10, (W - 230) * (it.value / 100) * p), background: col, borderRadius: 6, boxShadow: `0 0 30px ${col}55`}} />
              <div style={{fontFamily: SERIF, fontSize: 78, color: col, opacity: interpolate(p, [0.6, 1], [0, 1], clamp)}}>{it.text}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** Buchcover im Video (nicht Endcard): schwebt mit Leuchten herein. */
const Cover: React.FC<{g: Graphic; cover?: string | null}> = ({g, cover}) => {
  const {active, local, inP, outP, fps} = useWindow(g, 14, 8);
  const {width, height} = useVideoConfig();
  if (!active || !cover) return null;
  const s = spring({frame: local, fps, config: {damping: 18, stiffness: 90}});
  const w = ((g.width as number) ?? 0.56) * width;
  const t = local / fps;
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'flex-start', paddingTop: ((g.y as number) ?? 0.2) * height, opacity: inP * (1 - outP)}}>
      <div style={{position: 'absolute', top: ((g.y as number) ?? 0.2) * height + w * 0.4, width: w * 1.6, height: w * 1.6, borderRadius: '50%',
        background: 'radial-gradient(circle, rgba(61,220,151,0.28), rgba(61,220,151,0) 65%)'}} />
      <Img src={staticFile(cover)} style={{width: w, borderRadius: 8, transform: `translateY(${(1 - s) * 140 + Math.sin(t * 1.1) * 6}px) rotate(${-4 + s * 2}deg) scale(${0.92 + s * 0.08})`,
        boxShadow: '0 50px 90px -30px rgba(0,0,0,0.8), 0 0 0 1px rgba(255,255,255,0.06)'}} />
    </AbsoluteFill>
  );
};

/** Kleine Zeile für Quelle, Hinweis oder „Werbung“. */
const Note: React.FC<{g: Graphic}> = ({g}) => {
  const {active, inP, outP} = useWindow(g, 8, 6);
  const {width, height} = useVideoConfig();
  if (!active) return null;
  const L = rcLayout(width, height);
  return (
    <div style={{position: 'absolute', left: L.textX, right: L.right, top: ((g.y as number) ?? (L.bottom - 70) / height) * height, fontFamily: MONO, fontSize: 26,
      lineHeight: 1.35, letterSpacing: '0.03em', color: 'rgba(232,230,225,0.6)', opacity: inP * (1 - outP)}}>
      {String(g.text ?? '')}
    </div>
  );
};

export const RcGraphics: React.FC<{graphics: Graphic[]; brand: ReelProps['brand']; cover?: string | null; layer: 'back' | 'front'}> = ({graphics, brand, cover, layer}) => (
  <>
    {graphics.map((g, i) => {
      const back = g.type === 'sky' || g.type === 'chart';
      if ((layer === 'back') !== back) return null;
      switch (g.type) {
        case 'sky': return <Sky key={i} g={g} />;
        case 'chart': return <Chart key={i} g={g} />;
        case 'text': return <TextBlock key={i} g={g} brand={brand} />;
        case 'stat': return <Stat key={i} g={g} brand={brand} />;
        case 'rows': return <Rows key={i} g={g} brand={brand} />;
        case 'bars': return <Bars key={i} g={g} brand={brand} />;
        case 'cover': return <Cover key={i} g={g} cover={cover} />;
        case 'note': return <Note key={i} g={g} />;
        default: return null;
      }
    })}
  </>
);
