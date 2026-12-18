import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {Broll} from './Broll';
import {ensureIGFonts, IG_SANS, IG_SERIF, IG_TIMES} from './fontsIG';
import type {FraseProps, Texto} from './types';

ensureIGFonts();

const FAMILY = {sans: IG_SANS, serif: IG_SERIF, times: IG_TIMES};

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
          transform: 'translateY(-50%)',
          fontFamily: FAMILY[t.font],
          fontWeight: t.weight ?? 700,
          fontSize: t.size,
          lineHeight: t.lineHeight ?? 1.16,
          letterSpacing: t.tracking ?? 0,
          color: t.color ?? 'white',
          textAlign: 'center',
          whiteSpace: 'pre-line',
          maxWidth: t.maxWidth ?? 840,
          textShadow: t.shadow === false ? undefined : '0 2px 12px rgba(0,0,0,0.5)',
          WebkitTextStroke: t.outline ? `${Math.max(2, Math.round(t.size * 0.06))}px ${t.outline}` : undefined,
          paintOrder: 'stroke fill',
        }}
      >
        {t.text}
      </div>
    </AbsoluteFill>
  );
};

export const ReelFrase: React.FC<FraseProps> = ({shots, textos}) => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    <Broll shots={shots} />
    {textos.map((t, i) => (
      <Linea key={i} t={t} />
    ))}
  </AbsoluteFill>
);
