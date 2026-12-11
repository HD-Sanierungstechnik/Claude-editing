import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {BOLD, HEAVY, SERIF, TEXT} from './fonts';
import {ReelProps, Title} from './types';

// Kinetische Typo: Text fährt mit Maske von unten ein (Mask Reveal), Akzentlinie wächst mit.
// Ein- und Ausgang mit Ease-Out/Ease-In statt linear, damit es wie Motion Design wirkt, nicht wie PowerPoint.
const ease = Easing.bezier(0.16, 1, 0.3, 1);

const One: React.FC<{t: Title; brand: ReelProps['brand']; serif?: boolean}> = ({t, brand, serif}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const f0 = Math.round(t.from * fps);
  const f1 = Math.round(t.to * fps);
  if (frame < f0 || frame > f1) return null;
  const local = frame - f0;
  const inP = interpolate(local, [0, 12], [0, 1], {extrapolateRight: 'clamp', easing: ease});
  const outP = interpolate(frame, [f1 - 8, f1], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic)});
  const y = (1 - inP) * 110 - outP * 40;
  const op = 1 - outP;
  const base = Math.min(width, height);
  const style = t.style ?? 'center';
  const nominal = style === 'center' ? base * 0.1 : style === 'lower' ? base * 0.085 : base * 0.045;
  // Lange Einzelwörter (z. B. „Verlustaversion“) dürfen nicht abgeschnitten werden: Schrift so weit verkleinern,
  // dass das längste Wort in 86 % der Breite passt (Versal-Breite ≈ 0,72 em, gemessen an Inter Display Black).
  const longest = Math.max(...t.text.split(/\s+/).map((w) => w.length), 1);
  const big = Math.min(nominal, (width * 0.86) / (longest * 0.72));
  const box: React.CSSProperties =
    style === 'center'
      ? {justifyContent: 'center', alignItems: 'center', textAlign: 'center'}
      : style === 'lower'
        ? {justifyContent: 'flex-end', alignItems: 'flex-start', padding: `0 ${width * 0.07}px ${height * (height > width ? 0.26 : 0.12)}px`}
        : {justifyContent: 'flex-start', alignItems: 'center', paddingTop: height > width ? 300 : height * 0.08};
  return (
    <AbsoluteFill style={box}>
      <div style={{overflow: 'hidden', paddingBottom: 6}}>
        <div
          style={{
            transform: `translateY(${y}%)`,
            opacity: op,
            fontFamily: serif ? SERIF : HEAVY,
            fontSize: serif ? big * 1.08 : big,
            lineHeight: 1.02,
            color: '#fff',
            letterSpacing: style === 'kicker' ? '0.12em' : '-0.01em',
            textTransform: serif ? 'none' : 'uppercase',
            textShadow: '0 6px 30px rgba(0,0,0,0.55)',
            maxWidth: width * 0.86,
          }}
        >
          {t.text}
        </div>
      </div>
      <div style={{height: Math.max(6, big * 0.08), width: `${inP * (1 - outP) * Math.min(width * 0.3, 360)}px`, backgroundColor: brand.accent, marginTop: big * 0.2, borderRadius: 4}} />
      {t.sub ? (
        <div style={{overflow: 'hidden', marginTop: big * 0.2}}>
          <div style={{transform: `translateY(${(1 - interpolate(local, [5, 18], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease})) * 110}%)`, opacity: op, fontFamily: serif ? TEXT : BOLD, fontSize: big * 0.48, color: 'rgba(255,255,255,0.92)', textShadow: '0 4px 18px rgba(0,0,0,0.6)'}}>
            {t.sub}
          </div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

export const Titles: React.FC<{titles: Title[]; brand: ReelProps['brand']; serif?: boolean}> = ({titles, brand, serif}) => (
  <>
    {titles.map((t, i) => (
      <One key={i} t={t} brand={brand} serif={serif} />
    ))}
  </>
);
