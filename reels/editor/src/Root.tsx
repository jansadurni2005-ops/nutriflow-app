import React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import type {ReelProps} from './types';

const FPS = 30;

const defaultProps: ReelProps = {
  id: 'demo',
  voice: 'voz/demo.wav',
  duration: 5,
  words: [],
  shots: [],
  boxes: [],
};

export const Root: React.FC = () => (
  <Composition
    id="Reel"
    component={Reel as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={FPS * 5}
    defaultProps={defaultProps as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: Math.ceil((props as unknown as ReelProps).duration * FPS)})}
  />
);
