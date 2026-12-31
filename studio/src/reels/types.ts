import type React from 'react';
import type { HostCue } from '../components/Host';
import type { Timing } from '../lib';

export type Scene = {
  from: number;
  to: number;
  /** White background for this scene. Use at most once per reel. */
  light?: boolean;
  render: (t: number, from: number, to: number) => React.ReactNode;
};

export type ReelDef = {
  /** Folder name and composition id. Letters, numbers and hyphens. */
  id: string;
  timing: Timing;
  scenes: Scene[];
  /** No host in the hook. New pose every 2 to 5 seconds, each on a word. */
  hostCues: HostCue[];
  /**
   * Pixels to move the caption strip down from y 170. Instagram's Reels tabs cover about the top 270 px, so new
   * reels use 110 (captions at y 280 to 440, stage from y 440).
   */
  captionDrop?: number;
  /**
   * Pixels to move the whole stage (shots and overlays) down. Only for reels composed before captionDrop existed:
   * it keeps their pictures clear of the lowered captions. New reels compose for a stage from y 440 instead.
   */
  stageDrop?: number;
  /** A light reel: white background, dark captions and a pale caption shade in every scene. */
  light?: boolean;
  /** Film finish over the whole frame: fine moving grain and a soft vignette. For reels built on rendered 3D shots. */
  finish?: boolean;
  /** true once public/host/<pose>.png exist and should replace the coded character. */
  hostImages?: boolean;
  /** Files are paths under public/. Leave a field null until its file exists. */
  audio: {
    voice: string | null;
    /** Volume 0.06 to 0.1 is about 24 dB under the voice, as measured in the source. */
    bed: { file: string; volume: number } | null;
    sfx: { t: number; file: string; volume: number }[];
  };
};
