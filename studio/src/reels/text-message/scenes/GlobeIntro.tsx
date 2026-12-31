import React from 'react';
import { Globe, mixView, type GlobeView } from '../../../components/Globe';
import { pop, ramp } from '../../../lib';
import { C } from '../../../theme';
import { Tag, type SceneProps } from '../parts';
import { T } from '../timing';

export const NYC: [number, number] = [40.7, -74.0];
export const LON: [number, number] = [51.5, -0.1];
/** Canvas is larger than the frame so the glow is never cut: 1800 px, centred on the stage. */
export const GLOBE_BOX = { size: 1800, left: -360, top: -85 } as const;
export const GLOBE_LABELS = { x0: 400, x1: 1400, y0: 430, y1: 1370 } as const;

/** Fades the top of the globe into the background so the captions above it stay readable. */
export const CaptionShade: React.FC = () => (
  <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 480, background: `linear-gradient(to bottom, ${C.bg} 0px, ${C.bg} 310px, rgba(11,11,14,0) 480px)` }} />
);

const AMERICA: GlobeView = { lat: 36, lon: -92, zoom: 0.56 };
const ATLANTIC: GlobeView = { lat: 44, lon: -38, zoom: 0.66 };

/** Line 4. "Say your friend is in London, and you hit send." The real 3D shot: the Earth turns to the Atlantic. */
export const GlobeIntro: React.FC<SceneProps> = ({ t, from, to }) => {
  const london = T.inLine(4, 'London');
  const send = T.inLine(4, 'send');
  const k = ramp(t, from - 0.2, london + 0.5);
  const drift = ramp(t, from, to);
  const view = mixView(AMERICA, { ...ATLANTIC, zoom: 0.66 + 0.05 * drift }, k * k * (3 - 2 * k));
  const dist = pop(t, send + 0.15);
  return (
    <>
      <Globe
        t={t}
        size={GLOBE_BOX.size}
        view={view}
        pins={[
          { lat: NYC[0], lon: NYC[1], label: 'You · New York', at: from + 0.15, side: 'bottom' },
          { lat: LON[0], lon: LON[1], label: 'Sam · London', at: london - 0.05, color: C.blue, side: 'top' },
        ]}
        arcs={[{ from: NYC, to: LON, start: send, dur: 0.9, height: 0.22, width: 1.3 }]}
        labelArea={GLOBE_LABELS}
        style={{ position: 'absolute', left: GLOBE_BOX.left, top: GLOBE_BOX.top }}
      />
      <CaptionShade />
      <Tag x={356} y={1196} opacity={dist} size={32} color={C.amber}>
        3,500 miles apart
      </Tag>
    </>
  );
};
