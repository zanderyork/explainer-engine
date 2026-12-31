import React from 'react';
import { pop, ramp } from '../../../lib';
import { FPS, MONO } from '../../../theme';
import { P, Shot, marker, startFrame } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/pin';
import { T } from '../timing';
import raw from '../shots/wrong.markers.json';

// Line 20. "And why it can sound sure and still be wrong. It's not looking anything up. It's predicting."
// The picture is the Blender shot `wrong` (blender/ask-ai/wrong.py): a fresh chat, "How many R's in strawberry?",
// the answer "There are 2." landing piece by piece; on "wrong" a red cross stamps onto the 2 and a ceramic tile with
// the word drops in, its three r's lighting red one after another. The overlay counts them, 1 2 3, on the tile above
// each r, and names what the model is really doing on "predicting".

const M = raw as unknown as Markers;
// Shot-local frames on which the three r's light (R_AT in wrong.py).
const R_AT = [78, 89, 100];

export const Wrong: React.FC<SceneProps> = ({ t, from }) => {
  const at = (f: number) => (startFrame(from) + f) / FPS;
  const predicting = T.inLine(20, 'predicting');
  const leave = 1 - ramp(t, predicting - 0.45, predicting - 0.2); // the camera goes back down to the answer
  return (
    <>
      <Shot file="wrong" from={from} />
      {R_AT.map((f, i) => {
        const start = at(f);
        if (t < start || leave <= 0) return null;
        const p = marker(M, `r${i + 1}`, t, from);
        const k = pop(t, start);
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: p.x + [0, -9, 9][i], // the last two r's are neighbours: keep their numbers apart
              top: p.y,
              transform: `translate(-50%, -50%) scale(${0.5 + 0.5 * k})`,
              opacity: Math.min(1, k * 2) * leave * (p.visible ? 1 : 0),
              fontFamily: MONO,
              fontWeight: 700,
              fontSize: 62,
              lineHeight: 1,
              color: P.red,
            }}
          >
            {i + 1}
          </div>
        );
      })}
      <Pin m={M} name="below" t={t} from={from} at={predicting} dy={0} size={46}>
        Predicting
      </Pin>
    </>
  );
};
