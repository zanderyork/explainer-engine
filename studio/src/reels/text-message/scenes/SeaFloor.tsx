import React from 'react';
import { pop, ramp } from '../../../lib';
import { Camera, Counter } from '../../../components/Stage';
import { C, MONO, SANS } from '../../../theme';
import { T } from '../timing';
import type { SceneProps } from '../parts';
import { DeepSea } from '../parts/seaBackdrop';
import { MAP_H, MAP_W, SeaMap } from '../parts/seaMap';
import { Dust, PopTag, clamp01, rnd } from '../parts/seaUtil';

/**
 * Lines 16-18. The world's cable map, cables against satellites, then one booster on the sea floor.
 * "There's almost a million miles of these cables on the sea floor. Satellites? They carry less than
 *  one percent. Every sixty miles or so, a booster makes the light bright again."
 */

const MAP_X = 40;
const MAP_Y = 428;

// ---------------------------------------------------------------- lines 16-17: the map

const Satellite: React.FC<{ t: number; p: number }> = ({ t, p }) => {
  const bob = Math.sin(t * 1.6) * 5;
  const x = 812 + Math.sin(t * 0.7) * 8;
  const y = 402 + bob;
  const target = { x: 690, y: 640 };
  return (
    <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
      <defs>
        <linearGradient id="st-panel" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#3D67C2" />
          <stop offset="55%" stopColor="#1E3A82" />
          <stop offset="100%" stopColor="#14275C" />
        </linearGradient>
        <linearGradient id="st-body" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#F4F6FA" />
          <stop offset="55%" stopColor="#A9B2C2" />
          <stop offset="100%" stopColor="#5D6676" />
        </linearGradient>
        <filter id="st-b6" x="-100%" y="-100%" width="300%" height="300%">
          <feGaussianBlur stdDeviation="6" />
        </filter>
      </defs>
      {/* thin dotted beam down to the map */}
      <g opacity={Math.min(1, p * 1.5)}>
        <line x1={x - 6} y1={y + 44} x2={target.x} y2={target.y} stroke={C.blue} strokeWidth={3.5} strokeLinecap="round" strokeDasharray="2 12" strokeDashoffset={-t * 46} />
        {[0, 1].map((i) => {
          const q = (t * 0.9 + i * 0.5) % 1;
          return <ellipse key={i} cx={target.x} cy={target.y} rx={10 + q * 44} ry={(10 + q * 44) * 0.45} fill="none" stroke={C.blue} strokeWidth={2.5} opacity={(1 - q) * 0.9} />;
        })}
        <circle cx={target.x} cy={target.y} r={5} fill="#CFE0FF" />
      </g>
      <g transform={`translate(${x} ${y}) rotate(${-14 + Math.sin(t * 0.9) * 2}) scale(${p})`}>
        <ellipse cx={0} cy={6} rx={120} ry={34} fill={C.blue} opacity={0.3} filter="url(#st-b6)" />
        {[-1, 1].map((sd) => (
          <g key={sd} transform={`scale(${sd} 1)`}>
            <rect x={26} y={-5} width={18} height={10} fill="#8C95A6" />
            <rect x={42} y={-27} width={92} height={54} rx={4} fill="url(#st-panel)" stroke="#C9D6F2" strokeWidth={2} />
            {[1, 2, 3].map((k) => (
              <line key={k} x1={42 + k * 23} y1={-27} x2={42 + k * 23} y2={27} stroke="#9DB7F0" strokeOpacity={0.55} strokeWidth={1.5} />
            ))}
            <line x1={42} y1={0} x2={134} y2={0} stroke="#9DB7F0" strokeOpacity={0.55} strokeWidth={1.5} />
            <rect x={46} y={-23} width={40} height={6} fill="#fff" opacity={0.25} />
          </g>
        ))}
        <rect x={-28} y={-34} width={56} height={68} rx={8} fill="url(#st-body)" stroke="#2B3140" strokeWidth={2} />
        <rect x={-20} y={-24} width={40} height={18} rx={3} fill="#E9B94A" opacity={0.9} />
        <rect x={-20} y={2} width={40} height={6} rx={2} fill="#2B3140" opacity={0.5} />
        <line x1={0} y1={-34} x2={0} y2={-56} stroke="#C8D0DC" strokeWidth={3} strokeLinecap="round" />
        <circle cx={0} cy={-58} r={5} fill={C.blue} />
        {/* dish, pointing down at the map */}
        <line x1={0} y1={34} x2={-4} y2={46} stroke="#8C95A6" strokeWidth={5} />
        <path d="M-32 44 Q-5 74 26 46 Z" fill="url(#st-body)" stroke="#2B3140" strokeWidth={2} />
        <line x1={-3} y1={50} x2={-6} y2={68} stroke="#2B3140" strokeWidth={2.5} />
        <circle cx={-6} cy={70} r={4} fill="#2B3140" />
      </g>
    </svg>
  );
};

const MapPart: React.FC<{ t: number; from: number }> = ({ t, from }) => {
  const tAlmost = T.inLine(16, 'almost');
  const tMillion = T.inLine(16, 'million');
  const tMiles = T.inLine(16, 'miles');
  const tSat = T.inLine(17, 'Satellites');
  const tLess = T.inLine(17, 'less');
  const tOne = T.inLine(17, 'one');

  // the first route (the message's own) is already lit; the rest draw from "million"
  const drawn = (i: number) => (i === 0 ? 1 : clamp01((t - (tMillion + (i - 1) * 0.07)) / 0.85));
  const mapIn = ramp(t, from, from + 0.15);
  const swap = ramp(t, tLess - 0.12, tLess);
  const cables = ramp(t, tLess, tLess + 0.45);
  const cablesE = 1 - Math.pow(1 - cables, 3);
  const sats = pop(t, tLess + 0.25);
  const readout = pop(t, tOne);
  const BAR_X = 78;
  const BAR_W = 924;
  const SLIVER = 4; // 0.37 % of the bar would be 3.4 px

  return (
    <>
      <Dust t={t} n={18} color="160,190,255" />
      {/* the map */}
      <div
        style={{
          position: 'absolute',
          left: MAP_X,
          top: MAP_Y,
          width: MAP_W,
          height: MAP_H,
          borderRadius: 28,
          overflow: 'hidden',
          border: '1.5px solid rgba(140,175,255,0.35)',
          boxShadow: '0 34px 80px rgba(0,0,0,0.7), 0 0 70px rgba(60,110,230,0.22)',
          transform: `perspective(1900px) rotateX(9deg) scale(${0.97 + 0.03 * mapIn})`,
        }}
      >
        <SeaMap t={t} drawn={drawn} />
        <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(2,6,18,0.55) 100%)' }} />
        <div style={{ position: 'absolute', left: 0, top: 0, right: 0, height: 2, background: 'rgba(200,220,255,0.35)' }} />
      </div>

      {t >= tSat ? <Satellite t={t} p={pop(t, tSat)} /> : null}

      {/* the count */}
      {swap < 1 ? (
        <div style={{ position: 'absolute', left: 40, top: 950, width: 1000, textAlign: 'center', opacity: 1 - swap, transform: `scale(${1 - 0.08 * swap})` }}>
          <div style={{ lineHeight: 1.05, textShadow: `0 0 60px ${C.amber}55` }}>
            <Counter t={t} start={tAlmost} from={0} to={930000} dur={tMiles + 0.2 - tAlmost} size={168} />
          </div>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 44, letterSpacing: '0.14em', color: C.amber, marginTop: 4 }}>MILES OF CABLE</div>
          <div style={{ fontFamily: MONO, fontSize: 32, color: C.dim, marginTop: 8, opacity: ramp(t, tMiles + 0.3, tMiles + 0.5) }}>1.5 million km</div>
        </div>
      ) : null}

      {/* cables against satellites */}
      {swap > 0 ? (
        <div style={{ position: 'absolute', left: 0, top: 0, opacity: swap }}>
          <div style={{ position: 'absolute', left: BAR_X, top: 962, fontFamily: SANS, fontWeight: 700, fontSize: 38, letterSpacing: '0.12em', color: C.amber }}>CABLES</div>
          <div style={{ position: 'absolute', left: BAR_X, top: 1020, width: BAR_W, height: 62, borderRadius: 14, background: 'rgba(255,255,255,0.06)', border: '1.5px solid rgba(255,255,255,0.12)', boxSizing: 'border-box' }} />
          <div
            style={{
              position: 'absolute',
              left: BAR_X,
              top: 1020,
              width: Math.max(SLIVER, (BAR_W - SLIVER) * cablesE),
              height: 62,
              borderRadius: 14,
              background: `linear-gradient(180deg, #FFE08F 0%, ${C.amber} 45%, #D48A10 100%)`,
              boxShadow: `0 0 46px ${C.amber}AA, inset 0 2px 0 rgba(255,255,255,0.6)`,
              overflow: 'hidden',
            }}
          >
            <div
              style={{
                position: 'absolute',
                top: 0,
                bottom: 0,
                width: 160,
                left: ((t * 520) % (BAR_W + 320)) - 160,
                background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.55), transparent)',
                transform: 'skewX(-20deg)',
              }}
            />
          </div>

          <div style={{ position: 'absolute', left: BAR_X, top: 1108, fontFamily: SANS, fontWeight: 700, fontSize: 38, letterSpacing: '0.12em', color: C.white, opacity: Math.min(1, sats * 2) }}>SATELLITES</div>
          <div
            style={{
              position: 'absolute',
              left: BAR_X,
              top: 1166,
              width: BAR_W,
              height: 62,
              borderRadius: 14,
              background: 'rgba(255,255,255,0.04)',
              border: '1.5px dashed rgba(255,255,255,0.16)',
              boxSizing: 'border-box',
              opacity: Math.min(1, sats * 2),
            }}
          />
          <div
            style={{
              position: 'absolute',
              left: BAR_X,
              top: 1166,
              width: SLIVER,
              height: 62 * Math.min(1, sats),
              borderRadius: 2,
              background: '#CFE0FF',
              boxShadow: `0 0 16px ${C.blue}`,
            }}
          />
          {readout > 0 ? (
            <div
              style={{
                position: 'absolute',
                left: BAR_X + 30,
                top: 1166,
                height: 62,
                display: 'flex',
                alignItems: 'center',
                gap: 18,
                opacity: Math.min(1, readout * 2),
                transform: `scale(${0.7 + 0.3 * readout})`,
                transformOrigin: 'left center',
              }}
            >
              <svg width={44} height={30} viewBox="0 0 44 30">
                <path d="M42 15 H6 M16 4 L5 15 L16 26" fill="none" stroke={C.white} strokeWidth={4.5} strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: 60, color: C.white, whiteSpace: 'nowrap', textShadow: '0 6px 20px rgba(0,0,0,0.6)' }}>LESS THAN 1%</span>
            </div>
          ) : null}
        </div>
      ) : null}
    </>
  );
};

// ---------------------------------------------------------------- line 18: the sea floor

const FLOOR_Y = 735;
const cableY = (x: number) => 1052 + 6 * Math.sin(x / 150 + 0.6) + 3 * Math.sin(x / 61 + 2);
const BS = 1.15; // booster scale
const HERO_X = 632;
const HALF = 215 * BS; // booster half length, boots included
const SPEED = 470;
const PERIOD = 0.7;
const DECAY = 270;
const BOOST = 0.26;
const SOURCE_X = -70; // where the light last left a booster, just out of frame

const CABLE_D = Array.from({ length: 60 }, (_, i) => {
  const x = -40 + i * 20;
  return `${i ? 'L' : 'M'}${x} ${cableY(x).toFixed(1)}`;
}).join(' ');

const ridge = (base: number, amp: number, seed: number) => {
  let d = `M-20 ${base + 400}`;
  for (let i = 0; i <= 22; i++) {
    const x = -20 + i * 51;
    const y = base - amp * (0.55 + 0.45 * Math.sin(i * 0.9 + seed)) * (0.5 + 0.5 * Math.sin(i * 0.37 + seed * 2.1)) - rnd(i + seed * 10) * amp * 0.18;
    d += ` L${x} ${y.toFixed(1)}`;
  }
  return `${d} L1100 ${base + 400} Z`;
};
const RIDGE_FAR = ridge(745, 300, 1.3);
const RIDGE_MID = ridge(760, 170, 4.1);
const FLOOR_D = (() => {
  let d = `M-20 1930 L-20 ${FLOOR_Y}`;
  for (let i = 0; i <= 22; i++) {
    const x = -20 + i * 51;
    d += ` L${x} ${(FLOOR_Y + 7 * Math.sin(i * 0.8 + 1) + 4 * Math.sin(i * 1.9)).toFixed(1)}`;
  }
  return `${d} L1100 1930 Z`;
})();

const Booster: React.FC<{ x: number; charge: number; flash: number; hot: number }> = ({ x, charge, flash, hot }) => {
  const y = cableY(x) - 4;
  const body = 'M-215 -11 L-150 -30 Q-132 -46 -112 -46 L112 -46 Q132 -46 150 -30 L215 -11 L215 11 L150 30 Q132 46 112 46 L-112 46 Q-132 46 -150 30 L-215 11 Z';
  return (
    <g transform={`translate(${x} ${y}) scale(${BS})`}>
      <ellipse cx={0} cy={54} rx={205} ry={15} fill="#000" opacity={0.55} filter="url(#sf-b8)" />
      {hot > 0 ? <path d={body} fill="none" stroke={C.amber} strokeWidth={10} opacity={0.6 * hot} filter="url(#sf-b8)" /> : null}
      <path d={body} fill="url(#sf-metal)" stroke="#0B1020" strokeWidth={2} />
      {/* ribbed boots where the cable goes in */}
      {[-1, 1].map((sd) =>
        [0, 1, 2, 3, 4].map((k) => {
          const bx = sd * (160 + k * 11);
          const h = 27 - k * 3.6;
          return <line key={`${sd}${k}`} x1={bx} y1={-h} x2={bx} y2={h} stroke="#0B1020" strokeOpacity={0.6} strokeWidth={3} />;
        }),
      )}
      {/* bands and bolts */}
      {[-108, 108].map((bx) => (
        <g key={bx}>
          <rect x={bx - 9} y={-47} width={18} height={94} rx={4} fill="url(#sf-band)" stroke="#0B1020" strokeWidth={1.5} />
          {[-30, -10, 10, 30].map((by) => (
            <circle key={by} cx={bx} cy={by} r={3.2} fill="#0E1424" />
          ))}
        </g>
      ))}
      <rect x={-92} y={-37} width={184} height={7} rx={3.5} fill="#FFFFFF" opacity={0.4} filter="url(#sf-b2)" />
      {/* the window: it fills as the light is boosted */}
      <rect x={-74} y={-13} width={148} height={26} rx={13} fill="#070B16" stroke="#000" strokeWidth={2} />
      <rect x={-70} y={-9} width={140 * clamp01(charge)} height={18} rx={9} fill={C.amber} opacity={0.35 + 0.65 * clamp01(charge)} />
      <rect x={-74} y={-13} width={148} height={26} rx={13} fill={C.amber} opacity={0.5 * Math.max(clamp01(charge), flash)} filter="url(#sf-b8)" />
      <rect x={-74} y={-13} width={148} height={26} rx={13} fill="none" stroke="rgba(255,255,255,0.25)" strokeWidth={1.5} />
    </g>
  );
};

const FloorPart: React.FC<{ t: number }> = ({ t }) => {
  const tSixty = T.inLine(18, 'sixty');
  const tBooster = T.inLine(18, 'booster');
  const tBright = T.inLine(18, 'bright');

  const heroIn = HERO_X - HALF;
  const heroOut = HERO_X + HALF;

  // a train of pulses; one of them leaves the booster exactly on "bright"
  // (the booster takes BOOST seconds to hand the light on, so its window can be seen filling)
  const pulses = Array.from({ length: 9 }, (_, i) => {
    const n = Math.floor((t - tBright) / PERIOD) + 2 - i;
    const exit = tBright + n * PERIOD;
    const enter = exit - BOOST;
    const x = t >= exit ? heroOut + SPEED * (t - exit) : t < enter ? heroIn - SPEED * (enter - t) : NaN;
    return { n, x };
  }).filter((p) => p.x > -120 && p.x < 1200);

  const lastExit = tBright + Math.floor((t - tBright) / PERIOD) * PERIOD;
  const sinceExit = t - lastExit;
  const untilExit = lastExit + PERIOD - t;
  const charge = untilExit < BOOST ? 1 - untilExit / BOOST : Math.max(0, 1 - sinceExit / 0.18);
  const strong = lastExit >= tBright - 0.01 ? 1 : 0.55;
  const flash = Math.exp(-sinceExit * 4.5) * strong;
  const bracket = pop(t, tSixty);
  const tagP = pop(t, tBooster);
  const hot = Math.max(Math.exp(-Math.max(0, t - tBooster) * 3) * (t >= tBooster ? 1 : 0), flash * 0.7);

  return (
    <>
      <DeepSea t={t} deep rays={0.7} specks={54} />
      <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
        <defs>
          <linearGradient id="sf-floor" gradientUnits="userSpaceOnUse" x1={0} y1={FLOOR_Y - 10} x2={0} y2={1500}>
            <stop offset="0%" stopColor="#274468" />
            <stop offset="18%" stopColor="#1A3050" />
            <stop offset="55%" stopColor="#0E1C33" />
            <stop offset="100%" stopColor="#060D1A" />
          </linearGradient>
          <linearGradient id="sf-metal" gradientUnits="userSpaceOnUse" x1={0} y1={-46} x2={0} y2={46}>
            <stop offset="0%" stopColor="#7E8CA2" />
            <stop offset="12%" stopColor="#E6EDF7" />
            <stop offset="30%" stopColor="#9AA8BC" />
            <stop offset="58%" stopColor="#4E5A6E" />
            <stop offset="88%" stopColor="#1E2636" />
            <stop offset="100%" stopColor="#3C5C8E" />
          </linearGradient>
          <linearGradient id="sf-band" gradientUnits="userSpaceOnUse" x1={0} y1={-47} x2={0} y2={47}>
            <stop offset="0%" stopColor="#5E6B80" />
            <stop offset="14%" stopColor="#BCC7D6" />
            <stop offset="55%" stopColor="#3A4558" />
            <stop offset="100%" stopColor="#1A2130" />
          </linearGradient>
          <linearGradient id="sf-level" gradientUnits="userSpaceOnUse" x1={0} y1={0} x2={1080} y2={0}>
            <stop offset="0%" stopColor={C.amber} stopOpacity={0.5} />
            <stop offset={`${((HERO_X - HALF) / 1080) * 55}%`} stopColor={C.amber} stopOpacity={0.16} />
            <stop offset={`${((HERO_X - HALF) / 1080) * 100}%`} stopColor={C.amber} stopOpacity={0.03} />
            <stop offset={`${((HERO_X + HALF) / 1080) * 100}%`} stopColor={C.amber} stopOpacity={0.75} />
            <stop offset="100%" stopColor={C.amber} stopOpacity={0.5} />
          </linearGradient>
          <radialGradient id="sf-pulse">
            <stop offset="0%" stopColor="#FFFFFF" />
            <stop offset="35%" stopColor="#FFE3A1" />
            <stop offset="100%" stopColor={C.amber} stopOpacity={0} />
          </radialGradient>
          <radialGradient id="sf-rock" cx="35%" cy="25%">
            <stop offset="0%" stopColor="#3A5276" />
            <stop offset="100%" stopColor="#0B1526" />
          </radialGradient>
          <filter id="sf-b2" x="-50%" y="-200%" width="200%" height="500%">
            <feGaussianBlur stdDeviation="2" />
          </filter>
          <filter id="sf-b8" x="-50%" y="-200%" width="200%" height="500%">
            <feGaussianBlur stdDeviation="8" />
          </filter>
          <filter id="sf-b20" x="-100%" y="-100%" width="300%" height="300%">
            <feGaussianBlur stdDeviation="20" />
          </filter>
          <filter id="sf-b40" x="-100%" y="-100%" width="300%" height="300%">
            <feGaussianBlur stdDeviation="40" />
          </filter>
        </defs>

        {/* distant ridges, for depth */}
        <path d={RIDGE_FAR} fill="#0C3260" opacity={0.75} filter="url(#sf-b2)" />
        {/* a few fish, far off */}
        {Array.from({ length: 7 }, (_, i) => {
          const dir = i % 2 ? 1 : -1;
          const span = 1300;
          const x = ((((rnd(i + 3) * span + dir * t * (26 + rnd(i) * 30)) % span) + span) % span) - 110;
          const y = 370 + rnd(i + 7) * 300 + Math.sin(t * 1.3 + i) * 8;
          const s = 0.9 + rnd(i + 11) * 1.1;
          const wag = Math.sin(t * 9 + i * 2) * 10;
          return (
            <g key={i} transform={`translate(${x} ${y}) scale(${-dir * s} ${s})`} fill="#0E3A6E" opacity={0.8}>
              <path d="M-30 0 Q-10 -15 18 -3 Q26 0 18 3 Q-10 15 -30 0 Z" />
              <path d={`M16 0 L36 ${-12 + wag * 0.3} L31 0 L36 ${12 + wag * 0.3} Z`} />
            </g>
          );
        })}
        <path d={RIDGE_MID} fill="#082347" opacity={0.92} />

        {/* the floor */}
        <path d={FLOOR_D} fill="url(#sf-floor)" />
        <path d={FLOOR_D} fill="none" stroke="#5F86BE" strokeOpacity={0.35} strokeWidth={3} filter="url(#sf-b2)" />
        {Array.from({ length: 9 }, (_, i) => {
          const y = FLOOR_Y + 22 + i * i * 6.2 + i * 12;
          return (
            <path
              key={i}
              d={`M-20 ${y} Q${200 + rnd(i) * 200} ${y - 12 - i} ${540} ${y + 4} T1100 ${y - 4}`}
              fill="none"
              stroke="#6E93C8"
              strokeOpacity={0.1 + 0.012 * i}
              strokeWidth={2 + i * 0.5}
            />
          );
        })}
        {Array.from({ length: 26 }, (_, i) => {
          const x = rnd(i + 20) * 1080;
          const depth = Math.pow(rnd(i + 40), 1.4);
          const y = FLOOR_Y + 22 + depth * 520;
          if (Math.abs(y - cableY(x)) < 70 || (y > 780 && y < 1000 && x < 780)) return null;
          const r = 5 + depth * 34;
          return (
            <g key={i}>
              <ellipse cx={x + 4} cy={y + r * 0.5} rx={r * 1.1} ry={r * 0.3} fill="#000" opacity={0.35} />
              <ellipse cx={x} cy={y} rx={r} ry={r * 0.62} fill="url(#sf-rock)" transform={`rotate(${rnd(i + 60) * 40 - 20} ${x} ${y})`} />
            </g>
          );
        })}

        {/* the cable on the floor */}
        <path d={CABLE_D} fill="none" stroke="#000" strokeWidth={26} opacity={0.5} transform="translate(0 14)" filter="url(#sf-b8)" />
        <path d={CABLE_D} fill="none" stroke="#0A0D14" strokeWidth={24} strokeLinecap="round" />
        <path d={CABLE_D} fill="none" stroke="#2A3142" strokeWidth={17} strokeLinecap="round" />
        <path d={CABLE_D} fill="none" stroke="#8FA2C0" strokeOpacity={0.5} strokeWidth={3} transform="translate(0 -7)" />
        {/* the faint glow of light inside it */}
        <path d={CABLE_D} fill="none" stroke="url(#sf-level)" strokeWidth={12} filter="url(#sf-b8)" />
        <path d={CABLE_D} fill="none" stroke="url(#sf-level)" strokeWidth={5} />

        {/* pulses: bright out of a booster, dimmer with every mile */}
        {pulses.map((p) => {
          const since = p.x >= heroOut ? p.x - heroOut : p.x - SOURCE_X;
          if (since < 0) return null;
          const b = Math.exp(-since / DECAY);
          const k = 0.35 + 0.65 * b;
          const y = cableY(p.x);
          return (
            <g key={p.n} transform={`translate(${p.x} ${y})`} opacity={Math.max(0.22, b)}>
              <ellipse rx={200 * k} ry={110 * k} fill={C.amber} opacity={0.75 * b} filter="url(#sf-b20)" />
              <ellipse rx={130 * k} ry={30 * k} fill="url(#sf-pulse)" />
              <ellipse rx={62 * k} ry={8 * k + 2} fill="#FFFFFF" opacity={0.4 + 0.6 * b} />
              {/* fading tail */}
              <rect x={-170 * k} y={-3} width={170 * k} height={6} rx={3} fill={C.amber} opacity={0.5 * b} filter="url(#sf-b2)" />
            </g>
          );
        })}

        <Booster x={HERO_X} charge={charge} flash={flash} hot={hot} />

        {/* the bloom as boosted light leaves */}
        {flash > 0.02 ? (
          <g transform={`translate(${heroOut + 6} ${cableY(heroOut)})`}>
            <circle r={170 + 80 * (1 - flash)} fill={C.amber} opacity={0.6 * flash} filter="url(#sf-b40)" />
            <circle r={54 * flash + 12} fill="url(#sf-pulse)" opacity={Math.min(1, flash * 1.6)} />
            {strong === 1
              ? Array.from({ length: 10 }, (_, j) => {
                  const a = (j / 10) * Math.PI * 2 + 0.2;
                  const r0 = 40 + (1 - flash) * 90;
                  const r1 = r0 + 60 * flash;
                  return <line key={j} x1={Math.cos(a) * r0} y1={Math.sin(a) * r0 * 0.8} x2={Math.cos(a) * r1} y2={Math.sin(a) * r1 * 0.8} stroke="#FFE9B8" strokeWidth={5 * flash} strokeLinecap="round" opacity={flash} />;
                })
              : null}
          </g>
        ) : null}

        {/* 60 miles, booster to booster */}
        {bracket > 0 ? (
          <g stroke={C.white} strokeWidth={4} strokeLinecap="round" fill="none" opacity={Math.min(1, bracket * 2)}>
            <line x1={HERO_X - (HERO_X - 24) * bracket} y1={938} x2={HERO_X} y2={938} />
            <line x1={HERO_X} y1={918} x2={HERO_X} y2={cableY(HERO_X) - 62} />
            <path d={`M${46} ${922} L${24} ${938} L${46} ${954}`} opacity={bracket} />
          </g>
        ) : null}

        {/* dark shapes close to the lens */}
        <ellipse cx={20} cy={1345} rx={200} ry={80} fill="#030812" filter="url(#sf-b8)" />
        <ellipse cx={1070} cy={1360} rx={210} ry={85} fill="#030812" filter="url(#sf-b8)" />

        {tagP > 0 ? <line x1={HERO_X} y1={cableY(HERO_X) + 52} x2={HERO_X} y2={1150} stroke={C.white} strokeWidth={2.5} opacity={Math.min(1, tagP * 2)} /> : null}
      </svg>

      {bracket > 0 ? (
        <div
          style={{
            position: 'absolute',
            left: 24,
            top: 790,
            width: HERO_X - 24,
            textAlign: 'center',
            fontFamily: MONO,
            fontWeight: 700,
            fontSize: 124,
            lineHeight: 1,
            color: C.white,
            textShadow: '0 8px 30px rgba(0,0,0,0.7)',
            opacity: Math.min(1, bracket * 2),
            transform: `scale(${0.7 + 0.3 * bracket})`,
            transformOrigin: '50% 100%',
            whiteSpace: 'nowrap',
          }}
        >
          60 <span style={{ fontFamily: SANS, fontSize: 76, letterSpacing: '0.08em' }}>MILES</span>
        </div>
      ) : null}
      <PopTag x={HERO_X - 122} y={1146} p={tagP} size={42} ox={122}>
        Booster
      </PopTag>
    </>
  );
};

export const SeaFloor: React.FC<SceneProps> = ({ t, from, to }) => {
  const tSat = T.line(17);
  const tEvery = T.inLine(18, 'Every');
  if (t < tEvery) {
    return (
      <Camera t={t} from={from} to={tEvery} s0={1} s1={1.05} origin={[540, 760]}>
        <MapPart t={t} from={from} />
      </Camera>
    );
  }
  return (
    <>
      <Camera t={t} from={tEvery} to={to} s0={1} s1={1.06} origin={[600, 960]}>
        <FloorPart t={t} />
      </Camera>
    </>
  );
};
