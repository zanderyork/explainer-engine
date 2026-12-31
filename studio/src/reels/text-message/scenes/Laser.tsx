import React from 'react';
import { pop, ramp } from '../../../lib';
import { Camera, Counter } from '../../../components/Stage';
import { C, MONO, SANS } from '../../../theme';
import { Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';
import { Dust } from '../parts/homeRouter';

// Lines 10-11. "A laser flickers on and off, over a billion times a second. Each flicker is a one or a zero."

/** The flicker, slowed way down: 1 = light on, 0 = light off. Five steps a second. */
const PATTERN = [1, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 1, 0];
const STEP = 0.2;
const V = 450; // px per second along the fibre
const SLOT = V * STEP;
const AXIS = 770;
const FACE = 470; // x of the fibre's polished end
const LENS = 318;
const bitAt = (k: number) => (k < 0 ? 1 : PATTERN[k % PATTERN.length]);

export const Laser: React.FC<SceneProps> = ({ t, from, to }) => {
  const F = T.inLine(10, 'flickers');
  const billion = T.inLine(10, 'billion');
  const each = T.line(11);
  const one = T.inLine(11, 'one');
  const zero = T.inLine(11, 'zero');

  const kNow = Math.floor((t - F) / STEP);
  const lit = t < F ? 1 : bitAt(kNow);
  // x of the leading and trailing edge of bit k's stretch of fibre
  const lead = (k: number) => FACE + V * (t - F - k * STEP);
  const trail = (k: number) => FACE + V * (t - F - (k + 1) * STEP);
  const kFirst = Math.max(0, Math.floor((t - F) / STEP - (1080 - FACE) / SLOT) - 1);
  const bits: number[] = [];
  for (let k = kFirst; k <= kNow; k++) bits.push(k);

  // light in the fibre: runs of 1s merged into dashes
  const dashes: [number, number][] = [];
  if (t < F + (1080 - FACE) / V + 0.1) dashes.push([Math.max(FACE, FACE + V * (t - F)), 1090]);
  bits.forEach((k) => {
    if (!bitAt(k)) return;
    const a = Math.max(FACE, trail(k));
    const b = Math.min(1090, lead(k));
    if (b - a > 1) dashes.push([a, b]);
  });

  const pick = (at: number, want: number) => {
    let k = Math.floor((at - 0.1 - F) / STEP);
    while (k > 0 && bitAt(k) !== want) k--;
    return k;
  };
  const k1 = pick(one, 1);
  const k0 = pick(zero, 0);

  // the read-out trace under the fibre
  const hi = 902;
  const lo = 950;
  const pts: string[] = [];
  for (let k = kNow; k >= kFirst && k >= 0; k--) {
    const y = bitAt(k) ? hi : lo;
    pts.push(`${Math.max(FACE, trail(k)).toFixed(1)},${y}`, `${lead(k).toFixed(1)},${y}`);
  }
  const trace = pts.length ? 'M' + pts.join(' L') : '';
  const tagL = pop(t, T.inLine(10, 'laser'));
  const cnt = pop(t, billion);
  const leg1 = pop(t, one);
  const leg0 = pop(t, zero);
  const shimmer = 0.9 + 0.1 * Math.sin(t * 47);
  // extreme macro first, then ease back to make room for the number
  const zp = ramp(t, billion - 0.4, billion + 0.1);
  const zs = 1.45 - 0.45 * zp * zp * (3 - 2 * zp);

  const ringFor = (k: number, at: number, color: string) => {
    const p = pop(t, at);
    if (p <= 0) return null;
    const cx = (lead(k) + trail(k)) / 2;
    return (
      <g opacity={Math.min(1, p * 1.5)}>
        <rect x={cx - SLOT / 2 - 10 - 30 * (1 - p)} y={688 - 30 * (1 - p)} width={SLOT + 20 + 60 * (1 - p)} height={450 + 60 * (1 - p)} rx={34} fill="none" stroke={color} strokeWidth={14} opacity={0.25} filter="url(#lz-soft)" />
        <rect x={cx - SLOT / 2 - 10 - 30 * (1 - p)} y={688 - 30 * (1 - p)} width={SLOT + 20 + 60 * (1 - p)} height={450 + 60 * (1 - p)} rx={34} fill="none" stroke={color} strokeWidth={5} />
      </g>
    );
  };

  return (
    <>
      <Camera t={t} from={from} to={to} s0={1} s1={1.035} origin={[540, 810]}>
        <div style={{ position: 'absolute', inset: 0, transformOrigin: '40px 800px', transform: `scale(${zs})` }}>
        <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
          <defs>
            <linearGradient id="lz-metal" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#8E94A3" />
              <stop offset="0.12" stopColor="#F4F6FA" />
              <stop offset="0.34" stopColor="#B4BAC8" />
              <stop offset="0.62" stopColor="#5C6272" />
              <stop offset="0.84" stopColor="#A2A8B6" />
              <stop offset="1" stopColor="#3A3E4A" />
            </linearGradient>
            <linearGradient id="lz-gold" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#F1DDA0" />
              <stop offset="0.5" stopColor="#B99A4E" />
              <stop offset="1" stopColor="#6E5A26" />
            </linearGradient>
            <linearGradient id="lz-dark" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#3A3D47" />
              <stop offset="1" stopColor="#0E0F13" />
            </linearGradient>
            <linearGradient id="lz-glass" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#DCE8FF" stopOpacity="0.5" />
              <stop offset="0.2" stopColor="#9FB8E8" stopOpacity="0.2" />
              <stop offset="0.6" stopColor="#6F88C0" stopOpacity="0.12" />
              <stop offset="1" stopColor="#9FB8E8" stopOpacity="0.34" />
            </linearGradient>
            <radialGradient id="lz-lens" cx="0.35" cy="0.3" r="0.9">
              <stop offset="0" stopColor="#FFFFFF" stopOpacity="0.95" />
              <stop offset="0.4" stopColor="#BFD6FF" stopOpacity="0.6" />
              <stop offset="1" stopColor="#5C78B8" stopOpacity="0.5" />
            </radialGradient>
            <radialGradient id="lz-bloom" cx="0.5" cy="0.5" r="0.5">
              <stop offset="0" stopColor="#FFFFFF" stopOpacity="1" />
              <stop offset="0.2" stopColor="#FFE9B0" stopOpacity="0.85" />
              <stop offset="0.5" stopColor={C.amber} stopOpacity="0.32" />
              <stop offset="1" stopColor={C.amber} stopOpacity="0" />
            </radialGradient>
            <linearGradient id="lz-edge" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0" stopColor="#fff" stopOpacity="0" />
              <stop offset="0.05" stopColor="#fff" stopOpacity="1" />
              <stop offset="0.92" stopColor="#fff" stopOpacity="1" />
              <stop offset="1" stopColor="#fff" stopOpacity="0" />
            </linearGradient>
            <mask id="lz-row">
              <rect x={FACE - 6} y={860} width={1086 - FACE} height={300} fill="url(#lz-edge)" />
            </mask>
            <filter id="lz-soft" x="-50%" y="-50%" width="200%" height="200%">
              <feGaussianBlur stdDeviation="10" />
            </filter>
            <filter id="lz-glow" x="-20%" y="-300%" width="140%" height="700%">
              <feGaussianBlur stdDeviation="16" />
            </filter>
            <clipPath id="lz-fibre">
              <rect x={FACE} y={600} width={700} height={340} />
            </clipPath>
          </defs>

          <Dust t={t} x={40} y={340} w={1000} h={940} n={30} seed={21} color="#FFE6B8" />

          {/* glass fibre */}
          <ellipse cx={780} cy={860} rx={330} ry={16} fill="#000" opacity={0.5} filter="url(#lz-soft)" />
          <rect x={FACE} y={AXIS - 66} width={640} height={132} fill="url(#lz-glass)" />
          <rect x={FACE} y={AXIS - 62} width={640} height={4} fill="#fff" opacity={0.65} />
          <rect x={FACE} y={AXIS - 46} width={640} height={2} fill="#fff" opacity={0.18} />
          <rect x={FACE} y={AXIS + 60} width={640} height={3} fill="#C7D8FF" opacity={0.45} />
          <rect x={FACE} y={AXIS - 15} width={640} height={30} fill="#0A1024" opacity={0.6} />
          <line x1={FACE} y1={AXIS - 15} x2={1110} y2={AXIS - 15} stroke="#C7D8FF" strokeWidth={1.5} opacity={0.45} />
          <line x1={FACE} y1={AXIS + 15} x2={1110} y2={AXIS + 15} stroke="#C7D8FF" strokeWidth={1.5} opacity={0.45} />

          {/* the light, travelling */}
          <g clipPath="url(#lz-fibre)" style={{ mixBlendMode: 'screen' }}>
            {dashes.map(([a, b], i) => (
              <g key={i}>
                <rect x={a - 6} y={AXIS - 62} width={b - a + 12} height={124} rx={20} fill={C.amber} opacity={0.3} filter="url(#lz-soft)" />
                <rect x={a} y={AXIS - 30} width={b - a} height={60} rx={14} fill={C.amber} opacity={0.85} filter="url(#lz-glow)" />
                <rect x={a} y={AXIS - 14} width={b - a} height={28} rx={12} fill={C.amber} />
                <rect x={a + 3} y={AXIS - 7} width={Math.max(0, b - a - 6)} height={14} rx={7} fill="#FFF8E4" />
              </g>
            ))}
          </g>
          {/* polished end face */}
          <ellipse cx={FACE} cy={AXIS} rx={15} ry={66} fill="#CFE0FF" opacity={0.55} stroke="#fff" strokeWidth={2.5} />
          <ellipse cx={FACE} cy={AXIS} rx={4} ry={15} fill={lit ? '#FFF8E4' : '#0A1024'} />

          {/* laser diode: leads, flange, can, lens */}
          <ellipse cx={200} cy={936} rx={210} ry={16} fill="#000" opacity={0.55} filter="url(#lz-soft)" />
          {[-64, 0, 64].map((dy) => (
            <g key={dy}>
              <rect x={-10} y={AXIS + dy - 7} width={90} height={14} fill="url(#lz-gold)" />
            </g>
          ))}
          <rect x={46} y={882} width={270} height={44} rx={8} fill="url(#lz-dark)" />
          <rect x={46} y={882} width={270} height={3} fill="rgba(255,255,255,0.25)" />
          <rect x={66} y={AXIS - 150} width={38} height={300} rx={7} fill="url(#lz-metal)" />
          <rect x={66} y={AXIS - 150} width={38} height={300} rx={7} fill="none" stroke="rgba(0,0,0,0.4)" strokeWidth={2} />
          <rect x={104} y={AXIS - 112} width={176} height={224} rx={14} fill="url(#lz-metal)" />
          <rect x={104} y={AXIS - 112} width={176} height={224} rx={14} fill="none" stroke="rgba(0,0,0,0.4)" strokeWidth={2} />
          <rect x={150} y={AXIS - 112} width={5} height={224} fill="rgba(0,0,0,0.16)" />
          <rect x={232} y={AXIS - 112} width={5} height={224} fill="rgba(0,0,0,0.16)" />
          <rect x={280} y={AXIS - 74} width={22} height={148} rx={5} fill="url(#lz-dark)" />
          <rect x={280} y={AXIS - 74} width={22} height={3} fill="rgba(255,255,255,0.3)" />
          <ellipse cx={LENS - 6} cy={AXIS} rx={30} ry={58} fill="url(#lz-lens)" stroke="rgba(255,255,255,0.75)" strokeWidth={2.5} />
          <ellipse cx={LENS - 16} cy={AXIS - 24} rx={7} ry={14} fill="#fff" opacity={0.8} />

          {/* beam in the air between lens and fibre */}
          {lit ? (
            <g style={{ mixBlendMode: 'screen' }}>
              <polygon points={`${LENS},${AXIS - 46} ${FACE},${AXIS - 10} ${FACE},${AXIS + 10} ${LENS},${AXIS + 46}`} fill={C.amber} opacity={0.75 * shimmer} filter="url(#lz-soft)" />
              <polygon points={`${LENS},${AXIS - 30} ${FACE},${AXIS - 7} ${FACE},${AXIS + 7} ${LENS},${AXIS + 30}`} fill={C.amber} opacity={0.8} />
              <polygon points={`${LENS},${AXIS - 12} ${FACE},${AXIS - 4} ${FACE},${AXIS + 4} ${LENS},${AXIS + 12}`} fill="#FFF8E4" />
              <circle cx={LENS - 4} cy={AXIS} r={150 * shimmer} fill="url(#lz-bloom)" />
              <ellipse cx={LENS - 4} cy={AXIS} rx={230} ry={5} fill="#fff" opacity={0.7} />
              <circle cx={FACE} cy={AXIS} r={70} fill="url(#lz-bloom)" opacity={0.8} />
            </g>
          ) : (
            <circle cx={LENS - 4} cy={AXIS} r={40} fill={C.amber} opacity={0.12} filter="url(#lz-soft)" />
          )}

          {/* read-out under the fibre: high for light, low for dark, then the digits */}
          <g mask="url(#lz-row)">
            {bits.map((k) =>
              bitAt(k) ? <rect key={k} x={Math.max(FACE, trail(k))} y={hi} width={Math.max(0, lead(k) - Math.max(FACE, trail(k)))} height={lo - hi} fill={C.amber} opacity={0.16} /> : null,
            )}
            <line x1={FACE} y1={lo} x2={1080} y2={lo} stroke="#fff" strokeWidth={2} opacity={0.14} />
            {trace ? <path d={trace} fill="none" stroke={C.amber} strokeWidth={5} strokeLinejoin="round" strokeLinecap="round" /> : null}
            {bits.map((k) => {
              const born = F + (k + 1) * STEP;
              const late = Math.floor((each - F) / STEP) - k;
              const show = pop(t, late >= 0 ? each + Math.max(0, 5 - late) * 0.05 : born - 0.08);
              if (show <= 0) return null;
              const cx = (lead(k) + trail(k)) / 2;
              const b = bitAt(k);
              return (
                <text
                  key={k}
                  x={cx}
                  y={1090}
                  textAnchor="middle"
                  fontFamily={MONO}
                  fontWeight={700}
                  fontSize={112}
                  fill={b ? C.amber : '#FFFFFF'}
                  opacity={Math.min(1, show * 1.4) * (b ? 1 : 0.8)}
                  transform={`translate(${cx} 1050) scale(${0.6 + 0.4 * show}) translate(${-cx} -1050)`}
                >
                  {b}
                </text>
              );
            })}
          </g>
          {ringFor(k1, one, C.amber)}
          {ringFor(k0, zero, '#FFFFFF')}
        </svg>

        <div style={{ position: 'absolute', left: 96, top: 962, opacity: Math.min(1, tagL * 1.5), transform: `scale(${0.7 + 0.3 * tagL})`, transformOrigin: '80px 30px' }}>
          <Tag x={0} y={0} size={38}>
            Laser
          </Tag>
        </div>
        </div>

        {/* counter */}
        <div style={{ position: 'absolute', left: 40, top: 366, width: 1000, textAlign: 'center', opacity: Math.min(1, cnt * 1.5), transform: `scale(${0.9 + 0.1 * cnt})` }}>
          <div style={{ lineHeight: '120px' }}>
            <Counter
              t={t}
              start={billion}
              from={0}
              to={1000000000}
              dur={0.7}
              size={96}
              color={C.amber}
              format={(n) => Math.round(n).toLocaleString('en-US') + (n >= 999999999.5 ? '+' : '\u00a0')}
            />
          </div>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 44, letterSpacing: '0.14em', color: C.white, marginTop: 6 }}>FLICKERS PER SECOND</div>
        </div>

        {/* legend */}
        {[
          { p: leg1, y: 1080, label: 'ON', v: '1', color: C.amber },
          { p: leg0, y: 1176, label: 'OFF', v: '0', color: '#FFFFFF' },
        ].map((r) =>
          r.p > 0 ? (
            <div
              key={r.v}
              style={{
                position: 'absolute',
                left: 70,
                top: r.y,
                width: 340,
                height: 84,
                boxSizing: 'border-box',
                borderRadius: 20,
                border: `3px solid ${r.color}`,
                background: 'rgba(11,11,14,0.85)',
                boxShadow: `0 0 34px ${r.color}44, 0 16px 40px rgba(0,0,0,0.5)`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: 22,
                opacity: Math.min(1, r.p * 1.5),
                transform: `scale(${0.8 + 0.2 * r.p})`,
              }}
            >
              <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 40, letterSpacing: '0.1em', color: r.color }}>{r.label}</span>
              <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: 44, color: C.dim }}>=</span>
              <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: 64, color: r.color }}>{r.v}</span>
            </div>
          ) : null,
        )}
      </Camera>
    </>
  );
};
