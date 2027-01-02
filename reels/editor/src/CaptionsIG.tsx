import React, {useMemo} from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {IG_EDIT, IG_SANS} from './fontsIG';
import type {Word} from './types';

// Subtítulos «aesthetic»: frases cortas en minúscula, letra limpia tipo Instagram, sombra suave (sin contorno),
// palabras clave en cursiva serif. Entran con un fundido corto, sin rebotes.
type Frase = {words: Word[]; start: number; end: number};

const agrupar = (words: Word[]): Frase[] => {
  const out: Frase[] = [];
  let cur: Word[] = [];
  const flush = () => {
    if (cur.length) out.push({words: cur, start: cur[0].start, end: cur[cur.length - 1].end});
    cur = [];
  };
  words.forEach((w, i) => {
    const prev = words[i - 1];
    const chars = cur.reduce((a, b) => a + b.text.length + 1, 0) + w.text.length;
    if (cur.length && (cur.length >= 4 || chars > 22 || (prev && w.start - prev.end > 0.25) || (prev && /[.,;:!?…]$/.test(prev.text)))) flush();
    cur.push(w);
  });
  flush();
  return out;
};

const limpia = (t: string) => t.replace(/[.,;:…]+$/g, '');

export const CaptionsIG: React.FC<{words: Word[]; y: number; size?: number}> = ({words, y, size = 60}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const frases = useMemo(() => agrupar(words), [words]);
  const idx = frases.findIndex((f, i) => {
    const next = frases[i + 1];
    const hasta = next ? next.start - 0.03 : f.end + 0.8;
    return t >= f.start - 0.05 && t < hasta;
  });
  if (idx < 0) return null;
  const f = frases[idx];
  const op = interpolate(t, [f.start - 0.05, f.start + 0.07], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const lift = interpolate(op, [0, 1], [8, 0]);
  return (
    <AbsoluteFill style={{top: y, height: 'auto', bottom: 'auto', alignItems: 'center', padding: '0 120px'}}>
      <div
        style={{
          transform: `translateY(calc(-50% + ${lift}px))`,
          opacity: op,
          fontFamily: IG_SANS,
          fontWeight: 600,
          fontSize: size,
          lineHeight: 1.15,
          color: 'white',
          textAlign: 'center',
          maxWidth: 820,
          textShadow: '0 2px 14px rgba(0,0,0,0.55), 0 0 2px rgba(0,0,0,0.35)',
        }}
      >
        {f.words.map((w, i) => (
          <React.Fragment key={i}>
            {i > 0 ? ' ' : ''}
            {w.emph ? (
              <span style={{fontFamily: IG_EDIT, fontStyle: 'italic', fontWeight: 400, fontSize: size * 1.25, textShadow: '0 2px 10px rgba(0,0,0,0.75), 0 0 3px rgba(0,0,0,0.65)'}}>{limpia(w.text)}</span>
            ) : (
              limpia(w.text)
            )}
          </React.Fragment>
        ))}
      </div>
    </AbsoluteFill>
  );
};
