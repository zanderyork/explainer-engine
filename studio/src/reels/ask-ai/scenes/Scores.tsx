import React from 'react';
import { BigNumber } from '../parts/numBig';
import { Shot } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';

// Line 17. "Out the other end comes one thing. A score for every piece it could say next."
// The picture is the Blender shot `scores` (blender/ask-ai/scores.py): the far end of the model and, in front of it,
// a field of token keys out to the haze; a wave of orange crosses them on "one thing"; on "score" a frosted bar
// lifts every key to its own height and the camera settles on the six nearest (Sun the tallest).
// The only overlay is how many scores there are; it leaves as the camera settles on the six keys.

export const Scores: React.FC<SceneProps> = ({ t, from }) => {
  const score = T.inLine(17, 'score');
  return (
    <>
      <Shot file="scores" from={from} />
      <BigNumber t={t} at={score} dur={0.9} to={128000} label="Scores" size={132} out={T.inLine(17, 'could')} />
    </>
  );
};
