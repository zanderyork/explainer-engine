import React from 'react';
import { Shot } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/pin';
import { T } from '../timing';
import raw from '../shots/parallel.markers.json';

// Line 15. "A GPU runs thousands of those at once. That's why A.I. lives on them."
// The picture is the Blender shot `parallel` (blender/ask-ai/parallel.py): one unbroken pull-out from the die's
// surface, thousands of identical blocks that all fire together on "once" and then in waves, to the whole module
// on "lives", then the sled of eight, the rack and the row, everything pulsing. One label, when the module is whole.

const M = raw as unknown as Markers;

export const Parallel: React.FC<SceneProps> = ({ t, from }) => {
  const lives = T.inLine(15, 'lives');
  return (
    <>
      <Shot file="parallel" from={from} />
      <Pin m={M} name="module" t={t} from={from} at={lives - 0.1} out={lives + 0.5} size={40} dy={250}>
        GPU
      </Pin>
    </>
  );
};
