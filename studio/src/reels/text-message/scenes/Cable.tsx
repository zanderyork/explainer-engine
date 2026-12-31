import React from 'react';
import { pop, ramp } from '../../../lib';
import { Camera } from '../../../components/Stage';
import { C } from '../../../theme';
import { T } from '../timing';
import type { SceneProps } from '../parts';
import { DeepSea } from '../parts/seaBackdrop';
import { PopTag, lerp, rnd } from '../parts/seaUtil';

/**
 * Line 15, second half. The cut end of an undersea cable, telescoped, then a garden hose at the same width.
 * "...in a cable no thicker than a garden hose."
 */

const K = 0.27; // how much the end faces are turned toward us
const R = 165; // cable and hose radius: the same
const CY = 655; // cable centre line once the hose is in
const HY = 1088; // hose centre line
const PIVOT = 1000;

// cable layers, stepped back from the cut end
const X_JACKET = 300;
const R_ARMOUR = 128;
const X_ARMOUR = 535;
const R_COPPER = 70;
const X_COPPER = 735;

/** A cylinder lying along x with its right end turned to the viewer. */
const cyl = (x0: number, x1: number, r: number) => `M${x0} ${-r} L${x1} ${-r} A${r * K} ${r} 0 0 1 ${x1} ${r} L${x0} ${r} Z`;
/** The half of a ring around the cylinder that we can see (it bulges away from the visible end). */
const ring = (x: number, r: number) => `M${x} ${-r} A${r * K} ${r} 0 0 0 ${x} ${r}`;

const FIBRES = Array.from({ length: 7 }, (_, i) => {
  const y0 = (i - 3) * 7;
  const len = 175 + rnd(i + 5) * 75;
  const y1 = (i - 3) * 30 + (rnd(i + 20) - 0.5) * 16;
  return { y0, x1: X_COPPER + len, y1, d: `M${X_COPPER - 6} ${y0} Q${X_COPPER + len * 0.5} ${y0 + (y1 - y0) * 0.15} ${X_COPPER + len} ${y1}` };
});

export const Cable: React.FC<SceneProps> = ({ t, from, to }) => {
  const tCable = T.inLine(15, 'cable');
  const tNo = T.inLine(15, 'no');
  const tThicker = T.inLine(15, 'thicker');
  const tGarden = T.inLine(15, 'garden');
  const tHose = T.inLine(15, 'hose');

  // pull back and lift on "garden" to make room for the hose; both stay at one scale
  const back = pop(t, tGarden);
  const s = lerp(1.28, 1, back) * lerp(0.96, 1, ramp(t, from, from + 0.15));
  const dy = lerp(215, 0, back);
  const hoseIn = pop(t, tGarden);
  const hoseX = (1 - hoseIn) * -960;
  const same = pop(t, tHose);
  const glow = 0.8 + 0.2 * Math.sin(t * 9);
  const group = { transform: `translateY(${dy}px) scale(${s})`, transformOrigin: `${PIVOT}px ${CY}px` };

  return (
    <>
      <DeepSea t={t} />
      <Camera t={t} from={from} to={to} s0={1} s1={1.04} origin={[540, 815]}>
        <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
          <defs>
            <linearGradient id="cb-jacket" gradientUnits="userSpaceOnUse" x1={0} y1={-R} x2={0} y2={R}>
              <stop offset="0%" stopColor="#2A3140" />
              <stop offset="9%" stopColor="#77849A" />
              <stop offset="20%" stopColor="#3A414E" />
              <stop offset="48%" stopColor="#191C22" />
              <stop offset="84%" stopColor="#07080B" />
              <stop offset="96%" stopColor="#0B111C" />
              <stop offset="100%" stopColor="#1B3156" />
            </linearGradient>
            <linearGradient id="cb-steel" gradientUnits="userSpaceOnUse" x1={0} y1={-R_ARMOUR} x2={0} y2={R_ARMOUR}>
              <stop offset="0%" stopColor="#66707E" />
              <stop offset="12%" stopColor="#F2F6FA" />
              <stop offset="30%" stopColor="#A4AFBC" />
              <stop offset="58%" stopColor="#5C6570" />
              <stop offset="88%" stopColor="#2A2F37" />
              <stop offset="100%" stopColor="#5E7088" />
            </linearGradient>
            <radialGradient id="cb-wire" cx="38%" cy="30%">
              <stop offset="0%" stopColor="#FFFFFF" />
              <stop offset="45%" stopColor="#B4BEC9" />
              <stop offset="100%" stopColor="#4B535E" />
            </radialGradient>
            <linearGradient id="cb-copper" gradientUnits="userSpaceOnUse" x1={0} y1={-R_COPPER} x2={0} y2={R_COPPER}>
              <stop offset="0%" stopColor="#99532A" />
              <stop offset="13%" stopColor="#FFDDB8" />
              <stop offset="30%" stopColor="#EC9A62" />
              <stop offset="58%" stopColor="#BE6832" />
              <stop offset="88%" stopColor="#6A3216" />
              <stop offset="100%" stopColor="#A85E30" />
            </linearGradient>
            <linearGradient id="cb-hose" gradientUnits="userSpaceOnUse" x1={0} y1={-R} x2={0} y2={R}>
              <stop offset="0%" stopColor="#1B6A36" />
              <stop offset="10%" stopColor="#8BEA9E" />
              <stop offset="24%" stopColor="#45B560" />
              <stop offset="56%" stopColor="#1F7D3A" />
              <stop offset="88%" stopColor="#0A431C" />
              <stop offset="100%" stopColor="#1C6C46" />
            </linearGradient>
            <linearGradient id="cb-brass" gradientUnits="userSpaceOnUse" x1={0} y1={-182} x2={0} y2={182}>
              <stop offset="0%" stopColor="#8A6418" />
              <stop offset="12%" stopColor="#FFF3B5" />
              <stop offset="27%" stopColor="#EBC658" />
              <stop offset="56%" stopColor="#B98B28" />
              <stop offset="88%" stopColor="#664610" />
              <stop offset="100%" stopColor="#A68430" />
            </linearGradient>
            <radialGradient id="cb-hole" cx="60%" cy="45%">
              <stop offset="0%" stopColor="#050604" />
              <stop offset="100%" stopColor="#2B2410" />
            </radialGradient>
            <filter id="cb-b3" x="-50%" y="-50%" width="200%" height="200%">
              <feGaussianBlur stdDeviation="3" />
            </filter>
            <filter id="cb-b8" x="-100%" y="-300%" width="300%" height="700%">
              <feGaussianBlur stdDeviation="8" />
            </filter>
            <filter id="cb-b24" x="-50%" y="-50%" width="200%" height="200%">
              <feGaussianBlur stdDeviation="24" />
            </filter>
          </defs>

          {/* ---------- garden hose ---------- */}
          {hoseIn > 0 ? (
            <g transform={`translate(${hoseX + 170} ${HY})`}>
              <path d={cyl(-520, 700, R * 0.94)} fill="#000" opacity={0.5} transform="translate(10 46)" filter="url(#cb-b24)" />
              <path d={cyl(-520, 430, R)} fill="url(#cb-hose)" />
              {Array.from({ length: 41 }, (_, i) => {
                const x = -480 + i * 22.5;
                return (
                  <g key={i} fill="none">
                    <path d={ring(x, R)} stroke="rgba(0,30,10,0.38)" strokeWidth={6} />
                    <path d={ring(x + 6, R)} stroke="rgba(220,255,225,0.16)" strokeWidth={2.5} />
                  </g>
                );
              })}
              <path d={`M-520 ${-R + 22} L430 ${-R + 22}`} stroke="#E9FFEA" strokeOpacity={0.35} strokeWidth={9} filter="url(#cb-b3)" />
              {/* brass coupling */}
              <path d={cyl(425, 560, 182)} fill="url(#cb-brass)" stroke="#3D2A08" strokeWidth={1.5} />
              {Array.from({ length: 15 }, (_, i) => {
                const a = ((i - 7) / 7) * 1.36;
                const y = 182 * Math.sin(a);
                return <line key={i} x1={432} y1={y} x2={560 + 182 * K * Math.cos(a) - 4} y2={y} stroke="rgba(60,38,4,0.5)" strokeWidth={3} />;
              })}
              <path d={ring(425, 182)} fill="none" stroke="rgba(255,245,190,0.5)" strokeWidth={3} />
              <ellipse cx={560} rx={182 * K} ry={182} fill="#6B4A12" />
              <ellipse cx={560} rx={182 * K} ry={182} fill="none" stroke="#FFF0AE" strokeOpacity={0.7} strokeWidth={2.5} />
              <path d={cyl(560, 690, 130)} fill="url(#cb-brass)" stroke="#3D2A08" strokeWidth={1.5} />
              {Array.from({ length: 9 }, (_, i) => (
                <g key={i} fill="none">
                  <path d={ring(584 + i * 13, 130)} stroke="rgba(55,34,4,0.6)" strokeWidth={4} />
                  <path d={ring(588 + i * 13, 130)} stroke="rgba(255,246,196,0.35)" strokeWidth={1.5} />
                </g>
              ))}
              <ellipse cx={690} rx={130 * K} ry={130} fill="#D9B145" stroke="#FFF3B5" strokeWidth={2.5} />
              <ellipse cx={690} rx={96 * K} ry={96} fill="url(#cb-hole)" stroke="#5C420E" strokeWidth={3} />
            </g>
          ) : null}

          {/* ---------- the cable, cut and telescoped ---------- */}
          <g style={group}>
            <g transform={`translate(0 ${CY})`}>
              <path d={cyl(-420, 900, R * 0.9)} fill="#000" opacity={0.45} transform="translate(10 50)" filter="url(#cb-b24)" />
              {/* outer jacket */}
              <path d={cyl(-420, X_JACKET, R)} fill="url(#cb-jacket)" />
              <path d={`M-420 ${-R + 20} L${X_JACKET + 6} ${-R + 20}`} stroke="#DCE8FF" strokeOpacity={0.4} strokeWidth={8} filter="url(#cb-b3)" />
              <path d={`M-420 ${R - 5} L${X_JACKET + 30} ${R - 5}`} stroke="#3F74C8" strokeOpacity={0.4} strokeWidth={3} filter="url(#cb-b3)" />
              <ellipse cx={X_JACKET} rx={R * K} ry={R} fill="#22262E" stroke="#8C97AA" strokeWidth={2.5} />
              <ellipse cx={X_JACKET} rx={(R - 14) * K} ry={R - 14} fill="#0B0C10" />

              {/* steel armour wires */}
              <path d={cyl(X_JACKET - 8, X_ARMOUR, R_ARMOUR)} fill="url(#cb-steel)" />
              {Array.from({ length: 13 }, (_, i) => {
                const a = ((i - 6) / 6) * 1.42;
                const y = R_ARMOUR * Math.sin(a);
                const tilt = 9 * Math.cos(a);
                return (
                  <g key={i}>
                    <line x1={X_JACKET + 28} y1={y - tilt} x2={X_ARMOUR + R_ARMOUR * K * Math.cos(a)} y2={y + tilt} stroke="rgba(10,14,20,0.55)" strokeWidth={2.5} />
                    <line x1={X_JACKET + 28} y1={y - tilt + 3} x2={X_ARMOUR + R_ARMOUR * K * Math.cos(a)} y2={y + tilt + 3} stroke="rgba(255,255,255,0.22)" strokeWidth={1.5} />
                  </g>
                );
              })}
              <ellipse cx={X_ARMOUR} rx={R_ARMOUR * K} ry={R_ARMOUR} fill="#14171C" stroke="#DDE4EC" strokeWidth={2} />
              {Array.from({ length: 20 }, (_, i) => {
                const a = (i / 20) * Math.PI * 2;
                return <ellipse key={i} cx={X_ARMOUR + 110 * K * Math.cos(a)} cy={110 * Math.sin(a)} rx={16 * K + 1.5} ry={16} fill="url(#cb-wire)" stroke="#1B1F26" strokeWidth={1.2} />;
              })}
              <ellipse cx={X_ARMOUR} rx={92 * K} ry={92} fill="#0C0D11" stroke="#3B4350" strokeWidth={2} />

              {/* copper tube */}
              <path d={cyl(X_ARMOUR - 4, X_COPPER, R_COPPER)} fill="url(#cb-copper)" />
              <path d={`M${X_ARMOUR + 22} ${-R_COPPER + 12} L${X_COPPER + 4} ${-R_COPPER + 12}`} stroke="#FFF1DE" strokeOpacity={0.55} strokeWidth={5} filter="url(#cb-b3)" />
              <ellipse cx={X_COPPER} rx={R_COPPER * K} ry={R_COPPER} fill="#F2A873" stroke="#FFE2C4" strokeWidth={2} />
              <ellipse cx={X_COPPER} rx={48 * K} ry={48} fill="#1A0E07" />
              <ellipse cx={X_COPPER} rx={48 * K + 4} ry={40} fill={C.amber} opacity={0.75 * glow} filter="url(#cb-b8)" />

              {/* hair-thin glass fibres, carrying the light */}
              {FIBRES.map((f, i) => (
                <g key={i} fill="none" strokeLinecap="round">
                  <path d={f.d} stroke={C.amber} strokeWidth={12} opacity={0.5 * glow} filter="url(#cb-b8)" />
                  <path d={f.d} stroke="#FFE3A1" strokeWidth={3.2} />
                  <path d={f.d} stroke="#FFFFFF" strokeWidth={3.2} strokeDasharray="26 70" strokeDashoffset={-t * 300 - i * 31} />
                  <circle cx={f.x1} cy={f.y1} r={15 + 4 * Math.sin(t * 12 + i * 1.7)} fill={C.amber} opacity={0.75} filter="url(#cb-b8)" />
                  <circle cx={f.x1} cy={f.y1} r={5} fill="#FFFFFF" />
                </g>
              ))}

              {/* leaders */}
              {[
                { at: tCable, x: 418, y0: -R - 62, y1: -R_ARMOUR + 10 },
                { at: tNo, x: 648, y0: -R + 22, y1: -R_COPPER + 8 },
                { at: tThicker, x: 880, y0: 92, y1: 36 },
              ].map((l) => {
                const p = ramp(t, l.at, l.at + 0.12);
                return p > 0 ? (
                  <g key={l.x} opacity={p}>
                    <line x1={l.x} y1={l.y0} x2={l.x} y2={l.y1} stroke="#FFFFFF" strokeWidth={2.5} />
                    <circle cx={l.x} cy={l.y1} r={6} fill="#FFFFFF" />
                  </g>
                ) : null;
              })}
            </g>
          </g>

          {/* ---------- one bracket across both ---------- */}
          {same > 0 ? (
            <g stroke="#FFFFFF" strokeWidth={5} strokeLinecap="round" opacity={Math.min(1, same * 2)}>
              {[CY, HY].map((y) => {
                const h = R * same;
                return (
                  <g key={y}>
                    <line x1={150} y1={y - h} x2={150} y2={y + h} />
                    <line x1={128} y1={y - h} x2={172} y2={y - h} />
                    <line x1={128} y1={y + h} x2={172} y2={y + h} />
                  </g>
                );
              })}
              <line x1={150} y1={CY + R} x2={150} y2={HY - R} strokeWidth={3} strokeDasharray="2 10" />
            </g>
          ) : null}
        </svg>

        {/* labels ride with the cable */}
        <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, ...group }}>
          <PopTag x={270} y={CY - R - 118} p={pop(t, tCable)} size={32} ox={150}>
            Steel wires
          </PopTag>
          <PopTag x={566} y={CY - R - 34} p={pop(t, tNo)} size={32} ox={80}>
            Copper
          </PopTag>
          <PopTag x={672} y={CY + 92} p={pop(t, tThicker)} color={C.amber} size={32} ox={200}>
            Glass fibers
          </PopTag>
        </div>
        <PopTag x={62} y={(CY + HY) / 2 - 31} p={same} size={34} ox={90}>
          Same width
        </PopTag>

      </Camera>
    </>
  );
};
