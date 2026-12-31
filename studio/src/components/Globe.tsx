// A stylised night-side Earth with pins and great-circle arcs, drawn with three.js.
//
// Everything is a pure function of the props: `t` drives the pins and arcs, `view` says which
// point of the globe faces the camera. Nothing reads the clock, so frames can render in any order.
//
// Sizing: the disc is 80% of `size` across at zoom 1 (diameter = 0.8 * size * zoom) and the
// atmosphere glow needs about 9% of `size` beyond it. Past zoom 1.1 the square canvas crops
// the disc, so make `size` larger than the frame and let it bleed off the edges.
//
// Rendering needs a GL backend in the headless browser: remotion.config.ts sets it to 'angle'.
import React, { useEffect, useMemo } from 'react';
import { ThreeCanvas } from '@remotion/three';
import * as THREE from 'three';
import { geoEquirectangular, geoGraticule, geoPath } from 'd3-geo';
import { feature, mesh as topoMesh } from 'topojson-client';
import type { GeometryCollection, Topology } from 'topojson-specification';
import landTopology from 'world-atlas/land-50m.json';
import { C, SANS } from '../theme';
import { pop, ramp } from '../lib';

export type LatLon = [lat: number, lon: number];

/** The point of the globe that faces the camera. zoom 1 shows the whole disc at 80% of the canvas. */
export type GlobeView = { lat: number; lon: number; zoom?: number };

export type GlobePin = {
  lat: number;
  lon: number;
  /** Text in the pill. Leave out for a bare dot. */
  label?: string;
  color?: string;
  /** Time in seconds at which the pin pops in. */
  at: number;
  /** Where the label sits relative to the dot. Default 'top'. */
  side?: 'top' | 'bottom' | 'left' | 'right';
};

export type GlobeArc = {
  from: LatLon;
  to: LatLon;
  /** The arc draws from `from` to `to` between start and start + dur, then stays. */
  start: number;
  dur: number;
  color?: string;
  /** Peak lift above the surface, as a fraction of the globe's radius. 0 hugs the surface. Default scales with distance. */
  height?: number;
  /** Line width multiplier. Default 1. */
  width?: number;
};

export type GlobeProps = {
  /** Time in seconds. */
  t: number;
  /** Width and height of the square canvas, in pixels. */
  size: number;
  view: GlobeView;
  pins?: GlobePin[];
  arcs?: GlobeArc[];
  /** Label font size in pixels. Default 34. */
  labelSize?: number;
  /** Labels are kept inside this box (canvas pixels). Default: the whole canvas. */
  labelArea?: { x0: number; x1: number; y0?: number; y1?: number };
  /** Atmosphere and rim colour. Default C.blue. */
  glow?: string;
  /** Width of the painted map in pixels. 4096 holds up while the disc (0.8 * size * zoom) is under about 1600 px across; use 8192 for closer shots (four times the memory). */
  mapWidth?: GlobeMapWidth;
  /** The canvas fades out over this many pixels at its edges, so a zoomed-in globe is never cut hard. Default 4% of size. */
  edgeFade?: number;
  style?: React.CSSProperties;
};

/** Blend two views, taking the short way round in longitude. k is 0..1. */
export const mixView = (a: GlobeView, b: GlobeView, k: number): GlobeView => {
  const dLon = ((b.lon - a.lon + 540) % 360) - 180;
  return {
    lat: a.lat + (b.lat - a.lat) * k,
    lon: a.lon + dLon * k,
    zoom: (a.zoom ?? 1) * Math.pow((b.zoom ?? 1) / (a.zoom ?? 1), k),
  };
};

// ---------------------------------------------------------------------------------------------
// Camera. Fixed; the globe turns and scales in front of it.

const FOV = 30;
const TAN_HALF = Math.tan((FOV / 2) * (Math.PI / 180));
const FILL = 0.8; // disc diameter as a fraction of the canvas at zoom 1
const TAN_A0 = FILL * TAN_HALF;
const CAM_D = 1 / Math.sin(Math.atan(TAN_A0)); // camera distance that puts a unit sphere at FILL

/** Scale that keeps a thing at depth z the size on screen it would have at the front of the globe at zoom 1. */
const hold = (z: number) => (CAM_D - z) / (CAM_D - 1);

/** Sphere radius in world units that gives a disc of 0.8 * size * zoom on screen. */
const radiusFor = (zoom: number) => Math.min(CAM_D * Math.sin(Math.atan(zoom * TAN_A0)), CAM_D - 0.12);

const DEG = Math.PI / 180;

type V3 = [number, number, number];

/** Unit vector for a latitude and longitude in the globe's own frame: lon 0 faces +Z, east is +X, north is +Y. */
const unit = (lat: number, lon: number): V3 => {
  const la = lat * DEG;
  const lo = lon * DEG;
  return [Math.cos(la) * Math.sin(lo), Math.sin(la), Math.cos(la) * Math.cos(lo)];
};

/** Turn a globe-frame vector into the world frame for a view (the same rotation the scene group gets). */
const toWorld = (v: V3, view: GlobeView): V3 => {
  const a = -view.lon * DEG;
  const b = view.lat * DEG;
  const x1 = v[0] * Math.cos(a) + v[2] * Math.sin(a);
  const z1 = -v[0] * Math.sin(a) + v[2] * Math.cos(a);
  const y2 = v[1] * Math.cos(b) - z1 * Math.sin(b);
  const z2 = v[1] * Math.sin(b) + z1 * Math.cos(b);
  return [x1, y2, z2];
};

/** World point to canvas pixels. */
const project = (p: V3, size: number): [number, number] => {
  const k = size / 2 / TAN_HALF / (CAM_D - p[2]);
  return [size / 2 + p[0] * k, size / 2 - p[1] * k];
};

/** 1 when a world point can be seen past a sphere of radius r at the origin, 0 when it is behind it, soft at the limb. */
const visibility = (p: V3, r: number) => {
  const dx = p[0];
  const dy = p[1];
  const dz = p[2] - CAM_D;
  const len = Math.hypot(dx, dy, dz);
  const tca = (-dz * CAM_D) / len; // distance along the ray to its closest approach to the centre
  const miss = Math.sqrt(Math.max(0, CAM_D * CAM_D - tca * tca)); // how far the ray passes from the centre
  const overLimb = (miss - r) / r;
  const inFront = (tca - len) / r;
  return Math.max(0, Math.min(1, Math.max(overLimb, inFront) / 0.14));
};

// ---------------------------------------------------------------------------------------------
// The surface texture: an equirectangular map painted on a 2D canvas from the world-atlas shapes.

export type GlobeMapWidth = 4096 | 8192;

const OCEAN_HI = '#0A1838';
const OCEAN_LO = '#061026';
const LAND = '#1D2E57';
const LAND_DOT = 'rgba(126,160,236,0.42)';
const COAST = '#86A9F7';
const COAST_HALO = 'rgba(76,141,255,0.22)';
const GRID = 'rgba(120,160,255,0.13)';

const earthCanvases = new Map<number, HTMLCanvasElement>();

const paintEarth = (TEX_W: GlobeMapWidth): HTMLCanvasElement => {
  const done = earthCanvases.get(TEX_W);
  if (done) return done;
  const TEX_H = TEX_W / 2;
  const px = TEX_W / 4096; // line widths below are in pixels of the 4096 map
  const cv = document.createElement('canvas');
  cv.width = TEX_W;
  cv.height = TEX_H;
  // willReadFrequently keeps the canvas on the CPU. A GPU-backed canvas antialiases a little differently
  // from one render tab to the next, which would show as a shimmer on the coastlines.
  const ctx = cv.getContext('2d', { willReadFrequently: true });
  if (!ctx) throw new Error('Globe: no 2D canvas context');

  const projection = geoEquirectangular()
    .scale(TEX_W / (2 * Math.PI))
    .translate([TEX_W / 2, TEX_H / 2])
    .precision(0.1);
  const draw = geoPath(projection, ctx);
  const topo = landTopology as unknown as Topology<{ land: GeometryCollection }>;
  const land = feature(topo, topo.objects.land);
  const coast = topoMesh(topo, topo.objects.land);
  const yOf = (lat: number) => ((90 - lat) / 180) * TEX_H;

  // A line of constant width on the map gets thinner on the sphere towards the poles, by cos(lat).
  // Stroke in latitude bands with the pen stretched sideways to cancel that. The path is laid down
  // once with no transform; only the pen takes the transform set when stroke() runs.
  const strokeEven = (trace: () => void, colour: string, width: number) => {
    ctx.beginPath();
    trace();
    ctx.strokeStyle = colour;
    ctx.lineWidth = width * px;
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    const step = 5;
    for (let lat = -90; lat < 90; lat += step) {
      const band = new Path2D();
      band.rect(0, yOf(lat + step), TEX_W, yOf(lat) - yOf(lat + step));
      const stretch = Math.min(7, 1 / Math.cos((lat + step / 2) * DEG));
      ctx.save();
      ctx.clip(band);
      ctx.setTransform(stretch, 0, 0, 1, 0, 0);
      ctx.stroke();
      ctx.restore();
    }
  };

  // Ocean: a little lighter at the equator.
  const sea = ctx.createLinearGradient(0, 0, 0, TEX_H);
  sea.addColorStop(0, OCEAN_LO);
  sea.addColorStop(0.5, OCEAN_HI);
  sea.addColorStop(1, OCEAN_LO);
  ctx.fillStyle = sea;
  ctx.fillRect(0, 0, TEX_W, TEX_H);

  // Latitude and longitude lines every 15 degrees.
  const graticule = geoGraticule().stepMinor([15, 15]).stepMajor([90, 360]).extentMinor([[-180, -75.01], [180, 75.01]])();
  strokeEven(() => draw(graticule), GRID, 2);

  // Land.
  ctx.beginPath();
  draw(land);
  ctx.fillStyle = LAND;
  ctx.fill();

  // A dot grid inside the land, evenly spaced on the sphere.
  ctx.save();
  ctx.beginPath();
  draw(land);
  ctx.clip();
  ctx.beginPath();
  const pitch = 1.0; // degrees
  const dot = (0.2 / 180) * TEX_H;
  for (let lat = -85.5; lat < 84; lat += pitch) {
    const c = Math.cos(lat * DEG);
    const n = Math.max(1, Math.round((360 * c) / pitch));
    const y = yOf(lat);
    const rx = Math.min(dot / c, TEX_W / n / 2.2);
    for (let i = 0; i < n; i++) {
      const x = ((i + 0.5) / n) * TEX_W;
      ctx.moveTo(x + rx, y);
      ctx.ellipse(x, y, rx, dot, 0, 0, Math.PI * 2);
    }
  }
  ctx.fillStyle = LAND_DOT;
  ctx.fill();
  ctx.restore();

  // Coastline: a soft halo, then the bright line.
  strokeEven(() => draw(coast), COAST_HALO, 10);
  strokeEven(() => draw(coast), COAST, 2.3);

  earthCanvases.set(TEX_W, cv);
  return cv;
};

// ---------------------------------------------------------------------------------------------
// Materials. Every shader writes premultiplied colour, so the canvas stays valid over any background.

const premultiplied = {
  transparent: true,
  depthWrite: false,
  blending: THREE.CustomBlending,
  blendEquation: THREE.AddEquation,
  blendSrc: THREE.OneFactor,
  blendDst: THREE.OneMinusSrcAlphaFactor,
  blendSrcAlpha: THREE.OneFactor,
  blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
} as const;

/** A CSS colour as display-referred RGB, which is what these shaders work in. */
const rgb = (css: string) => {
  const c = new THREE.Color(css).convertLinearToSRGB();
  return new THREE.Vector3(c.r, c.g, c.b);
};

const SURFACE_VERT = /* glsl */ `
  varying vec2 vUv;
  varying vec3 vN;
  varying vec3 vV;
  void main() {
    vUv = uv;
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    vN = normalize(normalMatrix * normal);
    vV = normalize(-mv.xyz);
    gl_Position = projectionMatrix * mv;
  }
`;

const SURFACE_FRAG = /* glsl */ `
  uniform sampler2D uMap;
  uniform vec3 uRim;
  varying vec2 vUv;
  varying vec3 vN;
  varying vec3 vV;
  void main() {
    vec3 n = normalize(vN);
    vec3 base = texture2D(uMap, vUv).rgb;
    float facing = max(dot(n, normalize(vV)), 0.0);
    float edge = 1.0 - facing;
    // A soft key light from the upper left, fixed to the camera, gives the ball its volume.
    float key = smoothstep(-0.55, 0.85, dot(n, normalize(vec3(-0.45, 0.5, 0.74))));
    vec3 col = base * mix(0.5, 1.12, key);
    col += uRim * (0.62 * pow(edge, 3.2) + 0.05 * edge);
    gl_FragColor = vec4(col, 1.0);
  }
`;

const ATMOS_VERT = /* glsl */ `
  varying vec2 vP;
  void main() {
    vP = position.xy;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

// Drawn on a plane through the centre of the globe. uEdge is the radius on that plane where the limb appears.
const ATMOS_FRAG = /* glsl */ `
  uniform vec3 uRim;
  uniform float uEdge;
  varying vec2 vP;
  void main() {
    float r = length(vP) / uEdge;
    float x = clamp(1.0 - (r - 1.0) / 0.2, 0.0, 1.0);
    float a = (0.62 * pow(x, 3.0) + 0.3 * pow(x, 12.0)) * step(0.985, r);
    gl_FragColor = vec4(mix(uRim, vec3(1.0), 0.25 * pow(x, 10.0)) * a, a);
  }
`;

// The arc is a tube of zero radius; the shader pushes it out along the normal, so one
// geometry serves both the core and the glow at any zoom.
const ARC_VERT = /* glsl */ `
  uniform float uRadius;
  varying float vS;
  varying vec3 vN;
  varying vec3 vV;
  void main() {
    vS = uv.x;
    vec4 mv = modelViewMatrix * vec4(position + normal * uRadius, 1.0);
    vN = normalize(normalMatrix * normal);
    vV = normalize(-mv.xyz);
    gl_Position = projectionMatrix * mv;
  }
`;

const ARC_FRAG = /* glsl */ `
  uniform vec3 uColor;
  uniform float uProgress;
  uniform float uHead;   // 1 while the head is alive, fading to 0 after it lands
  uniform float uSoft;   // 0 for the core, 1 for the glow
  uniform float uCap;    // the glow's radius as a fraction of the arc's length, to round off its ends
  varying float vS;
  varying vec3 vN;
  varying vec3 vV;
  void main() {
    if (vS > uProgress) discard;
    float behind = uProgress - vS;
    float hot = exp(-behind / 0.22) * uHead;
    float facing = max(dot(normalize(vN), normalize(vV)), 0.0);
    float core = 0.8 + 0.2 * hot;
    float ends = smoothstep(0.0, uCap, behind) * smoothstep(0.0, uCap, vS);
    float glow = pow(facing, 2.0) * (0.2 + 0.62 * hot) * ends;
    float a = mix(core, glow, uSoft);
    vec3 col = mix(uColor, vec3(1.0), mix(0.1 + 0.75 * hot, 0.12 * hot, uSoft));
    gl_FragColor = vec4(col * a, a);
  }
`;

const SPRITE_VERT = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv * 2.0 - 1.0;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

// A dot with a halo. uCore is the dot's radius as a fraction of the sprite.
const DOT_FRAG = /* glsl */ `
  uniform vec3 uColor;
  uniform float uOpacity;
  uniform float uCore;
  varying vec2 vUv;
  void main() {
    float d = length(vUv);
    float core = 1.0 - smoothstep(uCore * 0.82, uCore, d);
    float halo = pow(clamp(1.0 - d, 0.0, 1.0), 2.6) * 0.75;
    float white = 1.0 - smoothstep(0.0, uCore * 0.75, d);
    vec3 col = mix(uColor, vec3(1.0), max(core * 0.35 + white * 0.55, 0.0));
    float a = max(core, halo) * uOpacity;
    gl_FragColor = vec4(col * a, a);
  }
`;

const RING_FRAG = /* glsl */ `
  uniform vec3 uColor;
  uniform float uPhase;   // 0..1 through one pulse
  uniform float uOpacity;
  varying vec2 vUv;
  void main() {
    float d = length(vUv);
    float radius = mix(0.16, 0.94, uPhase);
    float a = (1.0 - smoothstep(0.0, 0.07, abs(d - radius))) * pow(1.0 - uPhase, 1.3) * uOpacity;
    gl_FragColor = vec4(uColor * a, a);
  }
`;

const useDisposable = <T extends { dispose: () => void }>(make: () => T, deps: React.DependencyList): T => {
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const value = useMemo(make, deps);
  useEffect(() => () => value.dispose(), [value]);
  return value;
};

// ---------------------------------------------------------------------------------------------
// Scene parts.

const Surface: React.FC<{ glow: string; mapWidth: GlobeMapWidth }> = ({ glow, mapWidth }) => {
  const map = useDisposable(() => {
    const tex = new THREE.CanvasTexture(paintEarth(mapWidth));
    tex.wrapS = THREE.RepeatWrapping;
    tex.anisotropy = 8;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    tex.magFilter = THREE.LinearFilter;
    tex.generateMipmaps = true;
    return tex;
  }, [mapWidth]);
  const material = useDisposable(
    () => new THREE.ShaderMaterial({ vertexShader: SURFACE_VERT, fragmentShader: SURFACE_FRAG, uniforms: { uMap: { value: map }, uRim: { value: rgb(glow) } } }),
    [map, glow],
  );
  // three's sphere puts longitude 0 on +X; a quarter turn brings it to +Z to match unit().
  return (
    <mesh rotation={[0, -Math.PI / 2, 0]} material={material}>
      <sphereGeometry args={[1, 128, 80]} />
    </mesh>
  );
};

const Atmosphere: React.FC<{ glow: string; r: number }> = ({ glow, r }) => {
  const material = useDisposable(
    () => new THREE.ShaderMaterial({ ...premultiplied, vertexShader: ATMOS_VERT, fragmentShader: ATMOS_FRAG, uniforms: { uRim: { value: rgb(glow) }, uEdge: { value: 1 } } }),
    [glow],
  );
  const edge = (CAM_D * r) / Math.sqrt(CAM_D * CAM_D - r * r);
  material.uniforms.uEdge.value = edge;
  return (
    <mesh material={material} renderOrder={1}>
      <planeGeometry args={[edge * 2.6, edge * 2.6]} />
    </mesh>
  );
};

class GreatCircle extends THREE.Curve<THREE.Vector3> {
  private a: THREE.Vector3;
  private b: THREE.Vector3;
  private omega: number;
  constructor(from: LatLon, to: LatLon, private lift: number, private base: number) {
    super();
    this.a = new THREE.Vector3(...unit(from[0], from[1]));
    this.b = new THREE.Vector3(...unit(to[0], to[1]));
    this.omega = this.a.angleTo(this.b);
  }
  override getPoint(u: number, target = new THREE.Vector3()) {
    const so = Math.sin(this.omega);
    if (so < 1e-5) target.copy(this.a).lerp(this.b, u).normalize();
    else target.copy(this.a).multiplyScalar(Math.sin((1 - u) * this.omega) / so).addScaledVector(this.b, Math.sin(u * this.omega) / so);
    return target.multiplyScalar(this.base + this.lift * Math.sin(Math.PI * u));
  }
}

const CORE_R = 0.0062;
const GLOW_R = 0.03;

const arcCurve = (arc: GlobeArc) => {
  const a = unit(arc.from[0], arc.from[1]);
  const b = unit(arc.to[0], arc.to[1]);
  const angle = Math.acos(Math.max(-1, Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2])));
  return new GreatCircle(arc.from, arc.to, arc.height ?? 0.18 * angle, 1.002 + CORE_R * (arc.width ?? 1));
};

/** How far along the arc the head is at time t, 0..1, eased. */
const arcProgress = (arc: GlobeArc, t: number) => {
  const p = ramp(t, arc.start, arc.start + Math.max(arc.dur, 1e-3));
  return p * p * (3 - 2 * p) * 0.6 + p * 0.4;
};

const arcHeadLife = (arc: GlobeArc, t: number) => 1 - ramp(t, arc.start + arc.dur + 0.1, arc.start + arc.dur + 0.7);

const Arc: React.FC<{ arc: GlobeArc; t: number; r: number }> = ({ arc, t, r }) => {
  const [fromLat, fromLon] = arc.from;
  const [toLat, toLon] = arc.to;
  const color = arc.color ?? C.amber;
  const width = arc.width ?? 1;
  const { geometry, length } = useMemo(() => {
    const curve = arcCurve(arc);
    return { geometry: new THREE.TubeGeometry(curve, 160, 0, 10, false), length: curve.getLength() };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [fromLat, fromLon, toLat, toLon, arc.height, width]);
  useEffect(() => () => geometry.dispose(), [geometry]);
  const make = (soft: number) =>
    new THREE.ShaderMaterial({
      ...premultiplied,
      vertexShader: ARC_VERT,
      fragmentShader: ARC_FRAG,
      uniforms: { uColor: { value: rgb(color) }, uProgress: { value: 0 }, uHead: { value: 1 }, uSoft: { value: soft }, uCap: { value: 0.03 }, uRadius: { value: 0 } },
    });
  const core = useDisposable(() => make(0), [color]);
  const halo = useDisposable(() => make(1), [color]);
  const progress = arcProgress(arc, t);
  if (progress <= 0) return null;
  for (const m of [core, halo]) {
    m.uniforms.uProgress.value = progress;
    m.uniforms.uHead.value = arcHeadLife(arc, t);
  }
  // The tube lives inside the scaled globe, so divide by r to hold its width on screen.
  const k = (width * hold(r)) / r;
  core.uniforms.uRadius.value = CORE_R * k;
  halo.uniforms.uRadius.value = GLOW_R * k;
  halo.uniforms.uCap.value = (GLOW_R * k) / Math.max(length, 1e-3);
  return (
    <>
      <mesh geometry={geometry} material={halo} renderOrder={3} />
      <mesh geometry={geometry} material={core} renderOrder={4} />
    </>
  );
};

/** A dot that always faces the camera, placed in world space. */
const Dot: React.FC<{ at: V3; radius: number; core: number; color: string; opacity: number; order: number }> = ({ at, radius, core, color, opacity, order }) => {
  const material = useDisposable(
    () =>
      new THREE.ShaderMaterial({
        ...premultiplied,
        depthTest: false,
        vertexShader: SPRITE_VERT,
        fragmentShader: DOT_FRAG,
        uniforms: { uColor: { value: rgb(color) }, uOpacity: { value: 1 }, uCore: { value: core } },
      }),
    [color, core],
  );
  material.uniforms.uOpacity.value = opacity;
  if (opacity <= 0.001 || radius <= 0) return null;
  return (
    <mesh position={at} scale={radius} material={material} renderOrder={order}>
      <planeGeometry args={[2, 2]} />
    </mesh>
  );
};

const PULSE = 1.8; // seconds per ring

/** The pulse ring, lying flat on the surface inside the turning globe. */
const Ring: React.FC<{ pin: GlobePin; t: number; r: number }> = ({ pin, t, r }) => {
  const color = pin.color ?? C.amber;
  const material = useDisposable(
    () =>
      new THREE.ShaderMaterial({
        ...premultiplied,
        side: THREE.DoubleSide,
        vertexShader: SPRITE_VERT,
        fragmentShader: RING_FRAG,
        uniforms: { uColor: { value: rgb(color) }, uPhase: { value: 0 }, uOpacity: { value: 1 } },
      }),
    [color],
  );
  const placement = useMemo(() => {
    const n = new THREE.Vector3(...unit(pin.lat, pin.lon));
    return { position: n.clone().multiplyScalar(1.004), quaternion: new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), n) };
  }, [pin.lat, pin.lon]);
  const age = t - pin.at;
  if (age <= 0) return null;
  material.uniforms.uPhase.value = (age % PULSE) / PULSE;
  material.uniforms.uOpacity.value = ramp(age, 0, 0.15);
  return (
    <mesh position={placement.position} quaternion={placement.quaternion} scale={(0.115 * hold(r)) / r} material={material} renderOrder={2}>
      <planeGeometry args={[2, 2]} />
    </mesh>
  );
};

// ---------------------------------------------------------------------------------------------

const Label: React.FC<{ pin: GlobePin; x: number; y: number; show: number; enter: number; fontSize: number; area: { x0: number; x1: number; y0: number; y1: number } }> = ({
  pin,
  x,
  y,
  show,
  enter,
  fontSize,
  area,
}) => {
  // A pin that has left the label area takes its label with it, rather than leaving it stuck at the edge.
  const inside = Math.min(x - area.x0, area.x1 - x, y - area.y0, area.y1 - y);
  const shown = show * Math.max(0, Math.min(1, (inside + 10) / 30));
  if (!pin.label || shown <= 0.01 || enter <= 0.01) return null;
  const color = pin.color ?? C.amber;
  const side = pin.side ?? 'top';
  const gap = Math.round(fontSize * 0.85);
  const padX = Math.round(fontSize * 0.55);
  const padY = Math.round(fontSize * 0.22);
  const w = pin.label.length * fontSize * 0.62 + padX * 2 + 4; // estimate, for keeping the pill in bounds
  const h = fontSize * 1.3 + padY * 2 + 4;
  const clampX = (cx: number) => Math.max(area.x0 + w / 2 + 6, Math.min(area.x1 - w / 2 - 6, cx));
  const clampY = (cy: number) => Math.max(area.y0 + h / 2 + 6, Math.min(area.y1 - h / 2 - 6, cy));
  // Centre of the pill.
  let cx = x;
  let cy = y;
  if (side === 'top') cy = y - gap - h / 2;
  if (side === 'bottom') cy = y + gap + h / 2;
  if (side === 'left') cx = x - gap - w / 2;
  if (side === 'right') cx = x + gap + w / 2;
  cx = clampX(cx);
  cy = clampY(cy);
  const vertical = side === 'top' || side === 'bottom';
  const stemLen = Math.max(0, gap - 14) * Math.min(1, enter);
  const sign = side === 'top' || side === 'left' ? -1 : 1;
  return (
    <div style={{ position: 'absolute', left: 0, top: 0, opacity: shown * Math.min(1, enter * 1.5) }}>
      <div
        style={{
          position: 'absolute',
          left: vertical ? x - 1.5 : sign < 0 ? x - 12 - stemLen : x + 12,
          top: vertical ? (sign < 0 ? y - 12 - stemLen : y + 12) : y - 1.5,
          width: vertical ? 3 : stemLen,
          height: vertical ? stemLen : 3,
          borderRadius: 2,
          background: color,
          opacity: 0.85,
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: cx,
          top: cy,
          transform: `translate(-50%, -50%) scale(${0.6 + 0.4 * enter})`,
          padding: `${padY}px ${padX}px`,
          borderRadius: 999,
          background: 'rgba(11,11,14,0.86)',
          border: `2px solid ${color}`,
          boxShadow: `0 0 22px ${color}55, 0 6px 22px rgba(0,0,0,0.55)`,
          fontFamily: SANS,
          fontWeight: 700,
          fontSize,
          lineHeight: 1.3,
          color: C.white,
          whiteSpace: 'nowrap',
        }}
      >
        {pin.label}
      </div>
    </div>
  );
};

const NO_PINS: GlobePin[] = [];
const NO_ARCS: GlobeArc[] = [];

export const Globe: React.FC<GlobeProps> = ({ t, size, view, pins = NO_PINS, arcs = NO_ARCS, labelSize = 34, labelArea, glow = C.blue, mapWidth = 4096, edgeFade, style }) => {
  const r = radiusFor(view.zoom ?? 1);
  const area = { x0: labelArea?.x0 ?? 0, x1: labelArea?.x1 ?? size, y0: labelArea?.y0 ?? 0, y1: labelArea?.y1 ?? size };
  const curves = useMemo(() => arcs.map(arcCurve), [arcs]);
  const fade = Math.max(0, edgeFade ?? size * 0.04);
  const stops = `transparent 0, #000 ${fade}px, #000 ${size - fade}px, transparent ${size}px`;
  const mask = fade > 0 ? `linear-gradient(to right, ${stops}), linear-gradient(to bottom, ${stops})` : undefined;

  const pinState = pins.map((pin) => {
    const n = toWorld(unit(pin.lat, pin.lon), view);
    const world: V3 = [n[0] * r * 1.006, n[1] * r * 1.006, n[2] * r * 1.006];
    const enter = pop(t, pin.at);
    return { pin, world, enter, show: visibility(world, r), screen: project(world, size) };
  });

  const heads = arcs.map((arc, i) => {
    const p = arcProgress(arc, t);
    const life = arcHeadLife(arc, t);
    if (p <= 0 || life <= 0) return null;
    const g = curves[i].getPointAt(Math.min(p, 1));
    const n = toWorld([g.x, g.y, g.z], view);
    const world: V3 = [n[0] * r, n[1] * r, n[2] * r];
    return { world, opacity: life * visibility(world, r) * ramp(p, 0, 0.03), color: arc.color ?? C.amber, width: arc.width ?? 1 };
  });

  return (
    <div style={{ position: 'relative', width: size, height: size, ...style }}>
      <ThreeCanvas
        width={size}
        height={size}
        flat
        gl={{ antialias: true, alpha: true }}
        camera={{ fov: FOV, near: 0.05, far: 40, position: [0, 0, CAM_D] }}
        style={{ position: 'absolute', left: 0, top: 0, maskImage: mask, WebkitMaskImage: mask, maskComposite: 'intersect', WebkitMaskComposite: 'source-in' }}
      >
        <group scale={r} rotation={[view.lat * DEG, -view.lon * DEG, 0]}>
          <Surface glow={glow} mapWidth={mapWidth} />
          {arcs.map((arc, i) => (
            <Arc key={i} arc={arc} t={t} r={r} />
          ))}
          {pins.map((pin, i) => (
            <Ring key={i} pin={pin} t={t} r={r} />
          ))}
        </group>
        <Atmosphere glow={glow} r={r} />
        {pinState.map((s, i) => (
          <Dot key={`p${i}`} at={s.world} radius={0.075 * hold(s.world[2]) * Math.max(0, s.enter)} core={0.3} color={s.pin.color ?? C.amber} opacity={s.show} order={5} />
        ))}
        {heads.map((h, i) =>
          h ? <Dot key={`h${i}`} at={h.world} radius={0.1 * hold(h.world[2]) * h.width} core={0.2} color={h.color} opacity={h.opacity} order={6} /> : null,
        )}
      </ThreeCanvas>
      <div style={{ position: 'absolute', left: 0, top: 0, width: size, height: size, pointerEvents: 'none' }}>
        {pinState.map((s, i) => (
          <Label key={i} pin={s.pin} x={s.screen[0]} y={s.screen[1]} show={s.show} enter={s.enter} fontSize={labelSize} area={area} />
        ))}
      </div>
    </div>
  );
};
