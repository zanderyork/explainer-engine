import React from 'react';
import { BigNumber } from '../parts/numBig';
import { Shot } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';

// Line 6. "Each number unlocks a list of sixteen thousand more. That list is what the piece means."
// The picture is the Blender shot `vector` (blender/ask-ai/vector.py): the " sky" tile (13180) comes forward; on
// "list" a roll of number cells unrolls behind it into a ribbon running off into the distance and the camera swoops
// along it; on "That list" a high wide view of all six lists cranes down to the head of the ribbon, where the tile
// turns back to its word on "means". The only overlay is the length of the list.

export const Vector: React.FC<SceneProps> = ({ t, from }) => {
  const sixteen = T.inLine(6, 'sixteen');
  const more = T.inLine(6, 'more');
  return (
    <>
      <Shot file="vector" from={from} />
      <BigNumber t={t} at={sixteen} dur={more - sixteen} to={16384} label="Numbers" out={T.inLine(6, 'That') - 0.22} />
    </>
  );
};
