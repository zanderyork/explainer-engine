import React from 'react';
import { OffthreadVideo, Sequence, staticFile } from 'remotion';
import { FPS, SANS } from '../../theme';

/** Props every scene in this reel takes: time now, and the scene's own start and end, all in seconds. */
export type SceneProps = { t: number; from: number; to: number };

/** This reel is light: white studio shots, dark text. Orange is anything carrying charge or currently active. */
export const P = {
  paper: '#F4F3F0', // the backdrop every Blender shot fades to at the top and bottom
  ink: '#0B0B0E',
  grey: '#6B6F76',
  orange: '#FF6A1A',
  blue: '#2F6BFF',
  green: '#12A150',
  red: '#E5372B',
};

/** First frame of a scene, the same rounding the Blender shots are cut to. */
export const startFrame = (from: number) => Math.round(from * FPS);
/** Frame number inside the scene's own shot (0 = the scene's first frame). */
export const localFrame = (t: number, from: number) => Math.max(0, Math.round(t * FPS) - startFrame(from));

/**
 * A Blender shot played full-frame under the scene's overlays.
 * `file` is the clip name in public/ask-ai/shots/ without the extension. The clip's frame 0 is the scene's first frame.
 */
export const Shot: React.FC<{ file: string; from: number; style?: React.CSSProperties }> = ({ file, from, style }) => (
  <Sequence from={startFrame(from)} layout="none">
    <OffthreadVideo
      src={staticFile(`ask-ai/shots/${file}.mp4`)}
      muted
      style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, ...style }}
    />
  </Sequence>
);

/** Per-frame screen positions of named points in a shot, written by its Blender script. */
export type Markers = { fps: number; frames: number; markers: Record<string, [number, number, number][]> };

/** Where a named point of the shot is on screen at time t: x, y in frame pixels, and whether it is in view. */
export const marker = (m: Markers, name: string, t: number, from: number) => {
  const track = m.markers[name];
  if (!track) throw new Error(`no marker "${name}"`);
  const [x, y, v] = track[Math.min(track.length - 1, localFrame(t, from))];
  return { x, y, visible: v > 0.5 };
};

/**
 * Uppercase part label, the reel's one label style: a white pill with dark text and a coloured edge.
 * Position by its top-left, or centre it on a point with `center`. `solid` fills it with the colour (white text).
 */
export const Tag: React.FC<{
  x: number;
  y: number;
  children: React.ReactNode;
  color?: string;
  opacity?: number;
  size?: number;
  center?: boolean;
  scale?: number;
  solid?: boolean;
}> = ({ x, y, children, color = P.ink, opacity = 1, size = 30, center, scale = 1, solid }) => (
  <div
    style={{
      position: 'absolute',
      left: x,
      top: y,
      padding: '7px 20px',
      borderRadius: 999,
      background: solid ? color : 'rgba(255,255,255,0.94)',
      border: `2px solid ${color}`,
      boxShadow: '0 10px 28px rgba(20,22,30,0.16), 0 2px 6px rgba(20,22,30,0.10)',
      fontFamily: SANS,
      fontWeight: 700,
      fontSize: size,
      letterSpacing: '0.1em',
      textTransform: 'uppercase',
      color: solid ? '#FFFFFF' : color,
      whiteSpace: 'nowrap',
      opacity,
      transform: `${center ? 'translate(-50%, -50%) ' : ''}scale(${scale})`,
    }}
  >
    {children}
  </div>
);
