import React from 'react';
import { AbsoluteFill } from 'remotion';
import { pop, ramp } from '../../../lib';
import { Camera } from '../../../components/Stage';
import { C, MONO, SANS } from '../../../theme';
import { Packet, Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';
import { Bubble, ChatPhone, G, MSG, PHONE_W, Specks, clamp01, ease, lerp, rnd } from '../parts/chatPhone';

/**
 * Line 5. "First, your phone locks the message, so only their phone can open it."
 * Macro of the blue bubble -> its text scrambles, it becomes THE MESSAGE (amber, padlocked)
 * -> Sam's phone appears holding the only key.
 */

const GLYPHS = 'x9$Kq#2@&%Z7!?<>*+=W4';
const BW = 860; // the macro bubble
const KM = BW / G.outW; // macro scale of the bubble
const BH = G.bubH * KM;
const KB = 2.2; // scale of the out-of-focus phone behind it
const PK = 2.6; // packet scale
const PAD_DX = -85 * PK; // padlock centre inside the packet, from the packet's centre

/** A key, pointing up-left. Drawn in a 100 x 100 box. */
const Key: React.FC<{ x: number; y: number; size: number; scale: number; t: number }> = ({ x, y, size, scale, t }) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 100 100"
    style={{
      position: 'absolute',
      left: x - size / 2,
      top: y - size / 2,
      overflow: 'visible',
      transform: `scale(${scale}) rotate(${-6 + 4 * Math.sin(t * 2.2)}deg)`,
      filter: `drop-shadow(0 0 ${14 + 6 * Math.sin(t * 5)}px ${C.blue}) drop-shadow(0 0 40px rgba(76,141,255,0.75)) drop-shadow(0 10px 14px rgba(0,0,0,0.6))`,
    }}
  >
    <defs>
      <linearGradient id="lk-key" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#FFFFFF" />
        <stop offset="0.55" stopColor="#D5E4FF" />
        <stop offset="1" stopColor="#8FB6FF" />
      </linearGradient>
    </defs>
    <g transform="rotate(-45 50 50)">
      {/* shaft and teeth (pointing left), bow on the right */}
      <rect x={4} y={44} width={56} height={12} rx={5} fill="url(#lk-key)" />
      <rect x={8} y={54} width={9} height={17} rx={2.5} fill="url(#lk-key)" />
      <rect x={22} y={54} width={9} height={12} rx={2.5} fill="url(#lk-key)" />
      <circle cx={74} cy={50} r={17} fill="none" stroke="url(#lk-key)" strokeWidth={11} />
    </g>
  </svg>
);

export const Lock: React.FC<SceneProps> = ({ t, from, to }) => {
  const locks = T.inLine(5, 'locks');
  const their = T.inLine(5, 'their');
  const open = T.inLine(5, 'open');

  const intro = ease(ramp(t, from, from + 0.15));
  const morph = ease(ramp(t, locks + 0.36, locks + 0.6));
  const snapT = locks + 0.6;
  const snap = pop(t, snapT);
  const up = ease(ramp(t, their - 0.12, their + 0.28));
  const cy = lerp(800, 566, up) + (morph > 0 ? 6 * Math.sin((t - locks) * 1.7) : 0);
  const cx = 540;

  // the macro bubble and the blurred phone it belongs to
  const bx = cx - BW / 2;
  const by = cy - BH / 2;
  const phoneW = PHONE_W * KB;
  const phoneX = 540 - phoneW / 2;
  const phoneY = lerp(800, 720, up) - (11 + G.outY + G.bubH / 2) * KB;

  // scramble, character by character
  const chars = MSG.split('').map((ch, i) => {
    const at = locks + 0.02 + i * 0.016;
    if (t < at || ch === ' ') return { ch, mono: false };
    const g = GLYPHS[Math.floor(rnd(i * 13 + Math.floor((t - at) * 16)) * GLYPHS.length)];
    return { ch: g, mono: true };
  });
  const amber = ramp(t, locks + 0.04, locks + 0.4);

  // bubble -> packet
  const w = lerp(BW, 300 * PK, morph);
  const h = lerp(BH, 140 * PK, morph);
  const rad = lerp(BH * 0.46, 26 * PK, morph);
  const bump = 1 + 0.07 * Math.sin(Math.PI * ramp(t, snapT, snapT + 0.28));
  const ring = ramp(t, snapT, snapT + 0.6);
  const ring2 = ramp(t, snapT + 0.12, snapT + 0.75);

  // Sam's phone and the key
  const sam = pop(t, their);
  const keyIn = pop(t, their + 0.12);
  const link = ramp(t, open, open + 0.3);
  const only = pop(t, open + 0.12);
  const SX = 752;
  const SY = 846;
  const SWD = 236;
  const keyX = 650;
  const keyY = 968;
  const padX = cx + PAD_DX;
  const padY = cy + 6;
  // dashed link, key tip -> padlock
  const p0: [number, number] = [keyX - 74, keyY - 72];
  const p1: [number, number] = [padX + 150, padY + 300];
  const p2: [number, number] = [padX + 14, padY + 66];
  const linkPts = Array.from({ length: 41 }, (_, i) => {
    const u = (i / 40) * link;
    const v = 1 - u;
    return [v * v * p0[0] + 2 * v * u * p1[0] + u * u * p2[0], v * v * p0[1] + 2 * v * u * p1[1] + u * u * p2[1]];
  });
  const linkD = linkPts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(' ');

  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.05} origin={[540, 800]}>
      <AbsoluteFill style={{ transform: `scale(${lerp(1.12, 1, intro)})`, transformOrigin: '540px 800px' }}>
        {/* the phone the bubble lives on, out of focus */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            opacity: lerp(0.7, 0.22, morph),
            WebkitMaskImage: 'linear-gradient(to bottom, transparent 330px, #000 420px, #000 1150px, transparent 1290px)',
            maskImage: 'linear-gradient(to bottom, transparent 330px, #000 420px, #000 1150px, transparent 1290px)',
          }}
        >
          <ChatPhone x={phoneX} y={phoneY} w={phoneW} bubble={0} delivered={0} send={1} blur={lerp(5, 11, morph)} halo={0} />
        </div>
        <Specks t={t} x={40} y={340} w={1000} h={940} n={30} seed={5} color={morph > 0.5 ? '#FFE2A8' : '#BFD6FF'} />

        {/* glow behind the subject */}
        <div
          style={{
            position: 'absolute',
            left: cx - 560,
            top: cy - 330,
            width: 1120,
            height: 660,
            borderRadius: 330,
            background: `radial-gradient(ellipse at center, ${amber > 0.5 ? 'rgba(245,180,55,0.34)' : 'rgba(76,141,255,0.34)'} 0%, rgba(0,0,0,0) 66%)`,
          }}
        />

        {/* pulse rings as the padlock snaps shut */}
        <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
          {[ring, ring2].map((r, i) =>
            r > 0 && r < 1 ? (
              <g key={i}>
                <circle cx={padX} cy={padY} r={70 + 420 * r} fill="none" stroke={C.amber} strokeWidth={26} opacity={(1 - r) * 0.2} />
                <circle cx={padX} cy={padY} r={70 + 420 * r} fill="none" stroke="#FFE7B0" strokeWidth={7 * (1 - r) + 1} opacity={1 - r} />
              </g>
            ) : null,
          )}
        </svg>

        {/* the bubble, scrambling and changing shape */}
        {morph < 1 ? (
          <Bubble
            x={cx - w / 2}
            y={cy - h / 2}
            w={w}
            h={h}
            side="out"
            fontSize={G.font * KM}
            amber={amber}
            glow={0.7}
            opacity={1 - ramp(morph, 0.45, 1)}
            style={morph > 0 ? { borderRadius: rad } : undefined}
          >
            <span style={{ opacity: 1 - ramp(morph, 0, 0.55), display: 'inline-flex', alignItems: 'baseline' }}>
              {chars.map((c, i) =>
                c.mono ? (
                  <span key={i} style={{ fontFamily: MONO, fontWeight: 700, fontSize: 58, width: 37, textAlign: 'center', display: 'inline-block' }}>
                    {c.ch}
                  </span>
                ) : (
                  <span key={i} style={{ whiteSpace: 'pre' }}>
                    {c.ch}
                  </span>
                ),
              )}
            </span>
          </Bubble>
        ) : null}

        {/* THE MESSAGE */}
        {morph > 0 ? (
          <Packet x={cx} y={cy} scale={PK * lerp(0.92, 1, morph) * bump} opacity={ramp(morph, 0.25, 0.85)} tag={0} open={clamp01(1 - snap) - 0.12 * Math.max(0, snap - 1)} glow={1 + 0.8 * (1 - ramp(t, snapT, snapT + 0.5))} rotate={1.2 * Math.sin((t - locks) * 1.3)} />
        ) : null}

        <Tag x={cx + w / 2 - 318} y={cy - (h / 2) * (morph > 0 ? bump : 1) - 44} size={32}>
          Your phone
        </Tag>

        {/* the link from the key to the padlock */}
        {link > 0 ? (
          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
            <path d={linkD} fill="none" stroke="rgba(8,10,16,0.85)" strokeWidth={12} strokeLinecap="round" />
            <path d={linkD} fill="none" stroke="#EAF2FF" strokeWidth={5} strokeLinecap="round" strokeDasharray="4 15" strokeDashoffset={-((t * 60) % 19)} />
            {link >= 1 ? (
              <>
                <circle cx={padX} cy={padY + 4} r={84 + 6 * Math.sin(t * 6)} fill="none" stroke="#EAF2FF" strokeWidth={5} strokeDasharray="4 13" opacity={0.95} />
                <circle cx={padX} cy={padY + 4} r={84} fill="none" stroke={C.blue} strokeWidth={16} opacity={0.25} />
              </>
            ) : null}
          </svg>
        ) : null}

        {/* Sam's phone, holding the key */}
        {sam > 0.001 ? (
          <>
            <div style={{ position: 'absolute', inset: 0, transform: `scale(${sam})`, transformOrigin: `${SX + SWD / 2}px ${SY + 300}px`, opacity: Math.min(1, sam * 2) }}>
              <ChatPhone x={SX} y={SY} w={SWD} view="blank" tilt={[5, -16, 3]} halo={1.6}>
                <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 40%, #3D6FD6 0%, #1B3270 42%, #0B1226 100%)' }} />
                <div style={{ position: 'absolute', left: 119, top: 210, width: 140, height: 140, borderRadius: 70, background: 'linear-gradient(160deg,#C3C9D6,#737A8C)', boxShadow: '0 0 70px rgba(120,170,255,0.9), inset 0 4px 0 rgba(255,255,255,0.4)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <span style={{ fontFamily: SANS, fontWeight: 600, fontSize: 74, color: '#fff' }}>S</span>
                </div>
                <div style={{ position: 'absolute', left: 0, top: 366, width: 378, textAlign: 'center', fontFamily: SANS, fontWeight: 600, fontSize: 52, color: '#fff' }}>Sam</div>
              </ChatPhone>
            </div>
            <Tag x={SX - 16} y={SY - 72} size={30} opacity={Math.min(1, sam * 1.5)}>
              Sam&apos;s phone
            </Tag>
            <Key x={keyX} y={keyY} size={200} scale={keyIn} t={t} />
          </>
        ) : null}

        {only > 0.001 ? (
          <div style={{ position: 'absolute', left: 0, top: 0, transform: `scale(${lerp(0.7, 1, only)})`, transformOrigin: '300px 1180px', opacity: Math.min(1, only * 1.6) }}>
            <Tag x={64} y={1150} size={34} color="#CFE0FF">
              Only this key opens it
            </Tag>
          </div>
        ) : null}
      </AbsoluteFill>
    </Camera>
  );
};
