import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {Broll} from './Broll';
import {ensureIGFonts, IG_EDIT, IG_SANS, IG_SERIF, IG_TIMES} from './fontsIG';
import type {FraseProps, Texto} from './types';

ensureIGFonts();

const FAMILY = {sans: IG_SANS, serif: IG_SERIF, times: IG_TIMES};

// *palabra* -> cursiva serif editorial, un poco más grande (resalta sin gritar)
export const rico = (text: string, size: number, sombra = true, fuerte = false) =>
  text.split(/(\*[^*]+\*)/g).map((part, i) =>
    part.startsWith('*') && part.endsWith('*') ? (
      <span key={i} style={{fontFamily: IG_EDIT, fontStyle: 'italic', fontWeight: 400, fontSize: size * 1.18, letterSpacing: 0, textShadow: sombra ? (fuerte ? '0 0 24px rgba(0,0,0,0.9), 0 0 8px rgba(0,0,0,0.85), 0 0 2px rgba(0,0,0,0.9)' : '0 2px 10px rgba(0,0,0,0.75), 0 0 3px rgba(0,0,0,0.65)') : undefined}}>
        {part.slice(1, -1)}
      </span>
    ) : (
      <React.Fragment key={i}>{part}</React.Fragment>
    ),
  );

// Texto como el de Instagram: centrado, sin animación, sombra suave. "\n" = salto de línea.
// Zona segura de Reels (1080x1920): texto entre y=250 y y=1350, ancho máx. 840 px centrado (iconos a la derecha, perfil abajo).
export const Linea: React.FC<{t: Texto}> = ({t}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = frame / fps;
  if (s < t.at || s >= t.until) return null;
  return (
    <AbsoluteFill style={{top: t.y, height: 'auto', bottom: 'auto', alignItems: 'center', padding: '0 50px'}}>
      <div
        style={{
          transform: `translate(${t.dx ?? 0}px, -50%)`,
          fontFamily: FAMILY[t.font],
          fontWeight: t.weight ?? 700,
          fontSize: t.size,
          lineHeight: t.lineHeight ?? (t.caja ? 1.42 : 1.16),
          letterSpacing: t.tracking ?? 0,
          color: t.color ?? 'white',
          textAlign: 'center',
          whiteSpace: 'pre-line',
          maxWidth: t.maxWidth ?? 840,
          textShadow: t.shadow === false || t.caja ? undefined : t.halo === 'fuerte' ? '0 0 26px rgba(0,0,0,0.9), 0 0 10px rgba(0,0,0,0.85), 0 2px 4px rgba(0,0,0,0.9), 0 0 2px rgba(0,0,0,0.9)' : t.halo ? '0 0 22px rgba(0,0,0,0.75), 0 2px 8px rgba(0,0,0,0.7), 0 0 3px rgba(0,0,0,0.6)' : '0 2px 12px rgba(0,0,0,0.5), 0 1px 3px rgba(0,0,0,0.4)',
          WebkitTextStroke: t.outline ? `${Math.max(2, Math.round(t.size * 0.06))}px ${t.outline}` : undefined,
          paintOrder: 'stroke fill',
        }}
      >
        {t.caja ? (
          <span style={{background: t.caja, padding: '0.1em 0.34em', borderRadius: '0.24em', boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone'}}>
            {rico(t.text, t.size, false)}
          </span>
        ) : (
          rico(t.text, t.size, t.shadow !== false, t.halo === 'fuerte')
        )}
      </div>
    </AbsoluteFill>
  );
};

export const ReelFrase: React.FC<FraseProps> = ({shots, textos, overlay = false}) => (
  <AbsoluteFill style={{backgroundColor: overlay ? 'transparent' : 'black'}}>
    {overlay ? null : <Broll shots={shots} />}
    {textos.map((t, i) => (
      <Linea key={i} t={t} />
    ))}
  </AbsoluteFill>
);
