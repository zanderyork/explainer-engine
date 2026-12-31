import React from 'react';
import { pop } from '../../../lib';
import { C } from '../../../theme';
import { Shot, Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';

// Line 13. "And they don't type every line. They direct coding agents. That's the expectation now."
// The picture is the Blender shot `agents` (blender/fde/agents.py): the workshop at night, the fde pawn on a podium
// conducting seven agent drones that build a machine, a keyboard lying dark in the foreground.

export const Agents: React.FC<SceneProps> = ({ t, from }) => {
  const at = T.inLine(13, 'agents');
  const p = pop(t, at);
  return (
    <>
      <Shot file="agents" from={from} />
      {t >= at && (
        <Tag x={540} y={394} center color={C.amber} size={36} opacity={Math.min(1, p * 2)} scale={0.6 + 0.4 * p}>
          Directs coding agents
        </Tag>
      )}
    </>
  );
};
