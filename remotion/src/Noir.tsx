import {AbsoluteFill, Easing, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {DISPLAY, DISPLAY_L, DISPLAY_R, DISPLAY_SB, MONO} from './fonts';
import {ReelProps, Word} from './types';

// NOIR v2 – Cinematic-Dark-Luxury-Vorlage (zuerst für THE TRADER'S NORTH STAR, Reel „the edge“).
// Typo wie die Referenz: EIN Wort pro Einblendung, exakt auf der Stimme, mittig, klein, ruhig (Inter Display).
// Ende: Produktaufnahme des Buchs (eigene 3D-Komposition BookShot, als Video) → CTA „Comment TRADING“.
// Maße für 1080×1920; bei 4K skaliert Remotion mit --scale.

const ease = Easing.bezier(0.25, 0.1, 0.25, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const WHITE = 'rgba(250,250,248,0.98)';
const GREY = 'rgba(235,235,232,0.62)';

/** Ein Wort, hart geschnitten mit 2-Frame-Weichheit wie in der Referenz. */
const WordCard: React.FC<{text: string; frames: number; y: number}> = ({text, frames, y}) => {
  const frame = useCurrentFrame();
  const f = Math.max(frames, 4);
  const fin = Math.min(2, f / 3);
  const op = interpolate(frame, [0, fin, f - 1, f], [0, 1, 1, 0.0], clamp);
  return (
    <div style={{position: 'absolute', top: y, left: 0, right: 0, textAlign: 'center', transform: 'translateY(-50%)',
      fontFamily: DISPLAY, fontSize: 56, letterSpacing: '-0.012em', color: WHITE, opacity: op,
      textShadow: '0 1px 14px rgba(0,0,0,0.55)'}}>
      {text}
    </div>
  );
};

/** Wörter aus words.json: jedes steht bis zum nächsten Wort seiner Zeile, das letzte etwas länger. */
const Words: React.FC<{words: Word[]; endFrom: number; hideFrom: number}> = ({words, endFrom, hideFrom}) => {
  const {fps, height} = useVideoConfig();
  // Sehr kurze Wörter ("the", "a") nicht als 2-Frame-Blitz zeigen, sondern mit dem Folgewort koppeln.
  type LW = Word & {line?: number};
  const merged: LW[] = [];
  let carry: LW | null = null;
  for (let k = 0; k < words.length; k++) {
    const cur = words[k] as LW;
    const w2: LW = carry ? {...cur, text: `${carry.text} ${cur.text}`, start: carry.start} : {...cur};
    carry = null;
    const nxt = words[k + 1] as LW | undefined;
    if (nxt && nxt.line === cur.line && nxt.start - w2.start < 0.2 && w2.text.split(' ').length < 2) {
      carry = w2;
      continue;
    }
    merged.push(w2);
  }
  words = merged;
  return (
    <>
      {words.map((w, i) => {
        const next = words[i + 1];
        const sameLine = next && (next as Word & {line?: number}).line === (w as Word & {line?: number}).line;
        let to = sameLine ? next.start : Math.min(w.end + 0.32, next ? next.start - 0.04 : w.end + 0.5);
        if (w.start < hideFrom && to > hideFrom) to = hideFrom;
        if (w.start >= hideFrom) return null;
        const from = Math.round(w.start * fps);
        const dur = Math.max(3, Math.round(to * fps) - from);
        const y = w.start >= endFrom ? height * 0.745 : height * 0.5;
        return (
          <Sequence key={i} from={from} durationInFrames={dur} layout="none">
            <WordCard text={w.text} frames={dur} y={y} />
          </Sequence>
        );
      })}
    </>
  );
};

/** Dezente Kennzeichnung (Werbung) oben links in der Safe Zone. */
const AdLabel: React.FC<{text: string}> = ({text}) => (
  <div style={{position: 'absolute', left: 72, top: 262, fontFamily: MONO, fontSize: 22, letterSpacing: '0.16em',
    color: 'rgba(235,235,230,0.45)', textTransform: 'uppercase'}}>{text}</div>
);

/** CTA unter dem Buch: ruhig, viel Luft, keine Effekte. */
const Cta: React.FC<{lead: string; word: string; offer: string; accent: string; wordAt: number; offerAt: number; wide?: boolean}> = (
  {lead, word, offer, accent, wordAt, offerAt, wide},
) => {
  const frame = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const a = interpolate(frame, [0, 10], [0, 1], {...clamp, easing: ease});
  const b = interpolate(frame, [wordAt * fps, wordAt * fps + 12], [0, 1], {...clamp, easing: ease});
  const c = interpolate(frame, [offerAt * fps, offerAt * fps + 14], [0, 1], {...clamp, easing: ease});
  return (
    <div style={{position: 'absolute', top: height * 0.585, left: 0, right: 0, textAlign: 'center'}}>
      <div style={{fontFamily: wide ? DISPLAY_L : DISPLAY_R, fontSize: wide ? 34 : 44, letterSpacing: wide ? '0.3em' : 0,
        textTransform: wide ? 'uppercase' : 'none', color: GREY, opacity: a, transform: `translateY(${(1 - a) * 10}px)`}}>{lead}</div>
      <div style={{fontFamily: wide ? DISPLAY_L : DISPLAY_SB, fontSize: wide ? 92 : 132, letterSpacing: wide ? '0.2em' : '0.07em',
        textTransform: wide ? 'uppercase' : 'none', paddingLeft: wide ? '0.2em' : 0, color: WHITE, marginTop: 4, opacity: b,
        transform: `translateY(${(1 - b) * 14}px)`}}>{word}</div>
      <div style={{width: interpolate(b, [0, 1], [0, 96]), height: 3, borderRadius: 2, background: accent, margin: '18px auto 30px'}} />
      <div style={{fontFamily: wide ? DISPLAY_L : DISPLAY_R, fontSize: wide ? 30 : 40, letterSpacing: wide ? '0.24em' : 0,
        textTransform: wide ? 'uppercase' : 'none', color: 'rgba(240,240,236,0.78)', lineHeight: 1.35, padding: wide ? '0 90px' : '0 150px',
        textWrap: 'balance', opacity: c, transform: `translateY(${(1 - c) * 10}px)`}}>{offer}</div>
    </div>
  );
};

export const NoirReel: React.FC<ReelProps> = (props) => {
  const {fps, durationInFrames, cta} = props;
  const accent = props.brand.accent ?? '#3DDC97';
  const ctaFrames = cta ? Math.round(cta.durationSec * fps) : 0;
  const endStart = durationInFrames - ctaFrames;
  const endSec = endStart / fps;
  const ctaAt = endSec + (cta?.bookSec ?? 0);
  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      {props.video ? <OffthreadVideo src={staticFile(props.video)} /> : null}
      {cta?.bookVideo ? (
        <Sequence from={endStart} durationInFrames={ctaFrames} layout="none">
          <AbsoluteFill>
            <OffthreadVideo src={staticFile(cta.bookVideo)} muted />
          </AbsoluteFill>
        </Sequence>
      ) : null}
      <Words words={props.words} endFrom={endSec} hideFrom={cta ? ctaAt : 1e9} />
      {cta ? (
        <Sequence from={Math.round(ctaAt * fps)} durationInFrames={durationInFrames - Math.round(ctaAt * fps)} layout="none">
          <Cta lead={cta.lead ?? 'Comment'} word={cta.subtitle} offer={cta.offer ?? ''} accent={accent}
            wordAt={cta.wordAt ?? 0.5} offerAt={cta.offerAt ?? 1.4} wide={cta.wide} />
        </Sequence>
      ) : null}
      {props.kicker ? <AdLabel text={props.kicker} /> : null}
    </AbsoluteFill>
  );
};
