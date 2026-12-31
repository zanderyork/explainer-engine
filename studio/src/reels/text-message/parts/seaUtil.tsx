import React from 'react';
import { Tag } from '../parts';

/** Deterministic 0..1 noise from an index. Never Math.random(): frames render out of order. */
export const rnd = (i: number) => {
  const v = Math.sin(i * 12.9898) * 43758.5453;
  return v - Math.floor(v);
};

export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const smooth = (p: number) => p * p * (3 - 2 * p);

/** A `Tag` that pops in (p = pop value 0..1), scaling about a point `ox` px from its left edge. */
export const PopTag: React.FC<{
  x: number;
  y: number;
  p: number;
  color?: string;
  size?: number;
  light?: boolean;
  ox?: number;
  children: React.ReactNode;
}> = ({ x, y, p, color, size, light, ox = 0, children }) =>
  p <= 0 ? null : (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        opacity: Math.min(1, p * 1.6),
        transform: `scale(${0.6 + 0.4 * p})`,
        transformOrigin: `${ox}px 28px`,
      }}
    >
      <Tag x={0} y={0} color={color} size={size} light={light}>
        {children}
      </Tag>
    </div>
  );

/** Slow out-of-focus specks, for depth. Positions are seeded. */
export const Dust: React.FC<{ t: number; n?: number; color?: string; top?: number; bottom?: number; seed?: number }> = ({
  t,
  n = 24,
  color = '255,255,255',
  top = 340,
  bottom = 1290,
  seed = 0,
}) => (
  <>
    {Array.from({ length: n }, (_, i) => {
      const k = i + seed * 100;
      const x = 20 + rnd(k + 1) * 1040 + Math.sin(t * (0.2 + rnd(k + 2) * 0.3) + k) * 18;
      const span = bottom - top;
      const y = top + ((rnd(k + 3) * span - t * (6 + rnd(k + 4) * 14)) % span + span) % span;
      const r = 2 + rnd(k + 5) * 5;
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
            background: `rgba(${color},${0.08 + rnd(k + 6) * 0.16})`,
            filter: `blur(${1 + rnd(k + 7) * 3}px)`,
          }}
        />
      );
    })}
  </>
);
