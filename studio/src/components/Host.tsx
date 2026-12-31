import React from 'react';
import { Img, interpolate, staticFile } from 'remotion';
import { pop } from '../lib';
import { C, W, Z } from '../theme';

/**
 * The host: an original flat cartoon of Zander, waist-up. Buzz cut, gray hoodie.
 * Drawn entirely in SVG so every pose shares the same head, torso and hands.
 * See references/host-pack.md for when to use each pose and how to re-export the PNG pack.
 */

export const POSES = [
  'idle',
  'shrug',
  'point-up',
  'point-up-left',
  'point-left',
  'point-right',
  'thumbs-up',
  'double-thumbs',
  'facepalm',
  'mind-blown',
  'stop',
  'two',
  'three',
  'think',
  'wave',
  'nope',
  'scared',
  'flex',
  'typing',
  'laptop',
  'phone',
  'coffee',
  'stopwatch',
  'magnifier',
] as const;

export type Pose = (typeof POSES)[number];
export type HostCue = { t: number; pose: Pose };

/** Change these to restyle the character. */
export const HOST_COLORS = {
  skin: '#F3CFAE',
  skinShade: '#DFAD88',
  hair: '#A2876F',
  hoodie: '#9A9FA8',
  hoodieShade: '#7C818B',
  hoodInner: '#62666F',
  string: '#ECEDF0',
  line: '#17181D',
  sticker: '#F4F5F7', // thin light contour so the figure reads on black and on white
  mouth: '#7A3535',
};
const K = HOST_COLORS;

/**
 * The reacting host. Cuts to a new pose on each cue with a short squash.
 * With `images`, it shows public/host/<pose>.png instead of drawing the SVG live.
 */
export const Host: React.FC<{ t: number; cues: HostCue[]; images?: boolean }> = ({ t, cues, images }) => {
  let cue: HostCue | undefined;
  for (const c of cues) if (c.t <= t) cue = c;
  if (!cue) return null;
  const first = cue === cues[0];
  const p = pop(t, cue.t);
  const scaleY = first ? p : interpolate(p, [0, 1], [0.9, 1]);
  const scaleX = first ? p : interpolate(p, [0, 1], [1.07, 1]);
  return (
    <div
      style={{
        position: 'absolute',
        left: (W - Z.hostSize) / 2,
        top: Z.hostTop,
        width: Z.hostSize,
        height: Z.hostSize,
        transform: `scale(${scaleX}, ${scaleY})`,
        transformOrigin: '50% 100%',
      }}
    >
      {images ? (
        <Img src={staticFile(`host/${cue.pose}.png`)} style={{ width: '100%', height: '100%' }} />
      ) : (
        <Character pose={cue.pose} t={t} />
      )}
    </div>
  );
};

// ---------------------------------------------------------------------------------------------
// Pose data. Coordinates are in a 300 x 300 box. L is the arm on the viewer's left.
// e = elbow, h = wrist. Shoulders are fixed at SL and SR.

type Pt = [number, number];
type HandKind = 'none' | 'fist' | 'open' | 'point' | 'thumb' | 'two' | 'three' | 'grip' | 'paw' | 'cover';
type PropKind = 'stopwatch' | 'magnifier' | 'phone' | 'coffee';
type Arm = { e: Pt; h: Pt; hand: HandKind; rot?: number; scale?: number; prop?: PropKind };
type Eyes = 'open' | 'wide' | 'closed' | 'happy' | 'squint' | 'none';
type Mouth = 'smile' | 'grin' | 'smirk' | 'o' | 'flat' | 'wavy' | 'teeth' | 'frown' | 'small';
/** brows: [left dy, left rotation, right dy, right rotation]. look: pupil offset. */
type Face = { eyes: Eyes; mouth: Mouth; brows?: [number, number, number, number]; look?: Pt };
type Spec = { face: Face; L: Arm; R: Arm; tilt?: number; extra?: 'laptop' | 'keyboard' | 'burst' };

const SL: Pt = [106, 216];
const SR: Pt = [194, 216];
// Arm resting with the hand in the hoodie pocket.
const PL: Arm = { e: [84, 262], h: [128, 288], hand: 'none' };
const PR: Arm = { e: [216, 262], h: [172, 288], hand: 'none' };

const UP: [number, number, number, number] = [-6, -6, -6, 6];
const STERN: [number, number, number, number] = [2, 13, 2, -13];
const WORRIED: [number, number, number, number] = [-6, -15, -6, 15];

const SPECS: Record<Pose, Spec> = {
  idle: { face: { eyes: 'open', mouth: 'smile' }, L: PL, R: PR },
  shrug: {
    face: { eyes: 'open', mouth: 'smirk', brows: UP },
    L: { e: [48, 250], h: [28, 196], hand: 'open', rot: -40 },
    R: { e: [252, 250], h: [272, 196], hand: 'open', rot: 40 },
    tilt: 5,
  },
  'point-up': {
    face: { eyes: 'open', mouth: 'grin', look: [2, -2] },
    L: PL,
    R: { e: [250, 242], h: [266, 182], hand: 'point', rot: 6 },
    tilt: -3,
  },
  'point-up-left': {
    face: { eyes: 'open', mouth: 'grin', look: [-2, -2] },
    L: { e: [50, 242], h: [32, 184], hand: 'point', rot: -24 },
    R: PR,
    tilt: 3,
  },
  'point-left': {
    face: { eyes: 'open', mouth: 'smile', look: [-3, 0], brows: [-4, -4, -2, 2] },
    L: { e: [70, 242], h: [38, 216], hand: 'point', rot: -80 },
    R: PR,
  },
  'point-right': {
    face: { eyes: 'open', mouth: 'smile', look: [3, 0], brows: [-2, -2, -4, 4] },
    L: PL,
    R: { e: [230, 242], h: [262, 216], hand: 'point', rot: 80 },
  },
  'thumbs-up': {
    face: { eyes: 'happy', mouth: 'grin' },
    L: PL,
    R: { e: [254, 252], h: [258, 196], hand: 'thumb', rot: 0 },
    tilt: -3,
  },
  'double-thumbs': {
    face: { eyes: 'happy', mouth: 'grin', brows: UP },
    L: { e: [46, 252], h: [42, 196], hand: 'thumb', rot: 0 },
    R: { e: [254, 252], h: [258, 196], hand: 'thumb', rot: 0 },
  },
  facepalm: {
    face: { eyes: 'none', mouth: 'frown' },
    L: PL,
    R: { e: [236, 240], h: [183, 121], hand: 'cover', rot: -62, scale: 1.25 },
    tilt: 7,
  },
  'mind-blown': {
    face: { eyes: 'wide', mouth: 'o', brows: [-9, -8, -9, 8] },
    L: { e: [36, 200], h: [84, 86], hand: 'open', rot: 40 },
    R: { e: [264, 200], h: [216, 86], hand: 'open', rot: -40 },
    extra: 'burst',
  },
  stop: {
    face: { eyes: 'open', mouth: 'flat', brows: STERN },
    L: { e: [52, 250], h: [52, 196], hand: 'open', rot: 0, scale: 1.55 },
    R: PR,
  },
  two: {
    face: { eyes: 'open', mouth: 'smile', brows: [-3, 0, -3, 0] },
    L: PL,
    R: { e: [254, 250], h: [260, 194], hand: 'two', rot: 0 },
  },
  three: {
    face: { eyes: 'open', mouth: 'smile', brows: [-3, 0, -3, 0] },
    L: PL,
    R: { e: [254, 250], h: [260, 194], hand: 'three', rot: 0 },
  },
  think: {
    face: { eyes: 'open', mouth: 'small', look: [3, -3], brows: [1, 4, -7, -10] },
    L: { e: [66, 268], h: [154, 268], hand: 'fist', rot: 90 },
    R: { e: [208, 272], h: [171, 187], hand: 'fist', rot: -14 },
    tilt: -4,
  },
  wave: {
    face: { eyes: 'open', mouth: 'grin', brows: UP },
    L: PL,
    R: { e: [254, 232], h: [276, 172], hand: 'open', rot: 14 },
    tilt: -3,
  },
  nope: {
    face: { eyes: 'closed', mouth: 'flat', brows: STERN },
    L: { e: [86, 274], h: [184, 196], hand: 'fist' },
    R: { e: [214, 274], h: [116, 196], hand: 'fist' },
  },
  scared: {
    face: { eyes: 'wide', mouth: 'teeth', brows: WORRIED },
    L: { e: [54, 256], h: [86, 172], hand: 'open', rot: 14 },
    R: { e: [246, 256], h: [214, 172], hand: 'open', rot: -14 },
  },
  flex: {
    face: { eyes: 'open', mouth: 'grin', brows: STERN },
    L: { e: [36, 226], h: [50, 166], hand: 'fist', rot: 14 },
    R: { e: [264, 226], h: [250, 166], hand: 'fist', rot: -14 },
  },
  typing: {
    face: { eyes: 'open', mouth: 'smile', look: [0, 3] },
    L: { e: [64, 262], h: [118, 264], hand: 'paw', rot: 172 },
    R: { e: [236, 262], h: [182, 264], hand: 'paw', rot: -172 },
    extra: 'keyboard',
  },
  laptop: {
    face: { eyes: 'open', mouth: 'smile', look: [0, 3], brows: [-3, 0, -3, 0] },
    L: { e: [54, 266], h: [82, 250], hand: 'fist', rot: 40 },
    R: { e: [246, 266], h: [218, 250], hand: 'fist', rot: -40 },
    extra: 'laptop',
  },
  phone: {
    face: { eyes: 'open', mouth: 'small', look: [2, 4] },
    L: PL,
    R: { e: [240, 268], h: [204, 226], hand: 'grip', prop: 'phone', rot: -10 },
    tilt: 4,
  },
  coffee: {
    face: { eyes: 'happy', mouth: 'smile' },
    L: PL,
    R: { e: [242, 268], h: [216, 226], hand: 'grip', prop: 'coffee', rot: 0 },
    tilt: -3,
  },
  stopwatch: {
    face: { eyes: 'open', mouth: 'o', look: [3, 0], brows: UP },
    L: PL,
    R: { e: [254, 250], h: [254, 196], hand: 'grip', prop: 'stopwatch', rot: 0 },
  },
  magnifier: {
    face: { eyes: 'open', mouth: 'smirk', brows: [1, 4, -8, -8] },
    L: PL,
    R: { e: [248, 256], h: [205, 160], hand: 'grip', prop: 'magnifier', rot: -34 },
    tilt: -2,
  },
};

// ---------------------------------------------------------------------------------------------
// Drawing

const stroke = { stroke: K.line, strokeWidth: 5, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const };
const thin = { ...stroke, strokeWidth: 4 };

export const Character: React.FC<{ pose: Pose; t?: number; sticker?: boolean }> = ({ pose, t = 1, sticker = true }) => {
  const spec = SPECS[pose];
  const bob = Math.sin(t * 2.1) * 1.4;
  const blink = (t + 1.3) % 3.7 < 0.12;
  let { L, R } = spec;
  if (pose === 'wave') R = { ...R, rot: 14 + Math.sin(t * 9) * 13 };
  if (pose === 'typing') {
    L = { ...L, h: [L.h[0], L.h[1] + Math.sin(t * 15) * 1.6] };
    R = { ...R, h: [R.h[0], R.h[1] + Math.cos(t * 15) * 1.6] };
  }
  const tilt = spec.tilt ?? 0;
  const headT = `translate(150 162) scale(1.1) rotate(${tilt}) translate(-150 -150)`;
  const pocketL = L.hand === 'none';
  const pocketR = R.hand === 'none';

  return (
    <svg viewBox="0 0 300 300" width="100%" height="100%" style={{ overflow: 'visible' }}>
      <defs>
        <filter id="host-sticker" filterUnits="userSpaceOnUse" x={-80} y={-80} width={460} height={460}>
          <feMorphology in="SourceAlpha" operator="dilate" radius={2.6} result="fat" />
          <feFlood floodColor={K.sticker} />
          <feComposite in2="fat" operator="in" result="edge" />
          <feMerge>
            <feMergeNode in="edge" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
        <clipPath id="host-head">
          <path d={SKULL} />
        </clipPath>
        <clipPath id="host-torso">
          <path d={TORSO} />
        </clipPath>
      </defs>
      {/* 0.86 leaves room inside the box for raised and outstretched hands */}
      <g transform={`translate(150 300) scale(0.86) translate(-150 ${-300 + bob})`} filter={sticker ? 'url(#host-sticker)' : undefined}>
        {/* hood, worn up: the back of it sits behind the shoulders and follows the head */}
        <g transform={headT}>
          <path d="M120 188 Q94 156 97 104 Q100 34 150 32 Q200 34 203 104 Q206 156 180 188 Z" fill={K.hoodie} {...stroke} />
          <path d="M124 184 Q104 154 106 106 Q108 46 150 44 Q192 46 194 106 Q196 154 176 184 Z" fill={K.hoodInner} />
        </g>

        {/* torso */}
        <path d={TORSO} fill={K.hoodie} {...stroke} />
        <g clipPath="url(#host-torso)">
          <path d="M190 194 Q214 204 214 234 L220 310 H198 L196 238 Q196 210 184 196 Z" fill={K.hoodieShade} />
          <path d="M124 198 Q150 224 176 198 L176 207 Q150 234 124 207 Z" fill={K.hoodieShade} opacity={0.7} />
        </g>
        <path d={TORSO} fill="none" {...stroke} />

        {pocketL ? <ArmView s={SL} a={L} side="L" t={t} /> : null}
        {pocketR ? <ArmView s={SR} a={R} side="R" t={t} /> : null}

        {/* kangaroo pocket */}
        <path d="M113 306 L121 268 Q150 261 179 268 L187 306 Z" fill={K.hoodie} {...thin} />
        <path d="M123 273 L118 296 M177 273 L182 296" fill="none" {...thin} strokeWidth={3} opacity={0.55} />

        {/* neck, then the collar that wraps it */}
        <rect x={137} y={150} width={26} height={54} fill={K.skinShade} {...stroke} />
        <path d="M112 206 Q116 184 137 182 L150 210 Z" fill={K.hoodie} {...stroke} />
        <path d="M188 206 Q184 184 163 182 L150 210 Z" fill={K.hoodie} {...stroke} />
        <String x1={141} y1={208} x2={139} y2={244} />
        <String x1={159} y1={208} x2={162} y2={238} />

        {/* head */}
        <g transform={headT}>
          <Head face={spec.face} blink={blink} hideRightEye={R.prop === 'magnifier'} />
        </g>

        {spec.extra === 'burst' ? <Burst t={t} /> : null}
        {spec.extra === 'laptop' ? <Laptop /> : null}
        {spec.extra === 'keyboard' ? <Keyboard /> : null}

        {pocketL ? null : <ArmView s={SL} a={L} side="L" t={t} />}
        {pocketR ? null : <ArmView s={SR} a={R} side="R" t={t} />}
      </g>
    </svg>
  );
};

const TORSO = 'M86 310 L90 238 Q92 210 116 200 L134 194 Q150 204 166 194 L184 200 Q208 210 210 238 L214 310 Z';
// Narrow face with a tapered jaw.
const SKULL = 'M110 84 Q110 42 150 42 Q190 42 190 84 V104 Q188 130 170 143 Q150 155 130 143 Q112 130 110 104 Z';

const String: React.FC<{ x1: number; y1: number; x2: number; y2: number }> = ({ x1, y1, x2, y2 }) => (
  <>
    <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={K.line} strokeWidth={8} strokeLinecap="round" />
    <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={K.string} strokeWidth={3.5} strokeLinecap="round" />
  </>
);

const Head: React.FC<{ face: Face; blink: boolean; hideRightEye?: boolean }> = ({ face, blink, hideRightEye }) => {
  const [lx, ly] = face.look ?? [0, 0];
  const b = face.brows ?? [0, 0, 0, 0];
  return (
    <g>
      {/* ears */}
      <ellipse cx={109} cy={104} rx={8} ry={12} fill={K.skin} {...stroke} />
      <ellipse cx={191} cy={104} rx={8} ry={12} fill={K.skin} {...stroke} />
      {/* skull */}
      <path d={SKULL} fill={K.skin} />
      <g clipPath="url(#host-head)">
        {/* buzz cut: a low, even cap with a squared hairline, fully visible in front of the hood */}
        <path d="M96 30 H204 V100 H188 Q189 84 183 76 Q168 68 150 68 Q132 68 117 76 Q111 84 112 100 H96 Z" fill={K.hair} />
        <path d="M117 76 Q132 68 150 68 Q168 68 183 76" fill="none" stroke={K.line} strokeWidth={2} opacity={0.25} />
        {/* jaw shadow */}
        <path d="M114 126 Q150 164 186 126 L192 160 H108 Z" fill={K.skinShade} opacity={0.35} />
      </g>
      <path d={SKULL} fill="none" {...stroke} />
      {face.eyes === 'none' ? null : (
        <>
          <Brow x={131} dy={b[0]} rot={b[1]} />
          <Brow x={169} dy={b[2]} rot={b[3]} />
          <Eye x={131 + lx} y={103 + ly} kind={face.eyes} blink={blink} />
          {hideRightEye ? null : <Eye x={169 + lx} y={103 + ly} kind={face.eyes} blink={blink} />}
        </>
      )}

      {/* nose */}
      <path d="M149 107 Q144 119 152 121" fill="none" {...thin} strokeWidth={3.5} />

      <MouthView kind={face.mouth} />
    </g>
  );
};

const Brow: React.FC<{ x: number; dy: number; rot: number }> = ({ x, dy, rot }) => (
  <line x1={-9} y1={0} x2={9} y2={0} transform={`translate(${x} ${87 + dy}) rotate(${rot})`} stroke={K.line} strokeWidth={5} strokeLinecap="round" />
);

const Eye: React.FC<{ x: number; y: number; kind: Eyes; blink: boolean }> = ({ x, y, kind, blink }) => {
  const g = `translate(${x} ${y})`;
  if (kind === 'closed') return <path d="M-7 -2 Q0 5 7 -2" transform={g} fill="none" {...thin} />;
  if (kind === 'happy') return <path d="M-7 3 Q0 -7 7 3" transform={g} fill="none" {...thin} />;
  if (blink) return <path d="M-6 0 H6" transform={g} fill="none" {...thin} />;
  if (kind === 'wide')
    return (
      <g transform={g}>
        <ellipse rx={10} ry={11} fill="#fff" {...thin} strokeWidth={3.5} />
        <circle r={4.6} fill={K.line} />
        <circle cx={-1.6} cy={-1.8} r={1.5} fill="#fff" />
      </g>
    );
  return (
    <g transform={g}>
      <ellipse rx={6.2} ry={kind === 'squint' ? 3.8 : 8.2} fill={K.line} />
      <circle cx={-1.6} cy={-2.6} r={1.9} fill="#fff" />
    </g>
  );
};

const MouthView: React.FC<{ kind: Mouth }> = ({ kind }) => {
  switch (kind) {
    case 'smile':
      return <path d="M135 130 Q150 143 165 130" fill="none" {...thin} />;
    case 'grin':
      return (
        <>
          <path d="M132 127 Q150 131 168 127 Q166 147 150 147 Q134 147 132 127 Z" fill={K.mouth} {...thin} />
          <path d="M136 129.5 Q150 133 164 129.5 L163 135 Q150 138 137 135 Z" fill="#fff" />
        </>
      );
    case 'smirk':
      return <path d="M137 134 Q153 138 166 126" fill="none" {...thin} />;
    case 'o':
      return <ellipse cx={150} cy={135} rx={7.5} ry={9.5} fill={K.mouth} {...thin} />;
    case 'flat':
      return <path d="M138 134 H162" fill="none" {...thin} />;
    case 'wavy':
      return <path d="M134 134 q4 -6 8 0 t8 0 t8 0 t8 0" fill="none" {...thin} />;
    case 'teeth':
      return (
        <>
          <rect x={133} y={126} width={34} height={15} rx={6} fill="#fff" {...thin} />
          <path d="M141.5 127 V140 M150 127 V140 M158.5 127 V140 M134 133.5 H166" fill="none" stroke={K.line} strokeWidth={2} />
        </>
      );
    case 'frown':
      return <path d="M137 138 Q150 128 163 138" fill="none" {...thin} />;
    case 'small':
      return <path d="M145 135 Q152 138 158 132" fill="none" {...thin} />;
  }
};

const ArmView: React.FC<{ s: Pt; a: Arm; side: 'L' | 'R'; t: number }> = ({ s, a, side, t }) => {
  const [ex, ey] = a.e;
  const [hx, hy] = a.h;
  const d = `M${s[0]} ${s[1]} L${ex} ${ey} L${hx} ${hy}`;
  const len = Math.hypot(hx - ex, hy - ey) || 1;
  const ux = (hx - ex) / len;
  const uy = (hy - ey) / len;
  const rot = a.rot ?? (Math.atan2(ux, -uy) * 180) / Math.PI;
  const flip = side === 'L' ? -1 : 1;
  return (
    <g>
      <path d={d} fill="none" stroke={K.line} strokeWidth={31} strokeLinecap="round" strokeLinejoin="round" />
      <path d={d} fill="none" stroke={K.hoodie} strokeWidth={23} strokeLinecap="round" strokeLinejoin="round" />
      {a.hand === 'none' ? null : (
        <>
          {/* ribbed cuff */}
          <line x1={hx - ux * 10} y1={hy - uy * 10} x2={hx + ux * 2} y2={hy + uy * 2} stroke={K.line} strokeWidth={31} />
          <line x1={hx - ux * 7.5} y1={hy - uy * 7.5} x2={hx - ux * 0.5} y2={hy - uy * 0.5} stroke={K.hoodieShade} strokeWidth={23} />
          <g transform={`translate(${hx + ux * 2} ${hy + uy * 2}) rotate(${rot}) scale(${flip * (a.scale ?? 1)} ${a.scale ?? 1})`}>
            <Hand kind={a.hand} prop={a.prop} t={t} />
          </g>
        </>
      )}
    </g>
  );
};

/** Hands are drawn with the wrist at the origin and the fingers pointing up (negative y). */
const Hand: React.FC<{ kind: HandKind; prop?: PropKind; t: number }> = ({ kind, prop, t }) => {
  const skin = { fill: K.skin, ...thin };
  const finger = (x: number, h: number, w = 8.4, r = 0) => (
    <rect x={x} y={-24 - h} width={w} height={h + 8} rx={w / 2} transform={r ? `rotate(${r} ${x + w / 2} -24)` : undefined} {...skin} />
  );
  const fist = <rect x={-16} y={-30} width={32} height={30} rx={12} {...skin} />;
  const knuckles = <path d="M-7 -29 V-22 M1 -29 V-22 M8.5 -28 V-22" fill="none" stroke={K.line} strokeWidth={2.4} strokeLinecap="round" opacity={0.6} />;
  const thumbSide = <rect x={-23} y={-22} width={11} height={19} rx={5.5} transform="rotate(-28 -17 -8)" {...skin} />;

  switch (kind) {
    case 'open':
      return (
        <g>
          <rect x={-26} y={-24} width={11.5} height={22} rx={5.7} transform="rotate(-34 -18 -6)" {...skin} />
          {finger(-16.5, 15)}
          {finger(-8.3, 19)}
          {finger(-0.1, 18)}
          {finger(8.1, 13)}
          <rect x={-17} y={-28} width={34} height={29} rx={11} {...skin} />
        </g>
      );
    case 'point':
      // Index finger: it rises from the thumb-side edge of the fist, the other three fingers are curled beside it,
      // and the thumb folds across them. With the finger in the middle of the fist it read as a rude gesture.
      return (
        <g>
          <rect x={-17} y={-60} width={11.5} height={40} rx={5.75} {...skin} />
          {fist}
          <path d="M-4.5 -29.5 V-19 M3.5 -29.5 V-19 M10.5 -28.5 V-19" fill="none" stroke={K.line} strokeWidth={2.4} strokeLinecap="round" opacity={0.6} />
          <rect x={-13} y={-17} width={25} height={10.5} rx={5.25} transform="rotate(-8 0 -12)" {...skin} />
        </g>
      );
    case 'thumb':
      return (
        <g>
          <rect x={-14} y={-52} width={13} height={32} rx={6.5} {...skin} />
          {fist}
          <path d="M-2 -21 H14 M-3 -14 H14 M-2 -7 H13" fill="none" stroke={K.line} strokeWidth={2.4} strokeLinecap="round" opacity={0.6} />
        </g>
      );
    case 'two':
      return (
        <g>
          {finger(-13, 24, 9.4, -13)}
          {finger(1.5, 24, 9.4, 13)}
          {thumbSide}
          {fist}
        </g>
      );
    case 'three':
      return (
        <g>
          {finger(-15, 22, 9, -17)}
          {finger(-4.5, 25, 9)}
          {finger(6, 22, 9, 17)}
          {thumbSide}
          {fist}
        </g>
      );
    case 'paw':
      return (
        <g>
          <rect x={-15} y={-26} width={30} height={26} rx={11} {...skin} />
          {knuckles}
        </g>
      );
    case 'grip':
      return (
        <g>
          {prop ? <PropView kind={prop} t={t} /> : null}
          {fist}
          <path d="M-9 -21 H10 M-10 -14 H10 M-9 -7 H9" fill="none" stroke={K.line} strokeWidth={2.4} strokeLinecap="round" opacity={0.6} />
        </g>
      );
    case 'cover':
      // a flat hand laid over the eyes: one mitt shape with the fingers hinted
      return (
        <g>
          <rect x={-29} y={-30} width={13} height={24} rx={6.5} transform="rotate(-30 -20 -10)" {...skin} />
          <rect x={-19} y={-50} width={38} height={51} rx={14} {...skin} />
          <path d="M-9 -49 V-30 M0 -50 V-29 M9 -49 V-30" fill="none" stroke={K.line} strokeWidth={2.8} strokeLinecap="round" opacity={0.7} />
        </g>
      );
    case 'fist':
      return (
        <g>
          {fist}
          {knuckles}
        </g>
      );
    default:
      return null;
  }
};

const PropView: React.FC<{ kind: PropKind; t: number }> = ({ kind, t }) => {
  switch (kind) {
    case 'stopwatch':
      return (
        <g>
          <rect x={-5} y={-86} width={10} height={10} rx={2} fill="#C9CCD3" {...thin} />
          <circle cx={0} cy={-54} r={24} fill="#F1F2F4" {...thin} />
          <path d="M0 -74 V-70 M0 -38 V-34 M-20 -54 H-16 M16 -54 H20" fill="none" stroke={K.line} strokeWidth={2.4} strokeLinecap="round" />
          <line x1={0} y1={-54} x2={0} y2={-70} transform={`rotate(${(t * 360) % 360} 0 -54)`} stroke={C.red} strokeWidth={3.4} strokeLinecap="round" />
          <circle cx={0} cy={-54} r={3} fill={K.line} />
        </g>
      );
    case 'magnifier':
      return (
        <g>
          <line x1={0} y1={-34} x2={0} y2={-4} stroke={K.line} strokeWidth={14} strokeLinecap="round" />
          <line x1={0} y1={-34} x2={0} y2={-4} stroke="#5B4A3F" strokeWidth={6} strokeLinecap="round" />
          <circle cx={0} cy={-60} r={25} fill={K.skin} />
          <circle cx={0} cy={-60} r={25} fill="#DCEEFF" opacity={0.55} />
          {/* the eye, enlarged by the lens */}
          <ellipse cx={-1} cy={-59} rx={10.5} ry={13} fill={K.line} />
          <circle cx={-5} cy={-64} r={3.6} fill="#fff" />
          <circle cx={0} cy={-60} r={25} fill="none" stroke={K.line} strokeWidth={10} />
          <circle cx={0} cy={-60} r={25} fill="none" stroke="#D8DBE1" strokeWidth={4} />
        </g>
      );
    case 'phone':
      return (
        <g>
          <rect x={-15} y={-66} width={30} height={54} rx={7} fill="#20222A" {...thin} />
          <rect x={-10.5} y={-61} width={21} height={40} rx={3} fill={C.blue} opacity={0.9} />
          <path d="M-6 -52 H6 M-6 -45 H3 M-6 -38 H5" fill="none" stroke="#fff" strokeWidth={2.4} strokeLinecap="round" opacity={0.85} />
        </g>
      );
    case 'coffee': {
      const w = Math.sin(t * 3) * 2.5;
      return (
        <g>
          <path d={`M-12 -58 q${5 + w} -7 0 -14 q${-5 - w} -7 0 -13 M2 -58 q${5 - w} -7 0 -14 q${-5 + w} -7 0 -13`} fill="none" stroke="#fff" strokeWidth={3} strokeLinecap="round" opacity={0.6} />
          <path d="M12 -44 Q28 -44 28 -32 Q28 -20 12 -20" fill="none" stroke={K.line} strokeWidth={11} strokeLinecap="round" />
          <path d="M12 -44 Q28 -44 28 -32 Q28 -20 12 -20" fill="none" stroke="#F1F2F4" strokeWidth={4.5} strokeLinecap="round" />
          <rect x={-22} y={-52} width={36} height={40} rx={6} fill="#F1F2F4" {...thin} />
          <rect x={-22} y={-52} width={36} height={8} rx={4} fill={C.amber} {...thin} />
        </g>
      );
    }
  }
};

const Burst: React.FC<{ t: number }> = ({ t }) => {
  const k = 1 + Math.sin(t * 10) * 0.08;
  const rays: [number, number, number, number][] = [
    [150, 26, 150, 2],
    [122, 30, 112, 8],
    [178, 30, 188, 8],
    [100, 42, 82, 26],
    [200, 42, 218, 26],
  ];
  return (
    <g transform={`translate(150 40) scale(${k}) translate(-150 -40)`}>
      {rays.map(([x1, y1, x2, y2]) => (
        <g key={`${x2}-${y2}`}>
          <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={K.line} strokeWidth={10} strokeLinecap="round" />
          <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={C.amber} strokeWidth={5} strokeLinecap="round" />
        </g>
      ))}
    </g>
  );
};

const Laptop: React.FC = () => (
  <g>
    <rect x={86} y={204} width={128} height={84} rx={9} fill="#D5D8DE" {...stroke} />
    <rect x={86} y={278} width={128} height={12} rx={5} fill="#AEB2BB" {...thin} />
    <circle cx={150} cy={242} r={9} fill={C.amber} {...thin} />
  </g>
);

const Keyboard: React.FC = () => (
  <g>
    <rect x={66} y={262} width={168} height={30} rx={7} fill="#D5D8DE" {...stroke} />
    <path d="M78 271 H222 M78 280 H222" fill="none" stroke={K.line} strokeWidth={3} strokeDasharray="7 4" opacity={0.45} />
  </g>
);
