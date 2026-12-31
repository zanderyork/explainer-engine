import React from 'react';
import { pop, ramp } from '../../../lib';
import { FPS, MONO } from '../../../theme';
import { P, Shot, startFrame } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/pin';
import { T } from '../timing';
import markers from '../shots/switch.markers.json';

const M = markers as unknown as Markers;
const CUT = 165; // shot-local frame of the cut to the second look ("Flowing")
const DIGIT = { x: 795, y: 462, size: 250 }; // the big 1 / 0, in the calm corner beside the transistor

// Lines 11-12. "A transistor is just a switch. A tiny voltage opens the gate, and electrons flow.
//               Flowing is a one. Blocked is a zero."
// The picture is the Blender shot `switch` (blender/ask-ai/switch.py): one transistor lifted out of the field, its
// gate milky so the channel shows. The electrons crowd against the shut gate; on "voltage" a pulse runs down the
// gate's rail and the gate lights; on "electrons flow" they pour through from source to drain. Second look from
// "Flowing": on "Blocked" the gate goes dark, the channel empties and the electrons pile up at the source side.

const Big: React.FC<{ t: number; at: number; out: number; color: string; children: string }> = ({ t, at, out, color, children }) => {
  if (t < at) return null;
  const o = Math.min(1, pop(t, at) * 2) * (1 - ramp(t, out, out + 0.12));
  if (o <= 0.001) return null;
  return (
    <div
      style={{
        position: 'absolute',
        left: DIGIT.x - 120,
        top: DIGIT.y,
        width: 240,
        textAlign: 'center',
        fontFamily: MONO,
        fontWeight: 700,
        fontSize: DIGIT.size,
        lineHeight: 1,
        color,
        opacity: o,
        transform: `scale(${0.7 + 0.3 * pop(t, at)})`,
        transformOrigin: '50% 60%',
        textShadow: '0 0 28px rgba(244,243,240,0.95), 0 0 10px rgba(244,243,240,0.95), 0 10px 30px rgba(20,22,30,0.14)',
      }}
    >
      {children}
    </div>
  );
};

export const Switch: React.FC<SceneProps> = ({ t, from, to }) => {
  const sw = T.inLine(11, 'switch');
  const gate = T.inLine(11, 'gate');
  const electrons = T.inLine(11, 'electrons');
  const cut = (startFrame(from) + CUT) / FPS;
  const one = T.inLine(12, 'one');
  const blocked = T.inLine(12, 'Blocked');
  const zero = T.inLine(12, 'zero');
  return (
    <>
      <Shot file="switch" from={from} />
      <Pin m={M} name="switch" t={t} from={from} at={sw} out={gate - 0.3} dx={-75} dy={40} size={36}>
        Switch
      </Pin>
      <Pin m={M} name="switch" t={t} from={from} at={gate} out={cut - 0.24} dx={-75} dy={40} size={36} color={P.orange}>
        Gate
      </Pin>
      <Pin m={M} name="source" t={t} from={from} at={electrons} out={cut - 0.24} dy={60} size={30}>
        Source
      </Pin>
      <Pin m={M} name="drain" t={t} from={from} at={electrons + 0.12} out={cut - 0.24} dy={60} size={30}>
        Drain
      </Pin>
      <Big t={t} at={one} out={blocked - 0.06} color={P.orange}>
        1
      </Big>
      <Big t={t} at={zero} out={to + 1} color={P.ink}>
        0
      </Big>
    </>
  );
};
