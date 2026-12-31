import React from 'react';
import { pop } from '../../../lib';
import { C } from '../../../theme';
import { Shot, Tag } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/pin';
import { T } from '../timing';
import raw from '../shots/payoff.markers.json';

// Lines 17-19. "Most engineers have one. Have all four, and you're the hardest person in the room to replace."
//              "You don't need the title. Start acting like one." "Send this to an engineer who needs to hear it."
// The picture is the Blender shot `payoff` (blender/fde/payoff.py): a line of light sweeps a row of one-bar engineers
// away and breaks on the four-bar fde pawn; then a blue pawn leaves its nameplate, crosses the bridge and turns amber
// one bar at a time, and the camera cranes back to the wide picture the reel ends on.

const M = raw as unknown as Markers;

export const Payoff: React.FC<SceneProps> = ({ t, from }) => {
  const send = T.inLine(19, 'Send');
  const p = pop(t, send);
  return (
    <>
      <Shot file="payoff" from={from} />
      <Pin m={M} name="row" t={t} from={from} at={T.inLine(17, 'one')} out={T.inLine(17, 'all')} color={C.blue} size={36}>
        1 of 4
      </Pin>
      <Pin m={M} name="fde" t={t} from={from} at={T.inLine(17, 'four')} out={T.line(18) - 0.25} color={C.amber} size={40}>
        4 of 4
      </Pin>
      {t >= send && (
        <Tag x={540} y={394} center color={C.white} size={36} opacity={Math.min(1, p * 2)} scale={0.6 + 0.4 * p}>
          Send this to an engineer
        </Tag>
      )}
    </>
  );
};
