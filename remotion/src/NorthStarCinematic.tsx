import React from 'react';
import {
  AbsoluteFill,
  Easing,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {continueRender, delayRender} from 'remotion';
import {BookReveal} from './BookReveal';

// "The Trader's North Star" – cinematic reel, 30 s @ 30 fps.
// Shots: AI keyframes (Z-Image-Turbo) animated with Wan 2.2 (FastWan TI2V-5B), graded + upscaled with ffmpeg.
// Text is set here (never generated), minimal editorial typography, outside the 9:16 safe-zone margins.

const loadFont = (name: string, file: string) => {
  const h = delayRender(`font ${name}`);
  new FontFace(name, `url(${staticFile(file)})`)
    .load()
    .then((f) => {
      document.fonts.add(f);
      continueRender(h);
    })
    .catch(() => continueRender(h));
};
loadFont('NSBlack', 'fonts/InterDisplay-Black.otf');
loadFont('NSBold', 'fonts/Inter-Bold.otf');
loadFont('NSLight', 'fonts/Inter-Light.otf');

const GOLD = '#F3CD86';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

type Shot = {id: string; from: number; dur: number; clipSec: number; zoom?: [number, number]};
// clipSec = length of the generated clip; if shorter than the slot it is slowed down slightly
export const SHOTS: Shot[] = [
  {id: 's01', from: 0, dur: 48, clipSec: 2.04, zoom: [1.08, 1.0]},
  {id: 's02', from: 48, dur: 48, clipSec: 2.04, zoom: [1.0, 1.1]},
  {id: 's03', from: 96, dur: 60, clipSec: 2.04, zoom: [1.0, 1.07]},
  {id: 's05', from: 156, dur: 36, clipSec: 2.04, zoom: [1.04, 1.0]},
  {id: 's06', from: 192, dur: 90, clipSec: 2.71, zoom: [1.08, 1.0]},
  {id: 's07', from: 282, dur: 78, clipSec: 2.71, zoom: [1.0, 1.06]},
  {id: 's08', from: 360, dur: 54, clipSec: 2.04, zoom: [1.0, 1.05]},
  {id: 's09', from: 414, dur: 60, clipSec: 2.04, zoom: [1.03, 1.0]},
  {id: 's10', from: 474, dur: 60, clipSec: 2.04, zoom: [1.0, 1.05]},
  {id: 's11', from: 534, dur: 96, clipSec: 2.71, zoom: [1.0, 1.06]},
  {id: 's12', from: 630, dur: 90, clipSec: 2.71, zoom: [1.0, 1.05]},
];
export const REVEAL_FROM = 720;
export const TOTAL = 900;

type Line = {from: number; to: number; words: {t: string; gold?: boolean}[]; style: 'hook' | 'line'; y?: number};
const LINES: Line[] = [
  {from: 4, to: 48, style: 'hook', words: [{t: 'THEY'}, {t: 'SAY'}]},
  {from: 50, to: 96, style: 'hook', words: [{t: 'TRADING'}, {t: 'IS'}, {t: 'GAMBLING…', gold: true}]},
  {from: 110, to: 156, style: 'line', words: [{t: 'WITHOUT'}, {t: 'A'}, {t: 'PLAN,', gold: true}]},
  {from: 214, to: 280, style: 'line', words: [{t: 'IT'}, {t: 'IS.', gold: true}]},
  {from: 300, to: 358, style: 'line', words: [{t: 'UNTIL'}, {t: 'HE'}, {t: 'STOPPED'}, {t: 'GUESSING.', gold: true}]},
  {from: 420, to: 472, style: 'line', words: [{t: 'UNDERSTAND'}, {t: 'THE'}, {t: 'MARKET.', gold: true}]},
  {from: 480, to: 532, style: 'line', words: [{t: 'BUILD'}, {t: 'A'}, {t: 'PHILOSOPHY.', gold: true}]},
  {from: 542, to: 586, style: 'line', words: [{t: 'FOLLOW'}, {t: 'A'}, {t: 'PLAN.', gold: true}]},
  {from: 588, to: 628, style: 'line', words: [{t: 'PATIENTLY.', gold: true}]},
  {from: 638, to: 676, style: 'line', words: [{t: 'THAT’S'}, {t: 'NOT'}, {t: 'GAMBLING.'}]},
  {from: 678, to: 718, style: 'line', words: [{t: 'THAT’S'}, {t: 'TRADING.', gold: true}]},
];

// Wan i2v: the first frames still carry the raw keyframe (different exposure/framing), skip 0.2 s
const SKIP = 6;
const Clip: React.FC<{s: Shot}> = ({s}) => {
  const f = useCurrentFrame();
  const rate = Math.min(1, (s.clipSec - SKIP / 30) / (s.dur / 30));
  const z = s.zoom ?? [1, 1.04];
  const scale = interpolate(f, [0, s.dur], z, {...clamp, easing: Easing.inOut(Easing.quad)});
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <OffthreadVideo
        src={staticFile(`tns/clips/${s.id}.mp4`)}
        playbackRate={rate}
        trimBefore={SKIP}
        muted
        style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${scale})`}}
      />
    </AbsoluteFill>
  );
};

const Words: React.FC<{l: Line}> = ({l}) => {
  const f = useCurrentFrame();
  const len = l.to - l.from;
  const out = interpolate(f, [len - 6, len], [1, 0], clamp);
  const hook = l.style === 'hook';
  return (
    <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center'}}>
      <div
        style={{
          position: 'absolute',
          top: l.y ?? (hook ? 1150 : 1235),
          width: 940,
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          columnGap: hook ? 30 : 20,
          rowGap: 0,
          opacity: out,
        }}
      >
        {l.words.map((w, i) => {
          const d = i * (hook ? 6 : 4);
          const p = interpolate(f, [d, d + 7], [0, 1], {...clamp, easing: Easing.bezier(0.2, 0.9, 0.3, 1)});
          return (
            <span
              key={i}
              style={{
                fontFamily: hook ? 'NSBlack' : 'NSBold',
                fontSize: hook ? 118 : 66,
                lineHeight: hook ? 1.02 : 1.15,
                letterSpacing: hook ? '-0.01em' : '0.05em',
                color: w.gold ? GOLD : '#fff',
                opacity: p,
                transform: `translateY(${(1 - p) * 26}px) scale(${1 + (1 - p) * 0.08})`,
                filter: `blur(${(1 - p) * 8}px)`,
                textShadow: '0 4px 30px rgba(0,0,0,0.75), 0 2px 6px rgba(0,0,0,0.6)',
                display: 'inline-block',
              }}
            >
              {w.t}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const Grain: React.FC = () => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  return (
    <AbsoluteFill style={{opacity: 0.06, mixBlendMode: 'overlay', pointerEvents: 'none'}}>
      <svg width={width} height={height}>
        <filter id="ng">
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={f % 30} />
        </filter>
        <rect width="100%" height="100%" filter="url(#ng)" />
      </svg>
    </AbsoluteFill>
  );
};

export const NorthStarCinematic: React.FC = () => {
  const f = useCurrentFrame();
  // red flash on the click (s05), light bloom into the reveal
  const click = 156 + 24;
  const redFlash = interpolate(f, [click, click + 2, click + 14], [0, 0.55, 0], clamp);
  const bloom = interpolate(f, [REVEAL_FROM - 10, REVEAL_FROM, REVEAL_FROM + 12], [0, 1, 0], clamp);
  const dip = interpolate(f, [279, 282, 288], [0, 1, 0], clamp); // breath of black before the star
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {SHOTS.map((s) => (
        <Sequence key={s.id} from={s.from} durationInFrames={s.dur} premountFor={30}>
          <Clip s={s} />
        </Sequence>
      ))}
      <Sequence from={REVEAL_FROM} durationInFrames={TOTAL - REVEAL_FROM}>
        <BookReveal />
      </Sequence>
      {/* readability: soft lower gradient only while lines are on screen */}
      <AbsoluteFill
        style={{
          background: 'linear-gradient(to bottom, transparent 52%, rgba(0,0,0,0.42) 66%, rgba(0,0,0,0.42) 74%, transparent 86%)',
          opacity: f < REVEAL_FROM ? 1 : 0,
        }}
      />
      {/* vignette */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 90% 75% at 50% 45%, transparent 60%, rgba(0,0,0,0.55))', opacity: f < REVEAL_FROM ? 1 : 0}} />
      {LINES.map((l, i) => (
        <Sequence key={i} from={l.from} durationInFrames={l.to - l.from}>
          <Words l={l} />
        </Sequence>
      ))}
      <AbsoluteFill style={{background: '#ff1e1e', mixBlendMode: 'screen', opacity: redFlash}} />
      <AbsoluteFill style={{background: '#000', opacity: dip}} />
      <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 40%, #fff6e6, #f3cd86 40%, rgba(0,0,0,0) 80%)', opacity: bloom}} />
      <Grain />
    </AbsoluteFill>
  );
};
