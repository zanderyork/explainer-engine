import React from 'react';
import { pop } from '../../../lib';
import { C } from '../../../theme';
import { Shot, Tag, marker } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { T } from '../timing';
import raw from '../shots/forward.markers.json';

// Lines 8-9. "Then one company tried something strange. It sent its engineers to sit inside the customer's building.
//             It called them forward deployed engineers."
// The picture is the Blender shot `forward` (blender/fde/forward.py): one blue engineer hops off the cliff edge, a
// plank of light appears under every hop, and it crosses the canyon into the office tower. On "forward" it turns
// amber and the label pops above it.

const M = raw as unknown as Markers;

export const Forward: React.FC<SceneProps> = ({ t, from }) => {
  const at = T.inLine(9, 'forward');
  if (t < at) return <Shot file="forward" from={from} />;
  const p = marker(M, 'fde', t, from);
  // The label is wide: follow the pawn, but keep the whole pill inside the stage.
  const x = Math.min(600, Math.max(480, p.x));
  return (
    <>
      <Shot file="forward" from={from} />
      <Tag x={x} y={p.y - 118} center color={C.amber} size={40} opacity={Math.min(1, pop(t, at) * 2)} scale={0.6 + 0.4 * pop(t, at)}>
        Forward deployed engineer
      </Tag>
    </>
  );
};
