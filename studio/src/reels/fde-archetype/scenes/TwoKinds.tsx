import React from 'react';
import { C } from '../../../theme';
import { Shot } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/pin';
import { T } from '../timing';
import raw from '../shots/twokinds.markers.json';

// Line 4. "For decades, companies had two kinds of people."
// The picture is the Blender shot `twokinds` (blender/fde/twokinds.py): the canyon world with no bridge, engineers by
// their workshop on the left mesa, consultants by their tower on the right. On "two" the left side lights up, then
// the right, and a label pops above each group.

const M = raw as unknown as Markers;

export const TwoKinds: React.FC<SceneProps> = ({ t, from }) => (
  <>
    <Shot file="twokinds" from={from} />
    <Pin m={M} name="eng" t={t} from={from} at={T.inLine(4, 'two')} color={C.blue} dy={74}>
      Engineers
    </Pin>
    <Pin m={M} name="con" t={t} from={from} at={T.inLine(4, 'kinds')} dy={74}>
      Consultants
    </Pin>
  </>
);
