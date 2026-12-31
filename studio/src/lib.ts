import { interpolate, spring } from 'remotion';
import { FPS } from './theme';

export type Word = { w: string; t: number; end: number; line?: number; key?: boolean; brk?: boolean };

export type Timing = {
  words: Word[];
  /** Start time in seconds of the nth time a word is spoken in the whole reel. */
  at: (word: string, n?: number) => number;
  /** Start time of a word inside one sentence (line numbers start at 1). Safer than at() for repeated words. */
  inLine: (line: number, word: string, n?: number) => number;
  /** Start time of a sentence. */
  line: (line: number) => number;
  /** Length of the reel in seconds: the last word plus a short tail. */
  total: number;
  /** Caption phrases: words grouped up to each `brk`, never more than four. */
  phrases: Word[][];
};

const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9']/g, '');

/** Build the timing helpers for one reel from its words.json. Time every scene event through these. */
export const timing = (raw: unknown, tail = 1.3): Timing => {
  const words = raw as Word[];
  const find = (pool: Word[], word: string, n: number, where: string) => {
    let seen = 0;
    for (const x of pool) if (norm(x.w) === norm(word) && ++seen === n) return x.t;
    throw new Error(`"${word}" (occurrence ${n}) is not in ${where}`);
  };
  const phrases: Word[][] = [];
  let cur: Word[] = [];
  for (const w of words) {
    cur.push(w);
    if (w.brk || cur.length === 4) {
      phrases.push(cur);
      cur = [];
    }
  }
  if (cur.length) phrases.push(cur);
  return {
    words,
    at: (word, n = 1) => find(words, word, n, 'words.json'),
    inLine: (line, word, n = 1) => find(words.filter((w) => w.line === line), word, n, `line ${line}`),
    line: (line) => {
      const first = words.find((w) => w.line === line);
      if (!first) throw new Error(`line ${line} is not in words.json`);
      return first.t;
    },
    total: words[words.length - 1].end + tail,
    phrases,
  };
};

/** 0 to 1 between two times, clamped. */
export const ramp = (t: number, a: number, b: number) =>
  interpolate(t, [a, b], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

/** Spring from 0 to 1 starting at `start`, with a slight overshoot. Use for every entrance. */
export const pop = (t: number, start: number) =>
  t < start ? 0 : spring({ frame: (t - start) * FPS, fps: FPS, config: { damping: 12, mass: 0.6, stiffness: 180 } });

/** Text revealed character by character from `start`, at `cps` characters per second. */
export const typed = (text: string, t: number, start: number, cps = 40) =>
  text.slice(0, Math.max(0, Math.floor((t - start) * cps)));
