import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {HEAVY} from './fonts';
import {ReelProps, Word} from './types';

const clean = (w: string) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');

// Wörter zu kurzen Häppchen gruppieren, an Satzzeichen und Pausen trennen
const chunk = (words: Word[], max: number): Word[][] => {
  const out: Word[][] = [];
  let cur: Word[] = [];
  words.forEach((w, i) => {
    cur.push(w);
    const next = words[i + 1];
    const pause = next ? next.start - w.end > 0.35 : true;
    const punct = /[.,!?;:]$/.test(w.text);
    if (cur.length >= max || pause || punct) {
      out.push(cur);
      cur = [];
    }
  });
  if (cur.length) out.push(cur);
  return out;
};

export const Captions: React.FC<ReelProps & {hideBeforeSec: number}> = ({
  words,
  highlight,
  brand,
  captions,
  hideBeforeSec,
}) => {
  const frame = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const t = frame / fps;
  if (t < hideBeforeSec) return null;

  const chunks = chunk(words, captions.wordsPerChunk);
  const current = chunks.find((c, i) => {
    const end = chunks[i + 1] ? Math.min(chunks[i + 1][0].start, c[c.length - 1].end + 0.6) : c[c.length - 1].end + 0.6;
    return t >= c[0].start && t < end;
  });
  if (!current) return null;

  const startFrame = Math.round(current[0].start * fps);
  const pop = spring({frame: frame - startFrame, fps, config: {damping: 12, stiffness: 220}, from: 0.85, to: 1});
  const hl = new Set(highlight.map(clean));

  return (
    <AbsoluteFill style={{alignItems: 'center'}}>
      <div
        style={{
          position: 'absolute',
          top: height * captions.position,
          transform: `translateY(-50%) scale(${pop})`,
          width: 960,
          textAlign: 'center',
          fontFamily: HEAVY,
          fontSize: captions.fontSize ?? 92,
          lineHeight: 1.08,
          textTransform: 'uppercase',
          color: brand.textColor,
          WebkitTextStroke: `${Math.round((captions.fontSize ?? 92) * 0.15)}px #000`,
          paintOrder: 'stroke fill',
          textShadow: '0 8px 24px rgba(0,0,0,0.6)',
        }}
      >
        {current.map((w, i) => {
          const active = t >= w.start && t < w.end + 0.05;
          const isHl = hl.has(clean(w.text)) || /\d/.test(w.text);
          return (
            <span
              key={i}
              style={{
                color: isHl ? brand.accent : active ? '#FFFFFF' : 'rgba(255,255,255,0.92)',
                display: 'inline-block',
                transform: active ? 'scale(1.08)' : 'scale(1)',
                margin: '0 12px',
              }}
            >
              {w.text.replace(/[.,;:]+$/, '')}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
