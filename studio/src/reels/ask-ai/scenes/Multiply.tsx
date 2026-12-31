import React from 'react';
import { BigNumber } from '../parts/numBig';
import { Shot } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';

// Line 8. "To answer, it multiplies your numbers by its numbers. Hundreds of billions of times. For one piece of
//          one word."
// The picture is the Blender shot `multiply` (blender/ask-ai/multiply.py): the ribbons slide into the first slab and
// an orange x sparks where a ribbon cell meets a slab cell; then we fly down the model behind the ribbons, slab
// after slab lighting as they pass; at the far end a single blank tile slides out and stays blank.
// The only overlay is the count of multiplications.

export const Multiply: React.FC<SceneProps> = ({ t, from }) => {
  const hundreds = T.inLine(8, 'Hundreds');
  return (
    <>
      <Shot file="multiply" from={from} />
      <BigNumber
        t={t}
        at={hundreds}
        dur={T.inLine(8, 'times') - hundreds}
        to={405000000000}
        label="Multiplications"
        size={100}
        out={T.inLine(8, 'For') - 0.2}
      />
    </>
  );
};
