import React from 'react';
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { reels } from '../reels';
import { FPS } from '../theme';
import { Captions } from './Captions';
import { Host } from './Host';
import { Background } from './Stage';

/** Fine film grain that changes every frame, plus a soft vignette. Ties rendered 3D shots and overlays into one picture. */
const Finish: React.FC<{ frame: number; light?: boolean }> = ({ frame, light }) => (
  <AbsoluteFill style={{ pointerEvents: 'none' }}>
    <svg width={1080} height={1920} style={{ position: 'absolute', mixBlendMode: 'overlay', opacity: light ? 0.1 : 0.16 }}>
      <filter id="grain" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={frame % 997} stitchTiles="stitch" />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width={1080} height={1920} filter="url(#grain)" />
    </svg>
    <AbsoluteFill
      style={{
        background: light
          ? 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 60%, rgba(30,32,40,0.07) 100%)'
          : 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.38) 100%)',
      }}
    />
  </AbsoluteFill>
);

/** Plays one reel: background, the current scene, host, captions, and the three sound layers. */
export const ReelView: React.FC<{ id: string }> = ({ id }) => {
  const def = reels.find((r) => r.id === id);
  if (!def) throw new Error(`no reel with id "${id}"`);
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const scene = def.scenes.find((s) => t >= s.from && t < s.to) ?? def.scenes[def.scenes.length - 1];
  const endFrame = Math.round(def.timing.total * FPS);
  const { voice, bed, sfx } = def.audio;
  const light = def.light || scene.light;
  const drop = def.captionDrop ?? 0;

  return (
    <AbsoluteFill>
      <Background light={light} />
      {def.stageDrop ? (
        <AbsoluteFill style={{ transform: `translateY(${def.stageDrop}px)` }}>{scene.render(t, scene.from, scene.to)}</AbsoluteFill>
      ) : (
        scene.render(t, scene.from, scene.to)
      )}
      <Host t={t} cues={def.hostCues} images={def.hostImages} />
      {def.finish ? (
        <AbsoluteFill
          style={{
            pointerEvents: 'none',
            background: light
              ? `linear-gradient(180deg, rgba(244,243,240,0.94) 0px, rgba(244,243,240,0.88) ${300 + drop}px, rgba(244,243,240,0) ${470 + drop}px)`
              : `linear-gradient(180deg, rgba(11,11,14,0.92) 0px, rgba(11,11,14,0.86) ${300 + drop}px, rgba(11,11,14,0) ${470 + drop}px)`,
          }}
        />
      ) : null}
      <Captions t={t} phrases={def.timing.phrases} light={light} drop={drop} />
      {def.finish ? <Finish frame={frame} light={light} /> : null}

      {voice ? <Audio src={staticFile(voice)} /> : null}
      {bed ? (
        <Audio
          src={staticFile(bed.file)}
          loop
          volume={(f) => bed.volume * interpolate(f, [endFrame - 15, endFrame], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })}
        />
      ) : null}
      {sfx.map((s, i) => (
        <Sequence key={i} from={Math.max(0, Math.round(s.t * FPS))}>
          <Audio src={staticFile(s.file)} volume={s.volume} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
