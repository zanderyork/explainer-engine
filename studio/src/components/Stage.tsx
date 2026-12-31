import React from 'react';
import { AbsoluteFill, interpolate } from 'remotion';
import { pop, ramp } from '../lib';
import { C, MONO, SANS, Z } from '../theme';

/** Near-black background with a faint grid and vignette. `light` is the once-per-reel white flip. */
export const Background: React.FC<{ light?: boolean }> = ({ light }) => {
  const line = light ? 'rgba(0,0,0,0.05)' : 'rgba(255,255,255,0.04)';
  return (
    <AbsoluteFill
      style={{
        backgroundColor: light ? '#F6F6F4' : C.bg,
        backgroundImage: `linear-gradient(${line} 1px, transparent 1px), linear-gradient(90deg, ${line} 1px, transparent 1px)`,
        backgroundSize: '60px 60px',
      }}
    >
      <AbsoluteFill
        style={{
          background: light
            ? 'radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(0,0,0,0.08) 100%)'
            : 'radial-gradient(ellipse at 50% 45%, transparent 45%, rgba(0,0,0,0.55) 100%)',
        }}
      />
    </AbsoluteFill>
  );
};

/** The camera never rests: scale from s0 to s1 between two times, around an origin point in pixels. */
export const Camera: React.FC<{
  t: number;
  from: number;
  to: number;
  s0?: number;
  s1?: number;
  origin?: [number, number];
  children: React.ReactNode;
}> = ({ t, from, to, s0 = 1, s1 = 1.06, origin = [540, 815], children }) => {
  const p = ramp(t, from, to);
  const eased = p * p * (3 - 2 * p);
  return (
    <AbsoluteFill style={{ transform: `scale(${s0 + (s1 - s0) * eased})`, transformOrigin: `${origin[0]}px ${origin[1]}px` }}>
      {children}
    </AbsoluteFill>
  );
};

/** Small source line, bottom-left of the stage. Every reel has at least one. */
export const Footnote: React.FC<{ children: React.ReactNode; light?: boolean }> = ({ children, light }) => (
  <div style={{ position: 'absolute', left: 70, top: Z.footY, fontFamily: SANS, fontSize: 22, color: light ? 'rgba(0,0,0,0.5)' : C.dim }}>
    {children}
  </div>
);

/** Thin leader line from a point to an uppercase label. Appears on the word that names the part. */
export const Callout: React.FC<{
  t: number;
  start: number;
  x: number;
  y: number;
  dx: number;
  dy: number;
  label: string;
  color?: string;
}> = ({ t, start, x, y, dx, dy, label, color = C.white }) => {
  const p = ramp(t, start, start + 0.25);
  if (p <= 0) return null;
  const len = Math.hypot(dx, dy);
  const right = dx >= 0;
  return (
    <>
      <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }} width={1} height={1}>
        <circle cx={x} cy={y} r={5} fill={color} opacity={p} />
        <line x1={x} y1={y} x2={x + dx} y2={y + dy} stroke={color} strokeWidth={1.5} strokeDasharray={len} strokeDashoffset={len * (1 - p)} />
      </svg>
      <div
        style={{
          position: 'absolute',
          left: right ? x + dx + 12 : undefined,
          right: right ? undefined : 1080 - (x + dx) + 12,
          top: y + dy - 14,
          fontFamily: SANS,
          fontWeight: 600,
          fontSize: 20,
          letterSpacing: '0.12em',
          textTransform: 'uppercase',
          color,
          opacity: ramp(t, start + 0.15, start + 0.3),
          whiteSpace: 'nowrap',
        }}
      >
        {label}
      </div>
    </>
  );
};

/** A number that moves. Counts from `from` to `to` over `dur` seconds, then lands with a small pop. */
export const Counter: React.FC<{
  t: number;
  start: number;
  from: number;
  to: number;
  dur?: number;
  size?: number;
  color?: string;
  format?: (n: number) => string;
}> = ({ t, start, from, to, dur = 0.6, size = 96, color = C.white, format = (n) => Math.round(n).toLocaleString('en-US') }) => {
  const p = ramp(t, start, start + dur);
  const value = from + (to - from) * (1 - Math.pow(1 - p, 3));
  const land = pop(t, start + dur);
  const scale = p < 1 ? 1 : interpolate(land, [0, 1], [1.12, 1]);
  return (
    <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: size, color, display: 'inline-block', transform: `scale(${scale})` }}>
      {format(value)}
    </span>
  );
};

/** A desktop window with a title bar, for terminals and apps rebuilt in code. */
export const Window: React.FC<{ title: string; style?: React.CSSProperties; children: React.ReactNode }> = ({ title, style, children }) => (
  <div
    style={{
      position: 'absolute',
      background: C.panel,
      border: `1px solid ${C.faint}`,
      borderRadius: 20,
      boxShadow: '0 30px 80px rgba(0,0,0,0.6)',
      overflow: 'hidden',
      ...style,
    }}
  >
    <div style={{ height: 54, display: 'flex', alignItems: 'center', gap: 10, padding: '0 20px', borderBottom: `1px solid ${C.faint}` }}>
      {['#FF5F57', '#FEBC2E', '#28C840'].map((c) => (
        <span key={c} style={{ width: 14, height: 14, borderRadius: 7, background: c }} />
      ))}
      <span style={{ flex: 1, textAlign: 'center', marginRight: 62, fontFamily: SANS, fontSize: 22, color: C.dim }}>{title}</span>
    </div>
    <div style={{ padding: 28, fontFamily: MONO, fontSize: 33, lineHeight: 1.6, color: C.white }}>{children}</div>
  </div>
);
