import React from 'react';
import { C } from '../../../theme';
import { Shot } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/pin';
import { T } from '../timing';
import raw from '../shots/engineer.markers.json';

// Line 5. "Engineers, who could build anything. Except what the business actually needed."
// The picture is the Blender shot `engineer` (blender/fde/engineer.py): the machine stacks perfect cubes, the camera
// pans to the order card with its sphere, the pawn tilts its head at it and a cube rolls off the pile into the card.

const M = raw as unknown as Markers;

export const Engineer: React.FC<SceneProps> = ({ t, from }) => (
  <>
    <Shot file="engineer" from={from} />
    <Pin m={M} name="cubes" t={t} from={from} at={T.inLine(5, 'anything')} color={C.blue} size={30} dy={50} dx={20}>
      What got built
    </Pin>
    <Pin m={M} name="card" t={t} from={from} at={T.inLine(5, 'needed')} size={30} dy={56} dx={-14}>
      What was needed
    </Pin>
  </>
);
