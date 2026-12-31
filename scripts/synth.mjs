#!/usr/bin/env node
// Synthesizes an original, licence-free sound kit: three music beds and twenty interface effects.
// Pure Node, no dependencies. Output is deterministic for a given --seed.
//
//   node scripts/synth.mjs --out studio/public/shared      everything, WAV then MP3 (needs ffmpeg for MP3)
//   --only bed | sfx | bed/harp-dsharp-minor | sfx/tick     one group or one file
//   --seed 7          different note choices and noise, same style
//   --transpose -2    beds only: shift key by semitones (file names do not change)
//   --bpm 64          harp bed tempo (length is whole 8-bar cycles nearest 120 s; 64 bpm = exactly 120 s)
//   --bright 1.0      beds only: multiplies the low-pass cutoff (0.7 darker, 1.4 brighter)
//   --no-mp3          keep WAV only
//
// Prints a measurement table (duration, peak, RMS, DC, clipped samples, energy by band) for every file.
import { writeFileSync, mkdirSync, statSync, unlinkSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { execFileSync } from 'node:child_process';

const SR = 48000;
const args = process.argv.slice(2);
const flag = (n, d) => {
  const i = args.indexOf(`--${n}`);
  return i >= 0 ? args[i + 1] : d;
};
const OUT = flag('out', 'studio/public/shared');
const ONLY = flag('only');
const SEED = Number(flag('seed', 7));
const TRANSPOSE = Number(flag('transpose', 0));
const BPM = Number(flag('bpm', 64));
const BRIGHT = Number(flag('bright', 1));
const MP3 = !args.includes('--no-mp3');

// ───────────────────────── helpers ─────────────────────────

function mulberry32(a) {
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rngFor = (name) => {
  let h = (SEED * 2654435761) >>> 0;
  for (const c of name) h = Math.imul(h ^ c.charCodeAt(0), 2654435761) >>> 0;
  return mulberry32(h);
};
const TAU = Math.PI * 2;
const db = (x) => 20 * Math.log10(Math.max(x, 1e-12));
const fromDb = (d) => Math.pow(10, d / 20);
const hz = (midi) => 440 * Math.pow(2, (midi - 69) / 12);
const secs = (s) => Math.round(s * SR);

class Buf {
  constructor(n) {
    this.n = n;
    this.L = new Float32Array(n);
    this.R = new Float32Array(n);
  }
  /** Add a mono signal at a sample offset with constant-power pan (-1 left, 1 right). wrap = loop around the end. */
  add(mono, start, gain = 1, pan = 0, wrap = false) {
    this.addStereo(mono, mono, start, gain, pan, wrap);
  }
  addStereo(l, r, start, gain = 1, pan = 0, wrap = false) {
    const a = ((pan + 1) * Math.PI) / 4;
    const gl = Math.cos(a) * gain * Math.SQRT2;
    const gr = Math.sin(a) * gain * Math.SQRT2;
    const s = Math.round(start);
    const n = this.n;
    for (let i = 0; i < l.length; i++) {
      let j = s + i;
      if (wrap) j = ((j % n) + n) % n;
      else if (j < 0 || j >= n) continue;
      this.L[j] += l[i] * gl;
      this.R[j] += r[i] * gr;
    }
  }
  scale(g) {
    for (let i = 0; i < this.n; i++) {
      this.L[i] *= g;
      this.R[i] *= g;
    }
    return this;
  }
  mix(other, g = 1) {
    for (let i = 0; i < this.n; i++) {
      this.L[i] += other.L[i] * g;
      this.R[i] += other.R[i] * g;
    }
    return this;
  }
  rms() {
    let s = 0;
    for (let i = 0; i < this.n; i++) s += this.L[i] * this.L[i] + this.R[i] * this.R[i];
    return Math.sqrt(s / (2 * this.n));
  }
  peak() {
    let p = 0;
    for (let i = 0; i < this.n; i++) p = Math.max(p, Math.abs(this.L[i]), Math.abs(this.R[i]));
    return p;
  }
  each(fn) {
    fn(this.L);
    fn(this.R);
    return this;
  }
}

const noise = (n, rng) => {
  const x = new Float32Array(n);
  for (let i = 0; i < n; i++) x[i] = rng() * 2 - 1;
  return x;
};

/**
 * State-variable filter, in place. type: 'lp' | 'bp' | 'hp'. fc is Hz or a function of the sample index.
 * passes > 1 runs the signal through repeatedly and keeps only the last pass, which makes the
 * filter's state continuous across the loop point of a looping bed.
 */
function svf(x, fc, q, type, passes = 1) {
  let ic1 = 0;
  let ic2 = 0;
  const k = 1 / q;
  const fixed = typeof fc === 'number';
  let g, a1, a2, a3;
  const set = (f) => {
    g = Math.tan((Math.PI * Math.min(Math.max(f, 10), SR * 0.45)) / SR);
    a1 = 1 / (1 + g * (g + k));
    a2 = g * a1;
    a3 = g * a2;
  };
  if (fixed) set(fc);
  for (let p = 0; p < passes; p++) {
    const last = p === passes - 1;
    for (let i = 0; i < x.length; i++) {
      if (!fixed && (i & 15) === 0) set(fc(i));
      const v3 = x[i] - ic2;
      const v1 = a1 * ic1 + a2 * v3;
      const v2 = ic2 + a2 * ic1 + a3 * v3;
      ic1 = 2 * v1 - ic1;
      ic2 = 2 * v2 - ic2;
      if (last) x[i] = type === 'lp' ? v2 : type === 'bp' ? v1 * k : x[i] - k * v1 - v2;
    }
  }
  return x;
}

/** Fade the first and last few milliseconds so no file starts or ends with a click. */
function fades(x, inMs = 2, outMs = 8) {
  const a = Math.min(secs(inMs / 1000), x.length >> 1);
  const b = Math.min(secs(outMs / 1000), x.length >> 1);
  for (let i = 0; i < a; i++) x[i] *= 0.5 - 0.5 * Math.cos((Math.PI * i) / a);
  for (let i = 0; i < b; i++) x[x.length - 1 - i] *= 0.5 - 0.5 * Math.cos((Math.PI * i) / b);
  return x;
}

/** Freeverb-style reverb (8 combs, 4 all-passes per side). Returns the wet signal only. */
function reverb(input, { room = 0.84, damp = 0.4, circular = false } = {}) {
  const k = SR / 44100;
  const combLens = [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617];
  const apLens = [556, 441, 341, 225];
  const n = input.length;
  const out = [new Float32Array(n), new Float32Array(n)];
  for (let ch = 0; ch < 2; ch++) {
    const spread = ch * 23;
    const combs = combLens.map((l) => ({ b: new Float32Array(Math.round((l + spread) * k)), i: 0, s: 0 }));
    const aps = apLens.map((l) => ({ b: new Float32Array(Math.round((l + spread) * k)), i: 0 }));
    const passes = circular ? 2 : 1;
    for (let p = 0; p < passes; p++) {
      const last = p === passes - 1;
      for (let t = 0; t < n; t++) {
        const x = input[t] * 0.015;
        let y = 0;
        for (const c of combs) {
          const o = c.b[c.i];
          c.s = o * (1 - damp) + c.s * damp;
          c.b[c.i] = x + c.s * room;
          if (++c.i === c.b.length) c.i = 0;
          y += o;
        }
        for (const a of aps) {
          const o = a.b[a.i];
          const v = -y + o;
          a.b[a.i] = y + o * 0.5;
          if (++a.i === a.b.length) a.i = 0;
          y = v;
        }
        if (last) out[ch][t] = y;
      }
    }
  }
  return out;
}

/** Add reverb to a stereo buffer so the wet part sits `wetDb` below the dry part. */
function addReverb(buf, wetDb, opts) {
  const mono = new Float32Array(buf.n);
  for (let i = 0; i < buf.n; i++) mono[i] = 0.5 * (buf.L[i] + buf.R[i]);
  const [wl, wr] = reverb(mono, opts);
  let s = 0;
  for (let i = 0; i < buf.n; i++) s += wl[i] * wl[i] + wr[i] * wr[i];
  const wetRms = Math.sqrt(s / (2 * buf.n)) || 1;
  const g = (buf.rms() * fromDb(wetDb)) / wetRms;
  for (let i = 0; i < buf.n; i++) {
    buf.L[i] += wl[i] * g;
    buf.R[i] += wr[i] * g;
  }
  return buf;
}

// ───────────────────────── instruments ─────────────────────────

/**
 * Karplus-Strong plucked string, tuned with an all-pass so pitch is exact.
 * bright = low-pass on the pluck noise (Hz): lower is a softer, rounder pluck.
 * t60 = seconds for the note to die away.
 */
function pluck(f, dur, rng, { bright = 3000, blend = 0.5, t60 = 4, attack = 0.002 } = {}) {
  const P = SR / f;
  let N = Math.floor(P - blend);
  let d = P - blend - N;
  if (d < 0.1) {
    N -= 1;
    d += 1;
  }
  const C = (1 - d) / (1 + d);
  const g = Math.pow(10, (-3 * P) / (SR * t60));
  const line = noise(N, rng);
  // Soften the excitation with a forward-and-back one-pole low-pass, remove DC, set peak to 1.
  const a = 1 - Math.exp((-TAU * bright) / SR);
  let lp = 0;
  for (let r = 0; r < 2; r++) for (let i = 0; i < N; i++) line[i] = lp += a * (line[i] - lp);
  for (let r = 0; r < 2; r++) for (let i = N - 1; i >= 0; i--) line[i] = lp += a * (line[i] - lp);
  let mean = 0;
  for (let i = 0; i < N; i++) mean += line[i];
  mean /= N;
  let pk = 0;
  for (let i = 0; i < N; i++) {
    line[i] -= mean;
    pk = Math.max(pk, Math.abs(line[i]));
  }
  for (let i = 0; i < N; i++) line[i] /= pk || 1;

  const n = secs(dur);
  const out = new Float32Array(n);
  let idx = 0;
  let prev = 0;
  let apIn = 0;
  let apOut = 0;
  for (let i = 0; i < n; i++) {
    const x = line[idx];
    const fl = (1 - blend) * x + blend * prev;
    prev = x;
    const ap = C * fl + apIn - C * apOut;
    apIn = fl;
    apOut = ap;
    line[idx] = g * ap;
    out[i] = x;
    if (++idx === N) idx = 0;
  }
  return fades(out, attack * 1000, 250);
}

/** A duller, rounder note: a dark pluck plus a few decaying sine partials. Reads as felt piano or kalimba. */
function softKey(f, dur, rng) {
  const p = pluck(f, dur, rng, { bright: Math.min(1100, f * 2.5), t60: 6 * Math.pow(220 / f, 0.3), attack: 0.01 });
  const tau = 1.7 * Math.pow(220 / f, 0.35);
  const ph = [rng() * TAU, rng() * TAU, rng() * TAU];
  for (let i = 0; i < p.length; i++) {
    const t = i / SR;
    const at = 1 - Math.exp(-t / 0.007);
    const s =
      Math.sin(TAU * f * t + ph[0]) * Math.exp(-t / tau) +
      0.22 * Math.sin(TAU * 2 * f * t + ph[1]) * Math.exp(-t / (tau * 0.45)) +
      0.05 * Math.sin(TAU * 3 * f * t + ph[2]) * Math.exp(-t / (tau * 0.25));
    p[i] = 0.45 * p[i] + 0.6 * at * s;
  }
  return fades(p, 1, 250);
}

/** One sustained pad voice with slow swell, slight left/right detune and gentle tremolo. Returns [left, right]. */
function padNote(f, dur, attack, release, rng) {
  const n = secs(dur);
  const l = new Float32Array(n);
  const r = new Float32Array(n);
  const det = 0.0012 + rng() * 0.0008;
  const rate = 0.05 + rng() * 0.08;
  const trPh = rng() * TAU;
  const p1 = rng() * TAU;
  const p2 = rng() * TAU;
  const aN = secs(attack);
  const rN = secs(release);
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    let e = 1;
    if (i < aN) e = 0.5 - 0.5 * Math.cos((Math.PI * i) / aN);
    else if (i > n - rN) e = 0.5 - 0.5 * Math.cos((Math.PI * (n - i)) / rN);
    e *= 0.78 + 0.22 * Math.sin(TAU * rate * t + trPh);
    const a = TAU * f * (1 - det) * t + p1;
    const b = TAU * f * (1 + det) * t + p2;
    l[i] = e * (Math.sin(a) + 0.16 * Math.sin(2 * a) + 0.05 * Math.sin(3 * a));
    r[i] = e * (Math.sin(b) + 0.16 * Math.sin(2 * b) + 0.05 * Math.sin(3 * b));
  }
  return [l, r];
}

// ───────────────────────── beds ─────────────────────────

/** Shared final chain for beds: loop-safe low-pass and rumble filter, then level to a target RMS. */
function finishBed(buf, { lp, target = -20 }) {
  const cut = lp * BRIGHT;
  buf.each((x) => {
    svf(x, cut, 0.707, 'lp', 2);
    svf(x, cut, 0.707, 'lp', 2);
    svf(x, 30, 0.707, 'hp', 2);
  });
  buf.scale(fromDb(target) / buf.rms());
  const pk = buf.peak();
  if (pk > fromDb(-1.5)) {
    // Rare: tame peaks with a soft knee, then restore the level.
    buf.each((x) => {
      for (let i = 0; i < x.length; i++) x[i] = Math.tanh(x[i] * 1.5) / 1.5;
    });
    buf.scale(fromDb(target) / buf.rms());
  }
  return buf;
}

/** Broken chords on a plucked string over a quiet pad. chords: [{ bass, tones[], colour[], pad[] }] in MIDI notes. */
function arpBed(name, { bpm, chords, grid, voice, lp, padDb, wetDb, restChance, bassGain = 0.5 }) {
  const rng = rngFor(name);
  const beat = 60 / bpm;
  const bars = Math.max(8, Math.round((120 * bpm) / 240 / 8) * 8); // whole 8-bar cycles closest to 120 s
  const n = secs(bars * 4 * beat);
  const plucks = new Buf(n);
  const pad = new Buf(n);
  const chordLen = 8 * beat; // two bars per chord
  const slots = bars / 2;
  for (let s = 0; s < slots; s++) {
    const ch = chords[s % chords.length];
    const t0 = s * chordLen;
    // bass note at the top of each chord, soft and long
    const bass = voice(hz(ch.bass + TRANSPOSE), 7, rng);
    plucks.add(bass, secs(t0), bassGain, 0, true);
    // arpeggio on an eighth-note grid, up then down through the chord tones
    const order = rng() < 0.5 ? [0, 1, 2, 3, 2, 1, 0, 2] : [1, 2, 3, 2, 0, 1, 3, 2];
    let step = 0;
    for (const pos of grid) {
      if (rng() < restChance) continue;
      let note = ch.tones[order[step++ % order.length] % ch.tones.length];
      if (rng() < 0.16) note = ch.colour[Math.floor(rng() * ch.colour.length)];
      const when = t0 + pos * (beat / 2) + (rng() - 0.5) * 0.024;
      const vel = 0.5 + 0.4 * rng();
      const pan = Math.max(-0.6, Math.min(0.6, (note - 66) / 26 + (rng() - 0.5) * 0.3));
      plucks.add(voice(hz(note + TRANSPOSE), 5.5, rng), secs(when), vel, pan, true);
    }
    // pad: swells in before the chord and overlaps the next one
    for (const m of ch.pad) {
      const [l, r] = padNote(hz(m + TRANSPOSE), chordLen + 5, 2.5, 3.5, rng);
      pad.addStereo(l, r, secs(t0 - 1.5), 1, 0, true);
    }
  }
  pad.scale((plucks.rms() * fromDb(padDb)) / pad.rms());
  const mix = plucks.mix(pad);
  addReverb(mix, wetDb, { room: 0.86, damp: 0.5, circular: true });
  return finishBed(mix, { lp });
}

const BEDS = {
  // D# minor, about 64 bpm, harp-like plucks. Notes chosen to match the peaks measured in the source bed:
  // D#, F#, A# as the frame, G# and F as colour, bass around F#2 to A#2.
  'bed/harp-dsharp-minor': () =>
    arpBed('bed/harp-dsharp-minor', {
      bpm: BPM,
      grid: [0, 2, 3, 5, 8, 10, 11, 14],
      restChance: 0.2,
      voice: (f, dur, rng) => pluck(f, dur, rng, { bright: 2600, t60: 4.2 * Math.pow(220 / f, 0.3) }),
      lp: 1250,
      padDb: -9,
      wetDb: -8,
      chords: [
        { bass: 39, tones: [63, 66, 70, 75], colour: [77, 82], pad: [51, 58, 66] }, // D#m
        { bass: 46, tones: [58, 63, 65, 70], colour: [75, 78], pad: [58, 65, 70] }, // D#m add9 over A#
        { bass: 44, tones: [63, 68, 70, 75], colour: [78, 80], pad: [56, 63, 68] }, // D# sus4 over G#
        { bass: 42, tones: [58, 66, 70, 75], colour: [77, 82], pad: [54, 61, 66] }, // F#6
      ],
    }),

  // A minor, 48 bpm, duller and sparser notes with a longer ring.
  'bed/felt-keys-a-minor': () =>
    arpBed('bed/felt-keys-a-minor', {
      bpm: 48,
      grid: [0, 3, 6, 10, 13],
      restChance: 0.25,
      voice: (f, dur, rng) => softKey(f, dur + 1.5, rng),
      lp: 900,
      padDb: -12,
      wetDb: -7,
      bassGain: 0.22,
      chords: [
        { bass: 45, tones: [60, 64, 69, 71], colour: [72, 76], pad: [60, 64] }, // Am add9
        { bass: 53, tones: [60, 64, 65, 69], colour: [72, 76], pad: [60, 65] }, // Fmaj7
        { bass: 48, tones: [60, 64, 67, 72], colour: [74, 76], pad: [60, 67] }, // C
        { bass: 52, tones: [59, 62, 64, 67], colour: [71, 74], pad: [59, 64] }, // Em7
      ],
    }),

  // D# minor, no plucks: eight slow chords that cross-fade, 15 s each.
  'bed/pad-only': () => {
    const name = 'bed/pad-only';
    const rng = rngFor(name);
    const n = secs(120);
    const buf = new Buf(n);
    const slot = 15;
    const chords = [
      [51, 58, 63, 66, 70], // D#m
      [51, 58, 65, 66, 70], // D#m add9
      [56, 63, 68, 70, 75], // G# sus
      [54, 61, 66, 70, 75], // F#6
      [58, 63, 66, 70, 77], // D#m over A#
      [59, 63, 66, 70, 75], // Bmaj7
      [56, 63, 66, 71, 75], // G#m7
      [58, 63, 65, 68, 75], // A#7sus
    ];
    chords.forEach((ch, s) => {
      ch.forEach((m, v) => {
        const [l, r] = padNote(hz(m + TRANSPOSE), slot + 9, 5, 6, rng);
        const gain = v === 0 ? 0.55 : v === ch.length - 1 ? 0.4 : 1;
        buf.addStereo(l, r, secs(s * slot - 3 + rng() * 1.5), gain, (v - 2) * 0.22, true);
      });
    });
    addReverb(buf, -6, { room: 0.9, damp: 0.55, circular: true });
    return finishBed(buf, { lp: 1000 });
  },
};

// ───────────────────────── effects ─────────────────────────

/** Mono effect to stereo buffer, peak set to -3 dBFS, with optional static or moving pan. */
function toSfx(mono, { pan = 0, sweep = 0, peakDb = -3, reverbDb = null, inMs = 2, outMs = 10 } = {}) {
  let mean = 0;
  for (let i = 0; i < mono.length; i++) mean += mono[i];
  mean /= mono.length;
  for (let i = 0; i < mono.length; i++) mono[i] -= mean;
  fades(mono, inMs, outMs);
  const buf = new Buf(mono.length);
  if (sweep) {
    for (let i = 0; i < mono.length; i++) {
      const p = pan + sweep * ((2 * i) / mono.length - 1);
      const a = ((p + 1) * Math.PI) / 4;
      buf.L[i] = mono[i] * Math.cos(a);
      buf.R[i] = mono[i] * Math.sin(a);
    }
  } else buf.add(mono, 0, 1, pan);
  if (reverbDb !== null) {
    addReverb(buf, reverbDb, { room: 0.7, damp: 0.45 });
    buf.each((x) => fades(x, 0, 60));
  }
  buf.scale(fromDb(peakDb) / buf.peak());
  return buf;
}

/** One soft keystroke: a tiny click, a low "thock", and a quieter release click. */
function keystroke(rng, { click = 2700, thock = 340, up = 0.06 } = {}) {
  const n = secs(0.11);
  const x = new Float32Array(n);
  const down = svf(noise(n, rng), click, 1.8, 'bp');
  const rel = svf(noise(n, rng), click * 1.25, 2, 'bp');
  const upN = secs(up);
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    x[i] = 1.3 * down[i] * Math.exp(-t / 0.004) + 0.6 * Math.sin(TAU * thock * t) * Math.exp(-t / 0.011);
    if (i >= upN) x[i] += 0.3 * rel[i] * Math.exp(-(t - up) / 0.0025);
  }
  return svf(x, 6000, 0.707, 'lp');
}

function counterTick(f = 1300, amp = 1) {
  const n = secs(0.05);
  const x = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const t = i / SR;
    x[i] = amp * (Math.sin(TAU * f * t) * Math.exp(-t / 0.007) + 0.3 * Math.sin(TAU * 2 * f * t) * Math.exp(-t / 0.004));
  }
  return fades(x, 0.5, 6);
}

const SFX = {
  // Scene change or camera push: filtered air that rises and falls, drifting left to right.
  'sfx/whoosh-soft': (rng) => {
    const n = secs(0.55);
    const x = svf(noise(n, rng), (i) => 320 * Math.pow(4, Math.sin((Math.PI * i) / n)), 1.2, 'bp');
    for (let i = 0; i < n; i++) x[i] *= Math.pow(Math.sin((Math.PI * i) / n), 2);
    return toSfx(svf(x, 2600, 0.707, 'lp'), { sweep: 0.4, outMs: 30 });
  },
  // Fast cut or zoom: shorter, brighter, peaks late.
  'sfx/whoosh-fast': (rng) => {
    const n = secs(0.3);
    const x = svf(noise(n, rng), (i) => 500 * Math.pow(8, i / n), 1.5, 'bp');
    for (let i = 0; i < n; i++) x[i] *= Math.pow(Math.sin(Math.PI * Math.pow(i / n, 1.6)), 2);
    return toSfx(svf(x, 5000, 0.707, 'lp'), { sweep: 0.5, outMs: 20 });
  },
  // Label or callout appears.
  'sfx/tick': () => {
    const n = secs(0.07);
    const x = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      x[i] = Math.sin(TAU * 2000 * t) * Math.exp(-t / 0.006) + 0.4 * Math.sin(TAU * 3100 * t) * Math.exp(-t / 0.003);
    }
    return toSfx(x, { inMs: 0.5 });
  },
  // Card or element pops in: a round blip that drops in pitch.
  'sfx/pop': () => {
    const n = secs(0.14);
    const x = new Float32Array(n);
    let ph = 0;
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      ph += (TAU * (180 + 520 * Math.exp(-t / 0.018))) / SR;
      x[i] = Math.sin(ph) * Math.exp(-t / 0.035);
    }
    return toSfx(x, { inMs: 1.5 });
  },
  // Key word boxed, button pressed.
  'sfx/click': (rng) => {
    const n = secs(0.06);
    const x = svf(noise(n, rng), 2800, 2, 'bp');
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      x[i] = 1.4 * x[i] * Math.exp(-t / 0.004) + 0.45 * Math.sin(TAU * 430 * t) * Math.exp(-t / 0.01);
    }
    return toSfx(x, { inMs: 0.5 });
  },
  // One step of a number counting.
  'sfx/counter-tick': () => toSfx(counterTick(), { inMs: 0.3 }),
  // A number rolling to its value: ticks that speed up and rise.
  'sfx/counter-roll': () => {
    const n = secs(0.5);
    const x = new Float32Array(n);
    let t = 0;
    let gap = 0.075;
    while (t < 0.44) {
      const p = t / 0.44;
      const tk = counterTick(1100 + 400 * p, 0.6 + 0.4 * p);
      for (let i = 0; i < tk.length && secs(t) + i < n; i++) x[secs(t) + i] += tk[i];
      gap = Math.max(0.028, gap * 0.9);
      t += gap;
    }
    return toSfx(x, { inMs: 0.3 });
  },
  // A number lands, a card docks: low bump with enough mid-range to be heard on a phone speaker.
  'sfx/thud': (rng) => {
    const n = secs(0.4);
    const x = new Float32Array(n);
    const body = svf(noise(n, rng), 520, 1.2, 'bp');
    let ph = 0;
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      ph += (TAU * (55 + 75 * Math.exp(-t / 0.04))) / SR;
      const low = Math.sin(ph) * Math.exp(-t / 0.09) + 0.5 * Math.sin(2 * ph) * Math.exp(-t / 0.06);
      const knock = 1.1 * Math.sin(TAU * 310 * t) * Math.exp(-t / 0.04) + 0.5 * Math.sin(TAU * 520 * t) * Math.exp(-t / 0.022);
      x[i] = 0.45 * Math.tanh(1.6 * low) + knock + 5 * body[i] * Math.exp(-t / 0.035);
    }
    return toSfx(x, { inMs: 1, outMs: 40 });
  },
  // The hook hit: bigger and longer than thud, with a short tail.
  'sfx/impact': (rng) => {
    const n = secs(0.9);
    const x = new Float32Array(n);
    const body = svf(noise(n, rng), 600, 1.0, 'bp');
    const snap = svf(noise(n, rng), 2000, 1.5, 'bp');
    let ph = 0;
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      ph += (TAU * (42 + 70 * Math.exp(-t / 0.06))) / SR;
      const low = Math.sin(ph) * Math.exp(-t / 0.2) + 0.5 * Math.sin(2 * ph) * Math.exp(-t / 0.12);
      const knock = 1.1 * Math.sin(TAU * 260 * t) * Math.exp(-t / 0.07) + 0.6 * Math.sin(TAU * 430 * t) * Math.exp(-t / 0.04);
      x[i] = 0.5 * Math.tanh(1.8 * low) + knock + 6 * body[i] * Math.exp(-t / 0.08) + 1.2 * snap[i] * Math.exp(-t / 0.012);
    }
    return toSfx(x, { inMs: 1, reverbDb: -12 });
  },
  // Single keystrokes, three slightly different keys.
  'sfx/key-1': (rng) => toSfx(keystroke(rng, { click: 2700, thock: 340, up: 0.06 }), { inMs: 0.3 }),
  'sfx/key-2': (rng) => toSfx(keystroke(rng, { click: 3100, thock: 390, up: 0.055 }), { inMs: 0.3 }),
  'sfx/key-3': (rng) => toSfx(keystroke(rng, { click: 2350, thock: 300, up: 0.068 }), { inMs: 0.3 }),
  // A burst of typing in a terminal, about nine keys.
  'sfx/typing': (rng) => {
    const n = secs(1.2);
    const buf = new Buf(n);
    let t = 0.01;
    while (t < 1.08) {
      const k = keystroke(rng, { click: 2300 + rng() * 900, thock: 290 + rng() * 110, up: 0.05 + rng() * 0.02 });
      buf.add(k, secs(t), 0.6 + 0.4 * rng(), (rng() - 0.5) * 0.5);
      t += 0.09 + rng() * 0.07;
    }
    buf.each((x) => fades(x, 0.3, 10));
    return buf.scale(fromDb(-3) / buf.peak());
  },
  // Electricity or a fast data hop.
  'sfx/zap': (rng) => {
    const n = secs(0.3);
    const x = new Float32Array(n);
    const fizz = svf(noise(n, rng), 3000, 3, 'bp');
    let ph = 0;
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      ph += (TAU * (300 + 1700 * Math.exp(-t / 0.05))) / SR;
      x[i] = Math.sin(ph + 2.5 * Math.sin(TAU * 90 * t)) * Math.exp(-t / 0.08) + 0.3 * fizz[i] * Math.exp(-t / 0.03) * (0.5 + 0.5 * Math.sin(TAU * 60 * t));
    }
    return toSfx(svf(x, 4500, 0.707, 'lp'), { inMs: 1, outMs: 30 });
  },
  // Sparkle for something flowing or lighting up: staggered high notes from the D# minor scale.
  'sfx/shimmer': (rng) => {
    const n = secs(0.58);
    const buf = new Buf(n);
    for (const m of [87, 90, 94, 99, 101, 106, 102]) {
      const start = rng() * 0.25;
      const len = n - secs(start);
      const x = new Float32Array(len);
      const f = hz(m);
      for (let i = 0; i < len; i++) x[i] = Math.sin((TAU * f * i) / SR) * Math.exp(-i / SR / 0.11);
      buf.add(fades(x, 2, 5), secs(start), 0.4 + 0.6 * rng(), (rng() - 0.5) * 1.2);
    }
    addReverb(buf, -10, { room: 0.7, damp: 0.3 });
    buf.each((x) => fades(x, 1, 80));
    return buf.scale(fromDb(-3) / buf.peak());
  },
  // Failure or refusal: two short, low, slightly rough pulses.
  'sfx/error-buzz': () => {
    const n = secs(0.34);
    const x = new Float32Array(n);
    const pulse = (t, a, b) => (t < a || t > b ? 0 : Math.min(1, (t - a) / 0.008, (b - t) / 0.012));
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      const e = pulse(t, 0, 0.13) + pulse(t, 0.18, 0.32);
      x[i] = e * (Math.tanh(3 * Math.sin(TAU * 233 * t)) + Math.tanh(3 * Math.sin(TAU * 241 * t)));
    }
    return toSfx(svf(x, 1600, 0.707, 'lp'), { inMs: 1, outMs: 12 });
  },
  // Success: two soft bell notes rising a major third (F#5 to A#5).
  'sfx/success-chime': () => {
    const n = secs(0.58);
    const x = new Float32Array(n);
    const bell = (f, at) => {
      for (let i = secs(at); i < n; i++) {
        const t = i / SR - at;
        const a = 1 - Math.exp(-t / 0.003);
        x[i] += a * (Math.sin(TAU * f * t) * Math.exp(-t / 0.16) + 0.35 * Math.sin(TAU * 2 * f * t) * Math.exp(-t / 0.07) + 0.12 * Math.sin(TAU * 3.01 * f * t) * Math.exp(-t / 0.04));
      }
    };
    bell(hz(78), 0);
    bell(hz(82), 0.11);
    return toSfx(x, { inMs: 1, reverbDb: -12 });
  },
  // Reverse swell into a cut, for the background flip. Ends abruptly on purpose.
  'sfx/riser': (rng) => {
    const n = secs(1.0);
    const x = svf(noise(n, rng), (i) => 300 * Math.pow(10.7, i / n), 2, 'bp');
    let ph = 0;
    for (let i = 0; i < n; i++) {
      const p = i / n;
      ph += (TAU * (200 + 600 * p * p)) / SR;
      x[i] = (x[i] + 0.25 * Math.sin(ph)) * Math.pow(p, 2.5);
    }
    return toSfx(svf(x, 5000, 0.707, 'lp'), { sweep: 0.3, inMs: 20, outMs: 12 });
  },
  // Message sent: a soft upward glide with a little air.
  'sfx/send': (rng) => {
    const n = secs(0.35);
    const x = new Float32Array(n);
    const air = svf(noise(n, rng), 2500, 0.707, 'hp');
    let ph = 0;
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      const p = Math.min(1, t / 0.22);
      ph += (TAU * 380 * Math.pow(1150 / 380, p)) / SR;
      const e = (1 - Math.exp(-t / 0.015)) * Math.exp(-t / 0.11);
      x[i] = e * (Math.sin(ph) + 0.2 * Math.sin(2 * ph)) + 0.12 * air[i] * Math.pow(Math.sin(Math.PI * Math.min(1, t / 0.3)), 2);
    }
    return toSfx(svf(x, 6000, 0.707, 'lp'), { sweep: 0.3, inMs: 2, outMs: 30 });
  },
  // A card or sheet sliding: dry, grainy air.
  'sfx/paper': (rng) => {
    const n = secs(0.3);
    const x = svf(svf(noise(n, rng), 2400, 0.9, 'bp'), 5000, 0.707, 'lp');
    const grain = svf(noise(n, rng), 80, 0.707, 'lp');
    let gp = 0;
    for (let i = 0; i < n; i++) gp = Math.max(gp, Math.abs(grain[i]));
    for (let i = 0; i < n; i++) {
      const t = i / SR;
      x[i] *= (1 - Math.exp(-t / 0.01)) * Math.exp(-t / 0.09) * (1 + (0.6 * grain[i]) / gp);
    }
    return toSfx(svf(x, 900, 0.707, 'hp'), { sweep: 0.35, inMs: 2, outMs: 40 });
  },
};

// ───────────────────────── output and measurement ─────────────────────────

function writeWav(path, buf) {
  const n = buf.n;
  const b = Buffer.alloc(44 + n * 4);
  b.write('RIFF', 0);
  b.writeUInt32LE(36 + n * 4, 4);
  b.write('WAVEfmt ', 8);
  b.writeUInt32LE(16, 16);
  b.writeUInt16LE(1, 20);
  b.writeUInt16LE(2, 22);
  b.writeUInt32LE(SR, 24);
  b.writeUInt32LE(SR * 4, 28);
  b.writeUInt16LE(4, 32);
  b.writeUInt16LE(16, 34);
  b.write('data', 36);
  b.writeUInt32LE(n * 4, 40);
  const q = (v) => Math.max(-32768, Math.min(32767, Math.round(v * 32767)));
  for (let i = 0; i < n; i++) {
    b.writeInt16LE(q(buf.L[i]), 44 + i * 4);
    b.writeInt16LE(q(buf.R[i]), 46 + i * 4);
  }
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, b);
}

function fft(re, im) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) {
      [re[i], re[j]] = [re[j], re[i]];
      [im[i], im[j]] = [im[j], im[i]];
    }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const ang = -TAU / len;
    for (let i = 0; i < n; i += len) {
      for (let k = 0; k < len / 2; k++) {
        const wr = Math.cos(ang * k);
        const wi = Math.sin(ang * k);
        const a = i + k;
        const b = a + len / 2;
        const xr = re[b] * wr - im[b] * wi;
        const xi = re[b] * wi + im[b] * wr;
        re[b] = re[a] - xr;
        im[b] = im[a] - xi;
        re[a] += xr;
        im[a] += xi;
      }
    }
  }
}

/** Peak, RMS, DC offset, clipped samples, and the share of energy in four bands. */
function measure(buf) {
  const n = buf.n;
  let dc = 0;
  let clipped = 0;
  for (let i = 0; i < n; i++) {
    dc += buf.L[i] + buf.R[i];
    if (Math.abs(buf.L[i]) >= 0.999 || Math.abs(buf.R[i]) >= 0.999) clipped++;
  }
  const size = n >= 8192 ? 8192 : 1 << Math.floor(Math.log2(n));
  const power = new Float64Array(size / 2);
  for (let s = 0; s + size <= n; s += size) {
    const re = new Float64Array(size);
    const im = new Float64Array(size);
    for (let i = 0; i < size; i++) re[i] = 0.5 * (buf.L[s + i] + buf.R[s + i]) * (0.5 - 0.5 * Math.cos((TAU * i) / size));
    fft(re, im);
    for (let k = 0; k < size / 2; k++) power[k] += re[k] * re[k] + im[k] * im[k];
  }
  const bands = [0, 0, 0, 0];
  let total = 0;
  let centroid = 0;
  for (let k = 1; k < size / 2; k++) {
    const f = (k * SR) / size;
    bands[f < 230 ? 0 : f < 930 ? 1 : f < 1500 ? 2 : 3] += power[k];
    total += power[k];
    centroid += f * power[k];
  }
  return {
    secs: n / SR,
    peak: db(buf.peak()),
    rms: db(buf.rms()),
    dc: dc / (2 * n),
    clipped,
    bands: bands.map((b) => (100 * b) / (total || 1)),
    centroid: centroid / (total || 1),
  };
}

function seam(buf) {
  // Jump across the loop point compared with the typical sample-to-sample step. Near 1 means seamless.
  let avg = 0;
  for (let i = 1; i < 4800; i++) avg += Math.abs(buf.L[i] - buf.L[i - 1]);
  avg /= 4799;
  return Math.abs(buf.L[0] - buf.L[buf.n - 1]) / (avg || 1e-9);
}

const hasFfmpeg = (() => {
  try {
    execFileSync('ffmpeg', ['-version'], { stdio: 'ignore' });
    return true;
  } catch {
    return false;
  }
})();

const jobs = [...Object.entries(BEDS), ...Object.entries(SFX)].filter(([name]) => !ONLY || name === ONLY || name.startsWith(`${ONLY}/`));
if (!jobs.length) {
  console.error(`nothing matches --only ${ONLY}`);
  process.exit(1);
}
console.log('file                         secs   peak    rms     dc        clip  <230Hz 230-930 930-1.5k >1.5k  centroid');
for (const [name, make] of jobs) {
  const isBed = name.startsWith('bed/');
  const buf = isBed ? make() : make(rngFor(name));
  const wav = join(OUT, `${name}.wav`);
  writeWav(wav, buf);
  const m = measure(buf);
  console.log(
    `${name.padEnd(28)} ${m.secs.toFixed(2).padStart(6)} ${m.peak.toFixed(1).padStart(6)} ${m.rms.toFixed(1).padStart(6)} ${m.dc.toExponential(1).padStart(9)} ${String(m.clipped).padStart(5)}  ${m.bands
      .map((b) => (b.toFixed(1) + '%').padStart(6))
      .join('  ')}  ${Math.round(m.centroid)} Hz${isBed ? `  seam ${seam(buf).toFixed(2)}` : ''}`,
  );
  if (MP3 && hasFfmpeg) {
    execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', wav, '-c:a', 'libmp3lame', '-b:a', isBed ? '192k' : '128k', join(OUT, `${name}.mp3`)]);
    if (isBed && statSync(wav).size > 15 * 1024 * 1024) unlinkSync(wav);
  }
}
if (MP3 && !hasFfmpeg) console.log('ffmpeg not found: WAV files written, MP3 skipped.');
