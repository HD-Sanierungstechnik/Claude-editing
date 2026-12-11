import {AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {MONO, SERIF, TEXT} from './fonts';
import {ReelProps, Title} from './types';

// NOIR – Cinematic-Dark-Luxury-Vorlage (zuerst für THE TRADER'S NORTH STAR, Reel „the edge“).
// Typo nach Referenz: kleine, zentrierte, kleingeschriebene Zeilen, Wort für Wort, viel Luft.
// Ende: Buch taucht aus der Nacht auf (Licht-Sweep, Stern-Glint) → CTA „comment TRADING“.
// Maße für 1080×1920; bei 4K skaliert Remotion mit --scale.

const ease = Easing.bezier(0.16, 1, 0.3, 1);
const easeIn = Easing.bezier(0.7, 0, 0.84, 0);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const INK = 'rgba(244,242,237,0.96)';

/** Eine Textzeile: Wörter erscheinen nacheinander (Blur → scharf), verschwinden gemeinsam. */
const NoirLine: React.FC<{t: Title; accent: string}> = ({t, accent}) => {
  const frame = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const len = Math.round((t.to - t.from) * fps);
  const words = t.text.split(' ');
  const stagger = Math.max(2, Math.min(4, Math.floor((len * 0.35) / Math.max(words.length, 1))));
  const out = interpolate(frame, [len - 7, len], [1, 0], {...clamp, easing: easeIn});
  const outBlur = interpolate(frame, [len - 7, len], [0, 6], clamp);
  const big = t.style === 'center';
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
      <div style={{position: 'absolute', top: height * 0.535, width: '78%', textAlign: 'center', fontFamily: TEXT,
        fontSize: big ? 60 : 50, lineHeight: 1.25, textWrap: 'balance', letterSpacing: '-0.005em', color: INK, opacity: out,
        filter: `blur(${outBlur}px)`, textShadow: '0 2px 22px rgba(0,0,0,0.75), 0 0 2px rgba(0,0,0,0.4)'}}>
        {words.map((w, i) => {
          const f0 = i * stagger;
          const p = interpolate(frame, [f0, f0 + 9], [0, 1], {...clamp, easing: ease});
          const key = t.sub && w.replace(/[.,!?']/g, '') === t.sub;
          return (
            <span key={i} style={{display: 'inline-block', marginRight: '0.26em', opacity: p,
              transform: `translateY(${(1 - p) * 10}px)`, filter: `blur(${(1 - p) * 7}px)`,
              color: key ? accent : undefined}}>
              {w}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Dezente Kennzeichnung (Werbung) oben links in der Safe Zone. */
const AdLabel: React.FC<{text: string}> = ({text}) => (
  <div style={{position: 'absolute', left: 72, top: 262, fontFamily: MONO, fontSize: 22, letterSpacing: '0.16em',
    color: 'rgba(235,235,230,0.5)', textTransform: 'uppercase'}}>{text}</div>
);

/** Buch-Reveal + CTA über dem (eingefrorenen, weichgezeichneten) letzten Bild. */
const BookEnd: React.FC<{cover: string | null; accent: string; bookFrames: number; title: string; subtitle: string; line?: string; offer?: string}> = (
  {cover, accent, bookFrames, title, subtitle, line, offer},
) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const veil = interpolate(frame, [0, 14], [0, 1], {...clamp, easing: ease});
  // Buch: aus der Dunkelheit, langsame Drehung, danach für den CTA nach oben
  const inP = interpolate(frame, [4, 40], [0, 1], {...clamp, easing: ease});
  const toCta = interpolate(frame, [bookFrames - 6, bookFrames + 18], [0, 1], {...clamp, easing: Easing.bezier(0.65, 0, 0.35, 1)});
  const rotY = interpolate(frame, [0, bookFrames + 40], [-22, -6], clamp);
  const rotX = interpolate(frame, [0, bookFrames + 40], [6, 2], clamp);
  const coverW = 600;
  const coverH = coverW * (2480 / 1748);
  const scale = interpolate(inP, [0, 1], [0.9, 1]) * interpolate(toCta, [0, 1], [1, 0.6]);
  const cy = interpolate(toCta, [0, 1], [height * 0.43, height * 0.3]);
  const bright = interpolate(frame, [4, 46], [0.15, 1], {...clamp, easing: ease});
  // Licht-Sweep einmal über das Cover
  const sweep = interpolate(frame, [22, 60], [-60, 160], clamp);
  // Glint am Stern (Position aus dem Cover: 73 % / 22 %)
  const glint = interpolate(frame, [30, 40, 70], [0, 1, 0.35], clamp) * (1 - toCta * 0.6);
  const lineOp = interpolate(frame, [34, 48, bookFrames - 8, bookFrames], [0, 1, 1, 0], clamp);
  const ctaF = frame - bookFrames;
  const c1 = interpolate(ctaF, [6, 18], [0, 1], {...clamp, easing: ease});
  const c2 = interpolate(ctaF, [12, 28], [0, 1], {...clamp, easing: ease});
  const c3 = interpolate(ctaF, [22, 36], [0, 1], {...clamp, easing: ease});
  const pulse = ctaF > 40 ? 0.5 + 0.5 * Math.sin((ctaF - 40) / 9) : 0;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{opacity: veil, backdropFilter: 'blur(26px) brightness(0.55) saturate(0.7)',
        background: 'radial-gradient(ellipse at 50% 42%, rgba(12,20,24,0.35) 0%, rgba(5,7,10,0.88) 70%)'}} />
      {cover ? (
        <div style={{position: 'absolute', left: width / 2 - coverW / 2, top: cy - coverH / 2, width: coverW, height: coverH,
          perspective: 1600, opacity: inP}}>
          <div style={{position: 'relative', width: '100%', height: '100%', transformStyle: 'preserve-3d',
            transform: `scale(${scale}) rotateY(${rotY}deg) rotateX(${rotX}deg)`,
            boxShadow: `0 70px 120px rgba(0,0,0,0.85), 0 0 90px ${accent}22`, borderRadius: 6, overflow: 'hidden',
            filter: `brightness(${bright})`}}>
            <Img src={staticFile(cover)} style={{width: '100%', height: '100%', display: 'block'}} />
            {/* Buchrücken-Kante + Papierlicht */}
            <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(90deg, rgba(0,0,0,0.55) 0%, rgba(255,255,255,0.08) 2.2%, rgba(0,0,0,0) 5%)'}} />
            <div style={{position: 'absolute', inset: 0, background: `linear-gradient(105deg, rgba(255,255,255,0) ${sweep - 18}%, rgba(255,255,255,0.16) ${sweep}%, rgba(255,255,255,0) ${sweep + 18}%)`}} />
            <div style={{position: 'absolute', left: '73%', top: '21.9%', width: 0, height: 0}}>
              <div style={{position: 'absolute', left: -160, top: -160, width: 320, height: 320, borderRadius: '50%', opacity: glint,
                background: `radial-gradient(circle, rgba(255,255,255,0.85) 0%, ${accent}55 18%, rgba(0,0,0,0) 60%)`, mixBlendMode: 'screen'}} />
              <div style={{position: 'absolute', left: -260, top: -1.5, width: 520, height: 3, opacity: glint * 0.8,
                background: 'linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.9), rgba(255,255,255,0))'}} />
            </div>
          </div>
        </div>
      ) : null}
      {/* Zeile zum Buch */}
      <div style={{position: 'absolute', top: height * 0.735, width: '100%', textAlign: 'center', opacity: lineOp}}>
        <div style={{fontFamily: MONO, fontSize: 24, letterSpacing: '0.32em', color: accent, marginBottom: 22}}>{title}</div>
        {line ? <div style={{fontFamily: TEXT, fontSize: 44, color: INK, lineHeight: 1.3, padding: '0 150px', textWrap: 'balance'}}>{line}</div> : null}
      </div>
      {/* CTA */}
      <div style={{position: 'absolute', top: height * 0.5, width: '100%', textAlign: 'center'}}>
        <div style={{fontFamily: TEXT, fontSize: 46, color: 'rgba(244,242,237,0.82)', opacity: c1, transform: `translateY(${(1 - c1) * 14}px)`}}>
          comment
        </div>
        <div style={{fontFamily: SERIF, fontSize: 150, letterSpacing: '0.06em', color: accent, marginTop: 6, opacity: c2,
          transform: `translateY(${(1 - c2) * 18}px) scale(${1 + pulse * 0.012})`, filter: `blur(${(1 - c2) * 8}px)`,
          textShadow: `0 0 ${30 + pulse * 26}px ${accent}66`}}>
          {subtitle}
        </div>
        <div style={{width: interpolate(c3, [0, 1], [0, 220]), height: 2, background: accent, opacity: 0.7, margin: '22px auto 30px'}} />
        <div style={{fontFamily: TEXT, fontSize: 44, color: INK, lineHeight: 1.3, padding: '0 130px', textWrap: 'balance', opacity: c3,
          transform: `translateY(${(1 - c3) * 12}px)`}}>
          {offer ?? ''}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const NoirReel: React.FC<ReelProps> = (props) => {
  const {fps, durationInFrames, cta} = props;
  const accent = props.brand.accent ?? '#3DDC97';
  const ctaFrames = cta ? Math.round(cta.durationSec * fps) : 0;
  const endStart = durationInFrames - ctaFrames;
  const bookFrames = Math.round((cta?.bookSec ?? cta?.durationSec ?? 0) * fps * (cta?.bookSec ? 1 : 0.5));
  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      {props.video ? <OffthreadVideo src={staticFile(props.video)} /> : null}
      {(props.titles ?? []).map((t, i) => (
        <Sequence key={i} from={Math.round(t.from * fps)} durationInFrames={Math.max(1, Math.round((t.to - t.from) * fps))} layout="none">
          <NoirLine t={t} accent={accent} />
        </Sequence>
      ))}
      {cta ? (
        <Sequence from={endStart} durationInFrames={ctaFrames} layout="none">
          <BookEnd cover={props.cover ?? null} accent={accent} bookFrames={bookFrames} title={cta.title} subtitle={cta.subtitle}
            line={cta.line} offer={cta.offer} />
        </Sequence>
      ) : null}
      {props.kicker ? <AdLabel text={props.kicker} /> : null}
    </AbsoluteFill>
  );
};
