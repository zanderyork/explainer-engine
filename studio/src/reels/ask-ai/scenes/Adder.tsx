import React from 'react';
import { pop, ramp } from '../../../lib';
import { FPS, MONO } from '../../../theme';
import { P, Shot, Tag, marker, startFrame } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/pin';
import { T } from '../timing';
import markers from '../shots/adder.markers.json';

const M = markers as unknown as Markers;
const SUM_OUT = 82; // shot-local frame at which the sum's pulse leaves the block

// Line 14. "Wire a few dozen switches together, and they can add. Wire up thousands, and they multiply."
// The picture is the Blender shot `adder` (blender/ask-ai/adder.py): copper wiring grows over 28 transistors on two
// metal levels; two numbers go in on the input wires as pulses, lowest bit first, and the sum comes out on the
// output wire; then the camera pulls up and out and the block is one tile in an array of them.
// Overlay: 0101 + 0011 = 1000 pinned to the three wires, ADD, then MULTIPLY.

const Num: React.FC<{ t: number; from: number; name: string; at: number; out: number; color?: string; pre?: string; children: string }> = ({
  t,
  from,
  name,
  at,
  out,
  color = P.ink,
  pre,
  children,
}) => {
  if (t < at) return null;
  const o = Math.min(1, pop(t, at) * 2) * (1 - ramp(t, out, out + 0.15));
  if (o <= 0.001) return null;
  const p = marker(M, name, t, from);
  return (
    <div
      style={{
        position: 'absolute',
        left: p.x,
        top: p.y - 46,
        transform: `translate(-50%, -50%) scale(${0.6 + 0.4 * pop(t, at)})`,
        padding: '2px 16px',
        borderRadius: 14,
        background: 'rgba(255,255,255,0.94)',
        boxShadow: '0 10px 28px rgba(20,22,30,0.16), 0 2px 6px rgba(20,22,30,0.10)',
        fontFamily: MONO,
        fontWeight: 700,
        fontSize: 54,
        lineHeight: '68px',
        whiteSpace: 'nowrap',
        color,
        opacity: o,
      }}
    >
      {pre && <span style={{ color: P.grey, marginRight: 12 }}>{pre}</span>}
      {children}
    </div>
  );
};

export const Adder: React.FC<SceneProps> = ({ t, from }) => {
  const and = T.inLine(14, 'and');
  const add = T.inLine(14, 'add');
  const thousands = T.inLine(14, 'thousands');
  const multiply = T.inLine(14, 'multiply');
  const sum = (startFrame(from) + SUM_OUT) / FPS;
  const out = thousands - 0.2;
  const mp = pop(t, multiply);
  return (
    <>
      <Shot file="adder" from={from} />
      <Num t={t} from={from} name="a" at={and} out={out}>
        0101
      </Num>
      <Num t={t} from={from} name="b" at={and + 0.12} out={out} pre="+">
        0011
      </Num>
      <Num t={t} from={from} name="sum" at={sum} out={out} color={P.orange} pre="=">
        1000
      </Num>
      <Pin m={M} name="add" t={t} from={from} at={add} out={out} dy={285} size={38} color={P.orange}>
        Add
      </Pin>
      {t >= multiply && (
        <>
          <div
            style={{
              position: 'absolute',
              left: 0,
              top: 470,
              width: 1080,
              textAlign: 'center',
              fontFamily: MONO,
              fontWeight: 700,
              fontSize: 190,
              lineHeight: '190px',
              color: P.orange,
              opacity: Math.min(1, mp * 2),
              transform: `scale(${0.6 + 0.4 * mp})`,
              transformOrigin: '540px 95px',
              textShadow: '0 0 30px rgba(244,243,240,1), 0 0 12px rgba(244,243,240,1), 0 10px 30px rgba(20,22,30,0.16)',
            }}
          >
            ×
          </div>
          <Tag x={540} y={700} center size={40} color={P.orange} opacity={Math.min(1, mp * 2)} scale={0.6 + 0.4 * mp}>
            Multiply
          </Tag>
        </>
      )}
    </>
  );
};
