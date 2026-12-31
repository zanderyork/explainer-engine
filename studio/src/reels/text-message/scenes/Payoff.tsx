import React from 'react';
import { pop, ramp } from '../../../lib';
import { Camera } from '../../../components/Stage';
import { C, SANS } from '../../../theme';
import { Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';
import { Dust, RadioRings, Router, along, clamp01, ease, lerp, polyD, rnd, routerHeart } from '../parts/homeRouter';

// Lines 21-22. "That's also why Wi-Fi dies two rooms away. Radio fades through walls.
//               Glass doesn't care. It carries light across an ocean."

const WARM = '#FFE6B8';
const RX = 104;
const RY = 872;
const RW = 214;
const HEART = routerHeart(RX, RY, RW);
const TOP = 590; // ceiling
const FLOOR = 1130;
const ROOMS = [
  { x: 78, w: 294 },
  { x: 412, w: 256 },
  { x: 708, w: 294 },
];
const WALLS = [372, 668];
const PH = { x: 866, y: 800, w: 120, h: 226 };
const DY = 56; // the whole house sits this far down the stage

/** Read-out for one room: eight segments and a word. */
const Meter: React.FC<{ x: number; y: number; w: number; lit: number; word: string; color: string; p: number }> = ({ x, y, w, lit, word, color, p }) =>
  p <= 0 ? null : (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        width: w,
        height: 96,
        boxSizing: 'border-box',
        borderRadius: 18,
        background: 'rgba(11,11,14,0.86)',
        border: `2px solid ${color}`,
        boxShadow: `0 0 26px ${color}33, 0 12px 30px rgba(0,0,0,0.5)`,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 6,
        opacity: Math.min(1, p * 1.5),
        transform: `scale(${0.7 + 0.3 * p})`,
      }}
    >
      <div style={{ display: 'flex', gap: 5 }}>
        {Array.from({ length: 8 }, (_, i) => (
          <span
            key={i}
            style={{
              width: Math.floor((w - 40 - 35) / 8),
              height: 16,
              borderRadius: 4,
              background: i < Math.round(lit * clamp01(p * 1.2)) ? color : 'rgba(255,255,255,0.13)',
              boxShadow: i < lit ? `0 0 10px ${color}88` : undefined,
            }}
          />
        ))}
      </div>
      <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 28, lineHeight: '34px', letterSpacing: '0.06em', color, whiteSpace: 'nowrap' }}>{word}</div>
    </div>
  );

/** Line 21: three rooms, two walls, one router. */
const House: React.FC<{ t: number; dies: number; fades: number; walls: number }> = ({ t, dies, fades, walls }) => {
  const drop = ramp(t, dies, dies + 0.36);
  const bars = 4 - Math.floor(drop * 3.001);
  const dead = drop >= 1;
  const since = t - dies;
  const shake = since > 0 && since < 0.6 ? Math.sin(since * 60) * 7 * Math.exp(-since * 6) : 0;
  const fl = (at: number) => (t < at ? 0 : Math.exp(-(t - at) * 3.5));
  const flash = Math.max(fl(fades), fl(walls));
  const walltint = t < fades ? 0 : 0.22;
  return (
    <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
      <defs>
        <clipPath id="po-clip">
          <rect x={40} y={340} width={1000} height={945} rx={30} />
        </clipPath>
        {ROOMS.map((r, i) => (
          <clipPath key={i} id={`po-room${i}`}>
            <rect x={i === 0 ? 60 : WALLS[i - 1] + 20} y={TOP} width={i === 0 ? WALLS[0] + 20 - 60 : i === 1 ? WALLS[1] - WALLS[0] : 1020 - WALLS[1] - 20} height={FLOOR - TOP} />
          </clipPath>
        ))}
        <linearGradient id="po-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#070B22" />
          <stop offset="1" stopColor="#1A2554" />
        </linearGradient>
        <linearGradient id="po-roof" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#3B4268" />
          <stop offset="1" stopColor="#1C2140" />
        </linearGradient>
        <linearGradient id="po-inA" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#1A2040" />
          <stop offset="1" stopColor="#2A3260" />
        </linearGradient>
        <linearGradient id="po-inB" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#1C2136" />
          <stop offset="1" stopColor="#2B3150" />
        </linearGradient>
        <linearGradient id="po-inC" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#171A2E" />
          <stop offset="1" stopColor="#232845" />
        </linearGradient>
        <linearGradient id="po-brick" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#8A90A8" />
          <stop offset="0.5" stopColor="#B4BACC" />
          <stop offset="1" stopColor="#6A7088" />
        </linearGradient>
        <linearGradient id="po-wood" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#5A5166" />
          <stop offset="1" stopColor="#2A2533" />
        </linearGradient>
        <linearGradient id="po-ground" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#1E2230" />
          <stop offset="1" stopColor="#0B0C12" />
        </linearGradient>
        <linearGradient id="po-cone" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={WARM} stopOpacity="0.32" />
          <stop offset="1" stopColor={WARM} stopOpacity="0.02" />
        </linearGradient>
        <linearGradient id="po-sofa" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#5A679C" />
          <stop offset="1" stopColor="#343D68" />
        </linearGradient>
        <linearGradient id="po-screen" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#1A2238" />
          <stop offset="1" stopColor="#0C101C" />
        </linearGradient>
        <filter id="po-soft" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="10" />
        </filter>
        <filter id="po-glow" x="-100%" y="-100%" width="300%" height="300%">
          <feGaussianBlur stdDeviation="16" />
        </filter>
      </defs>
      <g clipPath="url(#po-clip)">
        {/* night sky */}
        <rect x={40} y={340} width={1000} height={900} fill="url(#po-sky)" />
        {Array.from({ length: 26 }, (_, i) => (
          <circle key={i} cx={50 + rnd(i + 500) * 980} cy={346 + rnd(i + 520) * 190} r={0.9 + rnd(i + 540) * 1.6} fill="#fff" opacity={0.3 + 0.5 * rnd(i + 560)} />
        ))}
        <circle cx={950} cy={410} r={44} fill="#DCE6FF" opacity={0.16} filter="url(#po-soft)" />
        <circle cx={950} cy={410} r={22} fill="#EEF2FF" />
        <circle cx={941} cy={403} r={22} fill="#0A0F2A" opacity={0.6} />
        {/* ground */}
        <rect x={40} y={1160 + DY} width={1000} height={130} fill="url(#po-ground)" />
        <rect x={40} y={1160 + DY} width={1000} height={5} fill="#3B5F58" opacity={0.8} />
        {Array.from({ length: 30 }, (_, i) => (
          <path key={i} d={`M${48 + i * 34 + rnd(i + 900) * 12},${1162 + DY} l${-4 + rnd(i + 910) * 8},${-10 - rnd(i + 920) * 8}`} stroke="#3B5F58" strokeWidth={3} strokeLinecap="round" opacity={0.8} />
        ))}

        <g transform={`translate(0 ${DY})`}>
        {/* roof */}
        <rect x={770} y={462} width={54} height={80} fill="#2A3052" />
        <rect x={764} y={454} width={66} height={14} rx={3} fill="#444C78" />
        <polygon points="36,574 540,436 1044,574" fill="url(#po-roof)" />
        <polyline points="36,574 540,436 1044,574" fill="none" stroke="rgba(255,255,255,0.3)" strokeWidth={3} />
        {Array.from({ length: 5 }, (_, i) => {
          const y = 470 + i * 22;
          const half = ((y - 436) / (574 - 436)) * 504;
          return <line key={i} x1={540 - half + 16} y1={y} x2={540 + half - 16} y2={y} stroke="rgba(0,0,0,0.25)" strokeWidth={2} />;
        })}

        {/* the house shell */}
        <rect x={60} y={570} width={960} height={590} fill="#9AA0B8" />
        <rect x={60} y={570} width={960} height={4} fill="rgba(255,255,255,0.5)" />
        {/* rooms */}
        <rect x={ROOMS[0].x} y={TOP} width={ROOMS[0].w} height={FLOOR - TOP} fill="url(#po-inA)" />
        <rect x={ROOMS[1].x} y={TOP} width={ROOMS[1].w} height={FLOOR - TOP} fill="url(#po-inB)" />
        <rect x={ROOMS[2].x} y={TOP} width={ROOMS[2].w} height={FLOOR - TOP} fill="url(#po-inC)" />
        {ROOMS.map((r) => (
          <g key={r.x}>
            <rect x={r.x} y={FLOOR - 16} width={r.w} height={16} fill="#3A4270" />
            <rect x={r.x} y={TOP} width={r.w} height={26} fill="#000" opacity={0.25} />
          </g>
        ))}
        <rect x={60} y={FLOOR} width={960} height={30} fill="#6A7088" />
        <rect x={60} y={FLOOR} width={960} height={4} fill="rgba(255,255,255,0.35)" />

        {/* room A: console, router, picture, plant */}
        <rect x={150} y={720} width={130} height={96} rx={4} fill="#0F1226" stroke="#5A648F" strokeWidth={6} />
        <polygon points="160,806 196,756 222,786 240,768 270,806" fill="#34406F" />
        <circle cx={254} cy={744} r={8} fill="#8D9AD0" />
        <ellipse cx={212} cy={FLOOR - 6} rx={130} ry={9} fill="#000" opacity={0.45} filter="url(#po-soft)" />
        <rect x={100} y={1004} width={10} height={FLOOR - 1004} fill="#17141D" />
        <rect x={312} y={1004} width={10} height={FLOOR - 1004} fill="#17141D" />
        <rect x={92} y={990} width={238} height={16} rx={4} fill="url(#po-wood)" />
        <rect x={92} y={990} width={238} height={3} fill="rgba(255,255,255,0.25)" />
        <rect x={104} y={1006} width={214} height={44} rx={4} fill="#2A2533" />
        <circle cx={211} cy={1028} r={4} fill="#9AA3C7" />
        <Router x={RX} y={RY} w={RW} t={t} id="po-rt" shadow={false} />
        {[-40, -14, 12, 38].map((a, i) => (
          <ellipse key={i} cx={338} cy={1010} rx={9} ry={44} fill={i % 2 ? '#3B5F58' : '#2C4A46'} transform={`rotate(${a} 338 1060)`} />
        ))}
        <path d="M318,1062 h40 l-6,52 h-28 Z" fill="#C9D0EC" />

        {/* room B: table, chairs, pendant lamp, window */}
        <rect x={480} y={736} width={120} height={130} rx={4} fill="#39426B" />
        <rect x={490} y={746} width={100} height={110} fill="#0A1030" />
        <rect x={537} y={746} width={6} height={110} fill="#39426B" />
        <rect x={490} y={798} width={100} height={6} fill="#39426B" />
        {[
          [502, 762],
          [560, 776],
          [516, 826],
          [574, 838],
        ].map(([x, y]) => (
          <circle key={`${x}${y}`} cx={x} cy={y} r={1.6} fill="#fff" opacity={0.7} />
        ))}
        <polygon points="508,946 572,946 640,1126 440,1126" fill="url(#po-cone)" />
        <rect x={538} y={TOP} width={4} height={316} fill="#6D7393" />
        <ellipse cx={540} cy={930} rx={50} ry={40} fill={WARM} opacity={0.4} filter="url(#po-glow)" />
        <path d="M500,946 a40,44 0 0 1 80,0 Z" fill="#E7EBFA" />
        <ellipse cx={540} cy={946} rx={40} ry={5} fill="#FFFBEF" />
        <ellipse cx={540} cy={FLOOR - 6} rx={110} ry={9} fill="#000" opacity={0.45} filter="url(#po-soft)" />
        <rect x={462} y={1040} width={156} height={14} rx={4} fill="url(#po-wood)" />
        <rect x={462} y={1040} width={156} height={3} fill="rgba(255,255,255,0.25)" />
        <rect x={534} y={1054} width={12} height={FLOOR - 1054} fill="#2A2533" />
        <rect x={506} y={FLOOR - 8} width={68} height={8} rx={3} fill="#2A2533" />
        {/* chairs */}
        <path d={`M430,1000 v${FLOOR - 1000} M430,1070 h34 v${FLOOR - 1070}`} fill="none" stroke="#8D93AA" strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" />
        <path d={`M650,1000 v${FLOOR - 1000} M650,1070 h-34 v${FLOOR - 1070}`} fill="none" stroke="#8D93AA" strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" />
        <rect x={520} y={1014} width={24} height={26} rx={4} fill="#E7EBFA" />

        {/* room C: armchair, side table with the phone */}
        <ellipse cx={782} cy={FLOOR - 4} rx={74} ry={9} fill="#000" opacity={0.45} filter="url(#po-soft)" />
        <rect x={724} y={930} width={112} height={150} rx={26} fill="#3A4474" />
        <rect x={718} y={1010} width={30} height={100} rx={14} fill="url(#po-sofa)" />
        <rect x={818} y={1010} width={30} height={100} rx={14} fill="url(#po-sofa)" />
        <rect x={738} y={1030} width={90} height={62} rx={14} fill="url(#po-sofa)" />
        <rect x={730} y={1108} width={10} height={FLOOR - 1108} fill="#14121A" />
        <rect x={826} y={1108} width={10} height={FLOOR - 1108} fill="#14121A" />
        <rect x={752} y={950} width={56} height={52} rx={12} fill="#C9D0EC" transform="rotate(-8 780 976)" />
        <rect x={856} y={1030} width={140} height={14} rx={4} fill="url(#po-wood)" />
        <rect x={856} y={1030} width={140} height={3} fill="rgba(255,255,255,0.25)" />
        <rect x={868} y={1044} width={10} height={FLOOR - 1044} fill="#17141D" />
        <rect x={974} y={1044} width={10} height={FLOOR - 1044} fill="#17141D" />

        {/* the walls between rooms */}
        {WALLS.map((wx) => (
          <g key={wx}>
            <rect x={wx} y={TOP} width={40} height={FLOOR - TOP} fill="url(#po-brick)" />
            {Array.from({ length: 18 }, (_, i) => (
              <g key={i}>
                <line x1={wx} y1={TOP + i * 30} x2={wx + 40} y2={TOP + i * 30} stroke="rgba(0,0,0,0.3)" strokeWidth={2} />
                <line x1={wx + (i % 2 ? 13 : 27)} y1={TOP + i * 30} x2={wx + (i % 2 ? 13 : 27)} y2={TOP + i * 30 + 30} stroke="rgba(0,0,0,0.3)" strokeWidth={2} />
              </g>
            ))}
            <rect x={wx} y={TOP} width={4} height={FLOOR - TOP} fill="rgba(255,255,255,0.4)" />
            <rect x={wx + 36} y={TOP} width={4} height={FLOOR - TOP} fill="rgba(0,0,0,0.3)" />
            <rect x={wx} y={TOP} width={40} height={FLOOR - TOP} fill={C.amber} opacity={walltint + 0.6 * flash} />
            {flash > 0.03 ? <rect x={wx - 16} y={TOP} width={72} height={FLOOR - TOP} fill={C.amber} opacity={0.7 * flash} filter="url(#po-glow)" /> : null}
          </g>
        ))}

        {/* radio rings, losing strength at each wall */}
        <g style={{ mixBlendMode: 'screen' }}>
          {[1, 0.4, 0.1].map((o, i) => (
            <g key={i} clipPath={`url(#po-room${i})`}>
              <RadioRings cx={HEART[0]} cy={HEART[1] - 30} t={t} period={0.3} speed={430} maxR={1500} r0={26} width={i === 0 ? 8 : i === 1 ? 6 : 4} opacity={o} />
            </g>
          ))}
        </g>

        {/* the phone, two rooms away */}
        <g transform={`translate(${shake} 0) rotate(${shake * 0.35} ${PH.x + PH.w / 2} ${PH.y + PH.h})`}>
          <ellipse cx={PH.x + PH.w / 2} cy={PH.y + PH.h / 2} rx={110} ry={150} fill={dead ? C.red : '#DCE7FF'} opacity={dead ? 0.3 : 0.14} filter="url(#po-glow)" />
          <rect x={PH.x} y={PH.y} width={PH.w} height={PH.h} rx={22} fill="#08080B" stroke="#9AA0B8" strokeWidth={3.5} />
          <rect x={PH.x + 8} y={PH.y + 8} width={PH.w - 16} height={PH.h - 16} rx={15} fill="url(#po-screen)" />
          <rect x={PH.x + PH.w / 2 - 18} y={PH.y + 14} width={36} height={9} rx={4.5} fill="#000" />
          {[0, 1, 2, 3].map((i) => {
            const h = 26 + i * 20;
            const on = i < bars;
            return (
              <rect
                key={i}
                x={PH.x + 19 + i * 22}
                y={PH.y + 140 - h}
                width={16}
                height={h}
                rx={4}
                fill={on ? (dead ? C.red : '#FFFFFF') : 'rgba(255,255,255,0.13)'}
                stroke={on ? 'none' : 'rgba(255,255,255,0.2)'}
                strokeWidth={1.5}
              />
            );
          })}
          <rect x={PH.x + 22} y={PH.y + 164} width={76} height={12} rx={6} fill={dead ? C.red : '#2B3147'} opacity={dead ? 0.55 + 0.45 * Math.sin(t * 14) : 1} />
          <rect x={PH.x + 36} y={PH.y + 186} width={48} height={10} rx={5} fill="#2B3147" />
        </g>

        <Dust t={t} x={60} y={590} w={960} h={540} n={22} seed={31} color={WARM} />
        </g>
      </g>
      <rect x={40} y={340} width={1000} height={945} rx={30} fill="none" stroke="rgba(255,255,255,0.16)" strokeWidth={2} />
    </svg>
  );
};

/** Line 22, first half: one glass fibre, macro, with a pulse streaking along it. */
const Glass: React.FC<{ t: number; start: number }> = ({ t, start }) => {
  const Y = 800;
  const heads = [0, 1].map((i) => (((t - start) * 1500 + i * 900) % 1800) - 300);
  return (
    <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
      <defs>
        <linearGradient id="gl-glass" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#DCE8FF" stopOpacity="0.55" />
          <stop offset="0.18" stopColor="#9FB8E8" stopOpacity="0.22" />
          <stop offset="0.6" stopColor="#6F88C0" stopOpacity="0.12" />
          <stop offset="1" stopColor="#9FB8E8" stopOpacity="0.38" />
        </linearGradient>
        <linearGradient id="gl-tail" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor={C.amber} stopOpacity="0" />
          <stop offset="0.75" stopColor={C.amber} stopOpacity="0.9" />
          <stop offset="1" stopColor="#FFF8E4" stopOpacity="1" />
        </linearGradient>
        <radialGradient id="gl-bloom" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFFFFF" stopOpacity="1" />
          <stop offset="0.2" stopColor="#FFE9B0" stopOpacity="0.85" />
          <stop offset="0.5" stopColor={C.amber} stopOpacity="0.3" />
          <stop offset="1" stopColor={C.amber} stopOpacity="0" />
        </radialGradient>
        <filter id="gl-soft" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="14" />
        </filter>
        <filter id="gl-far" x="-10%" y="-100%" width="120%" height="300%">
          <feGaussianBlur stdDeviation="9" />
        </filter>
      </defs>
      <rect x={0} y={330} width={1080} height={965} fill={C.bg} />
      {/* out-of-focus fibres behind */}
      <g filter="url(#gl-far)" opacity={0.5}>
        <rect x={-20} y={452} width={1120} height={40} fill="#6F88C0" opacity={0.35} transform="rotate(-4 540 472)" />
        <rect x={-20} y={1160} width={1120} height={54} fill="#6F88C0" opacity={0.3} transform="rotate(3 540 1180)" />
        <rect x={-20} y={466} width={1120} height={8} fill={C.amber} opacity={0.5} transform="rotate(-4 540 472)" />
        <rect x={-20} y={1182} width={1120} height={10} fill={C.amber} opacity={0.4} transform="rotate(3 540 1180)" />
      </g>
      <Dust t={t} x={0} y={340} w={1080} h={940} n={34} seed={41} color={WARM} />
      {/* the fibre */}
      <rect x={-10} y={Y + 160} width={1100} height={36} fill="#000" opacity={0.5} filter="url(#gl-soft)" />
      <rect x={-10} y={Y - 150} width={1100} height={300} fill="url(#gl-glass)" />
      <rect x={-10} y={Y - 142} width={1100} height={7} fill="#fff" opacity={0.7} />
      <rect x={-10} y={Y - 108} width={1100} height={3} fill="#fff" opacity={0.2} />
      <rect x={-10} y={Y + 138} width={1100} height={5} fill="#C7D8FF" opacity={0.5} />
      <rect x={-10} y={Y - 32} width={1100} height={64} fill="#0A1024" opacity={0.6} />
      <line x1={-10} y1={Y - 32} x2={1090} y2={Y - 32} stroke="#C7D8FF" strokeWidth={2} opacity={0.5} />
      <line x1={-10} y1={Y + 32} x2={1090} y2={Y + 32} stroke="#C7D8FF" strokeWidth={2} opacity={0.5} />
      <g style={{ mixBlendMode: 'screen' }}>
        <rect x={-10} y={Y - 16} width={1100} height={32} fill={C.amber} opacity={0.4} />
        {heads.map((hx, i) => (
          <g key={i}>
            <rect x={hx - 640} y={Y - 130} width={660} height={260} rx={90} fill="url(#gl-tail)" opacity={0.35} filter="url(#gl-soft)" />
            <rect x={hx - 560} y={Y - 28} width={572} height={56} rx={28} fill="url(#gl-tail)" />
            <rect x={hx - 260} y={Y - 11} width={268} height={22} rx={11} fill="#FFF8E4" />
            <circle cx={hx} cy={Y} r={250} fill="url(#gl-bloom)" />
            <ellipse cx={hx} cy={Y} rx={420} ry={7} fill="#fff" opacity={0.75} />
            <ellipse cx={hx} cy={Y} rx={6} ry={210} fill="#fff" opacity={0.3} />
          </g>
        ))}
      </g>
    </svg>
  );
};

// --- the ocean ---
const SEA = 640;
const XA = 215;
const XB = 865;
const sm = (a: number, b: number, v: number) => {
  const p = clamp01((v - a) / (b - a));
  return p * p * (3 - 2 * p);
};
const floorY = (x: number) => {
  const u = (x - XA) / (XB - XA);
  if (u <= 0 || u >= 1) return 612;
  const m = Math.min(u, 1 - u);
  const ridge = 60 * Math.exp(-Math.pow((u - 0.5) / 0.08, 2));
  return 612 + sm(0, 0.03, m) * 44 + sm(0.02, 0.09, m) * 76 + sm(0.07, 0.24, m) * 424 - ridge + sm(0.05, 0.15, m) * (7 * Math.sin(x * 0.045) + 4 * Math.sin(x * 0.13));
};
const BED: [number, number][] = Array.from({ length: 101 }, (_, i) => [40 + i * 10, floorY(40 + i * 10)] as [number, number]);
const CABLE: [number, number][] = Array.from({ length: 72 }, (_, i) => {
  const x = 188 + i * 10;
  return [x, floorY(x) - 5] as [number, number];
});

/** Line 22, second half: that fibre is a line on the sea floor between two coasts. */
const Ocean: React.FC<{ t: number; go: number; land: number }> = ({ t, go, land }) => {
  const p = ease(ramp(t, go, land));
  const head = along(CABLE, p);
  const arrived = t >= land;
  const bloom = arrived ? Math.max(0.35, Math.exp(-(t - land) * 2.2)) : 0;
  const END = CABLE[CABLE.length - 1];
  const tail = Array.from({ length: 14 }, (_, i) => along(CABLE, Math.max(0, p - i * 0.012)));
  const sky = (x0: number, n: number, seed: number, hmax: number) =>
    Array.from({ length: n }, (_, i) => ({ x: x0 + i * 20, w: 17 + Math.round(rnd(i + seed) * 4), h: 40 + Math.round(rnd(i + seed + 9) * hmax) }));
  const ny = sky(46, 7, 600, 170);
  const ldn = sky(896, 7, 640, 70);
  const surface = Array.from({ length: 66 }, (_, i) => {
    const x = XA - 6 + i * 10.2;
    return `${i ? 'L' : 'M'}${x.toFixed(1)},${(SEA + 3 * Math.sin(x * 0.06 + t * 2.4)).toFixed(1)}`;
  }).join(' ');
  return (
    <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
      <defs>
        <clipPath id="oc-clip">
          <rect x={40} y={340} width={1000} height={945} rx={30} />
        </clipPath>
        <linearGradient id="oc-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#060A1E" />
          <stop offset="1" stopColor="#1E2B60" />
        </linearGradient>
        <linearGradient id="oc-water" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#1C4C8C" />
          <stop offset="0.35" stopColor="#0F2C5C" />
          <stop offset="1" stopColor="#050A1C" />
        </linearGradient>
        <linearGradient id="oc-rock" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#3A4060" />
          <stop offset="0.3" stopColor="#23273C" />
          <stop offset="1" stopColor="#0C0D14" />
        </linearGradient>
        <linearGradient id="oc-ray" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#BFD6FF" stopOpacity="0.16" />
          <stop offset="1" stopColor="#BFD6FF" stopOpacity="0" />
        </linearGradient>
        <radialGradient id="oc-bloom" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFFFFF" stopOpacity="1" />
          <stop offset="0.2" stopColor="#FFE9B0" stopOpacity="0.85" />
          <stop offset="0.5" stopColor={C.amber} stopOpacity="0.3" />
          <stop offset="1" stopColor={C.amber} stopOpacity="0" />
        </radialGradient>
        <filter id="oc-soft" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="9" />
        </filter>
      </defs>
      <g clipPath="url(#oc-clip)">
        <rect x={40} y={340} width={1000} height={320} fill="url(#oc-sky)" />
        {Array.from({ length: 34 }, (_, i) => (
          <circle key={i} cx={50 + rnd(i + 700) * 980} cy={346 + rnd(i + 720) * 230} r={0.9 + rnd(i + 740) * 1.6} fill="#fff" opacity={0.3 + 0.5 * rnd(i + 760)} />
        ))}
        <circle cx={560} cy={440} r={46} fill="#DCE6FF" opacity={0.16} filter="url(#oc-soft)" />
        <circle cx={560} cy={440} r={22} fill="#EEF2FF" />
        <circle cx={551} cy={433} r={22} fill="#0A0F2A" opacity={0.6} />

        {/* water */}
        <rect x={40} y={SEA} width={1000} height={660} fill="url(#oc-water)" />
        {[300, 420, 560, 690].map((x, i) => (
          <polygon key={x} points={`${x},${SEA} ${x + 50},${SEA} ${x + 150 - i * 30},${SEA + 380} ${x + 30 - i * 30},${SEA + 380}`} fill="url(#oc-ray)" />
        ))}
        <rect x={XA} y={SEA + 2} width={XB - XA} height={3} fill="#fff" opacity={0.12} />
        <path d={surface} fill="none" stroke="#9FC2FF" strokeWidth={3} opacity={0.8} />
        <ellipse cx={560} cy={SEA + 6} rx={90} ry={5} fill="#EEF2FF" opacity={0.25} />
        {Array.from({ length: 16 }, (_, i) => {
          const x = 260 + rnd(i + 800) * 560;
          const y = 700 + ((rnd(i + 820) * 330 + 330 - ((t * (8 + 10 * rnd(i + 840))) % 330)) % 330);
          return <circle key={i} cx={x} cy={y} r={1.5 + 2.5 * rnd(i + 860)} fill="#BFD6FF" opacity={0.22} />;
        })}
        {/* a ship, for scale */}
        <g transform={`translate(${430 + 14 * Math.sin(t * 0.7)} ${SEA - 2 + 2 * Math.sin(t * 2.4)})`}>
          <polygon points="-44,-16 44,-16 34,4 -34,4" fill="#0A0E22" />
          <rect x={-22} y={-30} width={30} height={14} fill="#1B2140" />
          <rect x={-4} y={-42} width={8} height={12} fill="#1B2140" />
          <rect x={-16} y={-26} width={5} height={5} fill="#FFE9B8" />
          <rect x={-6} y={-26} width={5} height={5} fill="#FFE9B8" />
        </g>

        {/* land and sea bed */}
        <path d={`${polyD(BED)} L1040,1290 L40,1290 Z`} fill="url(#oc-rock)" />
        <path d={polyD(BED)} fill="none" stroke="rgba(255,255,255,0.22)" strokeWidth={2.5} />
        {[1190, 1222, 1256].map((y, i) => (
          <path key={y} d={`M40,${y} C300,${y - 14 + i * 6} 700,${y + 16 - i * 5} 1040,${y - 4}`} fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth={3} />
        ))}
        {/* skylines */}
        {[ny, ldn].map((city, c) => (
          <g key={c}>
            {city.map((b, i) => (
              <g key={i}>
                <rect x={b.x} y={612 - b.h} width={b.w} height={b.h} fill={i % 2 ? '#0D1230' : '#080B1F'} stroke="rgba(255,255,255,0.08)" strokeWidth={1} />
                {Array.from({ length: Math.floor((b.h - 6) / 13) }, (_, r) =>
                  [0, 1, 2].map((k) =>
                    rnd(c * 97 + i * 31 + r * 7 + k) > 0.45 ? (
                      <rect key={`${r}-${k}`} x={b.x + 2.5 + k * 5.5} y={612 - b.h + 6 + r * 13} width={3.5} height={6} fill={c === 1 && bloom > 0 ? C.amber : '#FFE9B8'} opacity={0.6 + 0.4 * rnd(r + k + i)} />
                    ) : null,
                  ),
                )}
              </g>
            ))}
          </g>
        ))}
        {/* a clock tower for London */}
        <rect x={1000} y={470} width={24} height={142} fill="#0D1230" stroke="rgba(255,255,255,0.12)" strokeWidth={1} />
        <polygon points="997,470 1012,430 1027,470" fill="#0D1230" stroke="rgba(255,255,255,0.12)" strokeWidth={1} />
        <circle cx={1012} cy={492} r={8} fill="#FFE9B8" />
        {/* landing stations */}
        {[CABLE[0], END].map(([x], i) => (
          <g key={i}>
            <rect x={x - 16} y={590} width={32} height={22} rx={3} fill="#C9D0EC" />
            <rect x={x - 16} y={590} width={32} height={4} fill="#fff" />
            <rect x={x - 4} y={598} width={8} height={14} fill="#23273C" />
          </g>
        ))}

        {/* the cable on the sea floor */}
        <path d={polyD(CABLE)} fill="none" stroke="#000" strokeWidth={9} opacity={0.5} transform="translate(0 4)" />
        <path d={polyD(CABLE)} fill="none" stroke="#11131C" strokeWidth={7} strokeLinecap="round" />
        <path d={polyD(CABLE)} fill="none" stroke={C.amber} strokeWidth={10} strokeLinecap="round" opacity={arrived ? 0.5 : 0.22} filter="url(#oc-soft)" />
        <path d={polyD(CABLE)} fill="none" stroke={C.amber} strokeWidth={3} strokeLinecap="round" opacity={arrived ? 1 : 0.6} />
        <g style={{ mixBlendMode: 'screen' }}>
          {/* later pulses keep coming */}
          {arrived
            ? [0, 1, 2].map((i) => {
                const q = along(CABLE, ((t - land) * 0.9 + i / 3) % 1);
                return (
                  <g key={i}>
                    <circle cx={q[0]} cy={q[1]} r={26} fill="url(#oc-bloom)" />
                    <circle cx={q[0]} cy={q[1]} r={5} fill="#FFF8E4" />
                  </g>
                );
              })
            : null}
          {p > 0 && !arrived ? (
            <>
              {tail.map((q, i) => (
                <circle key={i} cx={q[0]} cy={q[1]} r={9 - i * 0.5} fill={C.amber} opacity={0.8 - i * 0.055} />
              ))}
              <circle cx={head[0]} cy={head[1]} r={90} fill="url(#oc-bloom)" />
              <ellipse cx={head[0]} cy={head[1]} rx={130} ry={3.5} fill="#fff" opacity={0.7} />
              <circle cx={head[0]} cy={head[1]} r={9} fill="#FFF8E4" />
            </>
          ) : null}
          {bloom > 0 ? (
            <>
              <circle cx={END[0]} cy={END[1] - 6} r={90 + 260 * bloom} fill="url(#oc-bloom)" opacity={Math.min(1, bloom * 1.4)} />
              <ellipse cx={END[0]} cy={END[1] - 6} rx={200 + 300 * bloom} ry={4} fill="#fff" opacity={0.8 * bloom} />
              <ellipse cx={END[0]} cy={END[1] - 6} rx={4} ry={120 + 200 * bloom} fill="#fff" opacity={0.5 * bloom} />
            </>
          ) : null}
        </g>
      </g>
      <rect x={40} y={340} width={1000} height={945} rx={30} fill="none" stroke="rgba(255,255,255,0.16)" strokeWidth={2} />
    </svg>
  );
};

export const Payoff: React.FC<SceneProps> = ({ t, from, to }) => {
  const dies = T.inLine(21, 'dies');
  const two = T.inLine(21, 'two');
  const rooms = T.inLine(21, 'rooms');
  const away = T.inLine(21, 'away');
  const fades = T.inLine(21, 'fades');
  const walls = T.inLine(21, 'walls');
  const glass = T.inLine(22, 'Glass');
  const doesnt = T.inLine(22, "doesn't");
  const carries = T.inLine(22, 'carries');
  const ocean = T.inLine(22, 'ocean');

  const wipe = ramp(t, glass, glass + 0.24);
  const back = ease(ramp(t, carries, carries + 0.5));
  const tagF = pop(t, fades);
  const tagG = pop(t, glass + 0.2);
  const tagNY = pop(t, carries + 0.35);
  const tagL = pop(t, carries + 0.5);
  const mG = pop(t, doesnt);

  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.035} origin={[540, 810]}>
      {wipe < 1 ? (
        <>
          <House t={t} dies={dies} fades={fades} walls={walls} />
          <Meter x={ROOMS[0].x + 12} y={606 + DY} w={ROOMS[0].w - 24} lit={8} word="STRONG" color={C.amber} p={pop(t, two)} />
          <Meter x={ROOMS[1].x + 10} y={606 + DY} w={ROOMS[1].w - 20} lit={3} word="WEAK" color={C.amber} p={pop(t, rooms)} />
          <Meter x={ROOMS[2].x + 12} y={606 + DY} w={ROOMS[2].w - 24} lit={1} word="ALMOST NONE" color={C.red} p={pop(t, away)} />
          <div style={{ position: 'absolute', left: 62, top: 366, opacity: Math.min(1, tagF * 1.5), transform: `scale(${0.7 + 0.3 * tagF})`, transformOrigin: '0 30px' }}>
            <Tag x={0} y={0} size={40} color={C.amber}>
              Radio fades
            </Tag>
          </div>
        </>
      ) : null}

      {wipe > 0 ? (
        <div style={{ position: 'absolute', inset: 0, clipPath: `inset(0 ${(1 - wipe) * 100}% 0 0)` }}>
          {back < 1 ? (
            <div style={{ position: 'absolute', inset: 0, transformOrigin: '540px 1100px', transform: `scale(${lerp(1, 0.25, back)}, ${lerp(1, 0.06, back)})`, opacity: 1 - ramp(back, 0.1, 0.55) }}>
              <Glass t={t} start={glass} />
              <Meter x={370} y={1016} w={340} lit={8} word="STRONG" color={C.amber} p={mG * (1 - ramp(back, 0, 0.1))} />
            </div>
          ) : null}
          {back > 0 ? (
            <div style={{ position: 'absolute', inset: 0, clipPath: 'inset(340px 40px 635px 40px round 30px)' }}>
            <div style={{ position: 'absolute', inset: 0, transformOrigin: '540px 1130px', transform: `scale(${lerp(3.2, 1, back)})`, opacity: ramp(back, 0.1, 0.6) }}>
              <Ocean t={t} go={carries + 0.45} land={ocean} />
              <div style={{ position: 'absolute', left: 62, top: 362, opacity: Math.min(1, tagNY * 1.5), transform: `scale(${0.7 + 0.3 * tagNY})`, transformOrigin: '0 30px' }}>
                <Tag x={0} y={0} size={34}>
                  New York
                </Tag>
              </div>
              <div style={{ position: 'absolute', left: 814, top: 362, opacity: Math.min(1, tagL * 1.5), transform: `scale(${0.7 + 0.3 * tagL})`, transformOrigin: '200px 30px' }}>
                <Tag x={0} y={0} size={34}>
                  London
                </Tag>
              </div>
            </div>
            </div>
          ) : null}
          {/* wipe edge */}
          {wipe < 1 ? <div style={{ position: 'absolute', left: wipe * 1080 - 6, top: 330, width: 12, height: 965, background: C.amber, boxShadow: `0 0 60px 20px ${C.amber}` }} /> : null}
        </div>
      ) : null}

      <div
        style={{
          position: 'absolute',
          left: lerp(292, 300, back),
          top: lerp(404, 800, back),
          opacity: Math.min(1, tagG * 1.5),
          transform: `scale(${0.7 + 0.3 * tagG})`,
          transformOrigin: '240px 30px',
        }}
      >
        <Tag x={0} y={0} size={lerp(46, 40, back)} color={C.amber}>
          Light in glass
        </Tag>
      </div>
    </Camera>
  );
};
