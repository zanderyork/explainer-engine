import React from 'react';
import { C } from '../../../theme';
import { Shot } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/pin';
import { T } from '../timing';
import raw from '../shots/pods.markers.json';

// Line 11. "Now A.I. companies send them out in pods. Because a model is worth nothing until someone deploys it."
// The picture is the Blender shot `pods` (blender/fde/pods.py): three pods of amber pawns leave the lab's loading bay
// over a miniature night city, each carrying a dim crystal model; one pod sets its crystal into a customer's building
// and the building lights floor by floor.

const M = raw as unknown as Markers;

export const Pods: React.FC<SceneProps> = ({ t, from }) => {
  const cut = T.inLine(11, 'model');
  return (
    <>
      <Shot file="pods" from={from} />
      <Pin m={M} name="pod" t={t} from={from} at={T.inLine(11, 'pods')} out={cut - 0.25} color={C.amber}>
        Pods
      </Pin>
      <Pin m={M} name="building" t={t} from={from} at={T.inLine(11, 'deploys')} color={C.green}>
        Deployed
      </Pin>
    </>
  );
};
