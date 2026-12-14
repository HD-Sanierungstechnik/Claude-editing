import React from 'react';
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  random,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {continueRender, delayRender} from 'remotion';

// Premium product reveal for "The Trader's North Star".
// Uses the real cover (public/tns/cover.png), never re-typesets it.
// Choreography: a star flares exactly where the cover's star sits, the book
// materialises around it, turns slightly to show spine and pages, a light
// edge sweeps across the cover, then the end line types in.

const loadFont = (name: string, file: string) => {
  const handle = delayRender(`font ${name}`);
  const face = new FontFace(name, `url(${staticFile(file)})`);
  face
    .load()
    .then(() => {
      document.fonts.add(face);
      continueRender(handle);
    })
    .catch(() => continueRender(handle));
};
loadFont('TNSLight', 'fonts/Inter-Light.otf');
loadFont('TNSExtraLight', 'fonts/Inter-ExtraLight.otf');
loadFont('TNSMedium', 'fonts/Inter-Medium.otf');

const COVER_W = 600;
const COVER_H = Math.round((COVER_W * 2480) / 1748); // 851, true aspect
const BOOK_TOP = 250;
const THICK = 46;
// Star position inside the cover artwork (measured on cover.png)
const STAR_FX = 0.5;
const STAR_FY = 0.5625;

const ease = Easing.bezier(0.22, 1, 0.36, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const Star: React.FC<{x: number; y: number; size: number; opacity: number}> = ({x, y, size, opacity}) => (
  <div style={{position: 'absolute', left: x, top: y, opacity, pointerEvents: 'none'}}>
    <div
      style={{
        position: 'absolute',
        width: size * 9,
        height: size * 9,
        left: -size * 4.5,
        top: -size * 4.5,
        borderRadius: '50%',
        background: 'radial-gradient(circle, rgba(255,236,205,0.55) 0%, rgba(255,214,160,0.18) 22%, rgba(120,160,255,0.06) 45%, transparent 70%)',
      }}
    />
    <div
      style={{
        position: 'absolute',
        width: size * 14,
        height: 2,
        left: -size * 7,
        top: -1,
        background: 'linear-gradient(90deg, transparent, rgba(255,240,220,0.95), transparent)',
      }}
    />
    <div
      style={{
        position: 'absolute',
        width: 2,
        height: size * 10,
        left: -1,
        top: -size * 5,
        background: 'linear-gradient(180deg, transparent, rgba(255,240,220,0.95), transparent)',
      }}
    />
    <div
      style={{
        position: 'absolute',
        width: size * 0.9,
        height: size * 0.9,
        left: -size * 0.45,
        top: -size * 0.45,
        borderRadius: '50%',
        background: '#fff',
        boxShadow: `0 0 ${size}px ${size * 0.4}px rgba(255,230,190,0.9)`,
      }}
    />
  </div>
);

const Book: React.FC<{rotY: number; sweep: number}> = ({rotY, sweep}) => {
  const face: React.CSSProperties = {position: 'absolute', backfaceVisibility: 'hidden'};
  return (
    <div
      style={{
        position: 'relative',
        width: COVER_W,
        height: COVER_H,
        transformStyle: 'preserve-3d',
        transform: `rotateY(${rotY}deg)`,
      }}
    >
      {/* front cover */}
      <div style={{...face, inset: 0, transform: `translateZ(${THICK / 2}px)`, overflow: 'hidden', borderRadius: '2px 4px 4px 2px'}}>
        <Img src={staticFile('tns/cover.png')} style={{width: '100%', height: '100%', display: 'block'}} />
        {/* hinge shadow near spine */}
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(90deg, rgba(0,0,0,0.55) 0px, rgba(255,255,255,0.06) 10px, rgba(0,0,0,0.0) 22px)'}} />
        {/* travelling light edge */}
        <div
          style={{
            position: 'absolute',
            top: -200,
            bottom: -200,
            width: 260,
            left: interpolate(sweep, [0, 1], [-420, COVER_W + 200]),
            transform: 'rotate(18deg)',
            background: 'linear-gradient(90deg, transparent, rgba(255,245,230,0.16) 45%, rgba(255,255,255,0.28) 50%, rgba(255,245,230,0.16) 55%, transparent)',
            mixBlendMode: 'screen',
          }}
        />
        {/* subtle gloss */}
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(115deg, rgba(255,255,255,0.07), transparent 35%, transparent 70%, rgba(255,255,255,0.03))'}} />
      </div>
      {/* spine (left) */}
      <div
        style={{
          ...face,
          width: THICK,
          height: COVER_H,
          left: -THICK / 2,
          transform: `rotateY(-90deg)`,
          background: 'linear-gradient(90deg, #020305, #0b0e14 40%, #10141c 60%, #030406)',
        }}
      />
      {/* pages (right) */}
      <div
        style={{
          ...face,
          width: THICK - 6,
          height: COVER_H - 10,
          top: 5,
          left: COVER_W - (THICK - 6) / 2,
          transform: `rotateY(90deg)`,
          background: 'repeating-linear-gradient(90deg, #d9d3c6 0px, #efe9dc 1px, #cfc8ba 2px)',
          filter: 'brightness(0.55)',
        }}
      />
      {/* back */}
      <div style={{...face, inset: 0, transform: `translateZ(${-THICK / 2}px) rotateY(180deg)`, background: '#050608'}} />
    </div>
  );
};

export const BookReveal: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const t = frame / fps;

  const starX = width / 2 + (STAR_FX - 0.5) * COVER_W;
  const starY = BOOK_TOP + STAR_FY * COVER_H;

  // 0.0–0.8 s: star flares alone; 0.5–1.6 s: book materialises around it
  const starIn = interpolate(t, [0, 0.45], [0, 1], {...clamp, easing: ease});
  const starFlare = interpolate(t, [0, 0.5, 1.3, 2.0], [6, 26, 18, 0], clamp);
  const bookIn = interpolate(t, [0.55, 1.7], [0, 1], {...clamp, easing: ease});
  const bookBlur = interpolate(t, [0.55, 1.6], [18, 0], clamp);
  const rotY = interpolate(t, [0.55, 6], [0, 21], {...clamp, easing: Easing.bezier(0.33, 0, 0.2, 1)});
  const scale = interpolate(t, [0.55, 6], [1.07, 0.93], {...clamp, easing: Easing.bezier(0.33, 0, 0.3, 1)});
  const lift = interpolate(t, [0.55, 6], [30, -10], clamp);
  const sweep = interpolate(t, [1.9, 3.3], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});

  const titleIn = interpolate(t, [2.4, 3.4], [0, 1], {...clamp, easing: ease});
  const subIn = interpolate(t, [3.1, 4.0], [0, 1], {...clamp, easing: ease});
  const ctaIn = interpolate(t, [3.7, 4.5], [0, 1], {...clamp, easing: ease});
  const ctaShine = interpolate(t, [4.6, 5.6], [-0.3, 1.3], clamp);
  const fadeOut = interpolate(t, [5.75, 6], [1, 0.92], clamp);

  const motes = new Array(70).fill(0).map((_, i) => {
    const x0 = random(`x${i}`) * width;
    const y0 = random(`y${i}`) * height;
    const sp = 6 + random(`s${i}`) * 18;
    const r = 1 + random(`r${i}`) * 2.6;
    const tw = 0.35 + 0.65 * Math.abs(Math.sin(t * (0.6 + random(`w${i}`)) + i));
    return {x: (x0 + t * sp * 0.6) % width, y: (y0 - t * sp + height) % height, r, o: tw * (0.15 + random(`o${i}`) * 0.4)};
  });

  return (
    <AbsoluteFill style={{background: '#020306', overflow: 'hidden', opacity: fadeOut}}>
      {/* atmosphere: deep space with a faint blue horizon glow echoing the cover's earth */}
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(ellipse 120% 55% at 50% 38%, rgba(40,58,92,0.35), transparent 70%), radial-gradient(ellipse 140% 40% at 50% 112%, rgba(70,120,210,0.28), transparent 60%)',
        }}
      />
      {/* warm key light pool behind the book */}
      <div
        style={{
          position: 'absolute',
          left: width / 2 - 520,
          top: BOOK_TOP - 120,
          width: 1040,
          height: 1100,
          borderRadius: '50%',
          background: 'radial-gradient(ellipse, rgba(255,210,150,0.13), transparent 62%)',
          opacity: bookIn,
        }}
      />
      {/* dust motes */}
      {motes.map((m, i) => (
        <div key={i} style={{position: 'absolute', left: m.x, top: m.y, width: m.r, height: m.r, borderRadius: '50%', background: '#f4e7d2', opacity: m.o, filter: 'blur(0.6px)'}} />
      ))}

      {/* book + reflection */}
      <div style={{position: 'absolute', left: 0, right: 0, top: BOOK_TOP + lift, display: 'flex', justifyContent: 'center', perspective: 1900}}>
        <div style={{transform: `scale(${scale})`, opacity: bookIn, filter: `blur(${bookBlur}px) drop-shadow(0 40px 60px rgba(0,0,0,0.85))`, transformStyle: 'preserve-3d'}}>
          <Book rotY={rotY} sweep={sweep} />
        </div>
      </div>
      {/* the guiding star: flares first, then hands over to the cover's own star */}
      <Star x={starX} y={starY + lift} size={starFlare} opacity={starIn * interpolate(t, [1.4, 2.0], [1, 0], clamp)} />

      {/* end line */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 1218, textAlign: 'center', color: '#fff'}}>
        <div
          style={{
            fontFamily: 'TNSLight',
            fontSize: 50,
            letterSpacing: `${interpolate(titleIn, [0, 1], [0.42, 0.24])}em`,
            paddingLeft: '0.24em',
            whiteSpace: 'nowrap',
            opacity: titleIn,
            filter: `blur(${(1 - titleIn) * 8}px)`,
            textShadow: '0 2px 24px rgba(0,0,0,0.9)',
          }}
        >
          THE TRADER’S NORTH STAR
        </div>
        <div
          style={{
            marginTop: 26,
            fontFamily: 'TNSExtraLight',
            fontSize: 40,
            letterSpacing: '0.02em',
            color: '#d7dde8',
            opacity: subIn,
            transform: `translateY(${(1 - subIn) * 14}px)`,
          }}
        >
          A clearer perspective on trading.
        </div>
        <div style={{marginTop: 58, display: 'flex', justifyContent: 'center', opacity: ctaIn, transform: `translateY(${(1 - ctaIn) * 14}px)`}}>
          <div
            style={{
              position: 'relative',
              overflow: 'hidden',
              padding: '22px 44px 22px 52px',
              border: '1.5px solid rgba(255,232,196,0.75)',
              borderRadius: 999,
              fontFamily: 'TNSMedium',
              fontSize: 30,
              letterSpacing: '0.3em',
              color: '#fff3e0',
              background: 'rgba(255,220,170,0.06)',
              boxShadow: '0 0 40px rgba(255,210,150,0.18)',
            }}
          >
            E-BOOK — LINK IN BIO
            <div
              style={{
                position: 'absolute',
                top: 0,
                bottom: 0,
                width: 140,
                left: `${ctaShine * 100}%`,
                transform: 'translateX(-50%) skewX(-20deg)',
                background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.35), transparent)',
              }}
            />
          </div>
        </div>
        <div style={{marginTop: 34, fontFamily: 'TNSLight', fontSize: 22, letterSpacing: '0.08em', color: 'rgba(255,255,255,0.45)', opacity: ctaIn}}>
          Education, not financial advice.
        </div>
      </div>

      {/* vignette + grain */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 85% 75% at 50% 45%, transparent 55%, rgba(0,0,0,0.75))'}} />
      <AbsoluteFill style={{opacity: 0.07, mixBlendMode: 'overlay'}}>
        <svg width={width} height={height}>
          <filter id="g">
            <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={frame % 24} />
          </filter>
          <rect width="100%" height="100%" filter="url(#g)" />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
