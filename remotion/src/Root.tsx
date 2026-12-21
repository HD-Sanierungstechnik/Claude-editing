import {Composition} from 'remotion';
import {Reel} from './Reel';
import {BookReveal} from './BookReveal';
import {NorthStarCinematic, TOTAL} from './NorthStarCinematic';
import {ReelProps} from './types';
import {BookShot} from './BookShot';

const defaults: ReelProps = {
  video: '',
  durationInFrames: 300,
  fps: 30,
  width: 1080,
  height: 1920,
  words: [
    {text: 'Das', start: 0.2, end: 0.4},
    {text: 'fanden', start: 0.4, end: 0.7},
    {text: 'wir', start: 0.7, end: 0.9},
    {text: 'hinter', start: 0.9, end: 1.2},
    {text: 'der', start: 1.2, end: 1.3},
    {text: 'Tapete', start: 1.3, end: 1.8},
    {text: 'Schimmel', start: 2.0, end: 2.6},
    {text: 'überall', start: 2.6, end: 3.2},
  ],
  highlight: ['schimmel', 'tapete'],
  hook: {text: 'Was steckt hinter dieser Wand?', durationSec: 2.5},
  cta: {title: 'Kostenlose Schadensanalyse', subtitle: 'Link in Bio', durationSec: 3},
  brand: {primary: '#0B3C5D', accent: '#FFD400', textColor: '#FFFFFF', logo: null, name: 'HD Sanierungstechnik'},
  captions: {wordsPerChunk: 3, position: 0.68},
  labels: [{text: '85 % Feuchte', start: 2.0, durationSec: 2.2, x: 0.5, y: 0.38, color: null}],
};

export const RemotionRoot: React.FC = () => (
  <>
  <Composition
    id="BookShot"
    component={BookShot}
    defaultProps={{ctaSec: 3.2}}
    durationInFrames={261}
    fps={30}
    width={1080}
    height={1920}
  />
  <Composition
    id="NorthStarCinematic"
    component={NorthStarCinematic}
    durationInFrames={TOTAL}
    fps={30}
    width={1080}
    height={1920}
  />
  <Composition
    id="BookReveal"
    component={BookReveal}
    durationInFrames={180}
    fps={30}
    width={1080}
    height={1920}
  />
  <Composition
    id="Reel"
    component={Reel}
    defaultProps={defaults}
    durationInFrames={defaults.durationInFrames}
    fps={defaults.fps}
    width={defaults.width}
    height={defaults.height}
    calculateMetadata={({props}) => ({
      durationInFrames: props.durationInFrames,
      fps: props.fps,
      width: props.width,
      height: props.height,
    })}
  />
  </>
);
