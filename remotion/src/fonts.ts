import {continueRender, delayRender, staticFile} from 'remotion';

export const HEAVY = 'HDHeavy';
export const BOLD = 'HDBold';

const load = (name: string, file: string) => {
  const handle = delayRender(`font ${name}`);
  const face = new FontFace(name, `url(${staticFile(file)})`);
  face
    .load()
    .then(() => {
      document.fonts.add(face);
      continueRender(handle);
    })
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
};

load(HEAVY, 'fonts/InterDisplay-Black.otf');
load(BOLD, 'fonts/Inter-Bold.otf');

// READCHARGE (E-Book-Dachmarke): Serif für Hook/Titel, Mono für Kicker, Inter SemiBold für Untertitel. Alle OFL.
export const SERIF = 'RCSerif';
export const MONO = 'RCMono';
export const TEXT = 'RCText';
load(SERIF, 'fonts/Fraunces-SemiBold.woff2');
load(MONO, 'fonts/JetBrainsMono-Medium.woff2');
load(TEXT, 'fonts/Inter-SemiBold.woff2');

// NOIR (Cinematic-Reels): Inter Display, nahe an der Systemschrift der Referenz, OFL.
export const DISPLAY = 'NoirDisplay';
export const DISPLAY_SB = 'NoirDisplaySemi';
export const DISPLAY_R = 'NoirDisplayRegular';
export const DISPLAY_L = 'NoirDisplayLight';
load(DISPLAY, 'fonts/InterDisplay-Medium.woff2');
load(DISPLAY_SB, 'fonts/InterDisplay-SemiBold.woff2');
load(DISPLAY_R, 'fonts/InterDisplay-Regular.woff2');
load(DISPLAY_L, 'fonts/InterDisplay-Light.woff2');
