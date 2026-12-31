import React from 'react';
import { Counter } from '../../../components/Stage';
import { pop, ramp } from '../../../lib';
import { C } from '../../../theme';
import { Shot, Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';

// Lines 1-3. "The most wanted engineer in tech isn't the best coder. Postings for this job jumped over eight hundred
//             percent in nine months. Here's why. And how to become one."
// The picture is the Blender shot `hook` (blender/fde/hook.py): a searchlight sweeps a grid of blue pawns and locks
// onto the one amber pawn; more beams converge on it while the number climbs; then the camera cranes up to show the
// canyon world and the amber pawn hops to the cliff edge. The only overlay is the number.

export const Hook: React.FC<SceneProps> = ({ t, from }) => {
  const eight = T.inLine(2, 'eight');
  const percent = T.inLine(2, 'percent');
  const out = T.inLine(3, "Here's") - 0.2; // gone before the camera cranes up
  const leave = 1 - ramp(t, out, out + 0.25);
  const show = t >= eight && leave > 0;
  return (
    <>
      <Shot file="hook" from={from} />
      {show && (
        <>
          <Tag x={540} y={404} center size={32} opacity={Math.min(1, pop(t, eight) * 2) * leave} scale={0.6 + 0.4 * pop(t, eight)}>
            Job postings
          </Tag>
          <div
            style={{
              position: 'absolute',
              left: 0,
              top: 432,
              width: 1080,
              textAlign: 'center',
              opacity: Math.min(1, pop(t, eight) * 2) * leave,
              transform: `scale(${0.8 + 0.2 * pop(t, eight)})`,
              transformOrigin: '540px 110px',
              filter: 'drop-shadow(0 8px 28px rgba(0,0,0,0.75))',
            }}
          >
            <Counter t={t} start={eight} from={0} to={800} dur={percent - eight} size={176} color={C.amber} format={(n) => `+${Math.round(n)}%`} />
          </div>
        </>
      )}
    </>
  );
};
