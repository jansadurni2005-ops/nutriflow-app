import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {ANTON} from './fonts';
import {RED} from './Captions';
import type {Card} from './types';

// Tarjetas de texto para reels sin voz. Mismo lenguaje visual que los rótulos:
// Anton blanco con contorno negro, palabras en MAYÚSCULAS del guion en rojo, sin cajas ni filtros.
const outline = (fs: number): React.CSSProperties => ({
  WebkitTextStroke: `${Math.round(fs * 0.09)}px black`,
  paintOrder: 'stroke fill',
  textShadow: '0 6px 22px rgba(0,0,0,0.7)',
});

const isRed = (tok: string) => tok === '≠' || (tok.replace(/[^A-Za-zÁÉÍÓÚÑÜáéíóúñü]/g, '').length > 1 && tok === tok.toUpperCase() && /[A-ZÁÉÍÓÚÑ]/.test(tok));

// Las palabras entran una a una (pop) muy rápido: se lee a la vez que aparece.
const PopText: React.FC<{text: string; fs: number; local: number; step?: number; color?: string}> = ({text, fs, local, step = 2, color = 'white'}) => {
  const {fps} = useVideoConfig();
  const words = text.split(/\s+/).filter(Boolean);
  return (
    <div style={{fontFamily: ANTON, fontSize: fs, lineHeight: 1.06, letterSpacing: 0.5, textAlign: 'center', ...outline(fs)}}>
      {words.map((w, i) => {
        const s = spring({frame: Math.max(0, local - i * step), fps, config: {damping: 22, stiffness: 300}}); // sin rebote: las palabras no se pisan
        const shown = local >= i * step;
        return (
          <span
            key={i}
            style={{
              display: 'inline-block',
              margin: `0 ${fs * 0.14}px`,
              color: isRed(w) ? RED : color,
              opacity: shown ? interpolate(s, [0, 0.25], [0, 1], {extrapolateRight: 'clamp'}) : 0,
              transform: `scale(${interpolate(s, [0, 1], [0.55, 1])}) translateY(${interpolate(s, [0, 1], [fs * 0.25, 0])}px)`,
            }}
          >
            {w.toUpperCase()}
          </span>
        );
      })}
    </div>
  );
};

const useCard = (c: Card) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const local = frame - Math.round(c.at * fps);
  return {visible: t >= c.at && t < c.until, local, fps, t};
};

const Center: React.FC<{children: React.ReactNode; top?: number; height?: number}> = ({children, top = 380, height = 1060}) => (
  <AbsoluteFill style={{top, height, alignItems: 'center', justifyContent: 'center', padding: '0 70px'}}>
    <div style={{maxWidth: 930, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>{children}</div>
  </AbsoluteFill>
);

const fitSize = (text: string, max: number, k: number) => Math.min(max, Math.floor(k / Math.max(...text.split(/\s+/).map((w) => w.length), 1)));

const Hook: React.FC<{c: Extract<Card, {type: 'hook'}>}> = ({c}) => {
  const {visible, local, fps} = useCard(c);
  if (!visible) return null;
  const n = c.text.split(/\s+/).length;
  const subS = spring({frame: Math.max(0, local - n - 8), fps, config: {damping: 14, stiffness: 200}});
  const fs = c.text.length > 46 ? 106 : 118;
  return (
    <Center>
      <PopText text={c.text} fs={fs} local={local + Math.ceil(n * 0.6)} step={1} />
      {c.sub ? (
        <div
          style={{
            marginTop: 26,
            fontFamily: ANTON,
            fontSize: 56,
            color: 'white',
            letterSpacing: 1,
            opacity: interpolate(subS, [0, 0.3], [0, 1], {extrapolateRight: 'clamp'}),
            transform: `translateY(${interpolate(subS, [0, 1], [30, 0])}px)`,
            ...outline(56),
          }}
        >
          {c.sub.toUpperCase()}
        </div>
      ) : null}
    </Center>
  );
};

const Beat: React.FC<{c: Extract<Card, {type: 'beat'}>}> = ({c}) => {
  const {visible, local} = useCard(c);
  if (!visible) return null;
  const len = c.text.length;
  const fs = len > 52 ? 84 : len > 34 ? 94 : 108;
  return (
    <Center>
      <PopText text={c.text} fs={fs} local={local} step={2} />
    </Center>
  );
};

// La respuesta: entra de golpe, grande y en rojo, con un pequeño temblor.
const Reveal: React.FC<{c: Extract<Card, {type: 'reveal'}>}> = ({c}) => {
  const {visible, local, fps} = useCard(c);
  if (!visible) return null;
  const big = fitSize(c.text, 230, 1900);
  const slam = spring({frame: Math.max(0, local - (c.pre ? 6 : 0)), fps, config: {damping: 11, stiffness: 240}});
  const shake = local - (c.pre ? 6 : 0) < 8 ? Math.sin(local * 2.7) * 6 * (1 - slam) : 0;
  const shown = local >= (c.pre ? 6 : 0);
  return (
    <Center>
      {c.pre ? <PopText text={c.pre} fs={70} local={local} step={1} /> : null}
      <div
        style={{
          marginTop: c.pre ? 14 : 0,
          fontFamily: ANTON,
          fontSize: big,
          lineHeight: 1.0,
          color: RED,
          textAlign: 'center',
          opacity: shown ? 1 : 0,
          transform: `translateX(${shake}px) scale(${interpolate(slam, [0, 1], [1.7, 1])})`,
          ...outline(big),
        }}
      >
        {c.text.toUpperCase()}
      </div>
    </Center>
  );
};

// Cuenta atrás 3-2-1 para que la gente piense su respuesta (y se quede).
const Cuenta: React.FC<{c: Extract<Card, {type: 'cuenta'}>}> = ({c}) => {
  const {visible, local, fps} = useCard(c);
  if (!visible) return null;
  const total = Math.round((c.until - c.at) * fps);
  const per = total / 3;
  const k = Math.min(2, Math.floor(local / per));
  const ll = local - k * per;
  const s = spring({frame: ll, fps, config: {damping: 12, stiffness: 250}});
  const R = 150;
  const C = 2 * Math.PI * R;
  const prog = interpolate(ll, [0, per], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <Center>
      <PopText text={c.text || 'Piensa tu respuesta'} fs={74} local={local} step={1} />
      <div style={{position: 'relative', width: 360, height: 360, marginTop: 40}}>
        <svg width={360} height={360} style={{position: 'absolute', inset: 0, transform: 'rotate(-90deg)', filter: 'drop-shadow(0 6px 16px rgba(0,0,0,0.6))'}}>
          <circle cx={180} cy={180} r={R} fill="none" stroke="rgba(0,0,0,0.55)" strokeWidth={30} />
          <circle cx={180} cy={180} r={R} fill="none" stroke={RED} strokeWidth={22} strokeLinecap="round" strokeDasharray={C} strokeDashoffset={C * prog} />
        </svg>
        <div
          style={{
            position: 'absolute',
            inset: 0,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontFamily: ANTON,
            fontSize: 220,
            color: 'white',
            transform: `scale(${interpolate(s, [0, 1], [1.6, 1])})`,
            ...outline(220),
          }}
        >
          {3 - k}
        </div>
      </div>
    </Center>
  );
};

// La pregunta se queda fijada arriba (pequeña) hasta que llega la respuesta: el bucle sigue abierto.
const Pin: React.FC<{c: Extract<Card, {type: 'pin'}>}> = ({c}) => {
  const {visible, local, fps} = useCard(c);
  if (!visible) return null;
  const s = spring({frame: local, fps, config: {damping: 15, stiffness: 200}});
  const bar = interpolate(local, [4, 12], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  return (
    <AbsoluteFill style={{top: 240, height: 150, alignItems: 'center'}}>
      <div style={{opacity: interpolate(s, [0, 0.4], [0, 1], {extrapolateRight: 'clamp'}), transform: `translateY(${interpolate(s, [0, 1], [-40, 0])}px)`, textAlign: 'center'}}>
        <div style={{fontFamily: ANTON, fontSize: 58, color: 'white', letterSpacing: 1, ...outline(58)}}>{c.text.toUpperCase()}</div>
        <div style={{height: 10, marginTop: 6, background: RED, borderRadius: 5, transform: `scaleX(${bar}) skewX(-12deg)`, boxShadow: '0 4px 12px rgba(0,0,0,0.45)'}} />
      </div>
    </AbsoluteFill>
  );
};

export const Tarjetas: React.FC<{cards: Card[]}> = ({cards}) => (
  <AbsoluteFill>
    {cards.map((c, i) =>
      c.type === 'hook' ? (
        <Hook key={i} c={c} />
      ) : c.type === 'beat' ? (
        <Beat key={i} c={c} />
      ) : c.type === 'reveal' ? (
        <Reveal key={i} c={c} />
      ) : c.type === 'cuenta' ? (
        <Cuenta key={i} c={c} />
      ) : (
        <Pin key={i} c={c} />
      )
    )}
  </AbsoluteFill>
);
