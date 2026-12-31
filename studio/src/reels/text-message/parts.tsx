import React from 'react';
import { C, MONO, SANS } from '../../theme';

/** Props every scene in this reel takes: time now, and the scene's own start and end, all in seconds. */
export type SceneProps = { t: number; from: number; to: number };

/** A closed or open padlock. `open` 0..1 swings the shackle. */
export const Padlock: React.FC<{ size?: number; color?: string; open?: number }> = ({ size = 48, color = '#1A1206', open = 0 }) => (
  <svg width={size} height={size} viewBox="0 0 48 48" style={{ display: 'block', overflow: 'visible' }}>
    <path
      d="M14 22 V15 a10 10 0 0 1 20 0 V22"
      fill="none"
      stroke={color}
      strokeWidth={5}
      strokeLinecap="round"
      transform={`rotate(${-38 * open} 34 22) translate(0 ${-3 * open})`}
    />
    <rect x={8} y={21} width={32} height={23} rx={6} fill={color} />
  </svg>
);

/**
 * THE MESSAGE. The same amber tile in every scene once the phone has locked it (line 5 onward):
 * a padlock for the contents and a readable address tag. Position it by its centre.
 */
export const Packet: React.FC<{
  x: number;
  y: number;
  scale?: number;
  opacity?: number;
  rotate?: number;
  /** 0..1: how much of the address tag is showing (it is stamped on in line 6). */
  tag?: number;
  /** 0..1: padlock open (line 20, on the receiving phone). */
  open?: number;
  glow?: number;
}> = ({ x, y, scale = 1, opacity = 1, rotate = 0, tag = 1, open = 0, glow = 1 }) => (
  <div
    style={{
      position: 'absolute',
      left: x - 150,
      top: y - 70,
      width: 300,
      height: 140,
      opacity,
      transform: `scale(${scale}) rotate(${rotate}deg)`,
    }}
  >
    <div
      style={{
        position: 'absolute',
        inset: 0,
        borderRadius: 26,
        background: `linear-gradient(160deg, #FFD479 0%, ${C.amber} 55%, #D98F12 100%)`,
        boxShadow: `0 0 ${70 * glow}px ${C.amber}88, 0 18px 50px rgba(0,0,0,0.55), inset 0 2px 0 rgba(255,255,255,0.5)`,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 18,
      }}
    >
      <Padlock size={62} open={open} />
      <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: 34, color: '#1A1206', letterSpacing: '0.04em' }}>x9$Kq#2</span>
    </div>
    <div
      style={{
        position: 'absolute',
        left: 28,
        top: -30,
        padding: '5px 16px',
        borderRadius: 10,
        background: C.white,
        boxShadow: '0 8px 20px rgba(0,0,0,0.45)',
        fontFamily: SANS,
        fontWeight: 700,
        fontSize: 24,
        letterSpacing: '0.06em',
        color: '#111',
        whiteSpace: 'nowrap',
        opacity: Math.min(1, tag * 2),
        transform: `rotate(-4deg) scale(${tag <= 0 ? 0 : 1.6 - 0.6 * Math.min(1, tag)})`,
        transformOrigin: 'left bottom',
      }}
    >
      TO: SAM · LONDON
    </div>
  </div>
);

/** Uppercase part label, the reel's one label style. Sits on a dark pill so it reads over anything. */
export const Tag: React.FC<{ x: number; y: number; children: React.ReactNode; color?: string; opacity?: number; size?: number; light?: boolean }> = ({
  x,
  y,
  children,
  color = C.white,
  opacity = 1,
  size = 30,
  light,
}) => (
  <div
    style={{
      position: 'absolute',
      left: x,
      top: y,
      padding: '6px 18px',
      borderRadius: 999,
      background: light ? 'rgba(255,255,255,0.92)' : 'rgba(11,11,14,0.82)',
      border: `2px solid ${color}`,
      fontFamily: SANS,
      fontWeight: 700,
      fontSize: size,
      letterSpacing: '0.1em',
      textTransform: 'uppercase',
      color: light && color === C.white ? '#111' : color,
      whiteSpace: 'nowrap',
      opacity,
    }}
  >
    {children}
  </div>
);
