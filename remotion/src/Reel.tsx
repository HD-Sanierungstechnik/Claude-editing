import {AbsoluteFill, OffthreadVideo, Sequence, staticFile} from 'remotion';
import './fonts';
import {Captions} from './Captions';
import {EndCard} from './EndCard';
import {Hook} from './Hook';
import {Labels} from './Labels';
import {Titles} from './Titles';
import {ChargeBar, Kicker, RcCaptions, RcEndCard, SerifHook} from './ReadCharge';
import {ReelProps} from './types';
import {NoirReel} from './Noir';

export const Reel: React.FC<ReelProps> = (props) => {
  const {fps, durationInFrames, hook, cta} = props;
  const ctaFrames = cta ? Math.round(cta.durationSec * fps) : 0;
  const ctaStart = durationInFrames - ctaFrames;
  const hookFrames = hook ? Math.round(hook.durationSec * fps) : 0;

  if (props.template === 'noir') {
    return <NoirReel {...props} />;
  }

  if (props.template === 'readcharge') {
    const contentSec = props.contentSec ?? ctaStart / fps;
    return (
      <AbsoluteFill style={{backgroundColor: 'black'}}>
        {props.video ? <OffthreadVideo src={staticFile(props.video)} /> : null}
        <Sequence durationInFrames={ctaStart} layout="none">
          <ChargeBar brand={props.brand} contentSec={contentSec} />
          {props.kicker ? <Kicker text={props.kicker} /> : null}
          <RcCaptions {...props} />
        </Sequence>
        <Titles titles={props.titles ?? []} brand={props.brand} serif />
        {hook ? (
          <Sequence durationInFrames={hookFrames} layout="none">
            <SerifHook text={hook.text} underline={props.underline} brand={props.brand} durationInFrames={hookFrames} size={props.layout?.hookSize ? Math.round(props.layout.hookSize * 1.35) : 104} />
          </Sequence>
        ) : null}
        {cta ? (
          <Sequence from={ctaStart} durationInFrames={ctaFrames} layout="none">
            <RcEndCard {...cta} brand={props.brand} cover={props.cover} kicker={props.kicker} />
          </Sequence>
        ) : null}
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      {props.video ? <OffthreadVideo src={staticFile(props.video)} /> : null}
      <Sequence durationInFrames={ctaStart} layout="none">
        <Captions {...props} hideBeforeSec={0} />
        <Labels labels={props.labels ?? []} brand={props.brand} captionY={props.captions.position} />
      </Sequence>
      <Titles titles={props.titles ?? []} brand={props.brand} />
      {hook ? (
        <Sequence durationInFrames={hookFrames} layout="none">
          <Hook
            text={hook.text}
            brand={props.brand}
            durationInFrames={hookFrames}
            top={props.layout?.hookTop}
            size={props.layout?.hookSize}
          />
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
