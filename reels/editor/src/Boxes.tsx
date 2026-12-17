import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {ANTON} from './fonts';
import {RED} from './Captions';
import type {Box} from './types';

// Estilo sin cajas: texto grande con contorno negro + sombra (se lee sobre cualquier fondo)
// y acentos en rojo (subrayado que barre, ✓, palabra clave).
const outline = (fs: number): React.CSSProperties => ({
  WebkitTextStroke: `${Math.round(fs * 0.09)}px black`,
  paintOrder: 'stroke fill',
  textShadow: '0 6px 20px rgba(0,0,0,0.65)',
});

// Palabras en MAYÚSCULAS del texto original (y el signo ≠) salen en rojo.
const Colored: React.FC<{text: string}> = ({text}) => (
  <>
    {text.split(/(\s+)/).map((tok, i) => {
      const red = tok === '≠' || (tok.length > 1 && tok === tok.toUpperCase() && /[A-ZÁÉÍÓÚÑ]/.test(tok));
      return (
        <span key={i} style={{color: red ? RED : 'white'}}>
          {tok.toUpperCase()}
        </span>
      );
    })}
  </>
);

const useLife = (at: number, until: number) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const local = Math.max(0, frame - Math.round(at * fps));
  const inS = spring({frame: local, fps, config: {damping: 15, stiffness: 190}});
  const out = interpolate(t, [until - 0.22, until], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic)});
  return {visible: t >= at && t < until, inS, out, local, t, fps, frame};
};

// Rótulo: frase corta arriba, entra deslizando y se subraya con una barra roja que barre.
const Rotulo: React.FC<{b: Extract<Box, {type: 'chip'}>}> = ({b}) => {
  const {visible, inS, out, local} = useLife(b.at, b.until);
  if (!visible) return null;
  const dir = b.side === 'right' ? 1 : -1;
  const bar = interpolate(local, [5, 13], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const fs = 92;
  return (
    <AbsoluteFill style={{top: 290, height: 260, alignItems: 'center', padding: '0 70px'}}>
      <div
        style={{
          transform: `translateX(${interpolate(inS, [0, 1], [dir * 160, 0])}px) translateY(${-out * 40}px) scale(${interpolate(inS, [0, 1], [0.9, 1])})`,
          opacity: interpolate(inS, [0, 0.35], [0, 1], {extrapolateRight: 'clamp'}) * (1 - out),
          textAlign: 'center',
          maxWidth: 920,
        }}
      >
        <div style={{fontFamily: ANTON, fontSize: fs, lineHeight: 1.05, letterSpacing: 1, ...outline(fs)}}>
          <Colored text={b.text} />
        </div>
        <div
          style={{
            height: 14,
            marginTop: 8,
            background: RED,
            borderRadius: 7,
            transform: `scaleX(${bar}) skewX(-12deg)`,
            transformOrigin: dir < 0 ? 'left center' : 'right center',
            boxShadow: '0 4px 14px rgba(0,0,0,0.45)',
          }}
        />
        {b.sub ? <div style={{fontFamily: ANTON, fontSize: 48, marginTop: 10, color: 'white', ...outline(48)}}>{b.sub.toUpperCase()}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

// Lista que se va construyendo: cada punto aparece cuando lo dices, con su ✓ rojo.
const Lista: React.FC<{b: Extract<Box, {type: 'check'}>}> = ({b}) => {
  const {visible, inS, out, t, fps, frame} = useLife(b.at, b.until);
  if (!visible) return null;
  return (
    <AbsoluteFill style={{top: 250, height: 760, alignItems: 'flex-start', padding: '0 70px'}}>
      <div style={{transform: `translateX(${-out * 900}px)`, opacity: 1 - out * 0.6}}>
        {b.title ? (
          <div
            style={{
              fontFamily: ANTON,
              fontSize: 68,
              color: RED,
              letterSpacing: 2,
              marginBottom: 10,
              opacity: interpolate(inS, [0, 0.4], [0, 1], {extrapolateRight: 'clamp'}),
              transform: `translateX(${interpolate(inS, [0, 1], [-80, 0])}px)`,
              ...outline(68),
            }}
          >
            {b.title.toUpperCase()}
          </div>
        ) : null}
        {b.items.map((it, i) => {
          if (t < it.at) return null;
          const s = spring({frame: Math.max(0, frame - Math.round(it.at * fps)), fps, config: {damping: 13, stiffness: 210}});
          return (
            <div
              key={i}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 24,
                margin: '6px 0',
                opacity: interpolate(s, [0, 0.35], [0, 1], {extrapolateRight: 'clamp'}),
                transform: `translateX(${interpolate(s, [0, 1], [-90, 0])}px)`,
              }}
            >
              <div
                style={{
                  width: 74,
                  height: 74,
                  borderRadius: 37,
                  background: RED,
                  color: 'white',
                  fontFamily: ANTON,
                  fontSize: 46,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  transform: `scale(${interpolate(s, [0, 1], [0.2, 1])})`,
                  boxShadow: '0 6px 16px rgba(0,0,0,0.5)',
                  border: '3px solid rgba(0,0,0,0.55)',
                  flexShrink: 0,
                }}
              >
                {b.mark === 'x' ? '✕' : '✓'}
              </div>
              <div style={{fontFamily: ANTON, fontSize: 88, color: 'white', lineHeight: 1.05, ...outline(88)}}>{it.text.toUpperCase()}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// Llamada final: la imagen se oscurece un poco y entra el mensaje por líneas, con la palabra clave en una etiqueta roja que late.
const Protocolo: React.FC<{b: Extract<Box, {type: 'protocolo'}>}> = ({b}) => {
  const {visible, local, t, fps} = useLife(b.at, b.until + 1);
  if (!visible || t >= b.until) return null;
  const dim = interpolate(local, [0, 8], [0, 0.3], {extrapolateRight: 'clamp'});
  const line = (k: number) => {
    const s = spring({frame: Math.max(0, local - k * 3), fps, config: {damping: 13, stiffness: 190}});
    return {opacity: interpolate(s, [0, 0.3], [0, 1], {extrapolateRight: 'clamp'}), transform: `translateY(${interpolate(s, [0, 1], [70, 0])}px)`};
  };
  const pulse = 1 + 0.04 * Math.sin((t - b.at) * 7);
  return (
    <>
      <AbsoluteFill style={{background: `rgba(0,0,0,${dim})`}} />
      <AbsoluteFill style={{top: 300, height: 760, alignItems: 'center', justifyContent: 'center', textAlign: 'center'}}>
        <div style={{fontFamily: ANTON, fontSize: 46, letterSpacing: 6, color: 'white', ...outline(46), ...line(0)}}>
          GRATIS · PARA CORREDORES
        </div>
        <div style={{fontFamily: ANTON, fontSize: 150, lineHeight: 1.02, color: 'white', marginTop: 6, ...outline(150), ...line(1)}}>COMENTA</div>
        <div style={{...line(2)}}>
          <div
            style={{
              display: 'inline-block',
              marginTop: 10,
              background: RED,
              color: 'white',
              fontFamily: ANTON,
              fontSize: 138,
              lineHeight: 1.1,
              padding: '4px 46px 10px',
              borderRadius: 26,
              transform: `rotate(-3deg) scale(${pulse})`,
              boxShadow: '0 16px 40px rgba(0,0,0,0.55)',
            }}
          >
            {b.keyword}
          </div>
        </div>
        <div style={{fontFamily: ANTON, fontSize: 58, color: 'white', marginTop: 26, letterSpacing: 1, ...outline(58), ...line(3)}}>
          Y TE ENVÍO <span style={{color: RED}}>EL PROTOCOLO</span> POR DM
        </div>
      </AbsoluteFill>
    </>
  );
};

export const Boxes: React.FC<{boxes: Box[]}> = ({boxes}) => (
  <AbsoluteFill>
    {boxes.map((b, i) =>
      b.type === 'chip' ? <Rotulo key={i} b={b} /> : b.type === 'check' ? <Lista key={i} b={b} /> : <Protocolo key={i} b={b} />
    )}
  </AbsoluteFill>
);
