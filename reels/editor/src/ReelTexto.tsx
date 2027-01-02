import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Broll} from './Broll';
import {Boxes} from './Boxes';
import {Tarjetas} from './Tarjetas';
import {ensureFonts} from './fonts';
import type {TextoProps} from './types';

ensureFonts();

// Reel sin voz: b-roll + tarjetas de texto (pregunta → intriga → respuesta → PROTOCOLO).
// Sin audio: la música se añade en Instagram (audio en tendencia).
export const ReelTexto: React.FC<TextoProps> = ({shots, cards, boxes}) => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    <Broll shots={shots} />
    <Tarjetas cards={cards} />
    <Boxes boxes={boxes} />
  </AbsoluteFill>
);
