import React from 'react';
import { pop } from '../../../lib';
import { C } from '../../../theme';
import { Shot, Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';

// Line 7. "Between them was a gap. That's where projects went to die."
// The picture is the Blender shot `gap` (blender/fde/gap.py): projects are pushed off both rims, the camera tips
// over the edge and falls with them to the canyon floor, a graveyard of broken crates. On "die" the last crate
// lands, its status light turns red and goes out, and the label pops.

export const Gap: React.FC<SceneProps> = ({ t, from }) => {
  const die = T.inLine(7, 'die');
  return (
    <>
      <Shot file="gap" from={from} />
      {t >= die && (
        <Tag x={540} y={700} center color={C.red} size={44} opacity={Math.min(1, pop(t, die) * 2)} scale={0.6 + 0.4 * pop(t, die)}>
          Where projects die
        </Tag>
      )}
    </>
  );
};
