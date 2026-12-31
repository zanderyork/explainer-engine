import React from 'react';
import { BigNumber } from '../parts/numBig';
import { Pin } from '../parts/pin';
import { Shot } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { T } from '../timing';
import raw from '../shots/weights.markers.json';

const M = raw as unknown as Markers;

// Line 7. "The model is numbers too. Over four hundred billion of them."
// The picture is the Blender shot `weights` (blender/ask-ai/weights.py): from the head of the " sky" ribbon the
// camera cranes up and back to the model, a deck of 126 frosted slabs running into the haze, the six ribbons small in
// front of it; on "numbers" every slab fills with numbers; then the camera sinks toward the first slab's face.
// Overlays: the label on the model, then how many numbers it is.

export const Weights: React.FC<SceneProps> = ({ t, from }) => {
  const four = T.inLine(7, 'four');
  return (
    <>
      <Shot file="weights" from={from} />
      <Pin m={M} name="model" t={t} from={from} at={T.inLine(7, 'model')} out={four - 0.12} size={36}>
        The model
      </Pin>
      <BigNumber t={t} at={four} dur={T.inLine(7, 'of') - four} to={405000000000} size={100} />
    </>
  );
};
