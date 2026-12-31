import React from 'react';
import { C } from '../../../theme';
import { Shot } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin, Tick } from '../parts/bankPin';
import { T } from '../timing';
import raw from '../shots/check.markers.json';

// Lines 15-16. "Your bank checks the code, checks your balance, and says yes.
//               The answer races back the same way, and the reader beeps."
// The picture is the Blender shot `check` (blender/tap-to-pay/check.py): in the vault the code tile and the scale
// turn green, green floods the room, the answer tears back down the line, and the reader shows APPROVED.

const M = raw as unknown as Markers;

export const Check: React.FC<SceneProps> = ({ t, from }) => {
  const out = T.inLine(15, 'yes') + 0.3; // the camera leaves the vault
  return (
    <>
      <Shot file="check" from={from} />
      <Pin m={M} name="code" t={t} from={from} at={T.inLine(15, 'code')} out={out} color={C.green} dy={48}>
        Code
        <Tick />
      </Pin>
      <Pin m={M} name="scale" t={t} from={from} at={T.inLine(15, 'balance')} out={out} color={C.green} dy={48} dx={-24}>
        Balance
        <Tick />
      </Pin>
    </>
  );
};
