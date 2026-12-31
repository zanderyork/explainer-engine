import React from 'react';
import { pop, ramp } from '../../../lib';
import { Camera } from '../../../components/Stage';
import { C } from '../../../theme';
import { Packet, Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';
import { Dust, RadioRings, Router, along, bezier, ease, lerp, polyD, rnd, routerHeart, routerPort } from '../parts/homeRouter';

// Lines 8-9. "Your router catches it, and hands it to a small box on your wall. That box turns it into light."

const RX = 64;
const RY = 470;
const RW = 560;
const PORT = routerPort(RX, RY, RW);
const HEART = routerHeart(RX, RY, RW);
const SHELF = RY + (RW / 560) * 314;
const BOX = { x: 770, y: 474, w: 220, h: 290 };
const BOXC: [number, number] = [BOX.x + BOX.w / 2, BOX.y + BOX.h / 2];
const CABLE: [number, number][] = [
  ...bezier(PORT, [PORT[0] + 4, PORT[1] + 150], [560, 1010], [680, 1004], 24),
  ...bezier([680, 1004], [790, 998], [822, 900], [822, BOX.y + BOX.h - 4], 24).slice(1),
];
const CABLE_LEN = CABLE.reduce((s, p, i) => (i ? s + Math.hypot(p[0] - CABLE[i - 1][0], p[1] - CABLE[i - 1][1]) : 0), 0);
const WARM = '#FFE6B8';
const AXIS = 812;

/** Scene one: the router on its shelf and the white box on the wall. */
const Wall: React.FC<{ t: number; from: number; catches: number; hands: number; boxAt: number }> = ({ t, from, catches, hands, boxAt }) => {
  const flash = t < catches ? 0 : Math.max(0.22, Math.exp(-(t - catches) * 2.4));
  const draw = ease(ramp(t, hands, hands + 0.5));
  const pulseP = ramp(t, hands + 0.5, boxAt);
  const pulse = along(CABLE, pulseP);
  const got = t < boxAt ? 0 : Math.max(0.3, Math.exp(-(t - boxAt) * 2.5));
  const led = t < boxAt ? 0.35 + 0.25 * Math.sin(t * 5) : 0.6 + 0.4 * Math.sin(t * 22);
  return (
    <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
      <defs>
        <clipPath id="wb-clip">
          <rect x={40} y={340} width={1000} height={945} rx={30} />
        </clipPath>
        <linearGradient id="wb-wall" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#151932" />
          <stop offset="1" stopColor="#212747" />
        </linearGradient>
        <linearGradient id="wb-floor" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#2A2634" />
          <stop offset="1" stopColor="#100F16" />
        </linearGradient>
        <linearGradient id="wb-wood" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#5A5166" />
          <stop offset="1" stopColor="#2A2533" />
        </linearGradient>
        <linearGradient id="wb-box" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="0.55" stopColor="#E6E9F2" />
          <stop offset="1" stopColor="#B9BFD0" />
        </linearGradient>
        <radialGradient id="wb-wash" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor={WARM} stopOpacity="0.22" />
          <stop offset="1" stopColor={WARM} stopOpacity="0" />
        </radialGradient>
        <radialGradient id="wb-vig" cx="0.5" cy="0.45" r="0.72">
          <stop offset="0.55" stopColor="#000" stopOpacity="0" />
          <stop offset="1" stopColor="#000" stopOpacity="0.55" />
        </radialGradient>
        <filter id="wb-soft" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="12" />
        </filter>
        <filter id="wb-glow" x="-200%" y="-200%" width="500%" height="500%">
          <feGaussianBlur stdDeviation="9" />
        </filter>
      </defs>
      <g clipPath="url(#wb-clip)">
        <rect x={40} y={340} width={1000} height={830} fill="url(#wb-wall)" />
        <ellipse cx={420} cy={560} rx={620} ry={420} fill="url(#wb-wash)" />
        {/* faint panel lines on the wall */}
        {[300, 560, 820].map((x) => (
          <line key={x} x1={x + 96} y1={340} x2={x + 96} y2={1160} stroke="rgba(255,255,255,0.03)" strokeWidth={2} />
        ))}
        {/* floor */}
        <rect x={40} y={1176} width={1000} height={110} fill="url(#wb-floor)" />
        {Array.from({ length: 12 }, (_, i) => (
          <line key={i} x1={lerp(540, -200 + i * 150, 0.72)} y1={1176} x2={-200 + i * 150} y2={1290} stroke="rgba(0,0,0,0.4)" strokeWidth={2} />
        ))}
        <rect x={40} y={1150} width={1000} height={26} fill="#353C64" />
        <rect x={40} y={1150} width={1000} height={3} fill="rgba(255,255,255,0.2)" />

        {/* power outlet and the router's power lead */}
        <path d={`M${RX + 150},${SHELF + 20} C${RX + 150},${SHELF + 130} 330,960 340,1040`} fill="none" stroke="#0A0A10" strokeWidth={6} strokeLinecap="round" />
        <rect x={300} y={1010} width={84} height={104} rx={12} fill="#DADEEA" />
        <rect x={300} y={1010} width={84} height={4} rx={2} fill="#fff" />
        <rect x={318} y={1030} width={48} height={50} rx={8} fill="#1A1B22" />
        <rect x={322} y={1034} width={40} height={30} rx={6} fill="#2B2D36" />

        {/* plant on the floor */}
        <ellipse cx={150} cy={1172} rx={84} ry={12} fill="#000" opacity={0.5} filter="url(#wb-soft)" />
        {[-58, -34, -12, 10, 32, 56].map((a, i) => (
          <ellipse key={i} cx={150} cy={930} rx={20} ry={92} fill={i % 2 ? '#3B5F58' : '#2C4A46'} transform={`rotate(${a} 150 1040)`} />
        ))}
        <path d="M96,1040 h108 l-14,128 h-80 Z" fill="#C9D0EC" />
        <path d="M96,1040 h108 l-3,26 h-102 Z" fill="#E7EBFA" />

        {/* shelf */}
        <polygon points={`130,${SHELF + 26} 170,${SHELF + 26} 130,${SHELF + 100}`} fill="#2A2533" />
        <polygon points={`560,${SHELF + 26} 600,${SHELF + 26} 600,${SHELF + 100}`} fill="#2A2533" />
        <rect x={40} y={SHELF} width={650} height={26} rx={5} fill="url(#wb-wood)" />
        <rect x={40} y={SHELF} width={650} height={4} fill="rgba(255,255,255,0.25)" />
        <rect x={60} y={SHELF + 26} width={620} height={16} fill="#000" opacity={0.3} filter="url(#wb-soft)" />

        {/* rings arriving from the phone */}
        <g style={{ mixBlendMode: 'screen' }}>
          <RadioRings cx={-330} cy={690} t={t} period={0.3} speed={560} maxR={1500} r0={200} width={8} a0={-48} a1={48} />
        </g>

        <Router x={RX} y={RY} w={RW} t={t} flash={flash} id="wb-rt" />

        {/* the box on the wall */}
        <rect x={BOX.x + 14} y={BOX.y + 22} width={BOX.w} height={BOX.h} rx={30} fill="#000" opacity={0.55} filter="url(#wb-soft)" />
        {got > 0 ? <rect x={BOX.x - 10} y={BOX.y - 10} width={BOX.w + 20} height={BOX.h + 20} rx={38} fill={C.amber} opacity={0.5 * got} filter="url(#wb-soft)" /> : null}
        {/* thin yellow fibre lead */}
        <path
          d={`M${BOX.x + 168},${BOX.y + BOX.h - 6} C${BOX.x + 168},${BOX.y + BOX.h + 90} ${BOX.x + 236},${BOX.y + BOX.h + 110} ${BOX.x + 200},${BOX.y + BOX.h + 190} S${BOX.x + 150},1060 ${BOX.x + 172},1160`}
          fill="none"
          stroke="#8E7C1E"
          strokeWidth={7}
          strokeLinecap="round"
        />
        <path
          d={`M${BOX.x + 168},${BOX.y + BOX.h - 6} C${BOX.x + 168},${BOX.y + BOX.h + 90} ${BOX.x + 236},${BOX.y + BOX.h + 110} ${BOX.x + 200},${BOX.y + BOX.h + 190} S${BOX.x + 150},1060 ${BOX.x + 172},1160`}
          fill="none"
          stroke="#F4DC55"
          strokeWidth={4}
          strokeLinecap="round"
        />
        <rect x={BOX.x + 150} y={1140} width={44} height={22} rx={5} fill="#DADEEA" />
        <rect x={BOX.x} y={BOX.y} width={BOX.w} height={BOX.h} rx={30} fill="url(#wb-box)" />
        <rect x={BOX.x + 3} y={BOX.y + 3} width={BOX.w - 6} height={BOX.h - 6} rx={27} fill="none" stroke="#fff" strokeWidth={3} opacity={0.9} />
        <line x1={BOX.x + 18} y1={BOX.y + 204} x2={BOX.x + BOX.w - 18} y2={BOX.y + 204} stroke="#9CA3B8" strokeWidth={2.5} />
        {[0, 1, 2, 3, 4].map((i) => (
          <rect key={i} x={BOX.x + 36} y={BOX.y + 42 + i * 18} width={76} height={7} rx={3.5} fill="#AEB5C8" />
        ))}
        <circle cx={BOX.x + 170} cy={BOX.y + 62} r={22} fill={C.green} opacity={0.45 * led} filter="url(#wb-glow)" />
        <circle cx={BOX.x + 170} cy={BOX.y + 62} r={10} fill={C.green} opacity={0.35 + 0.65 * led} />
        <circle cx={BOX.x + 167} cy={BOX.y + 59} r={3} fill="#fff" opacity={0.8} />
        <rect x={BOX.x + 36} y={BOX.y + 150} width={104} height={10} rx={5} fill="#C3C9D9" />
        <rect x={BOX.x + 36} y={BOX.y + 170} width={62} height={10} rx={5} fill="#C3C9D9" />
        <rect x={BOX.x + 30} y={BOX.y + 232} width={46} height={40} rx={6} fill="#23252D" />
        <rect x={BOX.x + 146} y={BOX.y + 236} width={44} height={36} rx={6} fill="#23252D" />
        <circle cx={BOX.x + 168} cy={BOX.y + 254} r={8} fill="#F4DC55" />

        {/* the cable from the router to the box */}
        {draw > 0 ? (
          <>
            <path d={polyD(CABLE)} fill="none" stroke="#000" strokeWidth={16} strokeLinecap="round" opacity={0.35} strokeDasharray={CABLE_LEN} strokeDashoffset={CABLE_LEN * (1 - draw)} transform="translate(8 12)" filter="url(#wb-soft)" />
            <path d={polyD(CABLE)} fill="none" stroke="#7F869C" strokeWidth={13} strokeLinecap="round" strokeDasharray={CABLE_LEN} strokeDashoffset={CABLE_LEN * (1 - draw)} />
            <path d={polyD(CABLE)} fill="none" stroke="#E9ECF5" strokeWidth={8} strokeLinecap="round" strokeDasharray={CABLE_LEN} strokeDashoffset={CABLE_LEN * (1 - draw)} transform="translate(-1 -1.5)" />
            <rect x={PORT[0] - 19} y={PORT[1] - 12} width={38} height={34} rx={5} fill="#EEF1F8" stroke="#8D93AA" strokeWidth={2} />
            <rect x={PORT[0] - 7} y={PORT[1] - 16} width={14} height={8} rx={2} fill="#C9CED9" />
          </>
        ) : null}
        {pulseP > 0 && pulseP < 1 ? (
          <>
            {[0.06, 0.04, 0.02].map((d, i) => {
              const q = along(CABLE, Math.max(0, pulseP - d));
              return <circle key={i} cx={q[0]} cy={q[1]} r={9 - i} fill={C.amber} opacity={0.25 + 0.2 * i} />;
            })}
            <circle cx={pulse[0]} cy={pulse[1]} r={44} fill={C.amber} opacity={0.75} filter="url(#wb-glow)" />
            <circle cx={pulse[0]} cy={pulse[1]} r={13} fill="#FFF3D0" />
          </>
        ) : null}

        <Dust t={t} x={40} y={340} w={1000} h={900} n={26} seed={5} color={WARM} />
        <rect x={40} y={340} width={1000} height={945} fill="url(#wb-vig)" />
      </g>
      <rect x={40} y={340} width={1000} height={945} rx={30} fill="none" stroke="rgba(255,255,255,0.16)" strokeWidth={2} />
    </svg>
  );
};

/** Scene two: inside the box. Electricity in on the left, a laser in the middle, light out on the right. */
const Inside: React.FC<{ t: number; start: number; turns: number; light: number }> = ({ t, start, turns, light }) => {
  const on = ramp(t, light, light + 0.12);
  const burst = t < light ? 0 : Math.exp(-(t - light) * 3.2);
  const chip = ramp(t, turns, turns + 0.15);
  const shimmer = 0.92 + 0.08 * Math.sin(t * 40);
  // square wave moving right along the copper track
  const x0 = 96;
  const x1 = 322;
  const period = 84;
  const shift = (t * 260) % period;
  let d = '';
  let prev = -1;
  for (let x = x0; x <= x1; x += 2) {
    const hi = Math.floor((x - shift + 4 * period) / (period / 2)) % 2 === 0 ? 1 : 0;
    const y = AXIS + (hi ? -34 : 34);
    if (prev < 0) d += `M${x},${y}`;
    else if (hi !== prev) d += ` L${x},${AXIS + (prev ? -34 : 34)} L${x},${y}`;
    prev = hi;
  }
  d += ` L${x1},${AXIS + (prev ? -34 : 34)}`;
  const comps = Array.from({ length: 22 }, (_, i) => ({
    x: rnd(i + 230) > 0.5 ? 130 + rnd(i + 200) * 440 : 340 + rnd(i + 200) * 380,
    y: rnd(i + 230) > 0.5 ? 500 + rnd(i + 260) * 60 : 990 + rnd(i + 290) * 130,
    w: 18 + rnd(i + 300) * 30,
    kind: Math.floor(rnd(i + 330) * 3),
  }));
  return (
    <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
      <defs>
        <clipPath id="wi-clip">
          <rect x={76} y={420} width={928} height={790} rx={40} />
        </clipPath>
        <linearGradient id="wi-shell" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="0.5" stopColor="#E3E7F0" />
          <stop offset="1" stopColor="#AEB5C8" />
        </linearGradient>
        <linearGradient id="wi-pcb" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#12314A" />
          <stop offset="1" stopColor="#0A1B2C" />
        </linearGradient>
        <linearGradient id="wi-cu" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#E3A46A" />
          <stop offset="0.5" stopColor="#B9733C" />
          <stop offset="1" stopColor="#7A4620" />
        </linearGradient>
        <linearGradient id="wi-metal" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F4F6FA" />
          <stop offset="0.25" stopColor="#B4BAC8" />
          <stop offset="0.55" stopColor="#6A7080" />
          <stop offset="0.8" stopColor="#A2A8B6" />
          <stop offset="1" stopColor="#4A4F5C" />
        </linearGradient>
        <linearGradient id="wi-chip" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#30333C" />
          <stop offset="1" stopColor="#0B0B0E" />
        </linearGradient>
        <radialGradient id="wi-lens" cx="0.35" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#FFFFFF" stopOpacity="0.95" />
          <stop offset="0.4" stopColor="#BFD6FF" stopOpacity="0.55" />
          <stop offset="1" stopColor="#5C78B8" stopOpacity="0.45" />
        </radialGradient>
        <radialGradient id="wi-bloom" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFFFFF" stopOpacity="1" />
          <stop offset="0.18" stopColor="#FFE9B0" stopOpacity="0.9" />
          <stop offset="0.5" stopColor={C.amber} stopOpacity="0.35" />
          <stop offset="1" stopColor={C.amber} stopOpacity="0" />
        </radialGradient>
        <linearGradient id="wi-streak" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#fff" stopOpacity="0" />
          <stop offset="0.5" stopColor="#fff" stopOpacity="1" />
          <stop offset="1" stopColor="#fff" stopOpacity="0" />
        </linearGradient>
        <filter id="wi-soft" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="10" />
        </filter>
        <filter id="wi-glow" x="-50%" y="-300%" width="200%" height="700%">
          <feGaussianBlur stdDeviation="14" />
        </filter>
      </defs>

      {/* white plastic shell, front removed */}
      <rect x={52} y={412} width={996} height={830} rx={64} fill="#000" opacity={0.6} filter="url(#wi-soft)" />
      <rect x={40} y={384} width={1000} height={862} rx={64} fill="url(#wi-shell)" />
      <rect x={44} y={388} width={992} height={854} rx={60} fill="none" stroke="#fff" strokeWidth={3} />
      <rect x={76} y={420} width={928} height={790} rx={40} fill="#070A12" />
      <g clipPath="url(#wi-clip)">
        {/* circuit board */}
        <rect x={96} y={470} width={888} height={690} rx={18} fill="url(#wi-pcb)" />
        <rect x={96} y={470} width={888} height={4} fill="rgba(255,255,255,0.14)" />
        {/* thin traces */}
        {Array.from({ length: 9 }, (_, i) => {
          const y = 520 + i * 26;
          const xa = 140 + rnd(i + 400) * 200;
          const xb = 560 + rnd(i + 420) * 380;
          return <path key={i} d={`M${xa},${y} H${xb} l22,22`} fill="none" stroke="#1E5275" strokeWidth={5} strokeLinecap="round" opacity={0.75} />;
        })}
        {Array.from({ length: 8 }, (_, i) => {
          const y = 930 + i * 26;
          const xa = 130 + rnd(i + 440) * 260;
          const xb = 520 + rnd(i + 460) * 420;
          return <path key={i} d={`M${xa},${y} H${xb} l-22,-22`} fill="none" stroke="#1E5275" strokeWidth={5} strokeLinecap="round" opacity={0.75} />;
        })}
        {comps.map((c, i) =>
          c.kind === 0 ? (
            <g key={i}>
              <rect x={c.x} y={c.y} width={c.w} height={16} rx={2} fill="#C9B48A" />
              <rect x={c.x} y={c.y} width={5} height={16} fill="#D9DDE8" />
              <rect x={c.x + c.w - 5} y={c.y} width={5} height={16} fill="#D9DDE8" />
            </g>
          ) : c.kind === 1 ? (
            <g key={i}>
              <rect x={c.x} y={c.y} width={c.w} height={18} rx={2} fill="#15161B" />
              <rect x={c.x - 3} y={c.y + 3} width={3} height={12} fill="#D9DDE8" />
              <rect x={c.x + c.w} y={c.y + 3} width={3} height={12} fill="#D9DDE8" />
            </g>
          ) : (
            <circle key={i} cx={c.x} cy={c.y + 8} r={7} fill="none" stroke="#C9B48A" strokeWidth={4} />
          ),
        )}
        {[
          [124, 498],
          [956, 498],
          [124, 1132],
          [956, 1132],
        ].map(([x, y]) => (
          <g key={`${x}-${y}`}>
            <circle cx={x} cy={y} r={13} fill="#C9B48A" />
            <circle cx={x} cy={y} r={7} fill="#070A12" />
          </g>
        ))}

        {/* bigger parts, for a board that looks lived in */}
        {[0, 1, 2, 3].map((i) => (
          <g key={i}>
            <circle cx={640 + i * 62} cy={534} r={24} fill="url(#wi-metal)" />
            <circle cx={640 + i * 62} cy={534} r={24} fill="none" stroke="rgba(0,0,0,0.4)" strokeWidth={2} />
            <path d={`M${640 + i * 62 - 24},534 a24,24 0 0 1 48,0 Z`} fill="#15161B" opacity={0.75} />
          </g>
        ))}
        <circle cx={916} cy={534} r={26} fill={C.green} opacity={0.3 + 0.2 * Math.sin(t * 22)} filter="url(#wi-soft)" />
        <circle cx={916} cy={534} r={11} fill={C.green} />
        <rect x={150} y={1010} width={150} height={96} rx={8} fill="url(#wi-chip)" stroke="rgba(255,255,255,0.16)" strokeWidth={2} />
        {Array.from({ length: 6 }, (_, i) => (
          <g key={i}>
            <rect x={162 + i * 23} y={994} width={9} height={16} fill="#C3C9D9" />
            <rect x={162 + i * 23} y={1106} width={9} height={16} fill="#C3C9D9" />
          </g>
        ))}
        <rect x={770} y={1000} width={120} height={120} rx={12} fill="#15161B" stroke="rgba(255,255,255,0.14)" strokeWidth={2} />
        <circle cx={830} cy={1060} r={42} fill="none" stroke="url(#wi-cu)" strokeWidth={14} />
        <circle cx={830} cy={1060} r={22} fill="none" stroke="url(#wi-cu)" strokeWidth={8} />

        {/* the copper track with the square pulses */}
        <rect x={76} y={AXIS - 66} width={258} height={132} rx={10} fill="url(#wi-cu)" />
        <rect x={76} y={AXIS - 54} width={252} height={108} rx={6} fill="#1A0F08" opacity={0.84} />
        <path d={d} fill="none" stroke={C.amber} strokeWidth={24} opacity={0.45} filter="url(#wi-glow)" />
        <path d={d} fill="none" stroke={C.amber} strokeWidth={10} strokeLinejoin="round" />
        <path d={d} fill="none" stroke="#FFF3D0" strokeWidth={3.5} strokeLinejoin="round" />

        {/* chip */}
        <rect x={326} y={AXIS - 112} width={250} height={250} rx={14} fill="#000" opacity={0.5} filter="url(#wi-soft)" />
        {Array.from({ length: 9 }, (_, i) => (
          <g key={i}>
            <rect x={338 + i * 24} y={AXIS - 142} width={11} height={24} fill="#C3C9D9" />
            <rect x={338 + i * 24} y={AXIS + 118} width={11} height={24} fill="#C3C9D9" />
            <rect x={298} y={AXIS - 102 + i * 24} width={24} height={11} fill="#C3C9D9" />
            <rect x={558} y={AXIS - 102 + i * 24} width={24} height={11} fill="#C3C9D9" />
          </g>
        ))}
        <rect x={320} y={AXIS - 120} width={240} height={240} rx={16} fill="url(#wi-chip)" stroke={chip > 0.1 ? C.amber : 'rgba(255,255,255,0.18)'} strokeWidth={3.5} />
        <rect x={320} y={AXIS - 120} width={240} height={240} rx={16} fill={C.amber} opacity={0.16 * chip * (0.7 + 0.3 * Math.sin(t * 30))} />
        <rect x={320} y={AXIS - 120} width={240} height={4} rx={2} fill="rgba(255,255,255,0.22)" />
        <circle cx={348} cy={AXIS - 92} r={9} fill="#3A3D47" />
        <rect x={378} y={AXIS - 48} width={124} height={96} rx={8} fill="none" stroke="rgba(255,255,255,0.14)" strokeWidth={2} />
        {[0, 1, 2].map((i) => (
          <rect key={i} x={394} y={AXIS - 26 + i * 22} width={92 - i * 20} height={8} rx={4} fill={chip > 0.1 ? C.amber : 'rgba(255,255,255,0.16)'} opacity={chip > 0.1 ? 0.35 + 0.4 * (Math.sin(t * 26 + i * 2) > 0 ? 1 : 0) : 1} />
        ))}

        {/* drive traces from the chip to the laser */}
        <path d={`M582,${AXIS - 26} H614`} stroke="url(#wi-cu)" strokeWidth={14} />
        <path d={`M582,${AXIS + 26} H614`} stroke="url(#wi-cu)" strokeWidth={14} />
        <path d={`M582,${AXIS - 26} H614`} stroke={C.amber} strokeWidth={6} opacity={chip * (0.5 + 0.5 * Math.sin(t * 34))} />
        <path d={`M582,${AXIS + 26} H614`} stroke={C.amber} strokeWidth={6} opacity={chip * (0.5 + 0.5 * Math.cos(t * 34))} />

        {/* glass fibre heading out to the right */}
        <rect x={930} y={AXIS - 11} width={170} height={22} fill="#BFD6FF" opacity={0.4} />
        <rect x={930} y={AXIS - 11} width={170} height={3} fill="#fff" opacity={0.7} />
        <rect x={930} y={AXIS + 8} width={170} height={3} fill="#5C78B8" opacity={0.7} />
        <rect x={872} y={AXIS - 38} width={70} height={76} rx={7} fill="url(#wi-metal)" />
        <rect x={858} y={AXIS - 24} width={18} height={48} rx={3} fill="#E9ECF5" />

        {/* laser diode: flange, can, lens */}
        <ellipse cx={710} cy={AXIS + 122} rx={120} ry={14} fill="#000" opacity={0.5} filter="url(#wi-soft)" />
        <rect x={612} y={AXIS - 108} width={30} height={216} rx={6} fill="url(#wi-metal)" />
        <rect x={642} y={AXIS - 82} width={130} height={164} rx={10} fill="url(#wi-metal)" />
        <rect x={642} y={AXIS - 82} width={130} height={164} rx={10} fill="none" stroke="rgba(0,0,0,0.35)" strokeWidth={2} />
        <rect x={684} y={AXIS - 82} width={4} height={164} fill="rgba(0,0,0,0.18)" />
        <rect x={760} y={AXIS - 56} width={18} height={112} rx={4} fill="#2B2D36" />
        <circle cx={806} cy={AXIS} r={40} fill="url(#wi-lens)" stroke="rgba(255,255,255,0.7)" strokeWidth={2.5} />
        <ellipse cx={794} cy={AXIS - 16} rx={10} ry={6} fill="#fff" opacity={0.8} />
      </g>

      {/* light */}
      {on > 0 ? (
        <g style={{ mixBlendMode: 'screen' }} opacity={on}>
          <rect x={806} y={AXIS - 26} width={300} height={52} fill={C.amber} opacity={0.9 * shimmer} filter="url(#wi-glow)" />
          <rect x={812} y={AXIS - 6} width={290} height={12} fill="#FFF6DC" />
          <ellipse cx={806} cy={AXIS} rx={(170 + 260 * burst) * shimmer} ry={(170 + 260 * burst) * shimmer} fill="url(#wi-bloom)" />
          <rect x={806 - 170 - 260 * burst} y={AXIS - 4} width={340 + 520 * burst} height={8} fill="url(#wi-streak)" opacity={0.9} />
          <ellipse cx={806} cy={AXIS} rx={8} ry={90 + 300 * burst} fill="#fff" opacity={0.1 + 0.3 * burst} filter="url(#wi-soft)" />
          {[
            [120, 14, 0.2],
            [-110, 10, 0.12],
          ].map(([dx, r, o], i) => (
            <circle key={i} cx={806 + dx} cy={AXIS + dx * 0.3} r={r} fill={i % 2 ? '#fff' : C.amber} opacity={o * (1 + burst)} />
          ))}
          {burst > 0.02 ? <ellipse cx={806} cy={AXIS} rx={1000} ry={1000} fill="url(#wi-bloom)" opacity={0.45 * burst} /> : null}
        </g>
      ) : null}
      <Dust t={t} x={80} y={430} w={920} h={760} n={18} seed={11} color="#FFE6B8" opacity={0.8} />
    </svg>
  );
};

export const WallBox: React.FC<SceneProps> = ({ t, from, to }) => {
  const catches = T.inLine(8, 'catches');
  const hands = T.inLine(8, 'hands');
  const boxAt = T.inLine(8, 'box');
  const wall = T.inLine(8, 'wall');
  const into = T.inLine(9, 'box');
  const turns = T.inLine(9, 'turns');
  const light = T.inLine(9, 'light');

  const z = ease(ramp(t, into, into + 0.45));
  // the packet riding in on the rings
  const inP = ease(ramp(t, from - 0.15, catches));
  const pk: [number, number] = [lerp(90, HEART[0], inP), lerp(620, HEART[1], inP) - 70 * Math.sin(inP * Math.PI)];
  const tagWall = pop(t, wall);
  const tagE = pop(t, into + 0.4);
  const tagL = pop(t, light);

  return (
    <>
      <Camera t={t} from={from} to={to} s0={1} s1={1.035} origin={[540, 810]}>
        {z < 1 ? (
          <div style={{ position: 'absolute', inset: 0, clipPath: 'inset(340px 40px 635px 40px round 30px)' }}>
          <div
            style={{
              position: 'absolute',
              inset: 0,
              transformOrigin: `${BOXC[0]}px ${BOXC[1]}px`,
              transform: `translate(${(540 - BOXC[0]) * z}px, ${(815 - BOXC[1]) * z}px) scale(${1 + 3.4 * z})`,
              opacity: 1 - ramp(z, 0.45, 1),
            }}
          >
            <Wall t={t} from={from} catches={catches} hands={hands} boxAt={boxAt} />
            {inP < 1 ? <Packet x={pk[0]} y={pk[1]} scale={0.62 - 0.4 * inP * inP} rotate={-5 + 8 * inP} glow={1.4} opacity={Math.min(1, (1 - inP) * 6)} /> : null}
            <div style={{ position: 'absolute', left: 506, top: 368, opacity: Math.min(1, tagWall * 1.5) * (1 - ramp(z, 0, 0.15)), transform: `scale(${0.7 + 0.3 * tagWall})`, transformOrigin: '400px 30px' }}>
              <Tag x={0} y={0}>
                The box on your wall
              </Tag>
            </div>
          </div>
          </div>
        ) : null}
        {z > 0 ? (
          <div
            style={{
              position: 'absolute',
              inset: 0,
              transformOrigin: '540px 815px',
              transform: `translate(${(BOXC[0] - 540) * (1 - z)}px, ${(BOXC[1] - 815) * (1 - z)}px) scale(${lerp(0.24, 1, z)})`,
              opacity: ramp(z, 0.25, 0.8),
            }}
          >
            <Inside t={t} start={into} turns={turns} light={light} />
            <div style={{ position: 'absolute', left: 104, top: 584, opacity: Math.min(1, tagE * 1.5), transform: `scale(${0.7 + 0.3 * tagE})`, transformOrigin: '0 30px' }}>
              <Tag x={0} y={0} size={38}>
                Electricity
              </Tag>
            </div>
            <div style={{ position: 'absolute', left: 786, top: 584, opacity: Math.min(1, tagL * 1.5), transform: `scale(${0.7 + 0.3 * tagL})`, transformOrigin: '100px 30px' }}>
              <Tag x={0} y={0} size={38} color={C.amber}>
                Light
              </Tag>
            </div>
          </div>
        ) : null}
      </Camera>
    </>
  );
};
