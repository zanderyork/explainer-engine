import React from 'react';
import { Globe, type GlobeView } from '../../../components/Globe';
import { pop, ramp } from '../../../lib';
import { C } from '../../../theme';
import { Tag, type SceneProps } from '../parts';
import { T } from '../timing';
import { CaptionShade, GLOBE_BOX, GLOBE_LABELS, LON, NYC } from './GlobeIntro';

/** Line 15, first half. "Then it dives under the Atlantic," The same globe; this time the line hugs the sea floor. */
export const Dive: React.FC<SceneProps> = ({ t, from, to }) => {
  const dives = T.inLine(15, 'dives');
  const p = ramp(t, from, to);
  const view: GlobeView = { lat: 44 + 2 * p, lon: -42 + 6 * p, zoom: 0.72 + 0.2 * p * p };
  return (
    <>
      <Globe
        t={t}
        size={GLOBE_BOX.size}
        view={view}
        pins={[
          { lat: NYC[0], lon: NYC[1], label: 'New York', at: -1, side: 'bottom' },
          { lat: LON[0], lon: LON[1], label: 'London', at: -1, color: C.blue, side: 'top' },
        ]}
        arcs={[{ from: NYC, to: LON, start: dives - 0.15, dur: to - dives - 0.05, height: 0, width: 1.6 }]}
        labelArea={GLOBE_LABELS}
        style={{ position: 'absolute', left: GLOBE_BOX.left, top: GLOBE_BOX.top }}
      />
      <CaptionShade />
      <Tag x={330} y={1196} opacity={pop(t, T.inLine(15, 'Atlantic'))} size={32} color={C.amber}>
        Under the Atlantic
      </Tag>
    </>
  );
};
