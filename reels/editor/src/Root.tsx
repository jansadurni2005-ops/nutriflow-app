import React from 'react';
import {Composition} from 'remotion';
import {Reel} from './Reel';
import {ReelTexto} from './ReelTexto';
import {ReelFrase} from './ReelFrase';
import type {FraseProps, ReelProps, TextoProps} from './types';

const FPS = 30;

const defaultProps: ReelProps = {
  id: 'demo',
  voice: 'voz/demo.wav',
  duration: 5,
  words: [],
  shots: [],
  boxes: [],
};

const fraseDefault: FraseProps = {id: 'frase', duration: 5, shots: [], textos: []};
const textoDefault: TextoProps = {id: 'texto', duration: 5, shots: [], cards: [], boxes: []};

export const Root: React.FC = () => (
  <>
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
  <Composition
    id="Texto"
    component={ReelTexto as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={FPS * 5}
    defaultProps={textoDefault as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: Math.ceil((props as unknown as TextoProps).duration * FPS)})}
  />
  <Composition
    id="Frase"
    component={ReelFrase as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={FPS * 5}
    defaultProps={fraseDefault as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({durationInFrames: Math.ceil((props as unknown as FraseProps).duration * FPS)})}
  />
  </>
);
