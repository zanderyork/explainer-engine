import React from 'react';
import { pop, ramp } from '../../../lib';
import { Camera } from '../../../components/Stage';
import { C, MONO } from '../../../theme';
import { T } from '../timing';
import type { SceneProps } from '../parts';
import { Dust, PopTag, clamp01, lerp, rnd, smooth } from '../parts/seaUtil';

/**
 * Lines 12-13. Macro cross-section drawn to scale (4.4 px per micrometre), then the view turns to a side view.
 * "The light rides inside a core of glass, eight times thinner than a hair.
 *  It can't escape. Every time it hits the edge, it bounces back in."
 */

// ---------- cross-section (to scale) ----------
const RF = 275; // 125 um fibre
const RC = 20; // 9 um core
const RH = 165; // 75 um hair
const F0 = { x: 540, y: 780 }; // fibre alone
const F1 = { x: 322, y: 660 }; // fibre once the hair is in
const HAIR = { x: 800, y: 1030 };

const hairR = (a: number) => RH * (1 + 0.02 * Math.sin(3 * a + 1) + 0.013 * Math.sin(5 * a + 2.2) + 0.008 * Math.sin(9 * a + 0.5));
const HAIR_PATH =
  Array.from({ length: 140 }, (_, i) => {
    const a = (i / 140) * Math.PI * 2;
    const r = hairR(a);
    return `${i ? 'L' : 'M'}${(r * Math.cos(a)).toFixed(1)} ${(r * Math.sin(a)).toFixed(1)}`;
  }).join(' ') + 'Z';

const SCALES = Array.from({ length: 46 }, (_, i) => {
  const a0 = (i / 46) * Math.PI * 2;
  const a1 = a0 + ((Math.PI * 2) / 46) * 2.1;
  const pts: string[] = [];
  for (let k = 0; k <= 6; k++) {
    const a = lerp(a0, a1, k / 6);
    const r = hairR(a) + 1;
    pts.push(`${k ? 'L' : 'M'}${(r * Math.cos(a)).toFixed(1)} ${(r * Math.sin(a)).toFixed(1)}`);
  }
  const am = lerp(a0, a1, 0.62);
  const ri = hairR(am) * (0.9 + rnd(i) * 0.025);
  pts.push(`Q${(hairR(a1) * 0.955 * Math.cos(a1)).toFixed(1)} ${(hairR(a1) * 0.955 * Math.sin(a1)).toFixed(1)} ${(ri * Math.cos(am)).toFixed(1)} ${(ri * Math.sin(am)).toFixed(1)}`);
  return pts.join(' ') + 'Z';
});

const SPECKS = Array.from({ length: 90 }, (_, i) => {
  const a = rnd(i + 11) * Math.PI * 2;
  const r = Math.sqrt(rnd(i + 31)) * RH * 0.8;
  return { x: r * Math.cos(a), y: r * Math.sin(a), len: 3 + rnd(i + 51) * 7, rot: rnd(i + 71) * 180, light: rnd(i + 91) > 0.6 };
});

const arc = (r: number, a0: number, a1: number) => {
  const p0 = [r * Math.cos(a0), r * Math.sin(a0)];
  const p1 = [r * Math.cos(a1), r * Math.sin(a1)];
  return `M${p0[0].toFixed(1)} ${p0[1].toFixed(1)} A${r} ${r} 0 ${Math.abs(a1 - a0) > Math.PI ? 1 : 0} ${a1 > a0 ? 1 : 0} ${p1[0].toFixed(1)} ${p1[1].toFixed(1)}`;
};
const deg = (d: number) => (d * Math.PI) / 180;

// ---------- side view (core enlarged) ----------
const A = { x: 128, y: 1015 };
const B = { x: 1180, y: 610 };
const LEN = Math.hypot(B.x - A.x, B.y - A.y);
const ANG = (Math.atan2(B.y - A.y, B.x - A.x) * 180) / Math.PI;
const R0 = 200;
const R1 = 116;
const rad = (x: number) => lerp(R0, R1, x / LEN);
const coreR = (x: number) => rad(x) * 0.37;
const XS = [175, 372, 552, 716, 866, 1002, 1124, 1236];
const PTS = [{ x: 0, y: 0 }, ...XS.map((x, i) => ({ x, y: (i % 2 ? 1 : -1) * (coreR(x) - 3) }))];
const CUM = PTS.reduce<number[]>((acc, p, i) => {
  acc.push(i === 0 ? 0 : acc[i - 1] + Math.hypot(p.x - PTS[i - 1].x, p.y - PTS[i - 1].y));
  return acc;
}, []);
const TOTAL = CUM[CUM.length - 1];
const BEAM = PTS.map((p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(' ');
const SPEED = 640;
const PERIOD = 230;

const Um: React.FC = () => <span style={{ textTransform: 'none' }}>µm</span>;

const CrossSection: React.FC<{ t: number }> = ({ t }) => {
  const tCore = T.inLine(12, 'core');
  const tGlass = T.inLine(12, 'glass');
  const tEight = T.inLine(12, 'eight');
  const tTimes = T.inLine(12, 'times');
  const tHair = T.inLine(12, 'hair');
  const tEscape = T.inLine(13, 'escape');

  const move = pop(t, tEight);
  const fx = lerp(F0.x, F1.x, move);
  const fy = lerp(F0.y, F1.y, move);
  const ig = ramp(t, tGlass, tGlass + 0.1);
  const wave = ramp(t, tGlass, tGlass + 0.55);
  const breathe = 0.85 + 0.15 * Math.sin(t * 7);
  const lock = ramp(t, tCore, tCore + 0.28);
  const hairIn = pop(t, tEight);
  const hx = HAIR.x + (1 - hairIn) * 560;

  // the view turns: the disc swings edge-on and becomes the cut end of the strand
  const turn = smooth(ramp(t, tEscape - 0.12, tEscape + 0.1));
  const gone = 1 - ramp(t, tEscape - 0.12, tEscape - 0.02);
  const cx = lerp(fx, A.x, turn);
  const cy = lerp(fy, A.y, turn);

  const count = Math.max(0, Math.min(8, Math.floor((t - tTimes) / 0.085) + 1));
  const eightIn = pop(t, tTimes);
  const eightLand = pop(t, tTimes + 7 * 0.085);
  const fly = smooth(ramp(t, tEight + 0.1, tTimes));
  const dot0 = { x: HAIR.x - RH + 20.6, y: HAIR.y };
  const ctrl = { x: F1.x + 60, y: HAIR.y - 40 };
  const q = (p: number) => ({
    x: (1 - p) * (1 - p) * fx + 2 * p * (1 - p) * ctrl.x + p * p * dot0.x,
    y: (1 - p) * (1 - p) * fy + 2 * p * (1 - p) * ctrl.y + p * p * dot0.y,
  });
  const ghost = q(fly);

  const labelP = pop(t, tGlass + 0.05);
  const tagX = lerp(345, 612, move);
  const tagY = lerp(385, 408, move);
  const leadX = lerp(540, 655, move);
  const hairTag = pop(t, tEight + 0.18);
  const hairBump = 1 + 0.08 * Math.sin(Math.PI * ramp(t, tHair, tHair + 0.3));

  return (
    <>
      <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
        <defs>
          <radialGradient id="fb-glass" cx="42%" cy="38%" r="70%">
            <stop offset="0%" stopColor="#B9CCEE" stopOpacity={0.2} />
            <stop offset="55%" stopColor="#8BA4D2" stopOpacity={0.2} />
            <stop offset="86%" stopColor="#6C8AC4" stopOpacity={0.3} />
            <stop offset="100%" stopColor="#CFE0FF" stopOpacity={0.6} />
          </radialGradient>
          <linearGradient id="fb-rim" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#FFFFFF" stopOpacity={0.95} />
            <stop offset="55%" stopColor="#AFC6F5" stopOpacity={0.35} />
            <stop offset="100%" stopColor="#FFFFFF" stopOpacity={0.6} />
          </linearGradient>
          <radialGradient id="fb-bloom">
            <stop offset="0%" stopColor={C.amber} stopOpacity={0.55} />
            <stop offset="35%" stopColor={C.amber} stopOpacity={0.16} />
            <stop offset="100%" stopColor={C.amber} stopOpacity={0} />
          </radialGradient>
          <radialGradient id="fb-core">
            <stop offset="0%" stopColor="#FFFFFF" />
            <stop offset="45%" stopColor="#FFE6A8" />
            <stop offset="100%" stopColor={C.amber} />
          </radialGradient>
          <radialGradient id="fb-hair" cx="36%" cy="32%" r="75%">
            <stop offset="0%" stopColor="#9C6A40" />
            <stop offset="50%" stopColor="#6B4124" />
            <stop offset="100%" stopColor="#2E180B" />
          </radialGradient>
          <filter id="fb-b4" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="4" />
          </filter>
          <filter id="fb-b18" x="-100%" y="-100%" width="300%" height="300%">
            <feGaussianBlur stdDeviation="18" />
          </filter>
          <filter id="fb-b30" x="-100%" y="-100%" width="300%" height="300%">
            <feGaussianBlur stdDeviation="30" />
          </filter>
          <clipPath id="fb-disc">
            <circle r={RF} />
          </clipPath>
          <clipPath id="fb-hairclip">
            <path d={HAIR_PATH} />
          </clipPath>
        </defs>

        {/* ---------- the hair ---------- */}
        {hairIn > 0 ? (
          <g transform={`translate(${hx} ${HAIR.y}) rotate(${(1 - hairIn) * 40})`} opacity={Math.min(1, hairIn * 2) * gone}>
            <ellipse cx={14} cy={30} rx={RH * 1.02} ry={RH * 1.02} fill="#000" opacity={0.6} filter="url(#fb-b18)" />
            <path d={HAIR_PATH} fill="url(#fb-hair)" />
            <g clipPath="url(#fb-hairclip)">
              {SPECKS.map((s, i) => (
                <rect
                  key={i}
                  x={s.x}
                  y={s.y}
                  width={s.len}
                  height={2.2}
                  rx={1}
                  fill={s.light ? 'rgba(255,205,160,0.22)' : 'rgba(35,16,6,0.5)'}
                  transform={`rotate(${s.rot} ${s.x} ${s.y})`}
                />
              ))}
              <ellipse rx={30} ry={24} fill="#22110A" opacity={0.75} transform="rotate(-20)" filter="url(#fb-b4)" />
              {SCALES.map((d, i) => (
                <path key={i} d={d} fill={i % 2 ? '#7E5230' : '#6C4426'} stroke="#24120A" strokeWidth={1.3} />
              ))}
              <circle r={RH * 0.89} fill="none" stroke="rgba(20,9,3,0.55)" strokeWidth={6} filter="url(#fb-b4)" />
              {[0.68, 0.46].map((k) => (
                <circle key={k} r={RH * k} fill="none" stroke="rgba(255,215,175,0.07)" strokeWidth={2} />
              ))}
            </g>
            <path d={HAIR_PATH} fill="none" stroke="#1E0E05" strokeWidth={2.5} />
            <path d={arc(RH - 7, deg(195), deg(262))} fill="none" stroke="rgba(255,220,185,0.6)" strokeWidth={5} strokeLinecap="round" filter="url(#fb-b4)" />
            <path d={arc(RH - 6, deg(200), deg(250))} fill="none" stroke="rgba(255,235,210,0.55)" strokeWidth={2} strokeLinecap="round" />

            {/* eight cores side by side across it */}
            {Array.from({ length: 8 }, (_, i) => {
              const p = pop(t, tTimes + i * 0.085);
              if (p <= 0) return null;
              const x = -RH + 20.6 + i * 41.25;
              return (
                <g key={i} transform={`translate(${x} 0) scale(${p})`}>
                  <circle r={RC + 10} fill={C.amber} opacity={0.55} filter="url(#fb-b4)" />
                  <circle r={RC} fill="url(#fb-core)" stroke="#7A4A10" strokeWidth={1.5} />
                </g>
              );
            })}
            {count > 0 ? (
              <g stroke={C.white} strokeWidth={3} strokeLinecap="round" opacity={0.95}>
                <line x1={-RH} y1={-46} x2={-RH + count * 41.25} y2={-46} />
                <line x1={-RH} y1={-58} x2={-RH} y2={-34} />
                {count === 8 ? <line x1={RH} y1={-58} x2={RH} y2={-34} /> : null}
              </g>
            ) : null}
          </g>
        ) : null}

        {/* dashed hop from the real core to the first copy */}
        {fly > 0 && gone > 0 ? (
          <g opacity={gone}>
            {Array.from({ length: 16 }, (_, i) => {
              const p = (i + 1) / 17;
              if (p > fly) return null;
              const d = q(p);
              return <circle key={i} cx={d.x} cy={d.y} r={3} fill={C.amber} opacity={0.8} />;
            })}
            {fly < 1 ? (
              <g transform={`translate(${ghost.x} ${ghost.y})`}>
                <circle r={RC + 12} fill={C.amber} opacity={0.5} filter="url(#fb-b4)" />
                <circle r={RC} fill="url(#fb-core)" />
              </g>
            ) : null}
          </g>
        ) : null}

        {/* ---------- the fibre, end-on ---------- */}
        <g transform={`translate(${cx} ${cy}) rotate(${ANG * turn}) scale(${lerp(1, 0.26 * (R0 / RF), turn)} ${lerp(1, R0 / RF, turn)})`} opacity={1 - ramp(t, tEscape + 0.04, tEscape + 0.12)}>
          <circle cx={18} cy={36} r={RF} fill="#000" opacity={0.65} filter="url(#fb-b30)" />
          <circle r={RF + 6} fill="none" stroke="#7FA6F0" strokeWidth={14} opacity={0.22} filter="url(#fb-b18)" />
          <circle r={RF} fill="#10151F" />
          <circle r={RF} fill="url(#fb-glass)" />
          <g clipPath="url(#fb-disc)">
            {[58, 102, 146, 190, 234].map((r, i) => (
              <circle
                key={r}
                r={r}
                fill="none"
                stroke="#DCE8FF"
                strokeOpacity={0.07 + 0.03 * (i % 2)}
                strokeWidth={i % 2 ? 1.5 : 2.5}
                strokeDasharray={i % 2 ? '2 9' : undefined}
                transform={`rotate(${t * (i % 2 ? 7 : -4) + i * 30})`}
              />
            ))}
            <ellipse cx={-105} cy={-135} rx={150} ry={62} fill="#FFFFFF" opacity={0.13} transform="rotate(-38 -105 -135)" filter="url(#fb-b18)" />
            <ellipse cx={120 + 10 * Math.sin(t * 1.3)} cy={150} rx={110} ry={46} fill="#9DBBFF" opacity={0.1} transform="rotate(-38 120 150)" filter="url(#fb-b18)" />
            {ig > 0 ? <circle r={RF} fill="url(#fb-bloom)" opacity={ig * breathe} /> : null}
          </g>
          <circle r={RF - 2} fill="none" stroke="url(#fb-rim)" strokeWidth={4} />
          <path d={arc(RF - 16, deg(205), deg(248))} fill="none" stroke="#FFFFFF" strokeOpacity={0.6} strokeWidth={6} strokeLinecap="round" filter="url(#fb-b4)" />
          <path d={arc(RF - 14, deg(28), deg(62))} fill="none" stroke="#A9C6FF" strokeOpacity={0.5} strokeWidth={7} strokeLinecap="round" filter="url(#fb-b4)" />

          {/* the core: dark until "glass" */}
          <circle r={RC} fill="rgba(255,255,255,0.07)" stroke="rgba(255,255,255,0.55)" strokeWidth={1.5} />
          {lock > 0 && ig < 1 ? (
            <circle
              r={lerp(120, RC + 14, smooth(lock))}
              fill="none"
              stroke={C.white}
              strokeWidth={2.5}
              strokeDasharray="10 8"
              opacity={0.85 * (1 - ig)}
              transform={`rotate(${t * 90})`}
            />
          ) : null}
          {ig > 0 ? (
            <g opacity={ig}>
              <circle r={90} fill={C.amber} opacity={0.5 * breathe} filter="url(#fb-b30)" />
              <circle r={44} fill={C.amber} opacity={0.75} filter="url(#fb-b18)" />
              <ellipse rx={170 * breathe} ry={3.2} fill="#FFE9B8" opacity={0.75} filter="url(#fb-b4)" />
              <ellipse rx={3.2} ry={110 * breathe} fill="#FFE9B8" opacity={0.55} filter="url(#fb-b4)" />
              <circle r={RC} fill="url(#fb-core)" />
              {wave < 1 ? <circle r={RC + wave * 250} fill="none" stroke={C.amber} strokeWidth={5 * (1 - wave)} opacity={1 - wave} /> : null}
            </g>
          ) : null}
        </g>

        {/* leader to the core label */}
        {labelP > 0 && gone > 0 ? (
          <g opacity={Math.min(1, labelP * 2) * gone}>
            <line x1={fx + (leadX - fx) * 0.09} y1={fy + (tagY + 56 - fy) * 0.09} x2={leadX} y2={tagY + 56} stroke={C.amber} strokeWidth={2.5} />
            <circle cx={leadX} cy={tagY + 56} r={5} fill={C.amber} />
          </g>
        ) : null}
      </svg>

      {gone > 0 ? (
        <div style={{ opacity: gone }}>
          <PopTag x={tagX} y={tagY} p={labelP} color={C.amber} size={29} ox={200}>
            Glass core · 9 <Um />
          </PopTag>
          <div style={{ position: 'absolute', left: 0, top: 0, transform: `scale(${hairBump})`, transformOrigin: `${HAIR.x}px 815px` }}>
            <PopTag x={HAIR.x - 222 + (1 - hairIn) * 560} y={788} p={hairTag} size={29} ox={220}>
              Human hair · 75 <Um />
            </PopTag>
          </div>
          {eightIn > 0 ? (
            <div
              style={{
                position: 'absolute',
                left: 70,
                top: 968,
                width: 470,
                textAlign: 'center',
                fontFamily: MONO,
                fontWeight: 700,
                fontSize: 230,
                lineHeight: 1,
                color: C.white,
                textShadow: `0 0 50px ${C.amber}66, 0 12px 30px rgba(0,0,0,0.6)`,
                opacity: Math.min(1, eightIn * 2),
                transform: `scale(${(0.7 + 0.3 * eightIn) * (count === 8 ? 1.14 - 0.14 * eightLand : 1)})`,
              }}
            >
              {count}
              <span style={{ color: C.amber }}>×</span>
            </div>
          ) : null}
        </div>
      ) : null}
    </>
  );
};

const SideView: React.FC<{ t: number }> = ({ t }) => {
  const tEscape = T.inLine(13, 'escape');
  const tEdge = T.inLine(13, 'edge');
  const tBounces = T.inLine(13, 'bounces');

  const grow = smooth(ramp(t, tEscape - 0.02, tEscape + 0.3)) * (LEN + 80);
  const reveal = clamp01((t - tEscape - 0.08) / 0.7) * TOTAL;
  const flow = ramp(t, tEscape + 0.5, tEscape + 0.8);
  const breathe = 0.85 + 0.15 * Math.sin(t * 9);
  const flashAt = [tEdge, tBounces, tBounces + 0.14, tBounces + 0.28];
  const tagP = pop(t, tBounces);
  const noteP = ramp(t, tEscape + 0.25, tEscape + 0.5);

  const body = (r: (x: number) => number, x0 = 0, x1 = LEN) => `M${x0} ${-r(x0)} L${x1} ${-r(x1)} L${x1} ${r(x1)} L${x0} ${r(x0)} Z`;

  return (
    <>
      <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
        <defs>
          <linearGradient id="fs-glass" gradientUnits="userSpaceOnUse" x1={0} y1={-R0} x2={0} y2={R0}>
            <stop offset="0%" stopColor="#DCE9FF" stopOpacity={0.55} />
            <stop offset="7%" stopColor="#8FA9DA" stopOpacity={0.3} />
            <stop offset="30%" stopColor="#5E7BB4" stopOpacity={0.16} />
            <stop offset="70%" stopColor="#4C679E" stopOpacity={0.16} />
            <stop offset="93%" stopColor="#7B98D0" stopOpacity={0.3} />
            <stop offset="100%" stopColor="#C4D8FF" stopOpacity={0.5} />
          </linearGradient>
          <linearGradient id="fs-fade" gradientUnits="userSpaceOnUse" x1={0} y1={0} x2={LEN} y2={0}>
            <stop offset="0%" stopColor="#fff" stopOpacity={1} />
            <stop offset="70%" stopColor="#fff" stopOpacity={0.9} />
            <stop offset="100%" stopColor="#fff" stopOpacity={0.55} />
          </linearGradient>
          <mask id="fs-mask" maskUnits="userSpaceOnUse" x={-300} y={-400} width={LEN + 600} height={800}>
            <rect x={-300} y={-400} width={300 + grow} height={800} fill="url(#fs-fade)" />
          </mask>
          <radialGradient id="fs-face" cx="40%" cy="35%" r="75%">
            <stop offset="0%" stopColor="#C9D8F5" stopOpacity={0.5} />
            <stop offset="70%" stopColor="#7C97CC" stopOpacity={0.42} />
            <stop offset="100%" stopColor="#D5E4FF" stopOpacity={0.8} />
          </radialGradient>
          <radialGradient id="fs-hot">
            <stop offset="0%" stopColor="#FFFFFF" />
            <stop offset="40%" stopColor="#FFE6A8" />
            <stop offset="100%" stopColor={C.amber} stopOpacity={0} />
          </radialGradient>
          <filter id="fs-b3" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="3" />
          </filter>
          <filter id="fs-b10" x="-50%" y="-300%" width="200%" height="700%">
            <feGaussianBlur stdDeviation="11" />
          </filter>
          <filter id="fs-b26" x="-50%" y="-100%" width="200%" height="300%">
            <feGaussianBlur stdDeviation="26" />
          </filter>
        </defs>

        <g transform={`translate(${A.x} ${A.y}) rotate(${ANG})`}>
          <g mask="url(#fs-mask)">
            {/* floor shadow and a soft halo, for depth */}
            <path d={body((x) => rad(x) * 0.9)} fill="#000" opacity={0.7} transform="translate(-20 70)" filter="url(#fs-b26)" />
            <path d={body((x) => rad(x) * 1.02)} fill="none" stroke="#7FA6F0" strokeWidth={12} opacity={0.2} filter="url(#fs-b10)" />
            {/* cladding */}
            <path d={body(rad)} fill="#0F1420" />
            <path d={body(rad)} fill="url(#fs-glass)" />
            {[0.82, 0.62, -0.58, -0.8].map((k, i) => (
              <line key={i} x1={0} y1={k * R0} x2={LEN} y2={k * R1} stroke="#DCE8FF" strokeOpacity={i === 0 ? 0.28 : 0.09} strokeWidth={i === 0 ? 5 : 2} filter={i === 0 ? 'url(#fs-b3)' : undefined} />
            ))}
            {/* core channel */}
            <path d={body(coreR)} fill="rgba(8,10,16,0.55)" />
            <path d={body(coreR)} fill={C.amber} opacity={0.1 + 0.03 * breathe} />
            <line x1={0} y1={-coreR(0)} x2={LEN} y2={-coreR(LEN)} stroke="#F2F6FF" strokeOpacity={0.6} strokeWidth={2.5} />
            <line x1={0} y1={coreR(0)} x2={LEN} y2={coreR(LEN)} stroke="#F2F6FF" strokeOpacity={0.6} strokeWidth={2.5} />

            {/* ghost rays: they try to leave, and curl back in */}
            {PTS.slice(1, 7).map((p, i) => {
              const prev = PTS[i];
              const next = PTS[i + 2];
              if (!next || CUM[i + 1] > reveal) return null;
              const din = { x: (p.x - prev.x) / Math.hypot(p.x - prev.x, p.y - prev.y), y: (p.y - prev.y) / Math.hypot(p.x - prev.x, p.y - prev.y) };
              const dout = { x: (next.x - p.x) / Math.hypot(next.x - p.x, next.y - p.y), y: (next.y - p.y) / Math.hypot(next.x - p.x, next.y - p.y) };
              const k = 1 - i * 0.07;
              return (
                <path
                  key={i}
                  d={`M${p.x} ${p.y} Q${p.x + din.x * 118 * k} ${p.y + din.y * 118 * k} ${p.x + dout.x * 150 * k} ${p.y + dout.y * 150 * k}`}
                  fill="none"
                  stroke={C.amber}
                  strokeOpacity={0.75}
                  strokeWidth={3.5}
                  strokeLinecap="round"
                  strokeDasharray="5 9"
                  strokeDashoffset={-t * 70}
                />
              );
            })}

            {/* the beam */}
            <path d={BEAM} fill="none" stroke={C.amber} strokeWidth={30} strokeLinejoin="round" opacity={0.42 * breathe} strokeDasharray={`${reveal} ${TOTAL}`} filter="url(#fs-b10)" />
            <path d={BEAM} fill="none" stroke={C.amber} strokeWidth={9} strokeLinejoin="round" strokeLinecap="round" strokeDasharray={`${reveal} ${TOTAL}`} />
            <path d={BEAM} fill="none" stroke="#FFF1CC" strokeWidth={3.5} strokeLinejoin="round" strokeDasharray={`${reveal} ${TOTAL}`} />
            {flow > 0 ? (
              <>
                <path d={BEAM} fill="none" stroke="#FFFFFF" strokeWidth={16} strokeLinecap="round" opacity={0.5 * flow} strokeDasharray={`60 ${PERIOD - 60}`} strokeDashoffset={-t * SPEED} filter="url(#fs-b3)" />
                <path d={BEAM} fill="none" stroke="#FFFFFF" strokeWidth={7} strokeLinecap="round" opacity={flow} strokeDasharray={`60 ${PERIOD - 60}`} strokeDashoffset={-t * SPEED} />
              </>
            ) : null}

            {/* where it meets the wall */}
            {PTS.slice(1, 7).map((p, i) => {
              if (CUM[i + 1] > reveal) return null;
              const u = (((t * SPEED - CUM[i + 1]) % PERIOD) + PERIOD) % PERIOD;
              const flick = flow * Math.exp(-(((u - (PERIOD - 60) + PERIOD) % PERIOD) / PERIOD) * 5);
              const tf = flashAt[i];
              const big = tf !== undefined && t >= tf ? t - tf : -1;
              const lit = tf === undefined ? 0.35 : t >= tf ? 1 : 0.2;
              const ring = big >= 0 ? ramp(big, 0, 0.5) : 1;
              const k = 1 - i * 0.07;
              return (
                <g key={i} transform={`translate(${p.x} ${p.y})`}>
                  <circle r={(16 + 20 * flick) * k} fill="url(#fs-hot)" opacity={(0.35 + 0.65 * flick) * lit} />
                  {big >= 0 && ring < 1 ? (
                    <>
                      <circle r={(14 + ring * 95) * k} fill="none" stroke="#FFFFFF" strokeWidth={7 * (1 - ring)} opacity={1 - ring} />
                      <circle r={70 * k * (1 - ring * 0.5)} fill="url(#fs-hot)" opacity={1 - ring} />
                      {Array.from({ length: 8 }, (_, j) => {
                        const a = (j / 8) * Math.PI * 2 + 0.3;
                        return (
                          <line
                            key={j}
                            x1={Math.cos(a) * (26 + ring * 50) * k}
                            y1={Math.sin(a) * (26 + ring * 50) * k}
                            x2={Math.cos(a) * (48 + ring * 90) * k}
                            y2={Math.sin(a) * (48 + ring * 90) * k}
                            stroke="#FFE9B8"
                            strokeWidth={4 * (1 - ring)}
                            strokeLinecap="round"
                            opacity={1 - ring}
                          />
                        );
                      })}
                    </>
                  ) : null}
                </g>
              );
            })}

            {/* equal angles at the first bounce */}
            {(() => {
              const p = pop(t, tEdge);
              if (p <= 0) return null;
              const c = PTS[1];
              const aIn = Math.atan2(PTS[0].y - c.y, PTS[0].x - c.x);
              const aOut = Math.atan2(PTS[2].y - c.y, PTS[2].x - c.x);
              const wall = Math.atan2(-(coreR(LEN) - coreR(0)), LEN);
              const r = 70 * p;
              const seg = (a0: number, a1: number) =>
                `M${c.x + r * Math.cos(a0)} ${c.y + r * Math.sin(a0)} A${r} ${r} 0 0 ${a1 > a0 ? 1 : 0} ${c.x + r * Math.cos(a1)} ${c.y + r * Math.sin(a1)}`;
              return (
                <g fill="none" stroke={C.white} strokeWidth={3.5} strokeLinecap="round" opacity={Math.min(1, p * 2)}>
                  <path d={seg(wall, aOut)} />
                  <path d={seg(Math.PI + wall, aIn)} />
                </g>
              );
            })()}

            {/* top sheen over everything */}
            <line x1={0} y1={-R0 * 0.93} x2={LEN} y2={-R1 * 0.93} stroke="#FFFFFF" strokeOpacity={0.35} strokeWidth={3} />
          </g>

          {/* the cut end, facing us */}
          <g opacity={ramp(t, tEscape - 0.02, tEscape + 0.08)}>
            <ellipse rx={R0 * 0.26} ry={R0} fill="#121826" />
            <ellipse rx={R0 * 0.26} ry={R0} fill="url(#fs-face)" />
            <ellipse rx={R0 * 0.26 * 0.7} ry={R0 * 0.7} fill="none" stroke="#DCE8FF" strokeOpacity={0.12} strokeWidth={2} />
            <ellipse rx={R0 * 0.26 - 1.5} ry={R0 - 1.5} fill="none" stroke="#F4F8FF" strokeOpacity={0.85} strokeWidth={3.5} />
            <ellipse rx={coreR(0) * 0.26 + 16} ry={coreR(0) + 26} fill={C.amber} opacity={0.6 * breathe} filter="url(#fs-b10)" />
            <ellipse rx={coreR(0) * 0.26} ry={coreR(0)} fill="#FFE6A8" />
            <ellipse rx={coreR(0) * 0.26 * 0.55} ry={coreR(0) * 0.55} fill="#FFFFFF" />
          </g>
        </g>
      </svg>

      <PopTag x={64} y={440} p={tagP} color={C.amber} size={38} ox={300}>
        It bounces off the walls
      </PopTag>
    </>
  );
};

export const Fibre: React.FC<SceneProps> = ({ t, from, to }) => {
  const tEscape = T.inLine(13, 'escape');
  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.05} origin={[540, 815]}>
      <Dust t={t} n={22} color="200,220,255" />
      {t > tEscape - 0.03 ? <SideView t={t} /> : null}
      {t < tEscape + 0.13 ? <CrossSection t={t} /> : null}
    </Camera>
  );
};
