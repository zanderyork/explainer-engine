import React from 'react';
import { pop, ramp } from '../../../lib';
import { Camera, Counter } from '../../../components/Stage';
import { C, SANS } from '../../../theme';
import { Packet, Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';
import { Dust, RadioRings, Router, bezier, along, ease, lerp, rnd, routerHeart } from '../parts/homeRouter';

// Lines 6-7. "Then it stamps on an address, and throws it across the room as radio waves.
//             That's Wi-Fi. Radio, wiggling five billion times a second."

const PHONE: [number, number] = [122, 812];
const RX = 738;
const RY = 496;
const RW = 272;
const HEART = routerHeart(RX, RY, RW);
const WARM = '#FFE6B8';

/** The living room at night, in frame coordinates. Fills x 40..1040, y 340..1285. */
const RoomSet: React.FC<{ t: number; flash: number; phoneGlow: number }> = ({ t, flash, phoneGlow }) => {
  const vp: [number, number] = [540, 760];
  const planks = Array.from({ length: 21 }, (_, i) => {
    const xb = -420 + i * 96;
    const u = (1285 - 960) / (1285 - vp[1]);
    return { xb, xt: xb + (vp[0] - xb) * u };
  });
  const buildings = Array.from({ length: 11 }, (_, i) => ({
    x: 214 + i * 25,
    w: 22 + Math.round(rnd(i + 40) * 8),
    h: 70 + Math.round(rnd(i + 11) * 150),
  }));
  return (
    <>
      <defs>
        <clipPath id="rm-clip">
          <rect x={40} y={340} width={1000} height={945} rx={30} />
        </clipPath>
        <clipPath id="rm-glass">
          <rect x={214} y={434} width={272} height={282} />
        </clipPath>
        <linearGradient id="rm-wall" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#141831" />
          <stop offset="1" stopColor="#1F2544" />
        </linearGradient>
        <linearGradient id="rm-floor" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#2A2634" />
          <stop offset="1" stopColor="#0F0E15" />
        </linearGradient>
        <linearGradient id="rm-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#070B22" />
          <stop offset="0.7" stopColor="#1B2759" />
          <stop offset="1" stopColor="#3B4A8C" />
        </linearGradient>
        <linearGradient id="rm-sofa" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#4A5688" />
          <stop offset="1" stopColor="#272E50" />
        </linearGradient>
        <linearGradient id="rm-sofa2" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#5A679C" />
          <stop offset="1" stopColor="#343D68" />
        </linearGradient>
        <linearGradient id="rm-wood" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#4A4254" />
          <stop offset="1" stopColor="#262230" />
        </linearGradient>
        <linearGradient id="rm-shade" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#E9CFA0" />
          <stop offset="1" stopColor="#FFF4DC" />
        </linearGradient>
        <linearGradient id="rm-cone" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={WARM} stopOpacity="0.34" />
          <stop offset="1" stopColor={WARM} stopOpacity="0.03" />
        </linearGradient>
        <radialGradient id="rm-wash" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor={WARM} stopOpacity="0.38" />
          <stop offset="1" stopColor={WARM} stopOpacity="0" />
        </radialGradient>
        <radialGradient id="rm-pool" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor={WARM} stopOpacity="0.5" />
          <stop offset="1" stopColor={WARM} stopOpacity="0" />
        </radialGradient>
        <radialGradient id="rm-vig" cx="0.5" cy="0.45" r="0.7">
          <stop offset="0.55" stopColor="#000" stopOpacity="0" />
          <stop offset="1" stopColor="#000" stopOpacity="0.6" />
        </radialGradient>
        <filter id="rm-soft" x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="10" />
        </filter>
        <filter id="rm-glow" x="-100%" y="-100%" width="300%" height="300%">
          <feGaussianBlur stdDeviation="16" />
        </filter>
      </defs>

      <g clipPath="url(#rm-clip)">
        {/* back wall */}
        <rect x={40} y={340} width={1000} height={620} fill="url(#rm-wall)" />
        <ellipse cx={636} cy={640} rx={330} ry={300} fill="url(#rm-wash)" />

        {/* window with the night skyline */}
        <rect x={196} y={416} width={308} height={318} rx={8} fill="#39426B" />
        <rect x={214} y={434} width={272} height={282} fill="url(#rm-sky)" />
        <g clipPath="url(#rm-glass)">
          {Array.from({ length: 16 }, (_, i) => (
            <circle key={i} cx={220 + rnd(i + 70) * 260} cy={440 + rnd(i + 90) * 120} r={0.8 + rnd(i) * 1.2} fill="#fff" opacity={0.35 + 0.5 * rnd(i + 5)} />
          ))}
          <circle cx={436} cy={486} r={34} fill="#DCE6FF" opacity={0.18} filter="url(#rm-soft)" />
          <circle cx={436} cy={486} r={17} fill="#EEF2FF" />
          <circle cx={429} cy={480} r={17} fill="#0C1230" opacity={0.55} />
          {buildings.map((b, i) => (
            <g key={i}>
              <rect x={b.x} y={716 - b.h} width={b.w} height={b.h} fill={i % 2 ? '#0A0E22' : '#070A19'} />
              {Array.from({ length: Math.floor(b.h / 16) }, (_, r) =>
                [0, 1, 2].map((c) =>
                  rnd(i * 31 + r * 7 + c) > 0.58 ? (
                    <rect key={`${r}-${c}`} x={b.x + 4 + c * 7} y={716 - b.h + 8 + r * 16} width={4} height={6} fill="#FFE9B8" opacity={0.55 + 0.4 * rnd(r + c + i)} />
                  ) : null,
                ),
              )}
            </g>
          ))}
          <polygon points="214,434 300,434 240,716 214,716" fill="#fff" opacity={0.05} />
        </g>
        <rect x={346} y={434} width={8} height={282} fill="#39426B" />
        <rect x={214} y={566} width={272} height={8} fill="#39426B" />
        <rect x={186} y={730} width={328} height={14} rx={4} fill="#4A5482" />
        <rect x={196} y={416} width={308} height={3} fill="rgba(255,255,255,0.25)" />
        {/* curtains */}
        <path d="M176,404 h46 c-6,110 8,220 -8,340 h-38 Z" fill="#2B3257" />
        <path d="M524,404 h-46 c6,110 -8,220 8,340 h38 Z" fill="#2B3257" />
        <rect x={166} y={398} width={368} height={8} rx={4} fill="#5A648F" />

        {/* picture */}
        <rect x={566} y={410} width={136} height={104} rx={4} fill="#0F1226" stroke="#5A648F" strokeWidth={6} />
        <polygon points="576,504 618,450 644,482 664,462 692,504" fill="#34406F" />
        <circle cx={676} cy={438} r={9} fill="#8D9AD0" />

        {/* shelf and the router on it */}
        <polygon points="760,663 790,663 760,712" fill="#2A2634" />
        <polygon points="950,663 980,663 980,712" fill="#2A2634" />
        <ellipse cx={870} cy={650} rx={130} ry={10} fill="#000" opacity={0.5} filter="url(#rm-soft)" />
        <Router x={RX} y={RY} w={RW} t={t} flash={flash} id="rm-rt" shadow={false} />
        <rect x={726} y={645} width={288} height={18} rx={4} fill="url(#rm-wood)" />
        <rect x={726} y={645} width={288} height={3} fill="rgba(255,255,255,0.22)" />
        <path d="M976,640 C1000,700 990,800 996,900" fill="none" stroke="#0A0A10" strokeWidth={4} />

        {/* cabinet under the shelf */}
        <rect x={752} y={846} width={252} height={150} rx={8} fill="url(#rm-wood)" />
        <rect x={752} y={846} width={252} height={4} fill="rgba(255,255,255,0.2)" />
        <rect x={764} y={862} width={110} height={120} rx={4} fill="none" stroke="rgba(0,0,0,0.4)" strokeWidth={3} />
        <rect x={882} y={862} width={110} height={120} rx={4} fill="none" stroke="rgba(0,0,0,0.4)" strokeWidth={3} />
        <circle cx={864} cy={922} r={5} fill="#9AA3C7" />
        <circle cx={892} cy={922} r={5} fill="#9AA3C7" />
        <rect x={766} y={996} width={10} height={40} fill="#17141D" />
        <rect x={980} y={996} width={10} height={40} fill="#17141D" />
        {/* books and a plant */}
        <rect x={770} y={826} width={74} height={10} rx={2} fill="#8D9AD0" />
        <rect x={776} y={816} width={66} height={10} rx={2} fill="#C9D0EC" />
        <rect x={772} y={836} width={78} height={10} rx={2} fill="#4A5688" />
        <path d="M918,846 l8,-44 h42 l8,44 Z" fill="#C9D0EC" />
        {[-52, -24, 0, 26, 50].map((a, i) => (
          <ellipse key={i} cx={947} cy={770} rx={11} ry={40} fill={i % 2 ? '#3B5F58' : '#2C4A46'} transform={`rotate(${a} 947 802)`} />
        ))}

        {/* floor */}
        <rect x={40} y={960} width={1000} height={325} fill="url(#rm-floor)" />
        {planks.map((p, i) => (
          <line key={i} x1={p.xt} y1={960} x2={p.xb} y2={1285} stroke="rgba(0,0,0,0.38)" strokeWidth={2} />
        ))}
        <rect x={40} y={944} width={1000} height={16} fill="#343B62" />
        <rect x={40} y={944} width={1000} height={2} fill="rgba(255,255,255,0.2)" />
        <ellipse cx={636} cy={1078} rx={250} ry={56} fill="url(#rm-pool)" />

        {/* rug and coffee table */}
        <ellipse cx={400} cy={1168} rx={370} ry={78} fill="#2C3358" />
        <ellipse cx={400} cy={1168} rx={330} ry={64} fill="none" stroke="#5A679C" strokeWidth={4} opacity={0.7} />
        <ellipse cx={400} cy={1168} rx={250} ry={44} fill="none" stroke="#5A679C" strokeWidth={2} opacity={0.5} />

        {/* light cone */}
        <polygon points="600,640 672,640 810,1080 462,1080" fill="url(#rm-cone)" />

        {/* sofa */}
        <ellipse cx={340} cy={1062} rx={300} ry={20} fill="#000" opacity={0.55} filter="url(#rm-soft)" />
        <rect x={104} y={786} width={460} height={200} rx={34} fill="url(#rm-sofa)" />
        <rect x={104} y={786} width={460} height={5} rx={2} fill="rgba(255,255,255,0.18)" />
        <line x1={334} y1={800} x2={334} y2={900} stroke="rgba(0,0,0,0.3)" strokeWidth={3} />
        <rect x={110} y={980} width={450} height={62} rx={12} fill="#232945" />
        <rect x={150} y={896} width={186} height={96} rx={20} fill="url(#rm-sofa2)" />
        <rect x={338} y={896} width={186} height={96} rx={20} fill="url(#rm-sofa2)" />
        <rect x={150} y={896} width={374} height={4} rx={2} fill="rgba(255,255,255,0.22)" />
        <rect x={82} y={858} width={84} height={186} rx={30} fill="url(#rm-sofa2)" />
        <rect x={518} y={858} width={84} height={186} rx={30} fill="url(#rm-sofa2)" />
        <rect x={452} y={846} width={86} height={72} rx={16} fill="#C9D0EC" transform="rotate(14 495 882)" />
        <rect x={112} y={1042} width={16} height={18} fill="#14121A" />
        <rect x={546} y={1042} width={16} height={18} fill="#14121A" />

        {/* coffee table in front */}
        <ellipse cx={380} cy={1216} rx={150} ry={14} fill="#000" opacity={0.5} filter="url(#rm-soft)" />
        <rect x={300} y={1150} width={10} height={64} fill="#17141D" />
        <rect x={452} y={1150} width={10} height={64} fill="#17141D" />
        <ellipse cx={380} cy={1146} rx={132} ry={26} fill="url(#rm-wood)" />
        <ellipse cx={380} cy={1142} rx={132} ry={26} fill="#5A5166" />
        <ellipse cx={380} cy={1142} rx={132} ry={26} fill="url(#rm-pool)" opacity={0.4} />
        <rect x={404} y={1112} width={30} height={30} rx={5} fill="#E7EBFA" />
        <ellipse cx={419} cy={1112} rx={15} ry={5} fill="#2A2634" />

        {/* floor lamp */}
        <ellipse cx={636} cy={1066} rx={44} ry={10} fill="#0B0A10" />
        <rect x={632} y={640} width={8} height={424} fill="#6D7393" />
        <rect x={632} y={640} width={3} height={424} fill="rgba(255,255,255,0.35)" />
        <ellipse cx={636} cy={610} rx={80} ry={70} fill={WARM} opacity={0.45} filter="url(#rm-glow)" />
        <polygon points="596,642 676,642 662,562 610,562" fill="url(#rm-shade)" />
        <ellipse cx={636} cy={642} rx={40} ry={6} fill="#FFFBEF" />

        {/* phone on the sofa arm */}
        <g transform={`rotate(-9 ${PHONE[0]} ${PHONE[1]})`}>
          <ellipse cx={PHONE[0]} cy={PHONE[1]} rx={70} ry={90} fill={phoneGlow > 0.5 ? C.amber : C.blue} opacity={0.25 + 0.3 * phoneGlow} filter="url(#rm-glow)" />
          <rect x={PHONE[0] - 33} y={PHONE[1] - 60} width={66} height={120} rx={13} fill="#08080B" stroke="#8D93AA" strokeWidth={2.5} />
          <rect x={PHONE[0] - 27} y={PHONE[1] - 54} width={54} height={108} rx={8} fill="#111828" />
          <rect x={PHONE[0] - 9} y={PHONE[1] - 51} width={18} height={5} rx={2.5} fill="#000" />
          <rect x={PHONE[0] - 21} y={PHONE[1] - 36} width={26} height={11} rx={5.5} fill="#2B3147" />
          <rect x={PHONE[0] - 8} y={PHONE[1] - 16} width={30} height={14} rx={7} fill={phoneGlow > 0.5 ? C.amber : C.blue} />
          <rect x={PHONE[0] - 22} y={PHONE[1] + 36} width={44} height={11} rx={5.5} fill="#1D2233" />
        </g>

        <Dust t={t} x={40} y={340} w={1000} h={900} n={30} seed={3} color={WARM} />
        <rect x={40} y={340} width={1000} height={945} fill="url(#rm-vig)" />
      </g>
    </>
  );
};

export const Room: React.FC<SceneProps> = ({ t, from, to }) => {
  const stamps = T.inLine(6, 'stamps');
  const address = T.inLine(6, 'address');
  const throws = T.inLine(6, 'throws');
  const radio = T.inLine(6, 'radio');
  const wifi = T.inLine(7, 'Wi-Fi');
  const macro = T.inLine(7, 'Radio');
  const five = T.inLine(7, 'five');

  // stamp
  // lands already half-way down so the oversized start of the stamp stays inside the frame
  const tag = t < address ? 0 : 0.45 + 0.55 * ramp(t, address, address + 0.25);
  const hit = t - (address + 0.2);
  const shake = hit > 0 && hit < 0.5 ? Math.sin(hit * 70) * 12 * Math.exp(-hit * 9) : 0;
  const ring = ramp(t, address + 0.2, address + 0.75);

  // pull back to the room
  const back = ease(ramp(t, throws, throws + 0.6));
  const k = 1 - back;
  const px = lerp(540, PHONE[0], back);
  const py = lerp(790, PHONE[1], back);
  const ps = lerp(2.4, 0.16, back);
  const pOp = 1 - ramp(t, throws + 0.48, throws + 0.62);
  const absorbed = ramp(t, throws + 0.45, throws + 0.6);

  // the message riding the rings to the router
  const rideP = ease(ramp(t, radio + 0.1, radio + 1.05));
  const path = bezier(PHONE, [330, 560], [640, 470], HEART, 30);
  const ride = along(path, rideP);
  const arrive = radio + 1.05;
  const flash = t < arrive ? 0 : Math.max(0.25, Math.exp(-(t - arrive) * 2.2));

  // push into the air: the wave itself
  const m = ease(ramp(t, macro, macro + 0.55));
  const amp = 165 * pop(t, macro + 0.1);
  const waveY = 640;
  const wave = (lambda: number, a: number, speed: number, ph = 0) =>
    Array.from({ length: 181 }, (_, i) => {
      const x = i * 6;
      return `${i ? 'L' : 'M'}${x},${(waveY + a * Math.sin((x / lambda) * Math.PI * 2 - t * speed + ph)).toFixed(1)}`;
    }).join(' ');
  const main = wave(250, amp, 11);
  const count = pop(t, five);

  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.035} origin={[540, 810]}>
      {/* the room */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          opacity: ramp(t, throws, throws + 0.3),
          transformOrigin: '540px 760px',
          transform: `scale(${1 + 1.5 * m})`,
          filter: m > 0.01 ? `blur(${14 * m}px) brightness(${1 - 0.72 * m})` : undefined,
        }}
      >
        <div style={m > 0 ? { position: 'absolute', inset: 0 } : { position: 'absolute', inset: 0, clipPath: 'inset(340px 40px 635px 40px round 30px)' }}>
        <div
          style={{
            position: 'absolute',
            inset: 0,
            transformOrigin: `${PHONE[0]}px ${PHONE[1]}px`,
            transform: `translate(${(540 - PHONE[0]) * k}px, ${(790 - PHONE[1]) * k}px) scale(${1 + 2.6 * k})`,
          }}
        >
          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
            <RoomSet t={t} flash={flash} phoneGlow={absorbed} />
            <g clipPath="url(#rm-clip)" style={{ mixBlendMode: 'screen' }}>
              <RadioRings cx={PHONE[0]} cy={PHONE[1]} t={t} start={radio} period={0.3} speed={560} maxR={1080} r0={30} width={7} />
            </g>
            <rect x={40} y={340} width={1000} height={945} rx={30} fill="none" stroke="rgba(255,255,255,0.16)" strokeWidth={2} />
          </svg>
          {rideP > 0 && rideP < 1 ? <Packet x={ride[0]} y={ride[1]} scale={0.38 - 0.1 * rideP} rotate={-6 + 10 * rideP} glow={1.4} tag={1} opacity={Math.min(1, (1 - rideP) * 8)} /> : null}
        </div>
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          left: 40,
          top: 340,
          width: 1000,
          height: 945,
          boxSizing: 'border-box',
          borderRadius: 30,
          border: '2px solid rgba(255,255,255,0.16)',
          opacity: ramp(t, throws, throws + 0.3) * (1 - m),
        }}
      />

      {/* phase A: the message, large */}
      {t < throws + 0.7 ? (
        <>
          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, opacity: 1 - back }}>
            <defs>
              <radialGradient id="rm-halo" cx="0.5" cy="0.5" r="0.5">
                <stop offset="0" stopColor={C.amber} stopOpacity="0.30" />
                <stop offset="0.6" stopColor={C.amber} stopOpacity="0.06" />
                <stop offset="1" stopColor={C.amber} stopOpacity="0" />
              </radialGradient>
            </defs>
            <ellipse cx={540} cy={790} rx={560} ry={470} fill="url(#rm-halo)" />
            <circle cx={540} cy={790} r={440} fill="none" stroke={C.amber} strokeWidth={2} strokeDasharray="4 22" opacity={0.4} transform={`rotate(${t * 9} 540 790)`} />
            <circle cx={540} cy={790} r={470} fill="none" stroke="#fff" strokeWidth={1.5} strokeDasharray="60 40" opacity={0.12} transform={`rotate(${-t * 6} 540 790)`} />
            {/* where the address is about to land */}
            {t >= stamps && t < address ? (
              <rect
                x={240}
                y={548}
                width={774}
                height={112}
                rx={24}
                fill="rgba(255,255,255,0.05)"
                stroke="#fff"
                strokeWidth={4}
                strokeDasharray="18 14"
                strokeDashoffset={-t * 60}
                opacity={Math.min(1, pop(t, stamps)) * (0.55 + 0.25 * Math.sin(t * 14))}
                transform={`rotate(-6 240 660) translate(${240 * (1 - pop(t, stamps)) * 0} ${-40 * (1 - Math.min(1, pop(t, stamps)))})`}
              />
            ) : null}
            {ring > 0 && ring < 1 ? (
              <rect
                x={540 - 380 - 200 * ring}
                y={790 - 200 - 150 * ring}
                width={760 + 400 * ring}
                height={400 + 300 * ring}
                rx={70 + 60 * ring}
                fill="none"
                stroke="#fff"
                strokeWidth={6 * (1 - ring)}
                opacity={0.8 * (1 - ring)}
              />
            ) : null}
            <Dust t={t} x={40} y={340} w={1000} h={940} n={28} seed={8} color="#FFE6B8" />
          </svg>
          <div style={{ position: 'absolute', inset: 0, transform: `translate(${shake}px, ${-shake * 0.6}px)` }}>
            <Packet x={px} y={py + Math.sin(t * 2.2) * 6 * k} scale={ps * (1 + 0.05 * (1 - Math.min(1, Math.abs(hit) * 6)) * (hit > -0.17 && hit < 0.17 ? 1 : 0))} tag={tag} opacity={pOp} glow={1.2} rotate={-2 * k} />
          </div>
        </>
      ) : null}

      {/* the wave, macro */}
      {m > 0 ? (
        <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, opacity: m }}>
          <defs>
            <linearGradient id="rm-wfade" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0" stopColor="#fff" stopOpacity="0" />
              <stop offset="0.07" stopColor="#fff" stopOpacity="1" />
              <stop offset="0.93" stopColor="#fff" stopOpacity="1" />
              <stop offset="1" stopColor="#fff" stopOpacity="0" />
            </linearGradient>
            <mask id="rm-wmask">
              <rect x={0} y={300} width={1080} height={700} fill="url(#rm-wfade)" />
            </mask>
            <filter id="rm-wblur" x="-10%" y="-50%" width="120%" height="200%">
              <feGaussianBlur stdDeviation="18" />
            </filter>
          </defs>
          <g mask="url(#rm-wmask)">
            <line x1={0} y1={waveY} x2={1080} y2={waveY} stroke="#fff" strokeWidth={2} strokeDasharray="6 14" opacity={0.22} />
            <path d={wave(410, amp * 0.55, 6, 1.3)} fill="none" stroke={C.amber} strokeWidth={4} opacity={0.2} />
            <path d={wave(170, amp * 0.3, 15, 0.4)} fill="none" stroke={C.amber} strokeWidth={3} opacity={0.14} />
            <path d={main} fill="none" stroke={C.amber} strokeWidth={46} opacity={0.5} filter="url(#rm-wblur)" strokeLinecap="round" />
            <path d={main} fill="none" stroke={C.amber} strokeWidth={14} strokeLinecap="round" />
            <path d={main} fill="none" stroke="#FFF6DC" strokeWidth={4} strokeLinecap="round" />
          </g>
        </svg>
      ) : null}

      {/* counter */}
      {count > 0 ? (
        <div
          style={{
            position: 'absolute',
            left: 70,
            top: 880,
            width: 940,
            height: 300,
            borderRadius: 32,
            background: 'linear-gradient(180deg, rgba(21,22,26,0.92), rgba(11,11,14,0.92))',
            border: '2px solid rgba(255,255,255,0.12)',
            boxShadow: `0 30px 80px rgba(0,0,0,0.6), 0 0 80px ${C.amber}22`,
            textAlign: 'center',
            opacity: Math.min(1, count * 1.5),
            transform: `scale(${0.9 + 0.1 * count})`,
          }}
        >
          <div style={{ marginTop: 34, lineHeight: '120px' }}>
            <Counter t={t} start={five} from={0} to={5000000000} dur={0.85} size={96} color={C.amber} />
          </div>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 44, letterSpacing: '0.14em', color: C.white, marginTop: 14 }}>WIGGLES PER SECOND</div>
        </div>
      ) : null}

      {/* labels */}
      <div style={{ position: 'absolute', left: lerp(360, 70, m), top: lerp(560, 366, m), opacity: Math.min(1, pop(t, wifi) * 1.5), transform: `scale(${0.6 + 0.4 * pop(t, wifi)})`, transformOrigin: 'left center' }}>
        <Tag x={0} y={0} color={C.amber} size={40}>
          Wi-Fi
        </Tag>
      </div>
      <div style={{ position: 'absolute', left: 850, top: 366, opacity: Math.min(1, pop(t, five + 0.85) * 1.5), transform: `scale(${0.6 + 0.4 * pop(t, five + 0.85)})`, transformOrigin: 'right center' }}>
        <Tag x={0} y={0} size={40}>
          <span style={{ textTransform: 'none' }}>5 GHz</span>
        </Tag>
      </div>
    </Camera>
  );
};
