import React from 'react';
import { pop } from '../../../lib';
import { C } from '../../../theme';
import { Shot, Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';

// Line 10. "One person who hears the problem, designs the system, and ships it."
// The picture is the Blender shot `oneperson` (blender/fde/oneperson.py): one move along the boardroom table.
// The ask appears as a small sphere, an amber blueprint rises into lines, the lines become the machine and it rolls
// a glowing sphere onto the pedestal. Three labels land on their words in a row across the top of the stage.

const Beat: React.FC<{ x: number; at: number; t: number; color: string; children: React.ReactNode }> = ({
  x,
  at,
  t,
  color,
  children,
}) => {
  if (t < at) return null;
  const p = pop(t, at);
  return (
    <Tag x={x} y={394} center color={color} size={42} opacity={Math.min(1, p * 2)} scale={0.6 + 0.4 * p}>
      {children}
    </Tag>
  );
};

export const OnePerson: React.FC<SceneProps> = ({ t, from }) => (
  <>
    <Shot file="oneperson" from={from} />
    <Beat x={212} at={T.inLine(10, 'hears')} t={t} color={C.white}>
      Hears
    </Beat>
    <Beat x={540} at={T.inLine(10, 'designs')} t={t} color={C.amber}>
      Designs
    </Beat>
    <Beat x={868} at={T.inLine(10, 'ships')} t={t} color={C.green}>
      Ships
    </Beat>
  </>
);
