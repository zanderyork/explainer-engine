import React from 'react';
import { pop, ramp } from '../../../lib';
import { C } from '../../../theme';
import { Shot, Tag, marker } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { T } from '../timing';
import markers from '../shots/two.markers.json';

// Lines 10-12. "Through that field, your phone sends two things. The stand-in number, and a code that works
//               exactly once. Steal them both, and you've got nothing."
// The picture is the Blender shot `two` (blender/tap-to-pay/two.py); this pins the three labels to it.

const M = markers as unknown as Markers;

export const TwoThings: React.FC<SceneProps> = ({ t, from }) => {
  const standIn = T.inLine(11, 'stand-in');
  const code = T.inLine(11, 'code');
  const exactly = T.inLine(11, 'exactly');
  const nothing = T.inLine(12, 'nothing');

  // both labels let go as the pair dives for the reader
  const leave = 1 - ramp(t, exactly + 0.2, exactly + 0.5);
  const card = marker(M, 'card', t, from);
  const tile = marker(M, 'code', t, from);
  const copy = marker(M, 'copy', t, from);
  const a = pop(t, standIn);
  const b = pop(t, code);
  const used = pop(t, nothing + 0.1);

  return (
    <>
      <Shot file="two" from={from} />
      {a > 0 && leave > 0 && (
        <Tag x={Math.max(250, card.x)} y={card.y - 196} center color={C.amber} size={32} opacity={Math.min(1, a) * leave} scale={0.7 + 0.3 * a}>
          Stand-in number
        </Tag>
      )}
      {b > 0 && leave > 0 && (
        <Tag x={Math.min(840, tile.x)} y={tile.y + 176} center color={C.amber} size={32} opacity={Math.min(1, b) * leave} scale={0.7 + 0.3 * b}>
          One-time code
        </Tag>
      )}
      {used > 0 && (
        <div style={{ position: 'absolute', left: Math.min(copy.x, 810), top: copy.y + 6, transform: `rotate(-6deg)` }}>
          <Tag x={0} y={0} center color={C.red} size={42} opacity={Math.min(1, used)} scale={1.5 - 0.5 * used}>
            Already used
          </Tag>
        </div>
      )}
    </>
  );
};
