import React from 'react';
import {AbsoluteFill, Audio, staticFile} from 'remotion';
import {Broll} from './Broll';
import {Captions} from './Captions';
import {Boxes} from './Boxes';
import {ensureFonts} from './fonts';
import type {ReelProps} from './types';

ensureFonts();

export const Reel: React.FC<ReelProps> = ({voice, music, musicVolume = 0.12, words, shots, boxes}) => {
  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      <Broll shots={shots} />
      <Boxes boxes={boxes} />
      <Captions words={words} top={1110} />
      <Audio src={staticFile(voice)} />
      {music ? <Audio src={staticFile(music)} volume={musicVolume} /> : null}
    </AbsoluteFill>
  );
};
