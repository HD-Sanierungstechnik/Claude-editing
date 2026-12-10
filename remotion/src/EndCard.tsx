import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {BOLD, HEAVY} from './fonts';
import {ReelProps} from './types';

// Endcard: Video wird abgedunkelt, CTA kommt rein, Button pulsiert (Handlungsimpuls)
export const EndCard: React.FC<{title: string; subtitle: string; brand: ReelProps['brand']}> = ({
  title,
  subtitle,
  brand,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dim = interpolate(frame, [0, 10], [0, 0.93], {extrapolateRight: 'clamp'});
  const rise = spring({frame, fps, config: {damping: 14}});
  const pulse = 1 + 0.04 * Math.sin((frame / fps) * Math.PI * 2.2);
  return (
    <AbsoluteFill>
      {/* Hintergrund weich wegblenden: Unschärfe + Markenfarbe, damit kein Restbild durchscheint */}
      <AbsoluteFill style={{backdropFilter: `blur(${dim * 40}px)`, WebkitBackdropFilter: `blur(${dim * 40}px)`}} />
      <AbsoluteFill style={{backgroundColor: brand.primary, opacity: dim}} />
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
          gap: 48,
          transform: `translateY(${(1 - rise) * 120}px)`,
          opacity: rise,
        }}
      >
        {brand.logo ? (
          <Img src={staticFile(brand.logo)} style={{width: 420, objectFit: 'contain'}} />
        ) : (
          <div style={{fontFamily: HEAVY, fontSize: 64, color: '#fff', textAlign: 'center', maxWidth: 900}}>
            {brand.name}
          </div>
        )}
        <div style={{fontFamily: HEAVY, fontSize: 84, color: '#fff', textAlign: 'center', maxWidth: 920, lineHeight: 1.1}}>
          {title}
        </div>
        <div
          style={{
            transform: `scale(${pulse})`,
            backgroundColor: brand.accent,
            color: '#111',
            fontFamily: BOLD,
            fontSize: 56,
            padding: '24px 56px',
            borderRadius: 999,
          }}
        >
          {subtitle} →
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
