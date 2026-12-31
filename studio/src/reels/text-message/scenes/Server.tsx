import React from 'react';
import { pop, ramp, typed } from '../../../lib';
import { Camera } from '../../../components/Stage';
import { Stamp } from '../../../components/Kit';
import { C, MONO, SANS } from '../../../theme';
import { T } from '../timing';
import { Packet, Padlock, type SceneProps } from '../parts';
import { PopTag, lerp, rnd, smooth } from '../parts/seaUtil';

/**
 * Line 14, the white section. Front elevation of a rack server with a scanner slot.
 * "Along the way, a server reads the address, but not the message."
 */

// rack geometry (front elevation)
const RX = 100;
const RW = 880;
const RY = 468;
const RH = 706;
const EAR = 44;
const SLOT_Y = 676;
const SLOT_H = 326;
const PY = SLOT_Y + SLOT_H / 2 + 22; // packet centre: the address tag sticks up above the tile
const REST_X = 668;
const S = 1.3; // packet scale

const LED: React.FC<{ x: number; y: number; color: string; on: number; r?: number }> = ({ x, y, color, on, r = 5 }) => (
  <>
    <circle cx={x} cy={y} r={r * 2.6} fill={color} opacity={0.35 * on} filter="url(#sv-b4)" />
    <circle cx={x} cy={y} r={r} fill={on > 0.5 ? color : '#2A2D33'} stroke="#0B0C0F" strokeWidth={1} />
    <circle cx={x - r * 0.3} cy={y - r * 0.3} r={r * 0.3} fill="#fff" opacity={0.6 * on} />
  </>
);

const Screw: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <g transform={`translate(${x} ${y})`}>
    <circle r={11} fill="url(#sv-screw)" stroke="#0E0F12" strokeWidth={1.5} />
    <line x1={-6} y1={-3} x2={6} y2={3} stroke="#15161A" strokeWidth={2.5} strokeLinecap="round" />
  </g>
);

export const Server: React.FC<SceneProps> = ({ t, from, to }) => {
  const tServer = T.inLine(14, 'server');
  const tReads = T.inLine(14, 'reads');
  const tAddress = T.inLine(14, 'address');
  const tBut = T.inLine(14, 'but');
  const tNot = T.inLine(14, 'not');
  const tMessage = T.inLine(14, 'message');

  // the message: drifts in, snaps into the scanner on "server", leaves on "message"
  const arrive = pop(t, tServer);
  const approach = lerp(-230, 10, smooth(ramp(t, from, tServer)));
  const leaving = ramp(t, tMessage, to);
  const leave = Math.pow(leaving, 2) * 125;
  const px = lerp(approach, REST_X, arrive) + leave;

  // scanner
  const lamp = ramp(t, tReads, tReads + 0.15);
  const sweep = ramp(t, tAddress, tAddress + 0.3);
  const read = pop(t, tAddress + 0.28);
  const sweep2 = ramp(t, tBut, tNot);
  const denied = t >= tNot ? 1 : 0;
  const shakeAge = t - tNot;
  const shake = shakeAge >= 0 ? Math.sin(shakeAge * 46) * Math.exp(-shakeAge * 4.2) : 0;
  const redFlash = shakeAge >= 0 ? Math.exp(-shakeAge * 3) : 0;
  const stampP = ramp(t, tNot + 0.06, tNot + 0.2);

  // address tag, in packet-local pixels (same box as Packet's own tag)
  const tagScale = 1 + 0.2 * read * (1 - ramp(t, tMessage, tMessage + 0.2));
  const tagLeft = px - 150 * S + 28 * S;
  const tagTop = PY - 70 * S - 30 * S;
  const tagW = 262 * S;
  const tagH = 46 * S;

  const slotGlow = denied ? `rgba(255,90,79,${0.25 + 0.5 * redFlash})` : `rgba(76,141,255,${0.2 + 0.45 * lamp})`;
  const stripColor = denied ? C.red : read > 0.5 ? C.green : C.blue;

  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.05} origin={[540, 820]}>
      {/* the line it travels on */}
      <div style={{ position: 'absolute', left: 0, top: PY + 4, width: 1080, height: 6, borderRadius: 3, background: 'linear-gradient(90deg, #E7A01F, #F5B437 50%, #E7A01F)', opacity: 0.9 }} />

      <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
        <defs>
          <linearGradient id="sv-body" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#50545E" />
            <stop offset="6%" stopColor="#3A3D46" />
            <stop offset="60%" stopColor="#2A2C33" />
            <stop offset="100%" stopColor="#1B1C21" />
          </linearGradient>
          <linearGradient id="sv-ear" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#5B606B" />
            <stop offset="50%" stopColor="#434751" />
            <stop offset="100%" stopColor="#2C2F36" />
          </linearGradient>
          <linearGradient id="sv-bay" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#383B44" />
            <stop offset="100%" stopColor="#1D1F24" />
          </linearGradient>
          <linearGradient id="sv-slot" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#020305" />
            <stop offset="35%" stopColor="#0B0D12" />
            <stop offset="100%" stopColor="#151821" />
          </linearGradient>
          <radialGradient id="sv-screw" cx="35%" cy="30%">
            <stop offset="0%" stopColor="#AEB4C0" />
            <stop offset="100%" stopColor="#4A4E58" />
          </radialGradient>
          <pattern id="sv-holes" width={12} height={12} patternUnits="userSpaceOnUse">
            <circle cx={6} cy={6} r={2.6} fill="#0C0D10" />
          </pattern>
          <pattern id="sv-vent" width={30} height={20} patternUnits="userSpaceOnUse">
            <rect x={3} y={5} width={24} height={9} rx={4.5} fill="#07080A" />
            <rect x={3} y={13} width={24} height={1.5} rx={0.75} fill="rgba(255,255,255,0.12)" />
          </pattern>
          <filter id="sv-b4" x="-100%" y="-100%" width="300%" height="300%">
            <feGaussianBlur stdDeviation="4" />
          </filter>
          <filter id="sv-b16" x="-50%" y="-100%" width="200%" height="300%">
            <feGaussianBlur stdDeviation="16" />
          </filter>
          <clipPath id="sv-slotclip">
            <rect x={RX + EAR + 8} y={SLOT_Y} width={RW - 2 * EAR - 16} height={SLOT_H} rx={14} />
          </clipPath>
        </defs>

        {/* shadow on the floor */}
        <ellipse cx={540} cy={RY + RH + 22} rx={RW / 2 + 10} ry={26} fill="#000" opacity={0.3} filter="url(#sv-b16)" />
        <rect x={RX + 14} y={RY + 26} width={RW - 28} height={RH} rx={22} fill="#000" opacity={0.3} filter="url(#sv-b16)" />

        {/* chassis and rack ears */}
        <rect x={RX} y={RY} width={RW} height={RH} rx={20} fill="url(#sv-body)" stroke="#0D0E11" strokeWidth={2} />
        <rect x={RX + 3} y={RY + 3} width={RW - 6} height={4} rx={2} fill="#fff" opacity={0.28} />
        <rect x={RX + 3} y={RY + RH - 8} width={RW - 6} height={5} rx={2} fill="#000" opacity={0.4} />
        {[RX, RX + RW - EAR].map((x) => (
          <g key={x}>
            <rect x={x} y={RY} width={EAR} height={RH} rx={14} fill="url(#sv-ear)" stroke="#0D0E11" strokeWidth={2} />
            {[RY + 46, RY + RH / 2, RY + RH - 46].map((y) => (
              <Screw key={y} x={x + EAR / 2} y={y} />
            ))}
          </g>
        ))}

        {/* drive bays, two rows */}
        {Array.from({ length: 12 }, (_, i) => {
          const col = i % 6;
          const row = Math.floor(i / 6);
          const bw = 121;
          const x = RX + EAR + 16 + col * (bw + 10);
          const y = RY + 22 + row * 86;
          const busy = Math.sin(t * (9 + rnd(i) * 14) + i * 2.1) > 0.1 ? 1 : 0.15;
          const ok = Math.sin(t * 2.2 + i) > -0.92 ? 1 : 0.2;
          return (
            <g key={i}>
              <rect x={x} y={y} width={bw} height={76} rx={7} fill="url(#sv-bay)" stroke="#0B0C0F" strokeWidth={1.5} />
              <rect x={x + 2} y={y + 2} width={bw - 4} height={2} rx={1} fill="#fff" opacity={0.14} />
              <rect x={x + 10} y={y + 12} width={62} height={52} rx={4} fill="url(#sv-holes)" />
              <rect x={x + 80} y={y + 10} width={8} height={56} rx={3} fill="#15161A" stroke="rgba(255,255,255,0.1)" strokeWidth={1} />
              <LED x={x + 104} y={y + 24} color={C.green} on={ok} />
              <LED x={x + 104} y={y + 50} color={C.amber} on={busy} />
            </g>
          );
        })}

        {/* scanner slot */}
        <rect x={RX + EAR + 8} y={SLOT_Y} width={RW - 2 * EAR - 16} height={SLOT_H} rx={14} fill="url(#sv-slot)" stroke="#000" strokeWidth={3} />
        <g clipPath="url(#sv-slotclip)">
          <rect x={RX} y={SLOT_Y} width={RW} height={26} fill="#000" opacity={0.7} filter="url(#sv-b4)" />
          {/* lamp strip along the top of the slot */}
          <rect x={RX + EAR + 40} y={SLOT_Y + 12} width={RW - 2 * EAR - 80} height={7} rx={3.5} fill={stripColor} opacity={0.35 + 0.65 * Math.max(lamp, denied)} />
          <rect x={RX + EAR + 20} y={SLOT_Y - 10} width={RW - 2 * EAR - 40} height={90} fill={slotGlow} filter="url(#sv-b16)" />
          {/* running chevrons on the floor of the slot */}
          {Array.from({ length: 16 }, (_, i) => {
            const x = RX + EAR + ((i * 56 + t * 90) % 896);
            return (
              <path
                key={i}
                d={`M${x} ${SLOT_Y + SLOT_H - 34} l12 10 l-12 10`}
                fill="none"
                stroke="#fff"
                strokeWidth={3}
                strokeLinecap="round"
                strokeLinejoin="round"
                opacity={0.16}
              />
            );
          })}
          <rect x={RX} y={SLOT_Y + SLOT_H - 9} width={RW} height={9} fill="#2B2F3A" />
        </g>
        <rect x={RX + EAR + 8} y={SLOT_Y} width={RW - 2 * EAR - 16} height={SLOT_H} rx={14} fill="none" stroke="rgba(255,255,255,0.14)" strokeWidth={1.5} />

        {/* lower panel: vents, read-out, ports, power */}
        <rect x={RX + EAR + 16} y={SLOT_Y + SLOT_H + 22} width={258} height={108} rx={8} fill="url(#sv-vent)" />
        <rect x={RX + EAR + 292} y={SLOT_Y + SLOT_H + 26} width={300} height={100} rx={10} fill="#06080A" stroke="#000" strokeWidth={2} />
        <rect x={RX + EAR + 292} y={SLOT_Y + SLOT_H + 26} width={300} height={100} rx={10} fill="none" stroke="rgba(255,255,255,0.12)" strokeWidth={1} />
        {[0, 1].map((i) => {
          const x = RX + EAR + 614 + i * 62;
          const y = SLOT_Y + SLOT_H + 42;
          return (
            <g key={i}>
              <rect x={x} y={y} width={50} height={40} rx={5} fill="#08090B" stroke="#55596380" strokeWidth={2} />
              <rect x={x + 8} y={y + 26} width={34} height={8} rx={2} fill="#1C1E24" />
              <LED x={x + 14} y={y + 60} color={C.green} on={Math.sin(t * (17 + i * 6) + i) > 0 ? 1 : 0.2} r={4.5} />
              <LED x={x + 36} y={y + 60} color={C.amber} on={Math.sin(t * (23 + i * 5) + 2) > 0.2 ? 1 : 0.2} r={4.5} />
            </g>
          );
        })}
        <g transform={`translate(${RX + RW - EAR - 44} ${SLOT_Y + SLOT_H + 76})`}>
          <circle r={24} fill="#15161A" stroke="#000" strokeWidth={2} />
          <circle r={18} fill="none" stroke={C.green} strokeWidth={3} opacity={0.75 + 0.25 * Math.sin(t * 3)} />
          <circle r={18} fill="none" stroke={C.green} strokeWidth={8} opacity={0.3} filter="url(#sv-b4)" />
          <path d="M0 -10 V-1 M-7 -6 a9 9 0 1 0 14 0" fill="none" stroke="#DDE2EA" strokeWidth={2.5} strokeLinecap="round" />
        </g>
      </svg>

      {/* read-out on the front panel */}
      <div
        style={{
          position: 'absolute',
          left: RX + EAR + 292,
          top: SLOT_Y + SLOT_H + 26,
          width: 300,
          height: 100,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontFamily: MONO,
          fontWeight: 700,
          fontSize: 34,
          color: read > 0 ? C.green : '#6F7786',
          textShadow: read > 0 ? `0 0 14px ${C.green}` : 'none',
        }}
      >
        {read > 0 ? typed('TO: LONDON', t, tAddress + 0.28, 45) : `SCAN${'.'.repeat(1 + (Math.floor(t * 4) % 3))}`}
      </div>

      {/* THE MESSAGE, with our own copy of its address tag and padlock so they can react */}
      <Packet x={px} y={PY} scale={S} tag={0} glow={0.7} />
      <div style={{ position: 'absolute', left: px - 150, top: PY - 70, width: 300, height: 140, transform: `scale(${S})` }}>
        <div
          style={{
            position: 'absolute',
            inset: 0,
            borderRadius: 26,
            background: `linear-gradient(160deg, #FFD479 0%, ${C.amber} 55%, #D98F12 100%)`,
            clipPath: 'inset(30px 196px 30px 24px)',
          }}
        />
        <div style={{ position: 'absolute', left: 33.84, top: 39, transform: `translateX(${shake * 5}px) rotate(${shake * 17}deg)`, transformOrigin: '31px 40px' }}>
          <Padlock size={62} color={denied && redFlash > 0.25 ? '#7A1008' : '#1A1206'} />
        </div>
        {denied ? (
          <div
            style={{
              position: 'absolute',
              left: 20,
              top: 24,
              width: 90,
              height: 92,
              borderRadius: 20,
              border: `4px solid ${C.red}`,
              boxShadow: `0 0 ${20 * redFlash}px ${C.red}`,
              opacity: 0.35 + 0.65 * redFlash,
            }}
          />
        ) : null}
        <div
          style={{
            position: 'absolute',
            left: 28,
            top: -30,
            padding: '5px 16px',
            borderRadius: 10,
            background: C.white,
            boxShadow: read > 0 ? `0 0 0 3px ${C.green}, 0 0 26px ${C.green}AA, 0 8px 20px rgba(0,0,0,0.45)` : '0 8px 20px rgba(0,0,0,0.45)',
            fontFamily: SANS,
            fontWeight: 700,
            fontSize: 24,
            letterSpacing: '0.06em',
            color: '#111',
            whiteSpace: 'nowrap',
            transform: `rotate(-4deg) scale(${tagScale})`,
            transformOrigin: 'left bottom',
            overflow: 'hidden',
          }}
        >
          TO: SAM · LONDON
          {sweep > 0 && sweep < 1 ? (
            <div
              style={{
                position: 'absolute',
                top: 0,
                bottom: 0,
                left: `${sweep * 100}%`,
                width: 70,
                marginLeft: -70,
                background: `linear-gradient(90deg, transparent, ${C.blue}88)`,
                borderRight: `3px solid ${C.blue}`,
              }}
            />
          ) : null}
        </div>
      </div>

      {/* scan line down from the lamp */}
      {sweep > 0 && sweep < 1 ? (
        <div
          style={{
            position: 'absolute',
            left: tagLeft + sweep * tagW - 3,
            top: SLOT_Y + 16,
            width: 6,
            height: tagTop + tagH - SLOT_Y + 4,
            borderRadius: 3,
            background: C.blue,
            boxShadow: `0 0 18px 4px ${C.blue}`,
          }}
        />
      ) : null}
      {sweep2 > 0 && !denied ? (
        <div
          style={{
            position: 'absolute',
            left: px - 150 * S + sweep2 * 105 * S - 3,
            top: SLOT_Y + 16,
            width: 6,
            height: PY + 70 * S - SLOT_Y - 16,
            borderRadius: 3,
            background: C.blue,
            boxShadow: `0 0 18px 4px ${C.blue}`,
          }}
        />
      ) : null}

      {/* tick on the address */}
      {read > 0 ? (
        <div
          style={{
            position: 'absolute',
            left: tagLeft + tagW * tagScale * 0.97 - 8,
            top: tagTop - 22 - 26 * tagScale,
            width: 60,
            height: 60,
            borderRadius: 30,
            background: `radial-gradient(circle at 35% 30%, #7DF0AE, ${C.green} 60%, #1F9E58)`,
            boxShadow: `0 0 24px ${C.green}AA, 0 6px 14px rgba(0,0,0,0.5)`,
            transform: `scale(${read})`,
          }}
        >
          <svg width={60} height={60} viewBox="0 0 60 60">
            <path d="M17 31 L26 40 L44 21" fill="none" stroke="#06371C" strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>
      ) : null}

      {/* verdicts */}
      {read > 0 ? (
        <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
          <line x1={REST_X - 150 * S + 28 * S + 150} y1={428} x2={REST_X - 150 * S + 28 * S + 150} y2={tagTop - 20} stroke="#12A150" strokeWidth={3} strokeDasharray="2 9" strokeLinecap="round" opacity={Math.min(1, read * 2) * (1 - ramp(t, tMessage, tMessage + 0.15))} />
        </svg>
      ) : null}
      <PopTag x={REST_X - 150 * S - 40} y={366} p={read} color={C.green} size={40} ox={220}>
        Address: read
      </PopTag>
      <div style={{ position: 'absolute', left: RX + EAR + 12, top: PY - 24, width: 420, transform: 'scale(1.0)', transformOrigin: 'left top' }}>
        <Stamp x={0} y={0} label="CAN'T OPEN" color={C.red} p={stampP} rotate={-7} />
      </div>

    </Camera>
  );
};
