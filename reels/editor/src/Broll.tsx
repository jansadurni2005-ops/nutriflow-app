import React from 'react';
import {AbsoluteFill, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import type {Shot} from './types';

const ShotView: React.FC<{shot: Shot; frames: number}> = ({shot, frames}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const kb = shot.kb === 'in' ? [1, 1.08] : shot.kb === 'out' ? [1.08, 1] : [1.02, 1.02];
  const base = interpolate(frame, [0, frames], kb, {extrapolateRight: 'clamp'});
  // "punch" de energía en el corte: entra 5% más grande y asienta en 5 frames
  const punch = interpolate(frame, [0, 5], [1.05, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const scale = shot.zoom * base * punch;
  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: 'black'}}>
      <AbsoluteFill
        style={{
          transform: `scale(${scale})`,
          transformOrigin: `${shot.x * 100}% ${shot.y * 100}%`,
        }}
      >
        <OffthreadVideo
          src={staticFile(shot.src)}
          muted
          trimBefore={Math.round(shot.clipStart * fps)}
          playbackRate={shot.rate}
          style={{width: '100%', height: '100%', objectFit: 'cover', transform: shot.mirror ? 'scaleX(-1)' : undefined}}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Broll: React.FC<{shots: Shot[]}> = ({shots}) => {
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill>
      {shots.map((s, i) => {
        const from = Math.round(s.from * fps);
        const to = Math.round((s.from + s.dur) * fps);
        return (
          <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)} premountFor={15}>
            <ShotView shot={s} frames={to - from} />
          </Sequence>
        );
      })}
      {/* velo suave solo donde va texto (arriba rótulos, abajo subtítulos); el centro queda limpio */}
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(to bottom, rgba(0,0,0,0.22) 0%, rgba(0,0,0,0.06) 24%, rgba(0,0,0,0) 46%, rgba(0,0,0,0.16) 60%, rgba(0,0,0,0.24) 74%, rgba(0,0,0,0.1) 88%, rgba(0,0,0,0.18) 100%)',
        }}
      />
    </AbsoluteFill>
  );
};
