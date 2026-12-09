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
