import React from 'react';
import {AbsoluteFill, Audio, staticFile} from 'remotion';
import {Broll} from './Broll';
import {Captions} from './Captions';
import {Boxes} from './Boxes';
import {Linea} from './ReelFrase';
import {ensureFonts} from './fonts';
import type {ReelProps} from './types';

ensureFonts();

export const Reel: React.FC<ReelProps> = ({voice, music, musicVolume = 0.12, words, shots, boxes, textos = [], capTop = 1110}) => {
  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      <Broll shots={shots} />
      <Boxes boxes={boxes} />
      {textos.map((t, i) => (
        <Linea key={i} t={t} />
      ))}
      <Captions words={words} top={capTop} />
      <Audio src={staticFile(voice)} />
      {music ? <Audio src={staticFile(music)} volume={musicVolume} /> : null}
    </AbsoluteFill>
  );
};
