import React from 'react';
import { pop } from '../../../lib';
import { FPS, MONO } from '../../../theme';
import { P, Shot, marker, startFrame } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { T } from '../timing';
import markers from '../shots/bits.markers.json';

const M = markers as unknown as Markers;
const BITS = [0, 0, 1, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0];
const FLIP: Record<number, number> = { 13: 82, 14: 90 }; // bit index -> shot-local frame at which it flips

// Line 13. "Every number in the model is a row of ones and zeros."
// The picture is the Blender shot `bits` (blender/ask-ai/bits.py): pull back from one blocked transistor to a row
// of sixteen, the ones conducting, the zeros shut, more rows out of focus behind. The overlay puts a 1 or a 0 over
// each, left to right from "row" to "zeros". Two of them flip once, and their digits with them.

export const Bits: React.FC<SceneProps> = ({ t, from }) => {
  const row = T.inLine(13, 'row');
  const zeros = T.inLine(13, 'zeros');
  const f0 = startFrame(from);
  return (
    <>
      <Shot file="bits" from={from} />
      {BITS.map((b0, i) => {
        const at = row + ((zeros - row) * i) / 15;
        if (t < at) return null;
        const flipAt = FLIP[i] === undefined ? Infinity : (f0 + FLIP[i]) / FPS;
        const bit = t >= flipAt ? 1 - b0 : b0;
        const p = marker(M, `b${i}`, t, from);
        const k = Math.min(pop(t, at), t >= flipAt ? 0.55 + 0.45 * pop(t, flipAt) : 1);
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: p.x - 32,
              top: p.y - 72,
              width: 64,
              textAlign: 'center',
              fontFamily: MONO,
              fontWeight: 700,
              fontSize: 58,
              lineHeight: '64px',
              color: bit ? P.orange : P.ink,
              opacity: Math.min(1, pop(t, at) * 2),
              transform: `scale(${0.5 + 0.5 * k})`,
              textShadow: '0 0 14px rgba(244,243,240,1), 0 0 6px rgba(244,243,240,1), 0 0 3px rgba(244,243,240,1)',
            }}
          >
            {bit}
          </div>
        );
      })}
    </>
  );
};
