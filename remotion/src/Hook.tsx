import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {HEAVY} from './fonts';
import {ReelProps} from './types';

// Hook-Text oben im Bild: knallt in Frame 0 rein (kein Fade, Aufmerksamkeit sofort)
export const Hook: React.FC<{
  text: string;
  brand: ReelProps['brand'];
  durationInFrames: number;
  top?: number;
  size?: number;
}> = ({text, brand, durationInFrames, top = 300, size = 78}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pop = spring({frame, fps, config: {damping: 11, stiffness: 180}, from: 0.75, to: 1});
  const out = interpolate(frame, [durationInFrames - 6, durationInFrames], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: top}}>
      <div
        style={{
          transform: `scale(${pop}) rotate(-2deg)`,
          opacity: out,
          backgroundColor: brand.accent,
          color: '#111',
          fontFamily: HEAVY,
          fontSize: size,
          lineHeight: 1.1,
          padding: '22px 34px',
          borderRadius: 18,
          maxWidth: 900,
          textAlign: 'center',
          boxShadow: '0 12px 40px rgba(0,0,0,0.45)',
        }}
      >
        {text}
      </div>
    </AbsoluteFill>
  );
};
