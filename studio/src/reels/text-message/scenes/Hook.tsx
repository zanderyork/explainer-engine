import React from 'react';
import { AbsoluteFill } from 'remotion';
import { pop, ramp } from '../../../lib';
import { Camera } from '../../../components/Stage';
import { C, MONO } from '../../../theme';
import type { SceneProps } from '../parts';
import { T } from '../timing';
import { Bubble, ChatPhone, G, MSG, PHONE_W, Specks, clamp01, ease, lerp, phonePoint, rnd } from '../parts/chatPhone';
import { Comet, RouteStop, along, polyD, type Pt } from '../parts/chatRoute';

/**
 * Lines 1-3, no host. "You just sent a text. In under a second, it became radio waves, then light,
 * and crossed an ocean. Here's the whole trip."
 * Phone and send -> the bubble lifts off, turns amber -> rings -> a streak of light -> the sea floor -> the route.
 */

// The phone, as it sits in the hook and again in the closing scene.
export const HOOK_PHONE = { x: 225, y: 336, w: 630 };
/** The phone's tilt while it rests after sending (the closing scene starts from this). */
export const hookTilt = (settle: number): [number, number, number] => [lerp(9, 4, settle), lerp(-17, -8, settle), lerp(-3, -1.5, settle)];

const CX = 540;
const CY = 830;

// ---------- ocean geometry ----------
const SURF = 520;
const FLOOR = 1392;
const LAND = 448;
const bedY = (x: number) => {
  const L0 = 118;
  const R0 = 1080 - 118;
  if (x <= L0 || x >= R0) return LAND;
  // steep off the coast, flattening into the deep floor
  const f = (q: number) => (FLOOR - LAND) * (1 - Math.pow(1 - clamp01(q / 250), 3));
  const depth = Math.min(f(x - L0), f(R0 - x));
  return LAND + depth + (9 * Math.sin(x / 47) + 5 * Math.sin(x / 19 + 1.3)) * clamp01(depth / 300);
};
const BED: Pt[] = Array.from({ length: 181 }, (_, i) => [i * 6, bedY(i * 6)] as Pt);
const CABLE: Pt[] = Array.from({ length: 180 }, (_, i) => {
  const x = 92 + (i * (988 - 92)) / 179;
  return [x, bedY(x) - 5] as Pt;
});

// ---------- route geometry ----------
const STOP_X = [130, 335, 540, 745, 950];
const routeY = (x: number) => 880 + 130 * Math.pow((x - 540) / 410, 2);
const ROUTE: Pt[] = Array.from({ length: 61 }, (_, i) => {
  const x = 130 + (i * 820) / 60;
  return [x, routeY(x)] as Pt;
});
const FLIGHT: Pt[] = Array.from({ length: 41 }, (_, i) => {
  const u = i / 40;
  const v = 1 - u;
  return [v * v * 988 + 2 * v * u * 600 + u * u * 130, v * v * (LAND - 5) + 2 * v * u * 560 + u * u * routeY(130)] as Pt;
});

const Building: React.FC<{ x: number; w: number; h: number; seed: number }> = ({ x, w, h, seed }) => (
  <g>
    <rect x={x} y={LAND - h} width={w} height={h + 2} fill="#141B27" stroke="rgba(150,190,255,0.22)" strokeWidth={1.2} />
    {Array.from({ length: Math.floor(h / 13) }, (_, r) =>
      Array.from({ length: Math.floor(w / 9) }, (_, c) =>
        rnd(seed * 31 + r * 7 + c) > 0.45 ? <rect key={`${r}-${c}`} x={x + 3.5 + c * 9} y={LAND - h + 5 + r * 13} width={3.4} height={5} fill="#CFE2FF" opacity={0.35 + 0.5 * rnd(seed + r + c * 3)} /> : null,
      ),
    )}
  </g>
);

const Ocean: React.FC<{ t: number; comet: number; dim: number; arrive: number }> = ({ t, comet, dim, arrive }) => {
  const wave = (x: number) => SURF + 6 * Math.sin(x / 38 + t * 2.4) + 3 * Math.sin(x / 17 - t * 3.3);
  const surf: Pt[] = Array.from({ length: 91 }, (_, i) => [i * 12, wave(i * 12)] as Pt);
  const boatX = 640;
  const boatY = wave(boatX);
  const boatTilt = (wave(boatX + 20) - wave(boatX - 20)) * 0.6;
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        opacity: lerp(1, 0.22, dim),
        filter: dim > 0.02 ? `blur(${5 * dim}px)` : undefined,
        WebkitMaskImage: 'linear-gradient(to bottom, #000 0px, #000 1440px, transparent 1530px)',
        maskImage: 'linear-gradient(to bottom, #000 0px, #000 1440px, transparent 1530px)',
      }}
    >
      <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
        <defs>
          <linearGradient id="hk-water" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#2270BD" />
            <stop offset="0.1" stopColor="#15518F" />
            <stop offset="0.45" stopColor="#0A2D5A" />
            <stop offset="1" stopColor="#030B1A" />
          </linearGradient>
          <linearGradient id="hk-bed" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#3C4758" />
            <stop offset="0.35" stopColor="#1C2431" />
            <stop offset="1" stopColor="#090C12" />
          </linearGradient>
          <linearGradient id="hk-shaft" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#BFE0FF" stopOpacity="0.2" />
            <stop offset="1" stopColor="#BFE0FF" stopOpacity="0" />
          </linearGradient>
          <radialGradient id="hk-bloom" cx="0.5" cy="0.5" r="0.5">
            <stop offset="0" stopColor="#FFFFFF" />
            <stop offset="0.3" stopColor={C.amber} stopOpacity="0.8" />
            <stop offset="1" stopColor={C.amber} stopOpacity="0" />
          </radialGradient>
          <filter id="hk-soft" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="14" />
          </filter>
        </defs>

        {/* water */}
        <path d={`${polyD(surf)} L1080,1600 L0,1600 Z`} fill="url(#hk-water)" />
        {/* light shafts */}
        <g filter="url(#hk-soft)">
          {[250, 420, 560, 705, 850].map((x, i) => {
            const sway = 26 * Math.sin(t * 0.9 + i * 1.7);
            const w = 46 + 30 * rnd(i + 11);
            return <polygon key={i} points={`${x},${SURF} ${x + w},${SURF} ${x + w - 150 + sway},${SURF + 620} ${x - 230 + sway},${SURF + 620}`} fill="url(#hk-shaft)" />;
          })}
        </g>
        {/* drifting specks */}
        {Array.from({ length: 46 }, (_, i) => {
          const span = FLOOR - SURF - 60;
          const x = 150 + rnd(i * 3 + 1) * 780 + 10 * Math.sin(t * 1.2 + i);
          const y = SURF + 40 + ((rnd(i * 3 + 2) * span + span * 20 - t * (14 + 30 * rnd(i * 3 + 3))) % span);
          return <circle key={i} cx={x} cy={y} r={1.4 + 3 * rnd(i + 40)} fill="#BFE0FF" opacity={0.1 + 0.3 * rnd(i + 70)} />;
        })}
        {/* far ridges, for depth */}
        <path d="M180,1392 C300,1250 360,1300 450,1360 C520,1290 600,1270 680,1350 C760,1300 830,1280 900,1392 Z" fill="#06162E" opacity={0.85} />

        {/* boat */}
        <g transform={`translate(${boatX} ${boatY - 3}) rotate(${boatTilt})`}>
          <path d="M-46,-2 H46 L34,16 H-34 Z" fill="#0B121C" stroke="rgba(170,205,255,0.5)" strokeWidth={1.6} />
          <rect x={-14} y={-20} width={30} height={18} fill="#0E1622" stroke="rgba(170,205,255,0.45)" strokeWidth={1.4} />
          <rect x={-8} y={-15} width={6} height={6} fill="#CFE2FF" opacity={0.8} />
          <rect x={3} y={-15} width={6} height={6} fill="#CFE2FF" opacity={0.8} />
          <line x1={-26} y1={-2} x2={-26} y2={-34} stroke="rgba(170,205,255,0.5)" strokeWidth={2} />
        </g>

        {/* surface line */}
        <path d={polyD(surf)} fill="none" stroke="#8CC4FF" strokeWidth={12} opacity={0.22} />
        <path d={polyD(surf)} fill="none" stroke="#CFE6FF" strokeWidth={3} />

        {/* coasts and sea floor */}
        <Building x={8} w={22} h={62} seed={1} />
        <Building x={32} w={26} h={104} seed={2} />
        <Building x={60} w={20} h={78} seed={3} />
        <Building x={990} w={20} h={70} seed={4} />
        <Building x={1012} w={28} h={96} seed={5} />
        <Building x={1042} w={24} h={58} seed={6} />
        <path d={`${polyD(BED)} L1080,1600 L0,1600 Z`} fill="url(#hk-bed)" />
        {[46, 104, 176].map((dy, i) => (
          <path key={dy} d={polyD(BED)} transform={`translate(0 ${dy})`} fill="none" stroke="rgba(170,205,255,0.07)" strokeWidth={2 + i} />
        ))}
        <path d={polyD(BED)} fill="none" stroke="rgba(170,205,255,0.45)" strokeWidth={2.5} />
        {/* landing huts */}
        <rect x={80} y={LAND - 22} width={26} height={22} rx={3} fill="#232C3A" stroke="rgba(170,205,255,0.5)" strokeWidth={1.5} />
        <rect x={974} y={LAND - 22} width={26} height={22} rx={3} fill="#232C3A" stroke="rgba(170,205,255,0.5)" strokeWidth={1.5} />

        {/* the cable */}
        <path d={polyD(CABLE)} fill="none" stroke="#020305" strokeWidth={9} strokeLinecap="round" />
        <path d={polyD(CABLE)} fill="none" stroke="#8A7A55" strokeWidth={4} strokeLinecap="round" />
        <path d={polyD(CABLE)} fill="none" stroke="rgba(255,236,190,0.75)" strokeWidth={1.5} strokeLinecap="round" />

        {/* boosters on the deep floor */}
        {[430, 540, 650].map((x) => (
          <g key={x} transform={`translate(${x} ${bedY(x) - 6})`}>
            <rect x={-17} y={-8} width={34} height={16} rx={8} fill="#2A313D" stroke="rgba(255,236,190,0.7)" strokeWidth={1.5} />
            <circle cx={0} cy={0} r={3} fill={comet * 896 + 92 > x ? '#FFE7B0' : '#5A6474'} />
          </g>
        ))}

        {comet > 0 && comet < 1 ? <Comet pts={CABLE} p={comet} len={0.26} size={1.5} id="hk-c1" /> : null}
        {arrive > 0 && arrive < 1 ? (
          <>
            <circle cx={988} cy={LAND - 8} r={60 + 200 * arrive} fill="url(#hk-bloom)" opacity={1 - arrive} />
            <circle cx={988} cy={LAND - 8} r={30 + 150 * arrive} fill="none" stroke={C.amber} strokeWidth={5 * (1 - arrive)} opacity={1 - arrive} />
          </>
        ) : null}
      </svg>
    </div>
  );
};

export const Hook: React.FC<SceneProps> = ({ t, to }) => {
  const sent = T.inLine(1, 'sent');
  const text = T.inLine(1, 'text');
  const under = T.inLine(2, 'under');
  const second = T.inLine(2, 'second');
  const it = T.inLine(2, 'it');
  const became = T.inLine(2, 'became');
  const radio = T.inLine(2, 'radio');
  const light = T.inLine(2, 'light');
  const ocean = T.inLine(2, 'ocean');
  const L2 = T.line(2);
  const L3 = T.line(3);
  const whole = T.inLine(3, 'whole');

  // ----- phone -----
  const { x: PX, y: PY, w: PW } = HOOK_PHONE;
  const kk = PW / PHONE_W;
  const settle = ease(ramp(t, 0, 2.4));
  const flat = ease(ramp(t, it - 0.55, it));
  const fall = ease(ramp(t, it + 0.04, radio));
  const rest = hookTilt(settle);
  const tilt: [number, number, number] = [lerp(rest[0], 0, flat) + 34 * fall, lerp(rest[1], 0, flat), lerp(rest[2], 0, flat)];
  const send = pop(t, sent);
  const phoneOn = t < light;
  const phoneOpacity = lerp(1, 0.3, fall) * (1 - ramp(t, radio + 0.3, light - 0.1));
  // the push toward the sent bubble: in from "In", released again by "became" so everything after is untouched
  const pushIn = 1 + 0.18 * ease(ramp(t, L2, it)) * (1 - ease(ramp(t, it, became)));
  // the "< 1 s" timer: pops on "under", its ring sweeps once and lands on "second"
  const chip = pop(t, under) * (1 - ramp(t, it, became));
  const sweep = ramp(t, under, second);
  const landed = pop(t, second);
  const tap = ramp(t, -0.12, sent + 0.06);

  // ----- the bubble leaves the phone -----
  const [bx, by] = phonePoint(PX, PY, PW, G.outX, G.outY);
  const bw = G.outW * kk;
  const bh = G.bubH * kk;
  const lift = ease(ramp(t, it, radio - 0.06));
  const burst = ramp(t, radio, radio + 0.12);
  const fcx = lerp(bx + bw / 2, CX, lift);
  const fcy = lerp(by + bh / 2, CY, lift) - 70 * Math.sin(Math.PI * lift);
  const fsc = lerp(1, 1.4, lift) * (1 + 0.6 * burst);

  // ----- rings -----
  const collapse = ease(ramp(t, light - 0.16, light + 0.04));
  const rings: React.ReactNode[] = [];
  if (t >= radio && t < light + 0.06) {
    for (let j = 0; j < 20; j++) {
      const born = radio + j * 0.125;
      if (born > light - 0.2) break;
      const age = t - born;
      if (age <= 0) continue;
      const r0 = 46 + 660 * age;
      const o = Math.pow(clamp01(1 - r0 / 720), 1.25) * Math.min(1, age / 0.06);
      if (o <= 0.004) continue;
      const r = r0 * (1 - collapse);
      const o2 = lerp(o, Math.min(1, o * 2.5), collapse);
      rings.push(
        <g key={j}>
          <circle cx={CX} cy={CY} r={r} fill="none" stroke={C.amber} strokeWidth={38} opacity={o2 * 0.16} />
          <circle cx={CX} cy={CY} r={r} fill="none" stroke={collapse > 0.3 ? '#FFE7B0' : C.amber} strokeWidth={lerp(11, 5, r0 / 720)} opacity={o2} />
          <circle cx={CX} cy={CY} r={r} fill="none" stroke="#FFF1CC" strokeWidth={2} opacity={o2 * 0.8} />
        </g>,
      );
    }
  }
  const core = t >= radio && t < light + 0.06 ? 1 : 0;
  const corePulse = 1 + 0.16 * Math.sin(((t - radio) / 0.125) * Math.PI * 2);

  // ----- streak -----
  const grow = ease(ramp(t, light, light + 0.18));
  const exit = Math.pow(ramp(t, ocean - 0.22, ocean - 0.02), 2);
  const sy = CY + 5 * Math.sin(t * 11);
  const headX = lerp(CX, 850, grow) + 520 * exit;
  const tailX = lerp(CX, -120, grow) + 1500 * exit;
  const streakOn = t >= light - 0.02 && t < ocean;
  const flash = 1 - ramp(t, light, light + 0.45);

  // ----- ocean -----
  const oceanIn = ramp(t, ocean - 0.2, ocean + 0.04);
  const oceanX = 760 * Math.pow(1 - oceanIn, 3);
  const comet = ramp(t, ocean, ocean + 0.84);
  const cometP = lerp(comet, ease(comet), 0.5);
  const arrive = ramp(t, ocean + 0.82, ocean + 1.3);
  const dim = ease(ramp(t, L3, L3 + 0.3));

  // ----- route -----
  const fly = ease(ramp(t, L3 - 0.04, whole - 0.03));
  const draw = ramp(t, whole, whole + 0.74);
  const drawn = Math.round(draw * 60);
  const done = ramp(t, whole + 0.74, whole + 1.2);

  return (
    <AbsoluteFill>
      {/* ===== the phone ===== */}
      {phoneOn ? (
        <Camera t={t} from={0} to={radio} s0={1} s1={1.07} origin={[CX, CY]}>
          <div style={{ position: 'absolute', inset: 0, transform: `scale(${pushIn})`, transformOrigin: '780px 300px' }}>
          <Specks t={t} x={20} y={330} w={1040} h={1180} n={34} seed={3} opacity={1 - fall} />
          <div style={{ position: 'absolute', inset: 0, transform: `translateY(${Math.sin(t * 1.5) * 5 * (1 - flat) + 110 * fall}px)` }}>
            <ChatPhone
              x={PX}
              y={PY}
              w={PW}
              tilt={tilt}
              scale={lerp(1, 0.8, fall)}
              opacity={phoneOpacity}
              blur={9 * fall}
              send={send}
              trail={t < sent + 0.5 ? [pop(t - 0.034, sent), pop(t - 0.068, sent), pop(t - 0.1, sent)] : []}
              bubble={t < it ? 1 : 0}
              bubbleGlow={lerp(1 - 0.65 * ramp(t, sent + 0.1, sent + 0.5), 1, ramp(t, second, it))}
              delivered={pop(t, text)}
              press={1 - ramp(t, sent - 0.04, sent + 0.16)}
              halo={1 - fall}
            >
              {[text + 0.06, text + 0.44, L2 + 0.04].map((d) => {
                const q = ramp(t, d, d + 0.75);
                return q > 0 && q < 1 ? (
                  <div
                    key={d}
                    style={{
                      position: 'absolute',
                      left: G.outX - 60 * q,
                      top: G.outY - 60 * q,
                      width: G.outW + 120 * q,
                      height: G.bubH + 120 * q,
                      borderRadius: 24 + 60 * q,
                      border: `${3.5 * (1 - q) + 0.5}px solid #8DB8FF`,
                      boxShadow: `0 0 ${18 * (1 - q)}px rgba(76,141,255,0.8), inset 0 0 ${14 * (1 - q)}px rgba(76,141,255,0.5)`,
                      boxSizing: 'border-box',
                      opacity: 0.95 * (1 - q),
                    }}
                  />
                ) : null;
              })}
              {tap < 1 ? (
                <div
                  style={{
                    position: 'absolute',
                    left: 344 - 60,
                    top: G.inputYKeys + 19.5 - 60,
                    width: 120,
                    height: 120,
                    borderRadius: 60,
                    border: '3px solid rgba(255,255,255,0.9)',
                    background: 'rgba(255,255,255,0.12)',
                    boxSizing: 'border-box',
                    transform: `scale(${0.22 + 0.5 * tap})`,
                    opacity: 1 - tap,
                  }}
                />
              ) : null}
            </ChatPhone>
          </div>

          {/* the bubble, off the glass */}
          {t >= it && burst < 1 ? (
            <>
              <div
                style={{
                  position: 'absolute',
                  left: fcx - 260,
                  top: fcy - 150,
                  width: 520,
                  height: 300,
                  borderRadius: 150,
                  background: `radial-gradient(ellipse at center, ${C.amber} 0%, rgba(245,180,55,0) 65%)`,
                  opacity: 0.55 * ramp(t, it + 0.15, radio - 0.1) * (1 - burst),
                  transform: `scale(${fsc})`,
                }}
              />
              <Bubble
                x={fcx - bw / 2}
                y={fcy - bh / 2}
                w={bw}
                h={bh}
                side="out"
                fontSize={G.font * kk}
                amber={ramp(t, it + 0.12, radio - 0.14)}
                glow={1}
                scale={fsc}
                rotate={-4 * Math.sin(Math.PI * lift)}
                opacity={1 - burst}
              >
                {MSG}
              </Bubble>
            </>
          ) : null}
          </div>
        </Camera>
      ) : null}

      {/* ===== "< 1 s" ===== */}
      {chip > 0.001 ? (
        <div
          style={{
            position: 'absolute',
            left: 632,
            top: 548,
            width: 364,
            height: 124,
            boxSizing: 'border-box',
            borderRadius: 34,
            background: 'linear-gradient(170deg,#3A2B10 0%,#1D1609 45%,#121008 100%)',
            border: `4px solid ${C.amber}`,
            boxShadow: `0 0 ${46 + 40 * Math.sin(Math.PI * clamp01(landed))}px rgba(245,180,55,0.7), 0 22px 46px rgba(0,0,0,0.7), inset 0 2px 0 rgba(255,255,255,0.18)`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 16,
            transform: `translateY(${4 * Math.sin(t * 2.6)}px) rotate(3deg) scale(${Math.min(chip, 1.06) * (1 + 0.1 * Math.sin(Math.PI * clamp01(landed)))})`,
            transformOrigin: '25% 60%',
            opacity: Math.min(1, chip * 2),
          }}
        >
          <svg width={88} height={96} viewBox="0 0 88 96" style={{ overflow: 'visible' }}>
            <rect x={36} y={0} width={16} height={11} rx={3} fill={C.amber} />
            <rect x={68} y={14} width={13} height={8} rx={3} fill={C.amber} transform="rotate(42 74 18)" />
            <circle cx={44} cy={54} r={35} fill="#0B0B0E" stroke="rgba(245,180,55,0.28)" strokeWidth={8} />
            <circle
              cx={44}
              cy={54}
              r={35}
              fill="none"
              stroke={sweep >= 1 ? '#FFE7B0' : C.amber}
              strokeWidth={8}
              strokeLinecap="round"
              strokeDasharray={`${2 * Math.PI * 35 * sweep} ${2 * Math.PI * 35}`}
              transform="rotate(-90 44 54)"
              style={{ filter: `drop-shadow(0 0 6px ${C.amber})` }}
            />
            <line x1={44} y1={54} x2={44 + 23 * Math.sin(2 * Math.PI * sweep)} y2={54 - 23 * Math.cos(2 * Math.PI * sweep)} stroke="#FFF1CC" strokeWidth={6} strokeLinecap="round" />
            <circle cx={44} cy={54} r={5} fill="#FFF1CC" />
          </svg>
          <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: 68, lineHeight: 1, color: C.amber, whiteSpace: 'nowrap', letterSpacing: '-0.08em', textShadow: '0 0 22px rgba(245,180,55,0.65)' }}>&lt; 1 s</span>
        </div>
      ) : null}

      {/* ===== radio rings ===== */}
      {core ? (
        <Camera t={t} from={radio} to={light} s0={1} s1={1.1} origin={[CX, CY]}>
          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
            <defs>
              <radialGradient id="hk-core" cx="0.5" cy="0.5" r="0.5">
                <stop offset="0" stopColor="#FFFFFF" />
                <stop offset="0.25" stopColor="#FFE7B0" />
                <stop offset="0.55" stopColor={C.amber} stopOpacity="0.85" />
                <stop offset="1" stopColor={C.amber} stopOpacity="0" />
              </radialGradient>
            </defs>
            <circle cx={CX} cy={CY} r={420} fill="url(#hk-core)" opacity={0.5 * (1 - ramp(t, radio, radio + 0.35))} />
            {rings}
            <circle cx={CX} cy={CY} r={lerp(84, 130, collapse) * corePulse} fill="url(#hk-core)" />
            <circle cx={CX} cy={CY} r={22} fill="#fff" />
          </svg>
        </Camera>
      ) : null}

      {/* ===== the streak of light ===== */}
      {streakOn ? (
        <>
          {/* speed lines */}
          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, opacity: grow * (1 - exit) }}>
            {Array.from({ length: 44 }, (_, i) => {
              const speed = 1500 + 2600 * rnd(i + 5);
              const len = 70 + 260 * rnd(i + 9);
              const x = 1400 - (((t - light) * speed + rnd(i) * 1700) % 1700);
              const y = 360 + rnd(i + 2) * 1100;
              const near = 1 - Math.min(1, Math.abs(y - CY) / 600);
              return <line key={i} x1={x} y1={y} x2={x + len * (1 + near)} y2={y} stroke={i % 3 === 0 ? C.amber : '#FFF1CC'} strokeWidth={2 + 4 * near * near} strokeLinecap="round" opacity={0.12 + 0.4 * near} />;
            })}
          </svg>
          {/* glow */}
          <div
            style={{
              position: 'absolute',
              left: tailX,
              top: sy - 80,
              width: Math.max(10, headX - tailX + 60),
              height: 160,
              borderRadius: 80,
              background: `linear-gradient(90deg, rgba(245,180,55,0) 0%, rgba(245,180,55,0.35) 40%, rgba(255,214,130,0.85) 100%)`,
              filter: 'blur(34px)',
            }}
          />
          {/* core beam */}
          <div
            style={{
              position: 'absolute',
              left: tailX,
              top: sy - 13,
              width: Math.max(10, headX - tailX),
              height: 26,
              borderRadius: 13,
              background: `linear-gradient(90deg, rgba(245,180,55,0) 0%, ${C.amber} 35%, #FFE9B8 75%, #FFFFFF 100%)`,
              boxShadow: `0 0 46px ${C.amber}`,
            }}
          />
          <div
            style={{
              position: 'absolute',
              left: tailX + (headX - tailX) * 0.35,
              top: sy - 5,
              width: Math.max(10, (headX - tailX) * 0.65),
              height: 10,
              borderRadius: 5,
              background: 'linear-gradient(90deg, rgba(255,255,255,0) 0%, #FFFFFF 100%)',
            }}
          />
          {/* lens flare at the head */}
          <div style={{ position: 'absolute', left: headX - 240, top: sy - 240, width: 480, height: 480, borderRadius: 240, background: `radial-gradient(circle, #FFFFFF 0%, #FFFFFF 9%, #FFF1CC 17%, rgba(245,180,55,0.7) 32%, rgba(245,180,55,0) 68%)` }} />
          <div style={{ position: 'absolute', left: headX - 640, top: sy - 4, width: 1280, height: 8, borderRadius: 4, background: 'linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,241,204,0.95) 50%, rgba(255,255,255,0) 100%)', filter: 'blur(1.5px)' }} />
          <div style={{ position: 'absolute', left: headX - 3, top: sy - 230, width: 6, height: 460, borderRadius: 3, background: 'linear-gradient(180deg, rgba(255,255,255,0) 0%, rgba(255,241,204,0.9) 50%, rgba(255,255,255,0) 100%)', filter: 'blur(1.5px)' }} />
          {[
            [-250, 46, 0.2],
            [-420, 26, 0.26],
            [-560, 70, 0.1],
          ].map(([dx, r, o], i) => (
            <div key={i} style={{ position: 'absolute', left: headX + dx - r, top: sy - r, width: r * 2, height: r * 2, borderRadius: r, border: `2px solid rgba(255,214,130,${o + 0.15})`, background: `rgba(255,200,100,${o})`, opacity: grow }} />
          ))}
          {/* the flash as the rings collapse */}
          <div style={{ position: 'absolute', left: CX - 800, top: CY - 800, width: 1600, height: 1600, borderRadius: 800, background: 'radial-gradient(circle, rgba(255,255,255,1) 0%, rgba(255,236,190,0.75) 12%, rgba(250,196,90,0.3) 30%, rgba(245,180,55,0.08) 48%, rgba(245,180,55,0) 62%)', opacity: flash }} />
        </>
      ) : null}

      {/* ===== the ocean ===== */}
      {t >= ocean - 0.2 ? (
        <Camera t={t} from={ocean - 0.2} to={L3} s0={1} s1={1.04} origin={[CX, 960]}>
          <div style={{ position: 'absolute', inset: 0, transform: `translateX(${oceanX}px)`, opacity: Math.min(1, oceanIn * 3), filter: oceanIn < 1 ? `blur(${12 * (1 - oceanIn)}px)` : undefined }}>
            <Ocean t={t} comet={cometP} dim={dim} arrive={arrive} />
          </div>
        </Camera>
      ) : null}

      {/* ===== the whole trip ===== */}
      {t >= L3 - 0.04 ? (
        <Camera t={t} from={L3} to={to} s0={1} s1={1.035} origin={[CX, 930]}>
          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
            <path d={polyD(ROUTE)} fill="none" stroke="rgba(255,255,255,0.2)" strokeWidth={5} strokeDasharray="4 16" strokeLinecap="round" opacity={ramp(t, L3 + 0.1, L3 + 0.35)} />
            {drawn > 0 ? (
              <>
                <path d={polyD(ROUTE.slice(0, drawn + 1))} fill="none" stroke={C.amber} strokeWidth={22} strokeLinecap="round" opacity={0.22} />
                <path d={polyD(ROUTE.slice(0, drawn + 1))} fill="none" stroke={C.amber} strokeWidth={7} strokeLinecap="round" />
                <path d={polyD(ROUTE.slice(0, drawn + 1))} fill="none" stroke="#FFF1CC" strokeWidth={2.5} strokeLinecap="round" />
              </>
            ) : null}
          </svg>
          {STOP_X.map((x, i) => (
            <RouteStop key={i} i={i} x={x} y={routeY(x)} r={80} enter={pop(t, L3 + 0.05 + 0.06 * i)} lit={pop(t, whole + 0.74 * (i / 4) - 0.02)} labelSize={32} />
          ))}
          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
            {fly < 1 ? <Comet pts={FLIGHT} p={fly} len={0.3} size={1.1} id="hk-c2" /> : null}
            {fly >= 1 ? <Comet pts={ROUTE} p={draw} len={0.16} size={1} opacity={1 - ramp(t, whole + 0.74, whole + 0.95)} id="hk-c3" /> : null}
            {done > 0 && done < 1 ? <circle cx={950} cy={routeY(950)} r={80 + 110 * done} fill="none" stroke={C.amber} strokeWidth={8 * (1 - done)} opacity={1 - done} /> : null}
          </svg>
          {(() => {
            const [hx, hy] = along(ROUTE, draw);
            return fly >= 1 ? <div style={{ position: 'absolute', left: hx - 120, top: hy - 120, width: 240, height: 240, borderRadius: 120, background: `radial-gradient(circle, rgba(245,180,55,0.45) 0%, rgba(245,180,55,0) 65%)`, opacity: 1 - 0.6 * done }} /> : null;
          })()}
        </Camera>
      ) : null}
    </AbsoluteFill>
  );
};
