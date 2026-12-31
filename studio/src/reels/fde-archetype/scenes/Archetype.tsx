import React from 'react';
import { pop, ramp } from '../../../lib';
import { C } from '../../../theme';
import { Shot, Tag } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/pin';
import { T } from '../timing';
import raw from '../shots/archetype.markers.json';

// Lines 14 to 16. "But here's what matters for you. Forward deployed engineer is a title. Really, it's an archetype.
// Four skills. Know the business. Explain it simply. Design the system. Build it."
// The picture is the Blender shot `archetype` (blender/fde/archetype.py): the amber pawn on a plinth with a brass
// nameplate; the plate unscrews and drops, the lacquer turns to glass, and the four shapes inside rise into a
// two-by-two grid, each lighting on its word. The shot carries the nameplate text itself; the scene adds five labels.

const M = raw as unknown as Markers;

/** Each skill's label sits under its object (markers s1..s4 are the objects' centres). */
const SKILLS: Array<{ name: string; line: number; word: string; dy: number; label: string }> = [
  { name: 's1', line: 16, word: 'business', dy: -166, label: 'Know the business' },
  { name: 's2', line: 16, word: 'Explain', dy: -166, label: 'Explain it simply' },
  { name: 's3', line: 16, word: 'Design', dy: -152, label: 'Design the system' },
  { name: 's4', line: 16, word: 'Build', dy: -152, label: 'Build it' },
];

export const Archetype: React.FC<SceneProps> = ({ t, from }) => {
  const arche = T.inLine(15, 'archetype');
  const four = T.inLine(16, 'Four');
  const archeOpacity = t < arche ? 0 : Math.min(1, pop(t, arche) * 2) * (1 - ramp(t, four - 0.45, four - 0.15));
  return (
    <>
      <Shot file="archetype" from={from} />
      {archeOpacity > 0.001 ? (
        <Tag x={540} y={404} center color={C.amber} size={40} opacity={archeOpacity} scale={0.6 + 0.4 * pop(t, arche)}>
          An archetype
        </Tag>
      ) : null}
      {SKILLS.map((s) => (
        <Pin key={s.name} m={M} name={s.name} t={t} from={from} at={T.inLine(s.line, s.word)} dy={s.dy} color={C.amber} size={30}>
          {s.label}
        </Pin>
      ))}
    </>
  );
};
