import React from 'react';
import { geoGraticule10, geoMercator, geoPath } from 'd3-geo';
import { feature } from 'topojson-client';
import type { GeometryCollection, Topology } from 'topojson-specification';
import land110 from 'world-atlas/land-110m.json';
import { C } from '../../../theme';
import routesRaw from './seaRoutes.json';

/**
 * Flat world map (Mercator, centred a little east of Greenwich so the cut falls in the mid-Pacific)
 * with simplified undersea cable routes. Everything is computed once at module load.
 */
export const MAP_W = 1000;
export const MAP_H = 500;
const LON0 = 10;
const K = MAP_W / (2 * Math.PI);
const EQ_Y = 312; // y of the equator: shows about 74 N to 56 S

const projection = geoMercator()
  .scale(K)
  .rotate([-LON0, 0])
  .translate([MAP_W / 2, EQ_Y])
  .clipExtent([
    [0, 0],
    [MAP_W, MAP_H],
  ]);
const topo = land110 as unknown as Topology;
const pathGen = geoPath(projection);
export const LAND_PATH = pathGen(feature(topo, topo.objects.land as GeometryCollection)) ?? '';
export const GRATICULE_PATH = pathGen(geoGraticule10()) ?? '';

/** Same projection, but longitude may run past the map edge (e.g. 240 for Los Angeles) so a route never doubles back. */
export const project = (lon: number, lat: number): [number, number] => [
  MAP_W / 2 + K * (((lon - LON0) * Math.PI) / 180),
  EQ_Y - K * Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360)),
];

export type Route = { id: string; d: string; wraps: boolean; ends: [number, number][] };

const smoothPath = (p: [number, number][]) => {
  let d = `M${p[0][0].toFixed(1)} ${p[0][1].toFixed(1)}`;
  for (let i = 0; i < p.length - 1; i++) {
    const p0 = p[Math.max(0, i - 1)];
    const p1 = p[i];
    const p2 = p[i + 1];
    const p3 = p[Math.min(p.length - 1, i + 2)];
    // Catmull-Rom as a cubic Bezier
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += ` C${c1[0].toFixed(1)} ${c1[1].toFixed(1)} ${c2[0].toFixed(1)} ${c2[1].toFixed(1)} ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`;
  }
  return d;
};

const wrapX = (x: number) => ((x % MAP_W) + MAP_W) % MAP_W;

export const ROUTES: Route[] = (routesRaw as { id: string; pts: number[][] }[]).map((r) => {
  const pts = r.pts.map(([lon, lat]) => project(lon, lat));
  const first = pts[0];
  const last = pts[pts.length - 1];
  return {
    id: r.id,
    d: smoothPath(pts),
    wraps: pts.some(([x]) => x > MAP_W || x < 0),
    ends: [
      [wrapX(first[0]), first[1]],
      [wrapX(last[0]), last[1]],
    ],
  };
});

/**
 * The map itself. `drawn(i)` returns 0..1 for how much of route i has drawn itself.
 */
export const SeaMap: React.FC<{ t: number; drawn: (i: number) => number }> = ({ t, drawn }) => (
  <svg width={MAP_W} height={MAP_H} viewBox={`0 0 ${MAP_W} ${MAP_H}`} style={{ display: 'block' }}>
    <defs>
      <radialGradient id="sm-ocean" cx="45%" cy="40%" r="80%">
        <stop offset="0%" stopColor="#11295A" />
        <stop offset="60%" stopColor="#0A1A3E" />
        <stop offset="100%" stopColor="#050D24" />
      </radialGradient>
      <linearGradient id="sm-land" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stopColor="#3B4E78" />
        <stop offset="100%" stopColor="#2A3A5E" />
      </linearGradient>
      <filter id="sm-b2" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="2.2" />
      </filter>
      <filter id="sm-b5" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="5" />
      </filter>
      <clipPath id="sm-clip">
        <rect width={MAP_W} height={MAP_H} />
      </clipPath>
    </defs>
    <rect width={MAP_W} height={MAP_H} fill="url(#sm-ocean)" />
    <path d={GRATICULE_PATH} fill="none" stroke="#7FA3E8" strokeOpacity={0.09} strokeWidth={1} />
    <path d={LAND_PATH} fill="none" stroke="#7EA2E6" strokeWidth={5} opacity={0.35} filter="url(#sm-b5)" />
    <path d={LAND_PATH} fill="url(#sm-land)" stroke="#9DB7EA" strokeWidth={1.1} strokeLinejoin="round" />

    <g clipPath="url(#sm-clip)">
      {ROUTES.map((r, i) => {
        const p = drawn(i);
        if (p <= 0) return null;
        const shifts = r.wraps ? [0, -MAP_W] : [0];
        const flow = p >= 1 ? 1 : 0;
        return shifts.map((dx) => (
          <g key={`${r.id}${dx}`} transform={`translate(${dx} 0)`} fill="none" strokeLinecap="round">
            <path d={r.d} pathLength={1} stroke={C.amber} strokeWidth={7} opacity={0.5} strokeDasharray={`${p} 2`} filter="url(#sm-b2)" />
            <path d={r.d} pathLength={1} stroke="#FFC95A" strokeWidth={2.4} strokeDasharray={`${p} 2`} />
            {flow ? (
              <path d={r.d} pathLength={1} stroke="#FFFFFF" strokeWidth={3.2} strokeDasharray="0.05 0.95" strokeDashoffset={-((t * 0.45 + i * 0.37) % 1)} opacity={0.95} />
            ) : null}
          </g>
        ));
      })}
      {ROUTES.map((r, i) => {
        const p = drawn(i);
        if (p <= 0) return null;
        return r.ends.map(([x, y], j) =>
          j === 1 && p < 1 ? null : (
            <g key={`${r.id}e${j}`}>
              <circle cx={x} cy={y} r={8} fill={C.amber} opacity={0.5} filter="url(#sm-b2)" />
              <circle cx={x} cy={y} r={3.6} fill="#FFF4D6" />
            </g>
          ),
        );
      })}
    </g>
  </svg>
);
