import React from 'react';
import { C } from '../../../theme';
import { Shot } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/pin';
import { T } from '../timing';
import raw from '../shots/consultant.markers.json';

// Line 6. "And consultants, who knew exactly what the business needed. And delivered a slide deck."
// The picture is the Blender shot `consultant` (blender/fde/consultant.py): the presentation, the briefcase that
// snaps open into a teetering stack of decks, then the pedestal where the real thing should be: empty.

const M = raw as unknown as Markers;

export const Consultant: React.FC<SceneProps> = ({ t, from }) => {
  const slide = T.inLine(6, 'slide');
  return (
    <>
      <Shot file="consultant" from={from} />
      <Pin m={M} name="deck" t={t} from={from} at={slide} size={30} dy={44} dx={24}>
        Delivered: a slide deck
      </Pin>
      <Pin m={M} name="pedestal" t={t} from={from} at={slide + 0.7} color={C.red} size={30} dy={36}>
        Shipped: nothing
      </Pin>
    </>
  );
};
