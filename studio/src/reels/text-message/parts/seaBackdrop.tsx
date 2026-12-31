import React from 'react';
import { AbsoluteFill } from 'remotion';
import { rnd } from './seaUtil';

/** Full-frame deep water: blue falling to black, slow light shafts from the surface, drifting specks. */
export const DeepSea: React.FC<{ t: number; rays?: number; specks?: number; deep?: boolean }> = ({ t, rays = 1, specks = 46, deep }) => (
  <AbsoluteFill style={{ overflow: 'hidden' }}>
    <AbsoluteFill
      style={{
        background: deep
          ? 'linear-gradient(180deg, #08305C 0%, #062347 22%, #041630 48%, #030D1F 72%, #020812 100%)'
          : 'linear-gradient(180deg, #0B4078 0%, #082E5C 22%, #051D40 48%, #031228 72%, #020A17 100%)',
      }}
    />
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse 70% 40% at 50% 0%, rgba(120,190,255,0.28), transparent 70%)' }} />
    {Array.from({ length: 7 }, (_, i) => {
      const x = -80 + i * 175 + Math.sin(t * 0.25 + i * 1.7) * 30;
      const w = 50 + rnd(i + 3) * 110;
      const o = (0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * (0.7 + rnd(i) * 0.6) + i * 2.3))) * rays;
      return (
        <div
          key={i}
          style={{
            position: 'absolute',
            left: x,
            top: -120,
            width: w,
            height: 1150 + rnd(i + 9) * 350,
            background: 'linear-gradient(180deg, rgba(170,215,255,0.22), rgba(170,215,255,0.07) 55%, transparent)',
            transform: `skewX(${-17 + i * 1.5}deg)`,
            transformOrigin: 'top left',
            filter: 'blur(16px)',
            opacity: o,
          }}
        />
      );
    })}
    {Array.from({ length: specks }, (_, i) => {
      const depth = rnd(i + 40); // 0 far, 1 near
      const span = 1500;
      const x = (((rnd(i + 1) * 1160 + t * (10 + depth * 26)) % 1160) + 1160) % 1160 - 40;
      const y = 200 + ((((rnd(i + 2) * span - t * (8 + depth * 22)) % span) + span) % span) + Math.sin(t * 1.1 + i) * 8;
      const r = 1.5 + depth * 4.5;
      return (
        <div
          key={i}
          style={{
            position: 'absolute',
            left: x,
            top: y,
            width: r * 2,
            height: r * 2,
            borderRadius: r,
            background: `rgba(190,225,255,${0.12 + (1 - Math.abs(depth - 0.5)) * 0.22})`,
            filter: `blur(${depth > 0.75 ? 4 : depth < 0.25 ? 1.5 : 0.6}px)`,
          }}
        />
      );
    })}
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 42%, transparent 45%, rgba(0,4,12,0.6) 100%)' }} />
  </AbsoluteFill>
);
