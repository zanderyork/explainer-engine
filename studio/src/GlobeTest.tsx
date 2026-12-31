import React from 'react';
import { AbsoluteFill, Composition, useCurrentFrame, useVideoConfig } from 'remotion';
import { Globe, mixView, type GlobeArc, type GlobePin, type GlobeView } from './components/Globe';
import { C, MONO } from './theme';
import { ramp } from './lib';

const NORTH_AMERICA: GlobeView = { lat: 38, lon: -98, zoom: 0.7 };
const NORTH_ATLANTIC: GlobeView = { lat: 45, lon: -38, zoom: 0.94 };

const PINS: GlobePin[] = [
  { lat: 40.7, lon: -74.0, label: 'New York', color: C.amber, at: 1.5 },
  { lat: 51.5, lon: -0.1, label: 'London', color: C.amber, at: 2.5 },
];

const ARCS: GlobeArc[] = [{ from: [40.7, -74.0], to: [51.5, -0.1], start: 4.5, dur: 2, color: C.amber, height: 0.05 }];

const ease = (k: number) => k * k * (3 - 2 * k);

/** Two shots: the globe turns to the North Atlantic while two pins pop, then an arc crosses the ocean. */
export const GlobeTest: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const t = frame / fps;
  const size = 1800;
  const left = (width - size) / 2;
  const turned = mixView(NORTH_AMERICA, NORTH_ATLANTIC, ease(ramp(t, 0.2, 3.6)));
  // A slow push for the second shot, so the camera never rests.
  const view = { ...turned, zoom: (turned.zoom ?? 1) * (1 + 0.05 * ramp(t, 4, 8)) };
  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      <Globe
        t={t}
        size={size}
        view={view}
        pins={PINS}
        arcs={ARCS}
        labelArea={{ x0: -left + 30, x1: -left + width - 30 }}
        style={{ position: 'absolute', left, top: 880 - size / 2 }}
      />
      <div style={{ position: 'absolute', left: 40, top: 40, fontFamily: MONO, fontSize: 24, color: C.dim }}>t = {t.toFixed(2)} s</div>
    </AbsoluteFill>
  );
};

const PROBE_PINS: GlobePin[] = [
  { lat: 40.7, lon: -74.0, label: 'New York', at: 0 },
  { lat: 51.5, lon: -0.1, label: 'London', at: 0, side: 'right' },
  { lat: 35.7, lon: 139.7, label: 'Tokyo', color: C.blue, at: 0 },
  { lat: -33.9, lon: 151.2, label: 'Sydney', color: C.green, at: 0, side: 'bottom' },
  { lat: -23.5, lon: -46.6, label: 'Sao Paulo', color: C.white, at: 0, side: 'left' },
  { lat: 64.1, lon: -21.9, at: 0 },
];

const PROBE_ARCS: GlobeArc[] = [
  { from: [40.7, -74.0], to: [51.5, -0.1], start: 0, dur: 2, height: 0 },
  { from: [40.7, -74.0], to: [35.7, 139.7], start: 0, dur: 2, color: C.blue },
  { from: [51.5, -0.1], to: [-33.9, 151.2], start: 0, dur: 2, color: C.green },
  { from: [40.7, -74.0], to: [-23.5, -46.6], start: 0.5, dur: 2, color: C.white, width: 0.7 },
];

/**
 * Edge cases in one place: pins on the far side and at the limb, every label side, arcs that pass
 * behind the globe, default and zero heights, and a close zoom. From frame 60 it shows the poles
 * and the date line instead.
 */
export const GlobeProbe: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const views: GlobeView[] =
    frame < 60
      ? [
          { lat: 30, lon: -40, zoom: 1 },
          { lat: 40, lon: -160, zoom: 1 },
          { lat: 44, lon: -62, zoom: 4 }, // close in, on the 8192 map
        ]
      : [
          { lat: 86, lon: 0, zoom: 1 }, // the north pole, where the map is most stretched
          { lat: 5, lon: 180, zoom: 1.5 }, // the map's seam at the date line
          { lat: -80, lon: 120, zoom: 1 }, // Antarctica
        ];
  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      {views.map((view, i) => (
        <Globe key={i} t={t} size={640} view={view} pins={PROBE_PINS} arcs={PROBE_ARCS} labelSize={30} mapWidth={(view.zoom ?? 1) > 2 ? 8192 : 4096} style={{ position: 'absolute', left: 220, top: i * 640 }} />
      ))}
    </AbsoluteFill>
  );
};

export const GlobeRoot: React.FC = () => (
  <>
    <Composition id="GlobeTest" component={GlobeTest} durationInFrames={240} fps={30} width={1080} height={1920} />
    <Composition id="GlobeProbe" component={GlobeProbe} durationInFrames={120} fps={30} width={1080} height={1920} />
  </>
);
