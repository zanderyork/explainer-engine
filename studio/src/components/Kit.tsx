import React from 'react';
import { interpolate } from 'remotion';
import { C, MONO, SANS } from '../theme';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

/** Value that moves through keyframes: fly(t, [t0, t1, ...], [v0, v1, ...]). Clamped at both ends. */
export const fly = (t: number, times: number[], values: number[]) => interpolate(t, times, values, clamp);

/** A titled box for a part of a system (the model, a service). `glow` 0..1 lights it in the energy colour. */
export const Panel: React.FC<{
  x: number;
  y: number;
  w: number;
  h: number;
  title: string;
  sub?: string;
  glow?: number;
  enter?: number;
  dim?: number;
  color?: string;
  children?: React.ReactNode;
}> = ({ x, y, w, h, title, sub, glow = 0, enter = 1, dim = 0, color = C.amber, children }) => (
  <div
    style={{
      position: 'absolute',
      left: x,
      top: y,
      width: w,
      height: h,
      boxSizing: 'border-box',
      padding: '22px 30px',
      borderRadius: 24,
      background: C.panel,
      border: `2px solid ${glow > 0.01 ? color : C.faint}`,
      boxShadow: `0 0 ${60 * glow}px ${color}${Math.round(90 * glow).toString(16).padStart(2, '0')}, 0 30px 80px rgba(0,0,0,0.5)`,
      opacity: enter * (1 - 0.6 * dim),
      transform: `scale(${0.92 + 0.08 * enter})`,
    }}
  >
    <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 44, letterSpacing: '0.08em', color: C.white }}>{title}</div>
    {sub ? <div style={{ fontFamily: MONO, fontSize: 27, color: C.dim, marginTop: 4 }}>{sub}</div> : null}
    {children}
  </div>
);

/** A message drawn as a card of monospace text. Amber for requests, blue for results. */
export const Note: React.FC<{
  x: number;
  y: number;
  w: number;
  color?: string;
  opacity?: number;
  scale?: number;
  size?: number;
  children: React.ReactNode;
}> = ({ x, y, w, color = C.amber, opacity = 1, scale = 1, size = 28, children }) => (
  <pre
    style={{
      position: 'absolute',
      left: x,
      top: y,
      width: w,
      margin: 0,
      boxSizing: 'border-box',
      padding: '16px 22px',
      borderRadius: 16,
      background: '#0F1014',
      border: `2px solid ${color}`,
      boxShadow: `0 0 40px ${color}33`,
      fontFamily: MONO,
      fontSize: size,
      lineHeight: 1.45,
      color: C.white,
      opacity,
      transform: `scale(${scale})`,
      whiteSpace: 'pre-wrap',
    }}
  >
    {children}
  </pre>
);

/** Small rounded label, for tool names, states and tags. */
export const Chip: React.FC<{ label: string; color?: string; on?: number; style?: React.CSSProperties }> = ({ label, color = C.white, on = 0, style }) => (
  <span
    style={{
      display: 'inline-block',
      padding: '6px 16px',
      borderRadius: 999,
      border: `2px solid ${on > 0.5 ? color : C.faint}`,
      background: on > 0.5 ? `${color}22` : 'rgba(255,255,255,0.04)',
      fontFamily: MONO,
      fontSize: 28,
      color: on > 0.5 ? color : C.white,
      ...style,
    }}
  >
    {label}
  </span>
);

/** Rubber stamp: ALLOWED, DENIED, NO ACCESS. `p` 0..1 slams it in. */
export const Stamp: React.FC<{ x: number; y: number; label: string; color: string; p: number; rotate?: number }> = ({ x, y, label, color, p, rotate = -8 }) =>
  p <= 0 ? null : (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        padding: '6px 18px',
        border: `4px solid ${color}`,
        borderRadius: 10,
        fontFamily: SANS,
        fontWeight: 700,
        fontSize: 34,
        letterSpacing: '0.1em',
        color,
        background: 'rgba(11,11,14,0.85)',
        opacity: Math.min(1, p * 1.5),
        transform: `rotate(${rotate}deg) scale(${interpolate(p, [0, 1], [1.8, 1], clamp)})`,
      }}
    >
      {label}
    </div>
  );

/** A horizontal progress bar with a moving percentage. */
export const Bar: React.FC<{ value: number; color: string; width: number }> = ({ value, color, width }) => (
  <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
    <div style={{ width, height: 16, borderRadius: 8, background: 'rgba(255,255,255,0.08)', overflow: 'hidden' }}>
      <div style={{ width: `${value * 100}%`, height: '100%', background: color, borderRadius: 8 }} />
    </div>
    <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: 26, color }}>{Math.round(value * 100)}%</span>
  </div>
);
