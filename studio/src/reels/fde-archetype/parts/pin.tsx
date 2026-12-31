import React from 'react';
import { pop, ramp } from '../../../lib';
import { C } from '../../../theme';
import { Tag, marker } from '../parts';
import type { Markers } from '../parts';

/**
 * A Tag pinned above a marker of a Blender shot. It pops in at `at`, follows the marker, fades from `out`,
 * and fades by itself when the marker leaves the stage or the frame.
 */
export const Pin: React.FC<{
  m: Markers;
  name: string;
  t: number;
  from: number;
  at: number;
  out?: number;
  dy?: number;
  dx?: number;
  color?: string;
  size?: number;
  children: React.ReactNode;
}> = ({ m, name, t, from, at, out = Infinity, dy = 44, dx = 0, color = C.white, size = 34, children }) => {
  if (t < at) return null;
  const p = marker(m, name, t, from);
  const x = p.x + dx;
  const y = p.y - dy;
  // Keep labels inside the stage: fade near its top edge and near the frame's sides.
  const inStage = ramp(y, 345, 375) * ramp(x, 110, 170) * (1 - ramp(x, 910, 970)) * (1 - ramp(y, 1270, 1300));
  const leave = Number.isFinite(out) ? 1 - ramp(t, out, out + 0.2) : 1;
  const opacity = (p.visible ? 1 : 0) * inStage * Math.min(1, pop(t, at) * 2) * leave;
  if (opacity <= 0.001) return null;
  return (
    <Tag x={x} y={y} center color={color} size={size} opacity={opacity} scale={0.6 + 0.4 * pop(t, at)}>
      {children}
    </Tag>
  );
};

/** A tick drawn as a shape, so it does not depend on a font having the glyph. */
export const Tick: React.FC<{ size?: number; color?: string }> = ({ size = 30, color = C.green }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{ display: 'inline-block', verticalAlign: '-0.14em', marginLeft: 10 }}>
    <path d="M4 12.5 L9.5 18 L20 6.5" fill="none" stroke={color} strokeWidth={3.6} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);
