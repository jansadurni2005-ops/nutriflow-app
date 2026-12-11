import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {ANTON, INTER} from './fonts';
import {RED} from './Captions';
import type {Box} from './types';

const useEnterExit = (at: number, until: number, fromX = -1) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const inS = spring({frame: Math.max(0, frame - Math.round(at * fps)), fps, config: {damping: 14, stiffness: 180}});
  const out = interpolate(t, [until - 0.2, until], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic)});
  const x = interpolate(inS, [0, 1], [fromX * 1100, 0]) + out * fromX * 1100;
  return {visible: t >= at && t < until, x, inS};
};

const Chip: React.FC<{b: Extract<Box, {type: 'chip'}>}> = ({b}) => {
  const dir = b.side === 'right' ? 1 : -1;
  const {visible, x} = useEnterExit(b.at, b.until, dir);
  if (!visible) return null;
  return (
    <AbsoluteFill style={{top: 250, height: 260, alignItems: b.side === 'right' ? 'flex-end' : 'flex-start', padding: '0 60px'}}>
      <div
        style={{
          transform: `translateX(${x}px)`,
          background: 'white',
          borderRadius: 26,
          padding: '22px 34px 22px 30px',
          borderLeft: `14px solid ${RED}`,
          boxShadow: '0 18px 40px rgba(0,0,0,0.35)',
          maxWidth: 860,
        }}
      >
        <div style={{fontFamily: ANTON, fontSize: 76, lineHeight: 1.05, color: '#0b0b0b', textTransform: 'uppercase'}}>{b.text}</div>
        {b.sub ? <div style={{fontFamily: INTER, fontWeight: 700, fontSize: 36, color: '#444', marginTop: 6}}>{b.sub}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

const Check: React.FC<{b: Extract<Box, {type: 'check'}>}> = ({b}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const {visible, x} = useEnterExit(b.at, b.until, -1);
  if (!visible) return null;
  return (
    <AbsoluteFill style={{top: 200, height: 700, alignItems: 'flex-start', padding: '0 60px'}}>
      <div
        style={{
          transform: `translateX(${x}px)`,
          background: 'rgba(255,255,255,0.96)',
          borderRadius: 30,
          padding: '26px 36px 18px 30px',
          boxShadow: '0 18px 40px rgba(0,0,0,0.35)',
          minWidth: 640,
          maxWidth: 900,
        }}
      >
        {b.title ? (
          <div style={{fontFamily: ANTON, fontSize: 56, color: RED, textTransform: 'uppercase', marginBottom: 8}}>{b.title}</div>
        ) : null}
        {b.items.map((it, i) => {
          const s = spring({frame: Math.max(0, frame - Math.round(it.at * fps)), fps, config: {damping: 13, stiffness: 200}});
          const shown = t >= it.at;
          return (
            <div
              key={i}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 22,
                margin: '10px 0',
                opacity: shown ? 1 : 0.18,
                transform: shown ? `translateX(${interpolate(s, [0, 1], [-60, 0])}px)` : 'none',
              }}
            >
              <div
                style={{
                  width: 62,
                  height: 62,
                  borderRadius: 31,
                  background: shown ? RED : '#bbb',
                  color: 'white',
                  fontFamily: ANTON,
                  fontSize: 40,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  transform: `scale(${shown ? interpolate(s, [0, 1], [0.3, 1]) : 1})`,
                  flexShrink: 0,
                }}
              >
                {shown ? '✓' : i + 1}
              </div>
              <div style={{fontFamily: ANTON, fontSize: 66, color: '#0b0b0b', textTransform: 'uppercase', lineHeight: 1.05}}>{it.text}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const Protocolo: React.FC<{b: Extract<Box, {type: 'protocolo'}>}> = ({b}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  if (t < b.at || t >= b.until) return null;
  const s = spring({frame: frame - Math.round(b.at * fps), fps, config: {damping: 12, stiffness: 170}});
  const y = interpolate(s, [0, 1], [500, 0]);
  const pulse = 1 + 0.035 * Math.sin((t - b.at) * 7);
  return (
    <AbsoluteFill style={{top: 260, height: 680, alignItems: 'center', justifyContent: 'center'}}>
      <div
        style={{
          transform: `translateY(${y}px)`,
          opacity: interpolate(s, [0, 0.4], [0, 1], {extrapolateRight: 'clamp'}),
          width: 900,
          background: 'rgba(10,10,10,0.94)',
          border: `5px solid ${RED}`,
          borderRadius: 40,
          padding: '34px 40px 38px',
          textAlign: 'center',
          boxShadow: '0 24px 60px rgba(0,0,0,0.5)',
        }}
      >
        <div style={{fontFamily: INTER, fontWeight: 800, fontSize: 34, letterSpacing: 6, color: '#bbb'}}>GRATIS · PARA CORREDORES</div>
        <div style={{fontFamily: ANTON, fontSize: 112, color: 'white', lineHeight: 1.05, marginTop: 6}}>
          EL <span style={{color: RED}}>PROTOCOLO</span>
        </div>
        <div style={{fontFamily: INTER, fontWeight: 700, fontSize: 40, color: '#ddd', marginTop: 10}}>Comenta la palabra</div>
        <div
          style={{
            display: 'inline-block',
            marginTop: 16,
            background: RED,
            color: 'white',
            fontFamily: ANTON,
            fontSize: 92,
            padding: '6px 44px 10px',
            borderRadius: 22,
            transform: `scale(${pulse})`,
          }}
        >
          {b.keyword}
        </div>
        <div style={{fontFamily: INTER, fontWeight: 700, fontSize: 36, color: '#ddd', marginTop: 18}}>y te lo envío por DM</div>
      </div>
    </AbsoluteFill>
  );
};

export const Boxes: React.FC<{boxes: Box[]}> = ({boxes}) => (
  <AbsoluteFill>
    {boxes.map((b, i) =>
      b.type === 'chip' ? <Chip key={i} b={b} /> : b.type === 'check' ? <Check key={i} b={b} /> : <Protocolo key={i} b={b} />
    )}
  </AbsoluteFill>
);
