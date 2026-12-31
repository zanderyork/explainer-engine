import React from 'react';
import { pop } from '../../../lib';
import { C } from '../../../theme';
import { Shot, Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';

// Line 22. "Send this to someone who still swipes."
// The picture is the Blender shot `swipe` (blender/tap-to-pay/swipe.py): a card dragged through an old swipe terminal
// in slow motion; on "swipes" its number lifts off the stripe and hangs in the air, red. This adds the one ask.

export const Swipe: React.FC<SceneProps> = ({ t, from }) => {
  const p = pop(t, T.inLine(22, 'Send') + 0.04);
  return (
    <>
      <Shot file="swipe" from={from} />
      {p > 0 && (
        <Tag x={540} y={392} center color={C.white} size={40} opacity={Math.min(1, p * 2)} scale={0.7 + 0.3 * p}>
          Send this to them
        </Tag>
      )}
    </>
  );
};
