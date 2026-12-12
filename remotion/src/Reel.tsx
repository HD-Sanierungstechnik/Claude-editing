import {AbsoluteFill, OffthreadVideo, Sequence, staticFile} from 'remotion';
import './fonts';
import {Captions} from './Captions';
import {EndCard} from './EndCard';
import {Hook} from './Hook';
import {Labels} from './Labels';
import {ReelProps} from './types';

export const Reel: React.FC<ReelProps> = (props) => {
  const {fps, durationInFrames, hook, cta} = props;
  const ctaFrames = cta ? Math.round(cta.durationSec * fps) : 0;
  const ctaStart = durationInFrames - ctaFrames;
  const hookFrames = hook ? Math.round(hook.durationSec * fps) : 0;

  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      {props.video ? <OffthreadVideo src={staticFile(props.video)} /> : null}
      <Sequence durationInFrames={ctaStart} layout="none">
        <Captions {...props} hideBeforeSec={0} />
        <Labels labels={props.labels ?? []} brand={props.brand} captionY={props.captions.position} />
      </Sequence>
      {hook ? (
        <Sequence durationInFrames={hookFrames} layout="none">
          <Hook text={hook.text} brand={props.brand} durationInFrames={hookFrames} />
        </Sequence>
      ) : null}
      {cta ? (
        <Sequence from={ctaStart} durationInFrames={ctaFrames} layout="none">
          <EndCard {...cta} brand={props.brand} />
        </Sequence>
      ) : null}
    </AbsoluteFill>
  );
};
