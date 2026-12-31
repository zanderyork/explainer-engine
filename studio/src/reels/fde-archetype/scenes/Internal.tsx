import React from 'react';
import { pop, ramp } from '../../../lib';
import { C } from '../../../theme';
import { Shot, Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';

// Line 12. "Big companies grow their own. Engineers who move from team to team, turning what people need into what
// gets built."
// The picture is the Blender shot `internal` (blender/fde/internal.py): a doll's-house cutaway of one company, six
// teams in six rooms. An amber pawn grows on the ground floor, hops through every room trailing an amber line, each
// team's need rises as a small shape, and the six shapes click into one system that lights the whole house.

/** Both labels share one spot at the top of the stage, above the roof; the second replaces the first. */
const X = 540;
const Y = 366;

export const Internal: React.FC<SceneProps> = ({ t, from }) => {
  const team = T.inLine(12, 'team');
  const need = T.inLine(12, 'need');
  const built = T.inLine(12, 'built');
  const teamOpacity = t < team ? 0 : Math.min(1, pop(t, team) * 2) * (1 - ramp(t, need + 0.5, need + 0.8));
  const builtOpacity = t < built ? 0 : Math.min(1, pop(t, built) * 2);
  return (
    <>
      <Shot file="internal" from={from} />
      {teamOpacity > 0.001 ? (
        <Tag x={X} y={Y} center color={C.amber} size={34} opacity={teamOpacity} scale={0.6 + 0.4 * pop(t, team)}>
          Team to team
        </Tag>
      ) : null}
      {builtOpacity > 0.001 ? (
        <Tag x={X} y={Y} center color={C.green} size={34} opacity={builtOpacity} scale={0.6 + 0.4 * pop(t, built)}>
          One architecture
        </Tag>
      ) : null}
    </>
  );
};
