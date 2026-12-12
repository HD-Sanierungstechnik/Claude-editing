import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {HEAVY} from './fonts';
import {Label, ReelProps} from './types';

// Safe Zone 9:16: oben 250 px, unten 420 px frei (bei anderen Formaten anteilig weniger streng)
const SAFE_TOP = 260;
const SAFE_BOTTOM = 440;

const LabelPop: React.FC<{label: Label; brand: ReelProps['brand']; captionY: number}> = ({label, brand, captionY}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const t = frame / fps;
  const local = (t - label.start) * fps;
  if (local < 0 || t > label.start + label.durationSec) return null;

  // Einploppen mit kleinem Überschwingen, kurzer Funken-Kranz, weich raus
  const pop = spring({frame: local, fps, config: {damping: 9, stiffness: 210, mass: 0.6}, from: 0, to: 1});
  const outFrames = label.durationSec * fps;
  const out = interpolate(local, [outFrames - 5, outFrames], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const burst = interpolate(local, [0, 9], [0, 1], {extrapolateRight: 'clamp'});

  const tall = height > width;
  const minY = tall ? SAFE_TOP / height : 0.08;
  // nie unter die Untertitel-Zone rutschen (Untertitel stehen bei captionY)
  const maxY = Math.min(tall ? (height - SAFE_BOTTOM) / height : 0.9, captionY - 0.1);
  const y = Math.min(Math.max(label.y, minY + 0.05), maxY - 0.05) * height;
  const x = Math.min(Math.max(label.x, 0.2), 0.8) * width;
  const bg = label.color ?? brand.accent;

  return (
    <div style={{position: 'absolute', left: x, top: y, transform: 'translate(-50%, -50%)', opacity: out}}>
      {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => {
        const a = (i / 8) * Math.PI * 2;
        const r = 40 + burst * 150;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: '50%',
              top: '50%',
              width: 22,
              height: 22,
              borderRadius: 11,
              backgroundColor: 'white',
              opacity: 1 - burst,
              transform: `translate(-50%, -50%) translate(${Math.cos(a) * r * 1.6}px, ${Math.sin(a) * r}px) scale(${1 - burst * 0.6})`,
            }}
          />
        );
      })}
      <div
        style={{
          transform: `scale(${pop})`,
          backgroundColor: bg,
          color: '#111',
          fontFamily: HEAVY,
          fontSize: 76,
          lineHeight: 1,
          padding: '20px 34px',
          borderRadius: 20,
          whiteSpace: 'nowrap',
          border: '5px solid #111',
          boxShadow: '0 14px 36px rgba(0,0,0,0.5)',
        }}
      >
        {label.text}
      </div>
    </div>
  );
};

export const Labels: React.FC<{labels: Label[]; brand: ReelProps['brand']; captionY: number}> = ({labels, brand, captionY}) => (
  <AbsoluteFill>
    {labels.map((l, i) => (
      <LabelPop key={i} label={l} brand={brand} captionY={captionY} />
    ))}
  </AbsoluteFill>
);
