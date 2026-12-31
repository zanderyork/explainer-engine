import React from 'react';
import { interpolateColors } from 'remotion';
import { C, SANS } from '../../../theme';

/** Deterministic 0..1 noise from an index. */
export const rnd = (i: number) => {
  const v = Math.sin(i * 12.9898 + 4.1414) * 43758.5453;
  return v - Math.floor(v);
};
export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const ease = (p: number) => {
  const q = clamp01(p);
  return q * q * (3 - 2 * q);
};

/** The phone is designed at 400 x 736 and scaled to any width. */
export const PHONE_W = 400;
export const PHONE_H = 736;
export const phoneH = (w: number) => (w * PHONE_H) / PHONE_W;
const BEZEL = 11;
const SW = PHONE_W - BEZEL * 2; // 378, the screen
const SH = PHONE_H - BEZEL * 2; // 714

/** Screen-space layout (design units inside the 378 x 714 screen). */
export const G = {
  inX: 14,
  inY: 170,
  inW: 216,
  outX: 112,
  outY: 228,
  outW: 252,
  bubH: 48,
  delY: 281,
  delH: 22,
  delW: 84,
  inputYKeys: 416,
  inputY: 650,
  fieldX: 54,
  keysY: 474,
  font: 21,
};

/** Stage position of a point given in screen design units, for a phone drawn flat at (x, y) with width w. */
export const phonePoint = (x: number, y: number, w: number, sx: number, sy: number): [number, number] => {
  const k = w / PHONE_W;
  return [x + (BEZEL + sx) * k, y + (BEZEL + sy) * k];
};

export const MSG = 'Landing Friday. Pub?';
export const ASK = 'when do you land?';

/**
 * One chat bubble. Blue when outgoing, grey when incoming. `amber` 0..1 turns an outgoing bubble into
 * the message's energy colour. (x, y) is its top-left; all sizes are in the caller's units.
 */
export const Bubble: React.FC<{
  x: number;
  y: number;
  w: number;
  h: number;
  side: 'in' | 'out';
  fontSize: number;
  children: React.ReactNode;
  amber?: number;
  glow?: number;
  opacity?: number;
  scale?: number;
  rotate?: number;
  weight?: number;
  origin?: string;
  style?: React.CSSProperties;
}> = ({ x, y, w, h, side, fontSize, children, amber = 0, glow = 0, opacity = 1, scale = 1, rotate = 0, weight = 400, origin = '50% 50%', style }) => {
  const out = side === 'out';
  // blue -> white-hot -> amber, so the change reads as energy and never passes through grey
  const top = out ? interpolateColors(amber, [0, 0.45, 1], ['#6CA5FF', '#FFFFFF', '#FFD98A']) : '#45464F';
  const mid = out ? interpolateColors(amber, [0, 0.45, 1], [C.blue, '#F4F1E6', C.amber]) : '#34353C';
  const bot = out ? interpolateColors(amber, [0, 0.45, 1], ['#3672EE', '#E9DDBF', '#DC9416']) : '#2A2B31';
  const ink = out ? interpolateColors(amber, [0, 0.3, 1], ['#FFFFFF', '#2A2A30', '#1A1206']) : '#FFFFFF';
  const r = h * 0.46;
  const tail = h * 0.13;
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        width: w,
        height: h,
        borderRadius: out ? `${r}px ${r}px ${tail}px ${r}px` : `${r}px ${r}px ${r}px ${tail}px`,
        background: `linear-gradient(175deg, ${top} 0%, ${mid} 48%, ${bot} 100%)`,
        boxShadow: `0 0 ${h * 1.1 * glow}px ${mid}, 0 ${h * 0.08}px ${h * 0.3}px rgba(0,0,0,0.45), inset 0 ${Math.max(1, h * 0.025)}px 0 rgba(255,255,255,0.32)`,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontFamily: SANS,
        fontWeight: weight,
        fontSize,
        color: ink,
        whiteSpace: 'nowrap',
        opacity,
        transform: `scale(${scale}) rotate(${rotate}deg)`,
        transformOrigin: origin,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

const StatusIcons: React.FC = () => (
  <svg width={74} height={16} viewBox="0 0 74 16" style={{ position: 'absolute', right: 24, top: 17 }}>
    {[0, 1, 2, 3].map((i) => (
      <rect key={i} x={i * 5} y={11 - i * 3} width={3.4} height={4 + i * 3} rx={1} fill="#fff" />
    ))}
    <path d="M25 6.5 a9.5 9.5 0 0 1 14 0" stroke="#fff" strokeWidth={2} fill="none" strokeLinecap="round" />
    <path d="M28 10 a5.5 5.5 0 0 1 8 0" stroke="#fff" strokeWidth={2} fill="none" strokeLinecap="round" />
    <circle cx={32} cy={13.2} r={1.7} fill="#fff" />
    <rect x={46} y={3} width={23} height={11.5} rx={3.5} fill="none" stroke="rgba(255,255,255,0.55)" strokeWidth={1.2} />
    <rect x={47.8} y={4.8} width={15} height={7.9} rx={2} fill="#fff" />
    <rect x={70.2} y={6.5} width={2} height={4.5} rx={1} fill="rgba(255,255,255,0.55)" />
  </svg>
);

const KEY_ROWS = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm'];

const Key: React.FC<{ x: number; y: number; w: number; label?: string; dark?: boolean; children?: React.ReactNode; size?: number }> = ({ x, y, w, label, dark, children, size = 19 }) => (
  <div
    style={{
      position: 'absolute',
      left: x,
      top: y,
      width: w,
      height: 40,
      borderRadius: 6.5,
      background: dark ? 'linear-gradient(180deg,#30313A,#26272E)' : 'linear-gradient(180deg,#55565F,#484952)',
      boxShadow: '0 1.5px 0 rgba(0,0,0,0.65), inset 0 1px 0 rgba(255,255,255,0.12)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      fontFamily: SANS,
      fontSize: size,
      color: '#fff',
    }}
  >
    {label}
    {children}
  </div>
);

const Keyboard: React.FC = () => {
  const gap = 5.6;
  const kw = (SW - 8 - gap * 9) / 10;
  const rowY = (r: number) => 10 + r * 51;
  return (
    <div style={{ position: 'absolute', left: 0, top: G.keysY, width: SW, height: SH - G.keysY, background: 'linear-gradient(180deg,#1E1F26 0%,#15161B 100%)', borderTop: '1px solid rgba(255,255,255,0.08)' }}>
      {KEY_ROWS.map((row, r) => {
        const x0 = (SW - (row.length * kw + (row.length - 1) * gap)) / 2;
        return row.split('').map((ch, i) => <Key key={ch} x={x0 + i * (kw + gap)} y={rowY(r)} w={kw} label={ch} />);
      })}
      <Key x={4} y={rowY(2)} w={42} dark>
        <svg width={18} height={18} viewBox="0 0 18 18">
          <path d="M9 2 L16 9.5 H12.2 V15.5 H5.8 V9.5 H2 Z" fill="none" stroke="#fff" strokeWidth={1.6} strokeLinejoin="round" />
        </svg>
      </Key>
      <Key x={SW - 46} y={rowY(2)} w={42} dark>
        <svg width={22} height={16} viewBox="0 0 22 16">
          <path d="M7 1.5 H19 a2 2 0 0 1 2 2 V12.5 a2 2 0 0 1 -2 2 H7 L1 8 Z" fill="none" stroke="#fff" strokeWidth={1.5} strokeLinejoin="round" />
          <path d="M10 5.2 l5.4 5.6 M15.4 5.2 l-5.4 5.6" stroke="#fff" strokeWidth={1.5} strokeLinecap="round" />
        </svg>
      </Key>
      <Key x={4} y={rowY(3)} w={84} dark label="123" size={15} />
      <Key x={94} y={rowY(3)} w={190} label="" />
      <Key x={290} y={rowY(3)} w={84} dark label="return" size={15} />
      <div style={{ position: 'absolute', left: (SW - 118) / 2, bottom: 7, width: 118, height: 5, borderRadius: 3, background: 'rgba(255,255,255,0.6)' }} />
    </div>
  );
};

export type ChatPhoneProps = {
  /** Top-left and width on the stage. Height is w * 1.84. */
  x: number;
  y: number;
  w: number;
  /** CSS 3D tilt in degrees: [rotateX, rotateY, rotateZ]. */
  tilt?: [number, number, number];
  opacity?: number;
  blur?: number;
  scale?: number;
  /** 'me' = the sender's chat with Sam. 'sam' = Sam's side of the same chat. 'blank' = empty screen for children. */
  view?: 'me' | 'sam' | 'blank';
  keyboard?: boolean;
  /** me: 0 = the bubble still sits in the input field, 1 = in the thread. May overshoot. */
  send?: number;
  /** me: earlier values of `send`, drawn as a fading motion trail. */
  trail?: number[];
  /** me: opacity of the outgoing bubble (0 once it has left the phone). */
  bubble?: number;
  bubbleGlow?: number;
  /** me: the word "Delivered", 0..1. */
  delivered?: number;
  /** me: blue selection box around "Delivered", 0..1. */
  highlight?: number;
  /** sam: the incoming "Landing Friday. Pub?" bubble, 0..1. */
  incoming?: number;
  /** Send button pressed, 0..1. */
  press?: number;
  /** Ambient glow behind the phone. */
  halo?: number;
  haloColor?: string;
  /** Drawn inside the screen, in design units (378 x 714), clipped to the screen. */
  children?: React.ReactNode;
};

/** A generic smartphone with a chat open. Everything inside is real layout, scaled as one piece. */
export const ChatPhone: React.FC<ChatPhoneProps> = ({
  x,
  y,
  w,
  tilt = [0, 0, 0],
  opacity = 1,
  blur = 0,
  scale = 1,
  view = 'me',
  keyboard = true,
  send = 1,
  trail = [],
  bubble = 1,
  bubbleGlow = 0,
  delivered = 1,
  highlight = 0,
  incoming = 1,
  press = 0,
  halo = 0.5,
  haloColor = C.blue,
  children,
}) => {
  const k = w / PHONE_W;
  const h = phoneH(w);
  const inputY = keyboard ? G.inputYKeys : G.inputY;
  const sendC = Math.min(send, 1.08);
  const outTop = (s: number) => lerp(inputY + 3, G.outY, s);
  const outLeft = (s: number) => lerp(G.fieldX + 4, G.outX, Math.min(1, s));
  const inField = clamp01(1 - send * 3);
  const me = view === 'me';
  const sam = view === 'sam';

  return (
    <div style={{ position: 'absolute', left: x, top: y, width: w, height: h, perspective: 2400, opacity, filter: blur > 0.2 ? `blur(${blur}px)` : undefined }}>
      <div
        style={{
          position: 'absolute',
          left: (w - PHONE_W) / 2,
          top: (h - PHONE_H) / 2,
          width: PHONE_W,
          height: PHONE_H,
          transform: `rotateX(${tilt[0]}deg) rotateY(${tilt[1]}deg) rotateZ(${tilt[2]}deg) scale(${k * scale})`,
        }}
      >
        {/* halo and floor shadow */}
        <div style={{ position: 'absolute', inset: -30, borderRadius: 90, background: haloColor, opacity: 0.16 * halo, filter: 'blur(60px)' }} />
        <div style={{ position: 'absolute', left: 14, right: 14, top: 40, bottom: -34, borderRadius: 70, background: '#000', opacity: 0.75, filter: 'blur(30px)' }} />

        {/* side buttons */}
        <div style={{ position: 'absolute', left: -3, top: 150, width: 5, height: 34, borderRadius: 2, background: 'linear-gradient(90deg,#4A4E59,#23252B)' }} />
        <div style={{ position: 'absolute', left: -3, top: 200, width: 5, height: 58, borderRadius: 2, background: 'linear-gradient(90deg,#4A4E59,#23252B)' }} />
        <div style={{ position: 'absolute', right: -3, top: 216, width: 5, height: 86, borderRadius: 2, background: 'linear-gradient(270deg,#4A4E59,#23252B)' }} />

        {/* metal frame */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            borderRadius: 60,
            background: 'linear-gradient(140deg,#7B808E 0%,#3A3D47 12%,#17181D 38%,#0E0F12 60%,#30333C 88%,#6A6F7C 100%)',
            boxShadow: 'inset 0 0 0 1.5px rgba(255,255,255,0.22), 0 2px 0 rgba(255,255,255,0.08)',
          }}
        />
        <div style={{ position: 'absolute', inset: 4.5, borderRadius: 56, background: '#040405', boxShadow: 'inset 0 0 0 1px rgba(255,255,255,0.06)' }} />

        {/* screen */}
        <div
          style={{
            position: 'absolute',
            left: BEZEL,
            top: BEZEL,
            width: SW,
            height: SH,
            borderRadius: 49,
            overflow: 'hidden',
            background: 'linear-gradient(180deg,#121319 0%,#0B0C10 55%,#0A0A0D 100%)',
          }}
        >
          {/* status bar */}
          <div style={{ position: 'absolute', left: 30, top: 13, fontFamily: SANS, fontWeight: 600, fontSize: 16, color: '#fff' }}>21:04</div>
          <StatusIcons />
          <div style={{ position: 'absolute', left: (SW - 98) / 2, top: 10, width: 98, height: 28, borderRadius: 14, background: '#000', boxShadow: 'inset 0 0 0 1px rgba(255,255,255,0.05)' }}>
            <div style={{ position: 'absolute', right: 10, top: 8, width: 12, height: 12, borderRadius: 6, background: 'radial-gradient(circle at 35% 35%, #2B3A5C 0%, #0A0D16 60%)' }} />
          </div>

          {view !== 'blank' ? (
            <>
              {/* header */}
              <div style={{ position: 'absolute', left: 0, top: 0, width: SW, height: 134, background: 'linear-gradient(180deg, rgba(255,255,255,0.07), rgba(255,255,255,0.035))', borderBottom: '1px solid rgba(255,255,255,0.09)' }} />
              <svg width={14} height={24} viewBox="0 0 14 24" style={{ position: 'absolute', left: 16, top: 66 }}>
                <path d="M11.5 2 L2.5 12 L11.5 22" fill="none" stroke={C.blue} strokeWidth={3.2} strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              <svg width={30} height={22} viewBox="0 0 30 22" style={{ position: 'absolute', right: 20, top: 67 }}>
                <rect x={1.5} y={2} width={18} height={18} rx={5} fill="none" stroke={C.blue} strokeWidth={2.6} />
                <path d="M20 9 L28 4.5 V17.5 L20 13 Z" fill="none" stroke={C.blue} strokeWidth={2.6} strokeLinejoin="round" />
              </svg>
              <div
                style={{
                  position: 'absolute',
                  left: (SW - 50) / 2,
                  top: 48,
                  width: 50,
                  height: 50,
                  borderRadius: 25,
                  background: sam ? 'linear-gradient(160deg,#8FB6FF,#4C74C9)' : 'linear-gradient(160deg,#A9B0C0,#666D7E)',
                  boxShadow: 'inset 0 1.5px 0 rgba(255,255,255,0.35), 0 4px 10px rgba(0,0,0,0.4)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontFamily: SANS,
                  fontWeight: 600,
                  fontSize: 25,
                  color: '#fff',
                  overflow: 'hidden',
                }}
              >
                {sam ? (
                  <svg width={50} height={50} viewBox="0 0 50 50">
                    <circle cx={25} cy={20} r={9} fill="#fff" />
                    <path d="M7 50 a18 17 0 0 1 36 0 Z" fill="#fff" />
                  </svg>
                ) : (
                  'S'
                )}
              </div>
              <div style={{ position: 'absolute', left: 0, top: 101, width: SW, textAlign: 'center', fontFamily: SANS, fontWeight: 600, fontSize: 16, color: '#fff' }}>
                {sam ? 'You' : 'Sam'}
                <span style={{ color: C.dim, fontWeight: 400, marginLeft: 4 }}>›</span>
              </div>

              {/* thread */}
              <div style={{ position: 'absolute', left: 0, top: 144, width: SW, textAlign: 'center', fontFamily: SANS, fontSize: 12.5, color: 'rgba(255,255,255,0.42)' }}>
                <b style={{ fontWeight: 600 }}>Today</b> 21:03
              </div>
              {me ? (
                <Bubble x={G.inX} y={G.inY} w={G.inW} h={G.bubH} side="in" fontSize={G.font}>
                  {ASK}
                </Bubble>
              ) : (
                <Bubble x={SW - 14 - G.inW} y={G.inY} w={G.inW} h={G.bubH} side="out" fontSize={G.font}>
                  {ASK}
                </Bubble>
              )}
              {sam && incoming > 0.001 ? (
                <Bubble x={G.inX} y={G.outY} w={G.outW} h={G.bubH} side="in" fontSize={G.font} opacity={Math.min(1, incoming * 1.6)} scale={0.6 + 0.4 * incoming} origin="0% 100%">
                  {MSG}
                </Bubble>
              ) : null}

              {/* input bar */}
              <div style={{ position: 'absolute', left: 0, top: inputY - 8, width: SW, height: 66, background: keyboard ? 'rgba(20,21,26,0.9)' : 'transparent' }} />
              <div style={{ position: 'absolute', left: 12, top: inputY + 4, width: 34, height: 34, borderRadius: 17, background: 'rgba(255,255,255,0.11)' }}>
                <div style={{ position: 'absolute', left: 9, top: 16, width: 16, height: 2.4, borderRadius: 1.2, background: 'rgba(255,255,255,0.7)' }} />
                <div style={{ position: 'absolute', left: 15.8, top: 9, width: 2.4, height: 16, borderRadius: 1.2, background: 'rgba(255,255,255,0.7)' }} />
              </div>
              <div
                style={{
                  position: 'absolute',
                  left: G.fieldX,
                  top: inputY,
                  width: SW - G.fieldX - 14,
                  height: 42,
                  boxSizing: 'border-box',
                  borderRadius: 21,
                  border: '1.5px solid rgba(255,255,255,0.18)',
                  background: 'rgba(255,255,255,0.04)',
                }}
              >
                <span style={{ position: 'absolute', left: 16, top: 7, fontFamily: SANS, fontSize: 17.5, color: 'rgba(255,255,255,0.32)', opacity: me ? 1 - inField : 1 }}>Message</span>
                <div
                  style={{
                    position: 'absolute',
                    right: 4,
                    top: 3.5,
                    width: 32,
                    height: 32,
                    borderRadius: 16,
                    background: `linear-gradient(180deg,#6CA5FF,${C.blue})`,
                    boxShadow: `0 0 ${22 * press}px ${C.blue}`,
                    transform: `scale(${1 - 0.16 * press})`,
                    opacity: me ? 1 : 0.35,
                  }}
                >
                  <svg width={32} height={32} viewBox="0 0 32 32">
                    <path d="M16 23.5 V9.5 M9.8 15 L16 8.8 L22.2 15" fill="none" stroke="#fff" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                </div>
              </div>

              {keyboard ? <Keyboard /> : <div style={{ position: 'absolute', left: (SW - 118) / 2, bottom: 7, width: 118, height: 5, borderRadius: 3, background: 'rgba(255,255,255,0.6)' }} />}

              {/* the outgoing bubble, its trail, and Delivered */}
              {me && bubble > 0.001 ? (
                <>
                  {trail.map((s, i) =>
                    Math.abs(s - send) > 0.03 ? (
                      <Bubble key={i} x={outLeft(s)} y={outTop(s)} w={G.outW} h={G.bubH} side="out" fontSize={G.font} opacity={bubble * 0.22 * (1 - i / (trail.length + 1))}>
                        {''}
                      </Bubble>
                    ) : null,
                  )}
                  <Bubble x={outLeft(sendC)} y={outTop(sendC)} w={G.outW} h={G.bubH} side="out" fontSize={G.font} opacity={bubble} glow={bubbleGlow}>
                    {MSG}
                  </Bubble>
                </>
              ) : null}
              {me && delivered > 0.001 ? (
                <div
                  style={{
                    position: 'absolute',
                    right: 16,
                    top: G.delY,
                    width: G.delW,
                    height: G.delH,
                    textAlign: 'right',
                    fontFamily: SANS,
                    fontWeight: 600,
                    fontSize: 15.5,
                    lineHeight: `${G.delH}px`,
                    color: interpolateColors(highlight, [0, 1], ['rgba(255,255,255,0.6)', 'rgba(255,255,255,1)']),
                    opacity: Math.min(1, delivered * 1.5),
                    transform: `translateY(${(1 - Math.min(1, delivered)) * 8}px) scale(${0.8 + 0.2 * delivered})`,
                    transformOrigin: '100% 50%',
                  }}
                >
                  Delivered
                </div>
              ) : null}
              {me && highlight > 0.001 ? (
                <div
                  style={{
                    position: 'absolute',
                    right: 9,
                    top: G.delY - 4,
                    width: (G.delW + 12) * Math.min(1, highlight),
                    height: G.delH + 8,
                    boxSizing: 'border-box',
                    border: `1.6px solid ${C.blue}`,
                    background: 'rgba(76,141,255,0.2)',
                    borderRadius: 5,
                    boxShadow: `0 0 14px rgba(76,141,255,0.6)`,
                    opacity: Math.min(1, highlight * 2),
                  }}
                >
                  <span style={{ position: 'absolute', left: -4, top: -4, width: 6, height: 6, borderRadius: 3, background: '#fff', border: `1.4px solid ${C.blue}`, boxSizing: 'border-box' }} />
                  <span style={{ position: 'absolute', right: -4, bottom: -4, width: 6, height: 6, borderRadius: 3, background: '#fff', border: `1.4px solid ${C.blue}`, boxSizing: 'border-box' }} />
                </div>
              ) : null}
            </>
          ) : null}

          {children}

          {/* glass reflection */}
          <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(118deg, rgba(255,255,255,0.075) 0%, rgba(255,255,255,0.02) 24%, transparent 36%, transparent 100%)', pointerEvents: 'none' }} />
        </div>
      </div>
    </div>
  );
};

/** Slow out-of-focus specks in a rectangle, as absolutely positioned dots. */
export const Specks: React.FC<{ t: number; x: number; y: number; w: number; h: number; n?: number; seed?: number; color?: string; opacity?: number }> = ({
  t,
  x,
  y,
  w,
  h,
  n = 26,
  seed = 1,
  color = '#FFFFFF',
  opacity = 1,
}) => (
  <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible', filter: 'blur(1.5px)' }} width={1080} height={1920}>
    {Array.from({ length: n }, (_, i) => {
      const q = i * 7 + seed * 101;
      const px = x + ((rnd(q) * w + t * (5 + 9 * rnd(q + 1))) % w);
      const py = y + ((rnd(q + 2) * h + h * 40 - t * (4 + 9 * rnd(q + 3))) % h);
      const r = 1.5 + 4.5 * rnd(q + 4);
      const o = (0.08 + 0.22 * rnd(q + 5)) * (0.6 + 0.4 * Math.sin(t * (0.8 + rnd(q + 6)) + q));
      return <circle key={i} cx={px} cy={py} r={r} fill={color} opacity={o * opacity} />;
    })}
  </svg>
);
