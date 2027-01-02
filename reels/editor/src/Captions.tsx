import React, {useMemo} from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {ANTON} from './fonts';
import type {Word} from './types';

export const RED = '#FF2B2B';

type Page = {words: Word[]; start: number; end: number};

// Agrupa en "páginas" de 1-3 palabras: corta en pausas, puntuación y palabras clave.
export const buildPages = (words: Word[]): Page[] => {
  const pages: Page[] = [];
  let cur: Word[] = [];
  const flush = () => {
    if (cur.length) pages.push({words: cur, start: cur[0].start, end: cur[cur.length - 1].end});
    cur = [];
  };
  words.forEach((w, i) => {
    const prev = words[i - 1];
    const chars = cur.reduce((a, b) => a + b.text.length + 1, 0) + w.text.length;
    const hasEmph = cur.some((c) => (c.emph ?? 0) > 0);
    if (
      cur.length &&
      (cur.length >= 3 ||
        chars > 15 ||
        (prev && w.start - prev.end > 0.28) ||
        (prev && /[.,;:!?…]$/.test(prev.text)) ||
        ((w.emph ?? 0) > 0 && cur.length >= 2) ||
        (hasEmph && cur.length >= 2))
    ) {
      flush();
    }
    cur.push(w);
  });
  flush();
  return pages;
};

const clean = (t: string) => t.replace(/[.,;:…]+$/g, '').toUpperCase();

const WordView: React.FC<{w: Word; size: number}> = ({w, size}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const appear = w.start - 0.04;
  const visible = t >= appear;
  const local = Math.max(0, Math.round((t - appear) * fps));
  const s = spring({frame: local, fps, config: {damping: 11, stiffness: 260, mass: 0.55}});
  const scale = visible ? interpolate(s, [0, 1], [0.45, 1]) : 1;
  const lift = visible ? interpolate(s, [0, 1], [28, 0]) : 0;
  const emph = w.emph ?? 0;
  const fs = emph ? size * 1.28 : size;
  return (
    <span
      style={{
        display: 'inline-block',
        fontFamily: ANTON,
        fontSize: fs,
        lineHeight: 1.02,
        color: emph === 2 ? RED : 'white',
        WebkitTextStroke: `${Math.round(fs * 0.11)}px black`,
        paintOrder: 'stroke fill',
        textShadow: '0 8px 22px rgba(0,0,0,0.55)',
        letterSpacing: 1,
        margin: '0 14px',
        opacity: visible ? 1 : 0,
        transform: `translateY(${lift}px) scale(${scale})`,
        transformOrigin: '50% 70%',
      }}
    >
      {clean(w.text)}
    </span>
  );
};

export const Captions: React.FC<{words: Word[]; top: number; hookUntil?: number}> = ({words, top, hookUntil = 2.2}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const pages = useMemo(() => buildPages(words), [words]);
  const idx = pages.findIndex((p, i) => {
    const next = pages[i + 1];
    const hideAt = next ? Math.min(next.start - 0.04, p.end + 0.7) : p.end + 0.6;
    return t >= p.start - 0.04 && t < hideAt;
  });
  if (idx < 0) return null;
  const page = pages[idx];
  const size = page.start < hookUntil ? 134 : 116; // el gancho entra más grande
  return (
    // tercio inferior: no tapa cara ni cuerpo y queda por encima del texto/botones de Instagram (zona segura)
    <AbsoluteFill style={{top, height: 400, justifyContent: 'center', alignItems: 'center', padding: '0 150px 0 70px'}}>
      <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'baseline', maxWidth: 880}}>
        {page.words.map((w, i) => (
          <WordView key={`${idx}-${i}`} w={w} size={size} />
        ))}
      </div>
    </AbsoluteFill>
  );
};
