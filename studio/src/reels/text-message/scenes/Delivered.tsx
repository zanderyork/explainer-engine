import React from 'react';
import { AbsoluteFill } from 'remotion';
import { pop, ramp } from '../../../lib';
import { Camera } from '../../../components/Stage';
import { C, SANS } from '../../../theme';
import type { SceneProps } from '../parts';
import { T } from '../timing';
import { ChatPhone, Specks, clamp01, ease, lerp } from '../parts/chatPhone';
import { Comet, RouteStop, along, fractionAt, polyD, type Pt } from '../parts/chatRoute';
import { HOOK_PHONE, hookTilt } from './Hook';

/**
 * Lines 23-24, the callback. "So that tiny Delivered means your words just crossed the Atlantic as light.
 * Send this to a friend. It'll take the same trip."
 * The hook's phone again -> push in on "Delivered" -> the whole route lights up around the phone
 * -> share sheet, pick a friend, Send, and the route runs again.
 */

// The route: an arch around the phone, PHONE bottom-left to LONDON bottom-right.
const RC: Pt = [540, 1130];
const RX = 420;
const RY = 742;
const N = 120;
const ARCH: Pt[] = Array.from({ length: N + 1 }, (_, i) => {
  const th = Math.PI * (1 - i / N);
  const c = Math.cos(th);
  const s = Math.sin(th);
  return [RC[0] + RX * Math.sign(c) * Math.sqrt(Math.abs(c)), RC[1] - RY * Math.sqrt(Math.max(0, s))] as Pt;
});
const STOP_I = [0, 20, 60, 100, 120];
const STOP_F = STOP_I.map((i) => fractionAt(ARCH, i));

const FRIENDS: { name: string; a: string; b: string }[] = [
  { name: 'Sam', a: '#A9B0C0', b: '#666D7E' },
  { name: 'Mia', a: '#B79AE0', b: '#7654AE' },
  { name: 'Leo', a: '#7CC3CF', b: '#3B8292' },
  { name: 'Ava', a: '#D79AB4', b: '#A35878' },
  { name: 'Dan', a: '#93A4E6', b: '#4E60A8' },
];

/** The share sheet, in the phone's design units. Slides up over the keyboard. */
const ShareSheet: React.FC<{ up: number; pick: number; press: number; sent: number }> = ({ up, pick, press, sent }) => {
  const top = 316;
  const slot = 70;
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        top,
        width: 378,
        height: 714 - top,
        transform: `translateY(${(1 - up) * 420}px)`,
        borderRadius: '28px 28px 0 0',
        background: 'linear-gradient(180deg,#2B2D37 0%,#1D1E25 40%,#17181D 100%)',
        boxShadow: '0 -18px 40px rgba(0,0,0,0.6), inset 0 1.5px 0 rgba(255,255,255,0.16)',
      }}
    >
      <div style={{ position: 'absolute', left: (378 - 44) / 2, top: 8, width: 44, height: 5, borderRadius: 3, background: 'rgba(255,255,255,0.3)' }} />
      {FRIENDS.map((f, i) => {
        const cx = 14 + slot * i + slot / 2;
        const on = i === 0 ? pick : 0;
        return (
          <React.Fragment key={f.name}>
            <div
              style={{
                position: 'absolute',
                left: cx - 29,
                top: 24,
                width: 58,
                height: 58,
                borderRadius: 29,
                background: `linear-gradient(160deg, ${f.a}, ${f.b})`,
                boxShadow: `inset 0 1.5px 0 rgba(255,255,255,0.35), 0 4px 10px rgba(0,0,0,0.4)${on > 0.01 ? `, 0 0 0 ${3 * Math.min(1, on)}px #1D1E25, 0 0 0 ${6.5 * Math.min(1, on)}px ${C.blue}, 0 0 22px ${C.blue}` : ''}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontFamily: SANS,
                fontWeight: 600,
                fontSize: 27,
                color: '#fff',
                transform: `scale(${1 + 0.1 * Math.sin(Math.PI * clamp01(on))})`,
                opacity: i === 0 ? 1 : 1 - 0.45 * clamp01(pick),
              }}
            >
              {f.name[0]}
            </div>
            {on > 0.01 ? (
              <div style={{ position: 'absolute', left: cx + 9, top: 60, width: 24, height: 24, borderRadius: 12, background: C.blue, border: '2.5px solid #1D1E25', boxSizing: 'border-box', transform: `scale(${on})` }}>
                <svg width={19} height={19} viewBox="0 0 19 19">
                  <path d="M5 9.8 L8.3 13 L14 6.6" fill="none" stroke="#fff" strokeWidth={2.4} strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </div>
            ) : null}
            <div style={{ position: 'absolute', left: cx - slot / 2, top: 88, width: slot, textAlign: 'center', fontFamily: SANS, fontWeight: i === 0 && pick > 0.5 ? 600 : 400, fontSize: 18.5, color: i === 0 && pick > 0.5 ? '#fff' : 'rgba(255,255,255,0.72)' }}>{f.name}</div>
          </React.Fragment>
        );
      })}
      <div
        style={{
          position: 'absolute',
          left: 20,
          top: 126,
          width: 338,
          height: 52,
          borderRadius: 26,
          background: `linear-gradient(180deg, ${sent > 0.5 ? '#8DB8FF' : '#6CA5FF'} 0%, ${C.blue} 55%, #3672EE 100%)`,
          boxShadow: `0 0 ${14 + 36 * sent}px rgba(76,141,255,${0.45 + 0.4 * sent}), 0 6px 14px rgba(0,0,0,0.45), inset 0 1.5px 0 rgba(255,255,255,0.4)`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 9,
          fontFamily: SANS,
          fontWeight: 700,
          fontSize: 23,
          color: '#fff',
          transform: `scale(${1 - 0.09 * press})`,
          opacity: 0.55 + 0.45 * clamp01(pick),
        }}
      >
        {sent > 0.5 ? 'Sent' : 'Send'}
        <svg width={22} height={22} viewBox="0 0 22 22">
          {sent > 0.5 ? (
            <path d="M4 11.5 L9 16.5 L18 6" fill="none" stroke="#fff" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" />
          ) : (
            <path d="M11 18 V4.5 M5 10.2 L11 4.2 L17 10.2" fill="none" stroke="#fff" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" />
          )}
        </svg>
      </div>
    </div>
  );
};

export const Delivered: React.FC<SceneProps> = ({ t, from, to }) => {
  const delivered = T.inLine(23, 'Delivered');
  const words = T.inLine(23, 'words');
  const crossed = T.inLine(23, 'crossed');
  const atlantic = T.inLine(23, 'Atlantic');
  const light = T.inLine(23, 'light');
  const send = T.inLine(24, 'Send');
  const friend = T.inLine(24, 'friend');
  const same = T.inLine(24, 'same');

  // phone: as in the hook -> pushed in on "Delivered" -> pulled back inside the route
  const push = ease(ramp(t, delivered - 0.04, delivered + 0.42));
  const back = ease(ramp(t, crossed - 0.12, crossed + 0.4));
  const creep = ramp(t, delivered + 0.4, crossed);
  const A = HOOK_PHONE;
  const B = { x: 140 - 14 * creep, y: 252 - 22 * creep, w: 800 + 28 * creep };
  const D = { x: 240, y: 496, w: 600 };
  const px = lerp(lerp(A.x, B.x, push), D.x, back);
  const py = lerp(lerp(A.y, B.y, push), D.y, back);
  const pw = lerp(lerp(A.w, B.w, push), D.w, back);
  const rest = hookTilt(1);
  const flat = 1 - push;
  const tilt: [number, number, number] = [rest[0] * flat, rest[1] * flat, rest[2] * flat];
  const maskTop = lerp(306, 332, push * (1 - back));
  const wordsGlow = Math.sin(Math.PI * ramp(t, words, words + 0.5));

  // route
  const drawP = ease(ramp(t, crossed, crossed + 0.42));
  const drawn = Math.round(drawP * N);
  const run1 = ramp(t, atlantic - 0.12, light);
  const p1 = lerp(run1, ease(run1), 0.35);
  const run2 = ramp(t, same + 0.1, same + 0.95);
  const p2 = lerp(run2, ease(run2), 0.35);
  const lit1 = Math.round(p1 * N);
  const bloom1 = ramp(t, light, light + 0.6);
  const bloom2 = ramp(t, same + 0.95, same + 1.5);
  const tStop1 = (f: number) => atlantic - 0.12 + f * (light - (atlantic - 0.12));
  const tStop2 = (f: number) => same + 0.1 + f * 0.85;

  // share sheet
  const upR = ramp(t, send, send + 0.36);
  const up = 1 - Math.pow(1 - upR, 3);
  const pick = pop(t, friend);
  const press = Math.sin(Math.PI * ramp(t, same, same + 0.26));
  const sent = ramp(t, same + 0.1, same + 0.3);

  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.03} origin={[540, 800]}>
      <Specks t={t} x={40} y={340} w={1000} h={940} n={28} seed={21} color={back > 0.5 ? '#FFE2A8' : '#BFD6FF'} />

      {/* ===== the route, behind the phone ===== */}
      {t >= crossed ? (
        <>
          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
            <path d={polyD(ARCH.slice(0, drawn + 1))} fill="none" stroke="rgba(255,255,255,0.26)" strokeWidth={5} strokeDasharray="4 15" strokeLinecap="round" />
            {lit1 > 0 ? (
              <>
                <path d={polyD(ARCH.slice(0, lit1 + 1))} fill="none" stroke={C.amber} strokeWidth={26} strokeLinecap="round" opacity={0.16 + 0.05 * Math.sin(t * 4)} />
                <path d={polyD(ARCH.slice(0, lit1 + 1))} fill="none" stroke={C.amber} strokeWidth={7} strokeLinecap="round" />
                <path d={polyD(ARCH.slice(0, lit1 + 1))} fill="none" stroke="#FFF1CC" strokeWidth={2.5} strokeLinecap="round" />
              </>
            ) : null}
            {/* light keeps flowing along the lit route */}
            {p1 >= 1
              ? [0, 1, 2, 3, 4, 5].map((i) => {
                  const q = (t * 0.22 + i / 6) % 1;
                  const [x, y] = along(ARCH, q);
                  return <circle key={i} cx={x} cy={y} r={5} fill="#FFF6DC" opacity={0.75 * Math.sin(Math.PI * q)} />;
                })
              : null}
          </svg>
          {STOP_I.map((idx, i) => {
            const f = STOP_F[i];
            const first = pop(t, tStop1(f) - 0.03);
            const again = t >= same ? 0.9 * Math.sin(Math.PI * ramp(t, tStop2(f) - 0.04, tStop2(f) + 0.34)) : 0;
            const lit = first >= 1 || t > tStop1(f) + 0.5 ? 1 + again + Math.max(0, first - 1) : first;
            return <RouteStop key={i} i={i} x={ARCH[idx][0]} y={ARCH[idx][1]} r={i === 2 ? 46 : 52} enter={pop(t, crossed + 0.06 + 0.07 * i)} lit={lit} labelSize={28} labelDy={i === 2 ? 54 : 62} />;
          })}
          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
            <defs>
              <radialGradient id="dl-bloom" cx="0.5" cy="0.5" r="0.5">
                <stop offset="0" stopColor="#FFFFFF" />
                <stop offset="0.25" stopColor="#FFE7B0" stopOpacity="0.9" />
                <stop offset="0.5" stopColor={C.amber} stopOpacity="0.5" />
                <stop offset="1" stopColor={C.amber} stopOpacity="0" />
              </radialGradient>
            </defs>
            {run1 > 0 && run1 < 1 ? <Comet pts={ARCH} p={p1} len={0.16} size={1.15} id="dl-c1" /> : null}
            {run2 > 0 && run2 < 1 ? <Comet pts={ARCH} p={p2} len={0.16} size={1.15} id="dl-c2" /> : null}
            {[bloom1, bloom2].map((b, i) =>
              b > 0 && b < 1 ? (
                <g key={i}>
                  <circle cx={ARCH[N][0]} cy={ARCH[N][1]} r={70 + 190 * b} fill="url(#dl-bloom)" opacity={1 - b * b} />
                  <circle cx={ARCH[N][0]} cy={ARCH[N][1]} r={52 + 150 * b} fill="none" stroke="#FFE7B0" strokeWidth={7 * (1 - b) + 1} opacity={1 - b} />
                </g>
              ) : null,
            )}
          </svg>
        </>
      ) : null}

      {/* ===== the phone from the hook ===== */}
      <AbsoluteFill
        style={{
          WebkitMaskImage: `linear-gradient(to bottom, transparent ${maskTop}px, #000 ${maskTop + 26}px, #000 1232px, transparent 1292px)`,
          maskImage: `linear-gradient(to bottom, transparent ${maskTop}px, #000 ${maskTop + 26}px, #000 1232px, transparent 1292px)`,
        }}
      >
        <ChatPhone
          x={px}
          y={py}
          w={pw}
          tilt={tilt}
          send={1}
          delivered={1}
          highlight={pop(t, delivered)}
          bubbleGlow={0.35 + 0.65 * wordsGlow}
          halo={1}
          haloColor={back > 0.5 ? C.amber : C.blue}
        >
          {t >= send ? <ShareSheet up={up} pick={pick} press={press} sent={sent} /> : null}
        </ChatPhone>
      </AbsoluteFill>
    </Camera>
  );
};
