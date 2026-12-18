import {continueRender, delayRender} from 'remotion';
import inter600 from './fonts/inter-latin-600-normal.woff2';
import inter700 from './fonts/inter-latin-700-normal.woff2';
import inter800 from './fonts/inter-latin-800-normal.woff2';
import serif600 from './fonts/source-serif-4-latin-600-normal.woff2';
import serif700 from './fonts/source-serif-4-latin-700-normal.woff2';
import tinos400 from './fonts/tinos-latin-400-normal.woff2';
import instr400 from './fonts/instrument-serif-latin-400-normal.woff2';
import instr400i from './fonts/instrument-serif-latin-400-italic.woff2';

// Letras parecidas a las de los textos nativos de Instagram (Clásica / serif), para que no parezca hecho por IA.
export const IG_SANS = 'IGSans';
export const IG_SERIF = 'IGSerif';
export const IG_TIMES = 'IGTimes';
// Serif editorial (cursiva) para resaltar palabras: el toque «aesthetic» (Instrument Serif, OFL).
export const IG_EDIT = 'IGEdit';

let loaded = false;
export const ensureIGFonts = () => {
  if (loaded || typeof document === 'undefined') return;
  loaded = true;
  const handle = delayRender('Cargando letras IG');
  const faces = [
    new FontFace(IG_SANS, `url(${inter600}) format('woff2')`, {weight: '600'}),
    new FontFace(IG_SANS, `url(${inter700}) format('woff2')`, {weight: '700'}),
    new FontFace(IG_SANS, `url(${inter800}) format('woff2')`, {weight: '800'}),
    new FontFace(IG_SERIF, `url(${serif600}) format('woff2')`, {weight: '600'}),
    new FontFace(IG_SERIF, `url(${serif700}) format('woff2')`, {weight: '700'}),
    new FontFace(IG_TIMES, `url(${tinos400}) format('woff2')`, {weight: '400'}),
    new FontFace(IG_EDIT, `url(${instr400}) format('woff2')`, {weight: '400', style: 'normal'}),
    new FontFace(IG_EDIT, `url(${instr400i}) format('woff2')`, {weight: '400', style: 'italic'}),
  ];
  Promise.all(faces.map((f) => f.load()))
    .then((fs) => {
      fs.forEach((f) => document.fonts.add(f));
      continueRender(handle);
    })
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
};
