import React from 'react';
import { AbsoluteFill } from 'remotion';
import { pop, ramp } from '../../../lib';
import { Camera } from '../../../components/Stage';
import { C, MONO, SANS } from '../../../theme';
import { Packet, Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';
import { ChatPhone, G, PHONE_W, Specks, clamp01, ease, lerp, phonePoint, rnd } from '../parts/chatPhone';
import { Comet, along, polyD, type Pt } from '../parts/chatRoute';
import { Router, routerHeart } from '../parts/homeRouter';

/**
 * Lines 19-20. "Thirty milliseconds later, it's in England. Light becomes radio again,
 * their phone unlocks it, and it buzzes."
 * A stopwatch locks on 0.030 s over a New York -> London strip, then the first half of the trip
 * runs in reverse inside Sam's flat: fibre -> wall box -> router -> rings -> Sam's phone.
 */

// ---------- line 19: the strip ----------
const LANDY = 962;
const NY: Pt = [178, LANDY];
const LDN: Pt = [902, LANDY];
const stripBed = (x: number) => {
  if (x <= NY[0] || x >= LDN[0]) return LANDY;
  const u = (x - NY[0]) / (LDN[0] - NY[0]);
  const bowl = Math.pow(Math.sin(Math.PI * u), 0.55);
  return LANDY + 262 * bowl + 7 * Math.sin(x / 31) * bowl;
};
const STRIP_BED: Pt[] = Array.from({ length: 126 }, (_, i) => [40 + i * 8, stripBed(40 + i * 8)] as Pt);
const STRIP_CABLE: Pt[] = Array.from({ length: 121 }, (_, i) => {
  const x = NY[0] + (i * (LDN[0] - NY[0])) / 120;
  return [x, stripBed(x) - 4] as Pt;
});

const Tower: React.FC<{ x: number; w: number; h: number; seed: number; spire?: boolean }> = ({ x, w, h, seed, spire }) => (
  <g>
    <rect x={x} y={LANDY - h} width={w} height={h + 2} fill="#161D2A" stroke="rgba(160,195,255,0.28)" strokeWidth={1.5} />
    {spire ? <path d={`M${x - 2},${LANDY - h} L${x + w / 2},${LANDY - h - 30} L${x + w + 2},${LANDY - h} Z`} fill="#161D2A" stroke="rgba(160,195,255,0.28)" strokeWidth={1.5} /> : null}
    {spire ? <circle cx={x + w / 2} cy={LANDY - h + 14} r={w * 0.3} fill="#DCE9FF" opacity={0.85} /> : null}
    {Array.from({ length: Math.floor((h - (spire ? 30 : 6)) / 15) }, (_, r) =>
      Array.from({ length: Math.floor(w / 10) }, (_, c) =>
        rnd(seed * 17 + r * 5 + c) > 0.4 ? (
          <rect key={`${r}-${c}`} x={x + 4 + c * 10} y={LANDY - h + (spire ? 32 : 7) + r * 15} width={4} height={6} fill="#CFE2FF" opacity={0.3 + 0.55 * rnd(seed + r * 3 + c)} />
        ) : null,
      ),
    )}
  </g>
);

const Strip: React.FC<{ t: number; p: number; arrive: number; arrived: boolean }> = ({ t, p, arrive, arrived }) => {
  const wave = (x: number) => LANDY + 20 + 4 * Math.sin(x / 30 + t * 2.3) + 2 * Math.sin(x / 13 - t * 3);
  const surf: Pt[] = Array.from({ length: 62 }, (_, i) => [NY[0] + 6 + (i * (LDN[0] - NY[0] - 12)) / 61, wave(NY[0] + 6 + (i * (LDN[0] - NY[0] - 12)) / 61)] as Pt);
  return (
    <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
      <defs>
        <linearGradient id="ar-water" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#2270BD" />
          <stop offset="0.25" stopColor="#134A86" />
          <stop offset="1" stopColor="#051631" />
        </linearGradient>
        <linearGradient id="ar-bed" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#3A4556" />
          <stop offset="0.4" stopColor="#1B222E" />
          <stop offset="1" stopColor="#0B0B0E" stopOpacity="0" />
        </linearGradient>
        <radialGradient id="ar-bloom" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="0.25" stopColor="#FFE7B0" stopOpacity="0.9" />
          <stop offset="0.5" stopColor={C.amber} stopOpacity="0.5" />
          <stop offset="1" stopColor={C.amber} stopOpacity="0" />
        </radialGradient>
        <clipPath id="ar-sea">
          <path d={`${polyD(STRIP_CABLE)} L${LDN[0]},${LANDY - 200} L${NY[0]},${LANDY - 200} Z`} />
        </clipPath>
      </defs>
      {/* skylines */}
      <Tower x={52} w={26} h={74} seed={1} />
      <Tower x={80} w={30} h={128} seed={2} />
      <Tower x={112} w={24} h={96} seed={3} />
      <Tower x={138} w={22} h={56} seed={4} />
      <Tower x={930} w={24} h={60} seed={5} />
      <Tower x={958} w={22} h={118} seed={6} spire />
      <Tower x={984} w={30} h={84} seed={7} />
      <Tower x={1016} w={20} h={50} seed={8} />
      {/* water in the bowl */}
      <g clipPath="url(#ar-sea)">
        <path d={`${polyD(surf)} L${LDN[0]},1300 L${NY[0]},1300 Z`} fill="url(#ar-water)" />
        {Array.from({ length: 22 }, (_, i) => (
          <circle key={i} cx={NY[0] + 40 + rnd(i * 3) * 640} cy={LANDY + 40 + ((rnd(i * 3 + 1) * 210 + 4200 - t * (10 + 14 * rnd(i + 9))) % 210)} r={1.5 + 2.5 * rnd(i + 5)} fill="#BFE0FF" opacity={0.15 + 0.3 * rnd(i + 2)} />
        ))}
      </g>
      <path d={polyD(surf)} fill="none" stroke="#8CC4FF" strokeWidth={10} opacity={0.22} />
      <path d={polyD(surf)} fill="none" stroke="#CFE6FF" strokeWidth={3} />
      {/* land and sea bed */}
      <path d={`${polyD(STRIP_BED)} L1040,1284 L40,1284 Z`} fill="url(#ar-bed)" />
      <path d={polyD(STRIP_BED)} fill="none" stroke="rgba(170,205,255,0.5)" strokeWidth={2.5} strokeLinecap="round" />
      {/* the cable */}
      <path d={polyD(STRIP_CABLE)} fill="none" stroke="#020305" strokeWidth={9} strokeLinecap="round" />
      <path d={polyD(STRIP_CABLE)} fill="none" stroke="#8A7A55" strokeWidth={4} strokeLinecap="round" />
      <path d={polyD(STRIP_CABLE)} fill="none" stroke="rgba(255,236,190,0.8)" strokeWidth={1.5} strokeLinecap="round" />
      <path d={polyD(STRIP_CABLE.slice(0, Math.max(2, Math.round(p * 120))))} fill="none" stroke={C.amber} strokeWidth={5} strokeLinecap="round" opacity={0.55} />
      {/* city dots */}
      {[NY, LDN].map((c, i) => {
        const on = i === 0 || arrived;
        const pulse = 1 + 0.12 * Math.sin(t * 5 + i);
        return (
          <g key={i}>
            <circle cx={c[0]} cy={c[1]} r={34 * pulse} fill={on ? C.amber : '#FFFFFF'} opacity={on ? 0.22 : 0.1} />
            <circle cx={c[0]} cy={c[1]} r={19} fill="#0B0B0E" stroke={on ? C.amber : 'rgba(255,255,255,0.7)'} strokeWidth={5} />
            <circle cx={c[0]} cy={c[1]} r={8} fill={on ? '#FFE7B0' : 'rgba(255,255,255,0.7)'} />
          </g>
        );
      })}
      {p < 1 ? <Comet pts={STRIP_CABLE} p={p} len={0.2} size={1.15} id="ar-c1" /> : null}
      {arrive > 0 && arrive < 1 ? (
        <>
          <circle cx={LDN[0]} cy={LDN[1]} r={90 + 230 * arrive} fill="url(#ar-bloom)" opacity={1 - arrive * arrive} />
          <circle cx={LDN[0]} cy={LDN[1]} r={30 + 190 * arrive} fill="none" stroke="#FFE7B0" strokeWidth={7 * (1 - arrive) + 1} opacity={1 - arrive} />
        </>
      ) : null}
    </svg>
  );
};

const CityLabel: React.FC<{ x: number; right?: boolean; on: boolean; scale?: number; children: React.ReactNode }> = ({ x, right, on, scale = 1, children }) => (
  <div
    style={{
      position: 'absolute',
      left: right ? undefined : x,
      right: right ? 1080 - x : undefined,
      top: 756,
      fontFamily: SANS,
      fontWeight: 700,
      fontSize: 36,
      letterSpacing: '0.1em',
      textTransform: 'uppercase',
      color: on ? '#FFFFFF' : 'rgba(255,255,255,0.6)',
      textShadow: on ? `0 0 22px ${C.amber}, 0 2px 8px rgba(0,0,0,0.9)` : '0 2px 8px rgba(0,0,0,0.9)',
      transform: `scale(${scale})`,
      transformOrigin: right ? '100% 50%' : '0% 50%',
      whiteSpace: 'nowrap',
    }}
  >
    {children}
  </div>
);

// ---------- line 20: Sam's flat ----------
const PH = { x: 480, y: 362, w: 504 };
const RT = { x: 58, y: 912, w: 372 };
const BOX = { x: 178, y: 470, w: 150, h: 172 };
const FIBRE_Y = 556;
const DROP: Pt[] = Array.from({ length: 31 }, (_, i) => {
  const u = i / 30;
  const v = 1 - u;
  const a: Pt = [BOX.x + 96, BOX.y + BOX.h - 4];
  const b: Pt = [BOX.x + 150, 800];
  const c: Pt = [RT.x + 250, 880];
  const d: Pt = [RT.x + 252, 1050];
  return [v * v * v * a[0] + 3 * v * v * u * b[0] + 3 * v * u * u * c[0] + u * u * u * d[0], v * v * v * a[1] + 3 * v * v * u * b[1] + 3 * v * u * u * c[1] + u * u * u * d[1]] as Pt;
});

const WallBox: React.FC<{ lit: number; t: number }> = ({ lit, t }) => (
  <g>
    <defs>
      <linearGradient id="ar-box" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#FFFFFF" />
        <stop offset="0.5" stopColor="#DADEE6" />
        <stop offset="1" stopColor="#A9AFBB" />
      </linearGradient>
      <radialGradient id="ar-boxglow" cx="0.5" cy="0.5" r="0.5">
        <stop offset="0" stopColor={C.amber} stopOpacity="0.85" />
        <stop offset="0.4" stopColor={C.amber} stopOpacity="0.3" />
        <stop offset="1" stopColor={C.amber} stopOpacity="0" />
      </radialGradient>
      <filter id="ar-blur" x="-100%" y="-100%" width="300%" height="300%">
        <feGaussianBlur stdDeviation="16" />
      </filter>
    </defs>
    {/* wall plate shadow */}
    <rect x={BOX.x + 8} y={BOX.y + 14} width={BOX.w} height={BOX.h} rx={20} fill="#000" opacity={0.6} filter="url(#ar-blur)" />
    {lit > 0.01 ? <circle cx={BOX.x + BOX.w / 2} cy={BOX.y + BOX.h / 2} r={230} fill="url(#ar-boxglow)" opacity={lit * (0.55 + 0.12 * Math.sin(t * 9))} /> : null}
    <rect x={BOX.x} y={BOX.y} width={BOX.w} height={BOX.h} rx={20} fill="url(#ar-box)" stroke="rgba(255,255,255,0.9)" strokeWidth={2} />
    <rect x={BOX.x + 12} y={BOX.y + 12} width={BOX.w - 24} height={BOX.h - 24} rx={12} fill="none" stroke="rgba(0,0,0,0.12)" strokeWidth={2} />
    {/* vents */}
    {[0, 1, 2, 3].map((i) => (
      <rect key={i} x={BOX.x + 30} y={BOX.y + 34 + i * 13} width={BOX.w - 60} height={5} rx={2.5} fill="rgba(0,0,0,0.22)" />
    ))}
    {/* lights */}
    {[0, 1, 2].map((i) => {
      const on = i === 0 ? 1 : lit > 0.3 ? (Math.sin(t * (19 + i * 7) + i) > -0.3 ? 1 : 0.3) : 0.15;
      const col = i === 0 ? '#8AA0C8' : C.amber;
      return (
        <g key={i}>
          <circle cx={BOX.x + 40 + i * 26} cy={BOX.y + BOX.h - 46} r={12} fill={col} opacity={0.5 * on} filter="url(#ar-blur)" />
          <circle cx={BOX.x + 40 + i * 26} cy={BOX.y + BOX.h - 46} r={6} fill={col} opacity={0.3 + 0.7 * on} />
        </g>
      );
    })}
    {/* fibre socket on the left edge, cable socket on the bottom */}
    <rect x={BOX.x - 10} y={FIBRE_Y - 13} width={22} height={26} rx={5} fill="#3B4252" stroke="rgba(255,255,255,0.5)" strokeWidth={1.5} />
    <rect x={BOX.x + 84} y={BOX.y + BOX.h - 8} width={24} height={16} rx={4} fill="#2A2E38" stroke="rgba(255,255,255,0.35)" strokeWidth={1.5} />
  </g>
);

export const Arrive: React.FC<SceneProps> = ({ t, from, to }) => {
  const L19 = T.line(19);
  const england = T.inLine(19, 'England');
  const L20 = T.line(20);
  const light = T.inLine(20, 'Light');
  const radio = T.inLine(20, 'radio');
  const their = T.inLine(20, 'their');
  const unlocks = T.inLine(20, 'unlocks');
  const buzzes = T.inLine(20, 'buzzes');

  // ----- line 19 -----
  const lockT = L19 + 0.35;
  const ms = Math.round(30 * ramp(t, L19, lockT));
  const locked = t >= lockT;
  const lockPop = pop(t, lockT);
  const swScale = locked ? lerp(1.12, 1, lockPop) : 1;
  const ring = ramp(t, lockT, lockT + 0.5);
  const travel = ramp(t, L19 - 0.1, england);
  const cometP = lerp(0.1, 1, lerp(travel, ease(travel), 0.4));
  const arrive = ramp(t, england, england + 0.55);
  const arrived = t >= england;
  const zoom = ease(ramp(t, england + 0.42, L20 - 0.04));

  // ----- line 20 -----
  const kk = PH.w / PHONE_W;
  const setIn = ease(ramp(t, england + 0.48, L20));
  const streak = ramp(t, light, light + 0.2);
  const boxLit = ramp(t, light + 0.16, light + 0.28);
  const drop = ramp(t, light + 0.28, light + 0.62);
  const rtFlash = ramp(t, light + 0.58, light + 0.7) * (1 - 0.6 * ramp(t, radio + 0.3, radio + 1.2));
  const [rhx, rhy] = routerHeart(RT.x, RT.y, RT.w);
  const antX = RT.x + (RT.w / 560) * 322;
  const antY = RT.y + (RT.w / 560) * 40;
  // packet: router -> phone
  const flyP = ease(ramp(t, their, their + 0.34));
  const rest: Pt = [PH.x + PH.w / 2 + 6, PH.y + (11 + 400) * kk];
  const [ibx, iby] = phonePoint(PH.x, PH.y, PH.w, G.inX, G.outY);
  const bubbleC: Pt = [ibx + (G.outW * kk) / 2, iby + (G.bubH * kk) / 2];
  const openP = ease(ramp(t, unlocks, unlocks + 0.26));
  const turn = ease(ramp(t, unlocks + 0.34, unlocks + 0.62));
  const pkx = lerp(lerp(rhx, rest[0], flyP), bubbleC[0], turn);
  const pky = lerp(lerp(rhy - 40, rest[1], flyP), bubbleC[1], turn) - 150 * Math.sin(Math.PI * flyP) * (1 - flyP * 0.3);
  const pks = lerp(lerp(0.45, 1.12, flyP), 0.7, turn) * (1 + 0.08 * Math.sin(Math.PI * ramp(t, unlocks, unlocks + 0.3)));
  const caught = pop(t, their + 0.3);
  const incoming = pop(t, unlocks + 0.44);
  // buzz
  const bz = t >= buzzes ? (1 - ramp(t, buzzes + 0.5, buzzes + 0.8)) * Math.min(1, (t - buzzes) / 0.04) : 0;
  const shakeX = 11 * bz * Math.sin((t - buzzes) * Math.PI * 2 * 21);
  const shakeR = 1.5 * bz * Math.sin((t - buzzes) * Math.PI * 2 * 21 + 0.8);

  // radio arcs from the router toward the phone
  const arcs: React.ReactNode[] = [];
  if (t >= radio) {
    const period = 0.2;
    const speed = 430;
    const maxR = 470;
    const kMax = Math.floor((t - radio) / period);
    for (let k = Math.max(0, kMax - 6); k <= kMax; k++) {
      const age = t - (radio + k * period);
      const r = 24 + speed * age;
      const q = r / maxR;
      if (q >= 1) continue;
      const o = Math.pow(1 - q, 1.2) * Math.min(1, age / 0.08);
      const a0 = (-58 * Math.PI) / 180;
      const a1 = (34 * Math.PI) / 180;
      const d = `M${antX + r * Math.cos(a0)},${antY + r * Math.sin(a0)} A${r},${r} 0 0 1 ${antX + r * Math.cos(a1)},${antY + r * Math.sin(a1)}`;
      arcs.push(
        <g key={k}>
          <path d={d} fill="none" stroke={C.amber} strokeWidth={26} strokeLinecap="round" opacity={o * 0.16} />
          <path d={d} fill="none" stroke={C.amber} strokeWidth={lerp(8, 4, q)} strokeLinecap="round" opacity={o} />
        </g>,
      );
    }
  }

  const showL19 = zoom < 1;
  const showL20 = setIn > 0;

  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.04} origin={[540, 810]}>
      {/* ===== line 19: stopwatch over the Atlantic strip ===== */}
      {showL19 ? (
        <AbsoluteFill style={{ transform: `scale(${1 + 2 * zoom * zoom})`, transformOrigin: `${LDN[0]}px ${LDN[1]}px`, opacity: 1 - ramp(zoom, 0.05, 0.6) }}>
          <Specks t={t} x={40} y={340} w={1000} h={900} n={26} seed={8} />
          {/* stopwatch */}
          <div style={{ position: 'absolute', left: 90, top: 372, width: 900, height: 330, transform: `scale(${swScale})`, transformOrigin: '50% 55%' }}>
            {[250, 590].map((bx) => (
              <div key={bx} style={{ position: 'absolute', left: bx, top: -18, width: 60, height: 26, borderRadius: '8px 8px 0 0', background: 'linear-gradient(180deg,#5A5F6C,#2B2E36)', boxShadow: 'inset 0 2px 0 rgba(255,255,255,0.25)' }} />
            ))}
            <div
              style={{
                position: 'absolute',
                inset: 0,
                borderRadius: 48,
                background: 'linear-gradient(165deg,#3A3D48 0%,#1E2027 40%,#111216 100%)',
                border: `3px solid ${locked ? C.amber : 'rgba(255,255,255,0.2)'}`,
                boxShadow: `0 0 ${locked ? 70 : 0}px rgba(245,180,55,0.55), 0 34px 70px rgba(0,0,0,0.65), inset 0 2px 0 rgba(255,255,255,0.18)`,
              }}
            />
            <div style={{ position: 'absolute', inset: 22, borderRadius: 30, background: 'linear-gradient(180deg,#050608,#0C0D11)', boxShadow: 'inset 0 6px 18px rgba(0,0,0,0.9), inset 0 0 0 1.5px rgba(255,255,255,0.07)' }} />
            <div style={{ position: 'absolute', left: 0, top: 20, width: 900, textAlign: 'center', fontFamily: MONO, fontWeight: 700, fontSize: 214, lineHeight: '236px', color: '#FFFFFF', textShadow: locked ? `0 0 34px rgba(245,180,55,0.75)` : '0 0 24px rgba(255,255,255,0.35)', whiteSpace: 'nowrap', letterSpacing: '-0.02em' }}>
              {(ms / 1000).toFixed(3)}
              <span style={{ fontSize: 110, color: locked ? C.amber : C.dim, marginLeft: 22 }}>s</span>
            </div>
            {/* one tick per millisecond */}
            <div style={{ position: 'absolute', left: 60, top: 262, width: 780, height: 26, display: 'flex', justifyContent: 'space-between' }}>
              {Array.from({ length: 30 }, (_, i) => (
                <span key={i} style={{ width: 14, height: i % 10 === 9 ? 26 : 18, borderRadius: 4, alignSelf: 'flex-end', background: i < ms ? C.amber : 'rgba(255,255,255,0.14)', boxShadow: i < ms ? `0 0 12px ${C.amber}` : undefined }} />
              ))}
            </div>
          </div>
          {ring > 0 && ring < 1 ? (
            <div style={{ position: 'absolute', left: 90 - 80 * ring, top: 372 - 60 * ring, width: 900 + 160 * ring, height: 330 + 120 * ring, borderRadius: 48 + 50 * ring, border: `${6 * (1 - ring) + 1}px solid ${C.amber}`, opacity: 1 - ring, boxSizing: 'border-box' }} />
          ) : null}

          <Strip t={t} p={cometP} arrive={arrive} arrived={arrived} />
          <CityLabel x={56} on>
            New York
          </CityLabel>
          <CityLabel x={1024} right on={arrived} scale={arrived ? 1 + 0.16 * Math.sin(Math.PI * clamp01(arrive * 1.6)) : 1}>
            London
          </CityLabel>
        </AbsoluteFill>
      ) : null}

      {/* ===== line 20: the trip in reverse, in Sam's flat ===== */}
      {showL20 ? (
        <AbsoluteFill style={{ transform: `scale(${lerp(0.55, 1, setIn)})`, transformOrigin: `${LDN[0]}px ${LDN[1]}px`, opacity: Math.min(1, setIn * 1.6) }}>
          <Specks t={t} x={40} y={340} w={1000} h={940} n={24} seed={12} color="#FFE2A8" />
          <Tag x={56} y={346} size={30}>
            London
          </Tag>

          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
            <defs>
              <linearGradient id="ar-shelf" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stopColor="#4A4034" />
                <stop offset="1" stopColor="#231D17" />
              </linearGradient>
              <linearGradient id="ar-fibre" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0" stopColor={C.amber} stopOpacity="0" />
                <stop offset="0.7" stopColor={C.amber} />
                <stop offset="1" stopColor="#FFFFFF" />
              </linearGradient>
              <radialGradient id="ar-bloom2" cx="0.5" cy="0.5" r="0.5">
                <stop offset="0" stopColor="#FFFFFF" />
                <stop offset="0.3" stopColor="#FFE7B0" stopOpacity="0.9" />
                <stop offset="1" stopColor={C.amber} stopOpacity="0" />
              </radialGradient>
            </defs>
            {/* the fibre coming in from the street */}
            <line x1={40} y1={FIBRE_Y} x2={BOX.x - 8} y2={FIBRE_Y} stroke="#05070B" strokeWidth={12} strokeLinecap="round" />
            <line x1={40} y1={FIBRE_Y} x2={BOX.x - 8} y2={FIBRE_Y} stroke="#6E6650" strokeWidth={6} strokeLinecap="round" />
            {t >= light + 0.2
              ? [0, 1, 2].map((i) => {
                  const x = 40 + (((t - light) * 520 + i * 46) % (BOX.x - 60));
                  return <line key={i} x1={x} y1={FIBRE_Y} x2={x + 18} y2={FIBRE_Y} stroke="#FFE7B0" strokeWidth={5} strokeLinecap="round" opacity={0.9} />;
                })
              : null}
            {streak > 0 && streak < 1 ? (
              <>
                <rect x={40 + (BOX.x - 40) * streak - 190} y={FIBRE_Y - 7} width={190} height={14} rx={7} fill="url(#ar-fibre)" />
                <circle cx={40 + (BOX.x - 40) * streak} cy={FIBRE_Y} r={46} fill="url(#ar-bloom2)" />
              </>
            ) : null}

            {/* cable from the wall box down to the router */}
            <path d={polyD(DROP)} fill="none" stroke="#05070B" strokeWidth={13} strokeLinecap="round" />
            <path d={polyD(DROP)} fill="none" stroke="#3A3F4C" strokeWidth={8} strokeLinecap="round" />
            <path d={polyD(DROP)} fill="none" stroke="rgba(255,255,255,0.18)" strokeWidth={2} strokeLinecap="round" />
            {drop > 0 && drop < 1 ? (
              <>
                <circle cx={along(DROP, drop)[0]} cy={along(DROP, drop)[1]} r={30} fill={C.amber} opacity={0.4} />
                <circle cx={along(DROP, drop)[0]} cy={along(DROP, drop)[1]} r={11} fill="#FFE7B0" />
              </>
            ) : null}
            {t >= light + 0.62
              ? [0, 1, 2].map((i) => {
                  const q = ((t - light) * 1.6 + i / 3) % 1;
                  const [x, y] = along(DROP, q);
                  return <circle key={i} cx={x} cy={y} r={6} fill="#FFE7B0" opacity={0.85 * Math.sin(Math.PI * q)} />;
                })
              : null}

            <WallBox lit={boxLit} t={t} />

            {/* shelf */}
            <rect x={44} y={1118} width={420} height={50} rx={8} fill="#000" opacity={0.5} filter="url(#ar-blur)" />
            <rect x={44} y={1112} width={420} height={22} rx={5} fill="url(#ar-shelf)" stroke="rgba(255,255,255,0.14)" strokeWidth={1.5} />
            <path d="M96,1134 V1200 L150,1134 Z M412,1134 V1200 L358,1134 Z" fill="#1C1814" stroke="rgba(255,255,255,0.1)" strokeWidth={1.5} />

            {arcs}
            <Router x={RT.x} y={RT.y} w={RT.w} t={t} flash={rtFlash} id="ar-rt" />
          </svg>

          {/* Sam's phone */}
          <div style={{ position: 'absolute', inset: 0, transform: `translateX(${shakeX}px) rotate(${shakeR}deg) scale(${1 + 0.035 * Math.sin(Math.PI * clamp01(caught))})`, transformOrigin: `${PH.x + PH.w / 2}px ${PH.y + 480}px` }}>
            <ChatPhone x={PH.x} y={PH.y} w={PH.w} view="sam" keyboard={false} tilt={[0, lerp(-7, 0, ease(ramp(t, their, unlocks))), 0]} incoming={incoming} halo={1 + 1.5 * bz} haloColor={t >= their + 0.25 ? C.amber : C.blue} />
          </div>

          <Tag x={PH.x - 96} y={PH.y - 28} size={30}>
            Sam&apos;s phone
          </Tag>

          {/* vibration lines */}
          {bz > 0.01 ? (
            <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
              {[0, 1, 2].map((i) => {
                const o = bz * (0.5 + 0.5 * Math.sin((t - buzzes) * 30 - i * 1.3)) * (1 - i * 0.22);
                const off = 12 + i * 15;
                const hh = 250 - i * 56;
                const cyv = PH.y + 470;
                return (
                  <g key={i} opacity={o} stroke={C.white} strokeWidth={8} strokeLinecap="round" fill="none">
                    <path d={`M${PH.x - off},${cyv - hh} Q${PH.x - off - 13},${cyv} ${PH.x - off},${cyv + hh}`} />
                    <path d={`M${PH.x + PH.w + off},${cyv - hh} Q${PH.x + PH.w + off + 13},${cyv} ${PH.x + PH.w + off},${cyv + hh}`} />
                  </g>
                );
              })}
            </svg>
          ) : null}

          {/* THE MESSAGE: router -> phone, unlocked, then it is the bubble */}
          {t >= their && turn < 1 ? (
            <Packet x={pkx} y={pky} scale={pks} rotate={lerp(-14, 0, flyP)} open={openP} opacity={Math.min(1, (t - their) / 0.06) * (1 - ramp(turn, 0.35, 1))} tag={1 - turn} glow={1 + openP} />
          ) : null}
          {openP > 0 && turn < 1 ? (
            <div
              style={{
                position: 'absolute',
                left: pkx - 260,
                top: pky - 260,
                width: 520,
                height: 520,
                borderRadius: 260,
                border: `5px solid #FFE7B0`,
                boxSizing: 'border-box',
                transform: `scale(${0.3 + 0.7 * ramp(t, unlocks + 0.1, unlocks + 0.55)})`,
                opacity: (1 - ramp(t, unlocks + 0.1, unlocks + 0.55)) * (t >= unlocks + 0.1 ? 1 : 0),
              }}
            />
          ) : null}
        </AbsoluteFill>
      ) : null}
    </Camera>
  );
};
