import React from 'react';
import { C } from '../../../theme';

/** Deterministic 0..1 noise from an index. */
export const rnd = (i: number) => {
  const v = Math.sin(i * 12.9898 + 78.233) * 43758.5453;
  return v - Math.floor(v);
};

export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
export const ease = (p: number) => p * p * (3 - 2 * p);
export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

/**
 * A home Wi-Fi router in three-quarter view, drawn as an SVG <g>. Put it inside an <svg>.
 * (x, y) is the top-left of its box; it is `w` wide and w * 0.625 tall (antennas included).
 * `flash` 0..1 turns the LEDs amber and lights the case (it just caught THE MESSAGE).
 * Port for a cable: use routerPort(x, y, w).
 */
export const Router: React.FC<{ x: number; y: number; w: number; t: number; flash?: number; id?: string; shadow?: boolean }> = ({
  x,
  y,
  w,
  t,
  flash = 0,
  id = 'rt',
  shadow = true,
}) => {
  const s = w / 560;
  const ants = [
    { bx: 150, by: 206, rot: -11 },
    { bx: 322, by: 204, rot: 0 },
    { bx: 494, by: 202, rot: 11 },
  ];
  const leds = [0, 1, 2, 3, 4, 5];
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <defs>
        <linearGradient id={`${id}-front`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#30333C" />
          <stop offset="0.5" stopColor="#1D1F25" />
          <stop offset="1" stopColor="#0E0F13" />
        </linearGradient>
        <linearGradient id={`${id}-top`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#50545F" />
          <stop offset="0.6" stopColor="#373A44" />
          <stop offset="1" stopColor="#2A2C34" />
        </linearGradient>
        <linearGradient id={`${id}-side`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#1B1C22" />
          <stop offset="1" stopColor="#08080B" />
        </linearGradient>
        <linearGradient id={`${id}-ant`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#484C57" />
          <stop offset="0.35" stopColor="#2B2D35" />
          <stop offset="1" stopColor="#0D0E11" />
        </linearGradient>
        <radialGradient id={`${id}-sh`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#000" stopOpacity="0.75" />
          <stop offset="1" stopColor="#000" stopOpacity="0" />
        </radialGradient>
        <filter id={`${id}-blur`} x="-100%" y="-100%" width="300%" height="300%">
          <feGaussianBlur stdDeviation="7" />
        </filter>
      </defs>

      {shadow ? <ellipse cx={285} cy={322} rx={300} ry={24} fill={`url(#${id}-sh)`} /> : null}

      {/* antennas, behind the case */}
      {ants.map((a, i) => (
        <g key={i} transform={`rotate(${a.rot} ${a.bx} ${a.by})`}>
          <rect x={a.bx - 12} y={18} width={24} height={a.by - 18} rx={12} fill={`url(#${id}-ant)`} />
          <rect x={a.bx - 8} y={26} width={3} height={a.by - 60} rx={1.5} fill="rgba(255,255,255,0.22)" />
          <rect x={a.bx - 12} y={a.by - 62} width={24} height={5} fill="rgba(0,0,0,0.45)" />
          <rect x={a.bx - 17} y={a.by - 30} width={34} height={34} rx={8} fill="#22242B" stroke="rgba(255,255,255,0.12)" strokeWidth={1.5} />
          <circle cx={a.bx} cy={a.by - 13} r={6} fill="#0B0B0E" />
        </g>
      ))}

      {/* amber wash when it catches the packet */}
      {flash > 0.01 ? <ellipse cx={270} cy={262} rx={300} ry={90} fill={C.amber} opacity={0.35 * flash} filter={`url(#${id}-blur)`} /> : null}

      {/* side face */}
      <polygon points="470,240 548,196 548,262 470,306" fill={`url(#${id}-side)`} />
      {/* top face */}
      <polygon points="12,240 470,240 548,196 90,196" fill={`url(#${id}-top)`} />
      <polyline points="90,196 548,196" stroke="rgba(255,255,255,0.35)" strokeWidth={2} fill="none" />
      {/* vents on the top face */}
      {Array.from({ length: 14 }, (_, i) => {
        const vx = 190 + i * 19;
        return <line key={i} x1={vx + 30} y1={206} x2={vx} y2={230} stroke="#0C0D10" strokeWidth={6} strokeLinecap="round" opacity={0.85} />;
      })}
      {Array.from({ length: 14 }, (_, i) => {
        const vx = 190 + i * 19;
        return <line key={i} x1={vx + 33} y1={206} x2={vx + 3} y2={230} stroke="rgba(255,255,255,0.10)" strokeWidth={1.5} strokeLinecap="round" />;
      })}
      {/* front face */}
      <path d="M12,240 H470 V292 a14,14 0 0 1 -14,14 H26 a14,14 0 0 1 -14,-14 Z" fill={`url(#${id}-front)`} />
      <line x1={14} y1={241.5} x2={470} y2={241.5} stroke="rgba(255,255,255,0.32)" strokeWidth={2} />
      <line x1={470} y1={241} x2={548} y2={197} stroke="rgba(255,255,255,0.18)" strokeWidth={2} />
      <line x1={470} y1={241} x2={470} y2={304} stroke="rgba(255,255,255,0.10)" strokeWidth={2} />
      {/* recessed strip for the lights */}
      <rect x={30} y={258} width={236} height={28} rx={14} fill="#07070A" stroke="rgba(255,255,255,0.08)" strokeWidth={1.5} />
      {leds.map((i) => {
        const blink = Math.sin(t * (7 + i * 2.3) + i * 1.7) > -0.2 + 0.5 * rnd(i + 3) ? 1 : 0.25;
        const on = i === 0 ? 1 : blink;
        const col = flash > 0.05 ? C.amber : '#DCE7FF';
        const a = Math.max(on * (1 - flash), flash);
        return (
          <g key={i}>
            <circle cx={52 + i * 38} cy={272} r={15} fill={col} opacity={0.5 * a} filter={`url(#${id}-blur)`} />
            <circle cx={52 + i * 38} cy={272} r={6.5} fill={col} opacity={0.25 + 0.75 * a} />
            <circle cx={50 + i * 38} cy={270} r={2.2} fill="#fff" opacity={0.8 * a} />
          </g>
        );
      })}
      {/* ethernet ports */}
      {[0, 1, 2].map((i) => (
        <g key={i} transform={`translate(${296 + i * 54} 254)`}>
          <rect x={0} y={0} width={44} height={36} rx={5} fill="#050507" stroke="rgba(255,255,255,0.22)" strokeWidth={2} />
          <path d="M7,30 V12 H14 V6 H30 V12 H37 V30 Z" fill="#15161B" />
          {[0, 1, 2, 3, 4].map((k) => (
            <rect key={k} x={11 + k * 5} y={24} width={2.4} height={6} fill="#B9A46A" />
          ))}
        </g>
      ))}
      {/* feet */}
      <rect x={40} y={306} width={46} height={8} rx={4} fill="#050506" />
      <rect x={396} y={306} width={46} height={8} rx={4} fill="#050506" />
    </g>
  );
};

/** Where a cable plugs into the router drawn at (x, y, w): the middle of its last ethernet port. */
export const routerPort = (x: number, y: number, w: number): [number, number] => [x + (w / 560) * 426, y + (w / 560) * 276];
/** Middle of the router's case, for things flying into it. */
export const routerHeart = (x: number, y: number, w: number): [number, number] => [x + (w / 560) * 270, y + (w / 560) * 250];

/**
 * Radio rings: amber circles that keep leaving a point, expanding and fading. SVG <g>; put inside an <svg>.
 * `start` = first ring leaves then (omit for "always been going"). `a0`/`a1` (degrees, 0 = right,
 * clockwise) draw arcs instead of full circles.
 */
export const RadioRings: React.FC<{
  cx: number;
  cy: number;
  t: number;
  start?: number;
  stop?: number;
  period?: number;
  speed?: number;
  maxR: number;
  r0?: number;
  color?: string;
  width?: number;
  opacity?: number;
  a0?: number;
  a1?: number;
}> = ({ cx, cy, t, start, stop, period = 0.34, speed = 480, maxR, r0 = 14, color = C.amber, width = 5, opacity = 1, a0, a1 }) => {
  const life = (maxR - r0) / speed;
  const base = start ?? 0;
  const kMax = Math.floor((t - base) / period);
  const kMin = Math.max(start === undefined ? -1e9 : 0, Math.ceil((t - life - base) / period));
  const out: React.ReactNode[] = [];
  for (let k = kMin; k <= kMax; k++) {
    const born = base + k * period;
    if (stop !== undefined && born > stop) continue;
    const age = t - born;
    const r = r0 + speed * age;
    const p = (r - r0) / (maxR - r0);
    const o = opacity * Math.pow(1 - p, 1.4) * Math.min(1, age / 0.12);
    if (o <= 0.004) continue;
    const w = width * (1 - 0.45 * p);
    if (a0 === undefined || a1 === undefined) {
      out.push(
        <g key={k}>
          <circle cx={cx} cy={cy} r={r} fill="none" stroke={color} strokeWidth={w * 4.5} opacity={o * 0.16} />
          <circle cx={cx} cy={cy} r={r} fill="none" stroke={color} strokeWidth={w} opacity={o} />
        </g>,
      );
    } else {
      const p0 = [cx + r * Math.cos((a0 * Math.PI) / 180), cy + r * Math.sin((a0 * Math.PI) / 180)];
      const p1 = [cx + r * Math.cos((a1 * Math.PI) / 180), cy + r * Math.sin((a1 * Math.PI) / 180)];
      const d = `M${p0[0]},${p0[1]} A${r},${r} 0 ${Math.abs(a1 - a0) > 180 ? 1 : 0} 1 ${p1[0]},${p1[1]}`;
      out.push(
        <g key={k}>
          <path d={d} fill="none" stroke={color} strokeWidth={w * 4.5} strokeLinecap="round" opacity={o * 0.16} />
          <path d={d} fill="none" stroke={color} strokeWidth={w} strokeLinecap="round" opacity={o} />
        </g>,
      );
    }
  }
  return <g>{out}</g>;
};

/** Slow out-of-focus dust in a rectangle. SVG <g>. */
export const Dust: React.FC<{ t: number; x: number; y: number; w: number; h: number; n?: number; seed?: number; color?: string; opacity?: number }> = ({
  t,
  x,
  y,
  w,
  h,
  n = 26,
  seed = 1,
  color = '#FFFFFF',
  opacity = 1,
}) => (
  <g>
    {Array.from({ length: n }, (_, i) => {
      const k = i * 7 + seed * 101;
      const px = x + ((rnd(k) * w + t * (6 + 10 * rnd(k + 1))) % w);
      const py = y + ((rnd(k + 2) * h + h - ((t * (4 + 9 * rnd(k + 3))) % h)) % h);
      const r = 1.5 + 4 * rnd(k + 4);
      const o = (0.08 + 0.2 * rnd(k + 5)) * (0.6 + 0.4 * Math.sin(t * (0.8 + rnd(k + 6)) + k));
      return <circle key={i} cx={px} cy={py} r={r} fill={color} opacity={o * opacity} />;
    })}
  </g>
);

/** A point and heading along a polyline at fraction p (0..1) of its length. */
export const along = (pts: [number, number][], p: number): [number, number] => {
  let total = 0;
  const seg: number[] = [];
  for (let i = 1; i < pts.length; i++) {
    const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    seg.push(d);
    total += d;
  }
  let want = clamp01(p) * total;
  for (let i = 0; i < seg.length; i++) {
    if (want <= seg[i] || i === seg.length - 1) {
      const f = seg[i] === 0 ? 0 : want / seg[i];
      return [lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f)];
    }
    want -= seg[i];
  }
  return pts[pts.length - 1];
};

/** Sample a cubic bezier into a polyline. */
export const bezier = (p0: [number, number], p1: [number, number], p2: [number, number], p3: [number, number], n = 40): [number, number][] =>
  Array.from({ length: n + 1 }, (_, i) => {
    const u = i / n;
    const v = 1 - u;
    return [
      v * v * v * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u * u * u * p3[0],
      v * v * v * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u * u * u * p3[1],
    ] as [number, number];
  });

export const polyD = (pts: [number, number][]) => pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ');
