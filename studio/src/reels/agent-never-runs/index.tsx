import React from 'react';
import type { ReelDef } from '../types';
import { T } from './timing';
import { Hook } from './scenes/Hook';
import { Writer } from './scenes/Writer';
import { System } from './scenes/System';
import { Permission } from './scenes/Permission';
import { TwoApps } from './scenes/TwoApps';
import { Rooms } from './scenes/Rooms';
import { Share } from './scenes/Share';

const L = T.line;
const W = T.inLine;
const SFX = 'shared/sfx';

// "Your AI agent has never run a single command." Hook type 7. See script.txt and research.md.
export const agentNeverRuns: ReelDef = {
  id: 'agent-never-runs',
  timing: T,
  scenes: [
    { from: 0, to: L(5), render: (t) => <Hook t={t} /> },
    { from: L(5), to: L(7), render: (t, from, to) => <Writer t={t} from={from} to={to} /> },
    { from: L(7), to: L(16), render: (t, from, to) => <System t={t} from={from} to={to} /> },
    { from: L(16), to: L(18), render: (t, from, to) => <Permission t={t} from={from} to={to} /> },
    { from: L(18), to: L(21), render: (t, from, to) => <TwoApps t={t} from={from} to={to} /> },
    { from: L(21), to: L(23), render: (t, from, to) => <Rooms t={t} from={from} to={to} /> },
    { from: L(23), to: T.total, render: (t, from, to) => <Share t={t} from={from} to={to} /> },
  ],
  hostCues: [
    { t: L(4), pose: 'shrug' },
    { t: W(5, 'one'), pose: 'point-up' },
    { t: W(6, 'ask'), pose: 'typing' },
    { t: W(7, 'harness'), pose: 'point-up' },
    { t: W(8, 'tools'), pose: 'three' },
    { t: W(9, 'never'), pose: 'nope' },
    { t: W(10, 'note'), pose: 'think' },
    { t: W(11, 'waits'), pose: 'stopwatch' },
    { t: W(12, 'your'), pose: 'point-up' },
    { t: W(12, 'pastes'), pose: 'thumbs-up' },
    { t: L(13), pose: 'idle' },
    { t: W(14, 'Read'), pose: 'typing' },
    { t: W(15, 'dozens'), pose: 'mind-blown' },
    { t: L(16), pose: 'point-up-left' },
    { t: W(17, 'decides'), pose: 'stop' },
    { t: L(18), pose: 'shrug' },
    { t: W(18, 'smart'), pose: 'double-thumbs' },
    { t: W(18, 'clumsy'), pose: 'facepalm' },
    { t: L(19), pose: 'two' },
    { t: W(20, 'anything'), pose: 'nope' },
    { t: L(21), pose: 'think' },
    { t: W(22, 'writer'), pose: 'point-left' },
    { t: W(22, 'runner'), pose: 'point-right' },
    { t: L(23), pose: 'wave' },
    { t: W(23, 'someone'), pose: 'phone' },
  ],
  audio: {
    voice: 'agent-never-runs/voice.mp3',
    bed: { file: 'shared/bed/harp-dsharp-minor.mp3', volume: 0.07 },
    sfx: cues(),
  },
};

// Sound cues: every one marks a visual event, on its word. Files come from the shared kit (node scripts/synth.mjs).
function cues() {
  // Few and quiet: the source uses almost none. Each one marks the visual event on its word.
  return [
    { t: W(1, 'single') - 0.15, file: `${SFX}/counter-roll.wav`, volume: 0.2 },
    { t: W(2, 'one'), file: `${SFX}/impact.wav`, volume: 0.32 },
    { t: L(4), file: `${SFX}/whoosh-soft.wav`, volume: 0.18 },
    { t: W(6, 'test') + 0.25, file: `${SFX}/send.wav`, volume: 0.2 },
    { t: W(8, 'message'), file: `${SFX}/paper.wav`, volume: 0.2 },
    { t: W(9, 'files'), file: `${SFX}/error-buzz.wav`, volume: 0.1 },
    { t: W(11, 'stops'), file: `${SFX}/pop.wav`, volume: 0.2 },
    { t: W(12, 'runs'), file: `${SFX}/key-1.wav`, volume: 0.25 },
    { t: W(12, 'pastes'), file: `${SFX}/paper.wav`, volume: 0.2 },
    { t: W(15, 'dozens'), file: `${SFX}/counter-roll.wav`, volume: 0.22 },
    { t: W(17, 'decides'), file: `${SFX}/success-chime.wav`, volume: 0.18 },
    { t: W(17, 'actually'), file: `${SFX}/thud.wav`, volume: 0.28 },
    { t: W(20, 'tool'), file: `${SFX}/thud.wav`, volume: 0.28 },
    { t: W(22, 'notes'), file: `${SFX}/paper.wav`, volume: 0.2 },
    { t: W(23, 'terminal') + 0.25, file: `${SFX}/send.wav`, volume: 0.22 },
  ];
}
