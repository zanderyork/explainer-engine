import React from 'react';
import { C, SANS } from '../../../theme';
import { clamp01, lerp } from './chatPhone';

/** The five stops of the trip, the same in the hook and in the closing callback. */
export const STOPS = ['PHONE', 'WI-FI', 'LIGHT', 'OCEAN', 'LONDON'] as const;

const Icon: React.FC<{ i: number; color: string }> = ({ i, color }) => {
  const s = { fill: 'none', stroke: color, strokeWidth: 3.6, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const };
  switch (i) {
    case 0:
      return (
        <>
          <rect x={14.5} y={5} width={19} height={38} rx={5} {...s} />
          <line x1={21} y1={37} x2={27} y2={37} {...s} strokeWidth={2.8} />
          <rect x={19} y={12} width={10} height={6} rx={3} fill={color} stroke="none" />
        </>
      );
    case 1:
      return (
        <>
          <path d="M6.5 19.5 a25 25 0 0 1 35 0" {...s} />
          <path d="M12.5 26 a16.5 16.5 0 0 1 23 0" {...s} />
          <path d="M18.5 32.5 a8 8 0 0 1 11 0" {...s} />
          <circle cx={24} cy={39} r={2.8} fill={color} />
        </>
      );
    case 2:
      return (
        <>
          <circle cx={24} cy={24} r={6} fill={color} />
          {[0, 45, 90, 135, 180, 225, 270, 315].map((a) => {
            const long = a % 180 === 0;
            const r0 = 11.5;
            const r1 = long ? 22 : a % 90 === 0 ? 18 : 16;
            const ca = Math.cos((a * Math.PI) / 180);
            const sa = Math.sin((a * Math.PI) / 180);
            return <line key={a} x1={24 + r0 * ca} y1={24 + r0 * sa} x2={24 + r1 * ca} y2={24 + r1 * sa} {...s} strokeWidth={long ? 3.6 : 3} />;
          })}
        </>
      );
    case 3:
      return (
        <>
          <path d="M5 15 q4.75 -7 9.5 0 t9.5 0 t9.5 0 t9.5 0" {...s} />
          <path d="M5 25 q4.75 -7 9.5 0 t9.5 0 t9.5 0 t9.5 0" {...s} />
          <line x1={5} y1={37} x2={43} y2={37} {...s} strokeWidth={2.6} strokeDasharray="1 6.2" />
          <line x1={5} y1={37} x2={43} y2={37} {...s} strokeWidth={1.4} opacity={0.6} />
        </>
      );
    default:
      return (
        <>
          <path d="M24 43.5 C24 43.5 9.5 29 9.5 18.5 a14.5 14.5 0 0 1 29 0 C38.5 29 24 43.5 24 43.5 Z" {...s} />
          <circle cx={24} cy={18.5} r={5} fill={color} />
        </>
      );
  }
};

/**
 * One stop on the route: a glowing disc with a simple icon and its label. Centred on (x, y).
 * `enter` 0..1 pops it in dim; `lit` 0..1 turns it amber.
 */
export const RouteStop: React.FC<{
  x: number;
  y: number;
  r: number;
  i: number;
  enter?: number;
  lit?: number;
  labelSize?: number;
  labelDy?: number;
}> = ({ x, y, r, i, enter = 1, lit = 0, labelSize = 30, labelDy }) => {
  if (enter <= 0.001) return null;
  const on = clamp01(lit);
  const bump = lit > 0 ? 1 + 0.16 * Math.max(0, lit - 1) + 0.1 * Math.sin(Math.min(1, lit) * Math.PI) : 1;
  const ring = on > 0.5 ? C.amber : 'rgba(255,255,255,0.28)';
  const ink = on > 0.5 ? '#FFE3A6' : 'rgba(255,255,255,0.55)';
  return (
    <>
      <div
        style={{
          position: 'absolute',
          left: x - r,
          top: y - r,
          width: r * 2,
          height: r * 2,
          borderRadius: r,
          boxSizing: 'border-box',
          border: `${Math.max(3, r * 0.06)}px solid ${ring}`,
          background: `radial-gradient(circle at 38% 30%, ${on > 0.5 ? '#3A2B10' : '#2A2C35'} 0%, ${on > 0.5 ? '#1A1307' : '#14151A'} 62%, #0B0B0E 100%)`,
          boxShadow: `0 0 ${r * 0.9 * on}px ${C.amber}${on > 0.5 ? 'AA' : '00'}, 0 ${r * 0.2}px ${r * 0.5}px rgba(0,0,0,0.6), inset 0 2px 0 rgba(255,255,255,0.14)`,
          opacity: Math.min(1, enter * 1.4),
          transform: `scale(${lerp(0.4, 1, Math.min(1.15, enter)) * bump})`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <svg width={r * 1.2} height={r * 1.2} viewBox="0 0 48 48" style={{ overflow: 'visible', filter: on > 0.5 ? `drop-shadow(0 0 ${r * 0.14}px ${C.amber})` : undefined }}>
          <Icon i={i} color={ink} />
        </svg>
      </div>
      <div
        style={{
          position: 'absolute',
          left: x - 150,
          top: y + (labelDy ?? r + 14),
          width: 300,
          textAlign: 'center',
          fontFamily: SANS,
          fontWeight: 700,
          fontSize: labelSize,
          letterSpacing: '0.08em',
          color: on > 0.5 ? '#FFFFFF' : 'rgba(255,255,255,0.5)',
          textShadow: '0 2px 10px rgba(0,0,0,0.9), 0 0 4px rgba(0,0,0,0.9)',
          opacity: Math.min(1, enter * 1.4),
          whiteSpace: 'nowrap',
        }}
      >
        {STOPS[i]}
      </div>
    </>
  );
};

export type Pt = [number, number];

/** Cumulative-length lookup on a polyline: point at fraction p (0..1). */
export const along = (pts: Pt[], p: number): Pt => {
  const seg: number[] = [];
  let total = 0;
  for (let i = 1; i < pts.length; i++) {
    const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    seg.push(d);
    total += d;
  }
  let want = clamp01(p) * total;
  for (let i = 0; i < seg.length; i++) {
    if (want <= seg[i] || i === seg.length - 1) {
      const f = seg[i] === 0 ? 0 : Math.min(1, want / seg[i]);
      return [lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f)];
    }
    want -= seg[i];
  }
  return pts[pts.length - 1];
};

/** The part of a polyline between fractions a and b, as a new polyline. */
export const slice = (pts: Pt[], a: number, b: number, n = 24): Pt[] => {
  const out: Pt[] = [];
  const lo = clamp01(Math.min(a, b));
  const hi = clamp01(Math.max(a, b));
  for (let i = 0; i <= n; i++) out.push(along(pts, lerp(lo, hi, i / n)));
  return out;
};

export const polyD = (pts: Pt[]) => pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ');

/** Fraction of the polyline's length at which each of its listed vertices sits. */
export const fractionAt = (pts: Pt[], index: number) => {
  let total = 0;
  let upTo = 0;
  for (let i = 1; i < pts.length; i++) {
    const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    total += d;
    if (i <= index) upTo += d;
  }
  return total === 0 ? 0 : upTo / total;
};

/**
 * A bright amber-white comet on a polyline: glowing head at fraction `p`, tail of `len` (fraction) behind it.
 * SVG <g>; put it inside an <svg>.
 */
export const Comet: React.FC<{ pts: Pt[]; p: number; len?: number; size?: number; opacity?: number; id?: string }> = ({ pts, p, len = 0.2, size = 1, opacity = 1, id = 'cm' }) => {
  if (opacity <= 0.001) return null;
  const head = along(pts, p);
  const layers = [0.25, 0.5, 0.75, 1];
  return (
    <g opacity={opacity}>
      <defs>
        <radialGradient id={`${id}-h`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="0.18" stopColor="#FFF3D0" />
          <stop offset="0.4" stopColor={C.amber} stopOpacity="0.75" />
          <stop offset="1" stopColor={C.amber} stopOpacity="0" />
        </radialGradient>
      </defs>
      {layers.map((f, i) => (
        <path key={i} d={polyD(slice(pts, p - len * (1 - f * 0.8), p))} fill="none" stroke={C.amber} strokeWidth={(4 + 8 * f) * size} strokeLinecap="round" opacity={0.16 + 0.14 * i} />
      ))}
      <path d={polyD(slice(pts, p - len * 0.45, p))} fill="none" stroke="#FFF6DC" strokeWidth={4 * size} strokeLinecap="round" opacity={0.95} />
      <circle cx={head[0]} cy={head[1]} r={60 * size} fill={`url(#${id}-h)`} />
      <ellipse cx={head[0]} cy={head[1]} rx={130 * size} ry={5 * size} fill="#FFF3D0" opacity={0.55} />
      <circle cx={head[0]} cy={head[1]} r={9 * size} fill="#FFFFFF" />
    </g>
  );
};
