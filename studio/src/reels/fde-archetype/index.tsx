import React from 'react';
import type { ReelDef, Scene } from '../types';
import type { SceneProps } from './parts';
import { T } from './timing';
import { Hook } from './scenes/Hook';
import { TwoKinds } from './scenes/TwoKinds';
import { Engineer } from './scenes/Engineer';
import { Consultant } from './scenes/Consultant';
import { Gap } from './scenes/Gap';
import { Forward } from './scenes/Forward';
import { OnePerson } from './scenes/OnePerson';
import { Pods } from './scenes/Pods';
import { Internal } from './scenes/Internal';
import { Agents } from './scenes/Agents';
import { Archetype } from './scenes/Archetype';
import { Payoff } from './scenes/Payoff';

const L = T.line;
const W = T.inLine;

const scene = (C: React.FC<SceneProps>, from: number, to: number): Scene => ({
  from,
  to,
  render: (t, a, b) => <C t={t} from={a} to={b} />,
});

// "The most wanted engineer in tech isn't the best coder." Every scene is a Blender shot with overlays.
// See script.txt, beats.md, research.md.
export const fdeArchetype: ReelDef = {
  id: 'fde-archetype',
  timing: T,
  captionDrop: 110, // captions clear Instagram's top tabs
  stageDrop: 110, // this reel was composed for the old caption position
  finish: true,
  scenes: [
    scene(Hook, 0, L(4)), // lines 1-3
    scene(TwoKinds, L(4), L(5)), // line 4
    scene(Engineer, L(5), L(6)), // line 5
    scene(Consultant, L(6), L(7)), // line 6
    scene(Gap, L(7), L(8)), // line 7
    scene(Forward, L(8), L(10)), // lines 8-9
    scene(OnePerson, L(10), L(11)), // line 10
    scene(Pods, L(11), L(12)), // line 11
    scene(Internal, L(12), L(13)), // line 12
    scene(Agents, L(13), L(14)), // line 13
    scene(Archetype, L(14), L(17)), // lines 14-16
    scene(Payoff, L(17), T.total), // lines 17-19
  ],
  // No host in the first line. He enters on the number and changes pose on a word every 2 to 4 seconds.
  hostCues: [
    { t: W(2, 'eight'), pose: 'mind-blown' },
    { t: W(3, 'why'), pose: 'point-up' },
    { t: W(4, 'two'), pose: 'two' },
    { t: W(5, 'Engineers'), pose: 'typing' },
    { t: W(5, 'Except'), pose: 'shrug' },
    { t: W(6, 'consultants'), pose: 'point-right' },
    { t: W(6, 'slide'), pose: 'facepalm' },
    { t: W(7, 'gap'), pose: 'scared' },
    { t: W(7, 'die'), pose: 'nope' },
    { t: W(8, 'strange'), pose: 'think' },
    { t: W(8, 'inside'), pose: 'point-right' },
    { t: W(9, 'forward'), pose: 'point-up' },
    { t: W(10, 'hears'), pose: 'magnifier' },
    { t: W(10, 'ships'), pose: 'thumbs-up' },
    { t: W(11, 'pods'), pose: 'three' },
    { t: W(11, 'nothing'), pose: 'stop' },
    { t: W(11, 'deploys'), pose: 'flex' },
    { t: W(12, 'own'), pose: 'point-up-left' },
    { t: W(12, 'need'), pose: 'think' },
    { t: W(12, 'built'), pose: 'double-thumbs' },
    { t: W(13, 'type'), pose: 'nope' },
    { t: W(13, 'agents'), pose: 'laptop' },
    { t: W(13, 'expectation'), pose: 'stopwatch' },
    { t: W(14, 'you'), pose: 'point-up' },
    { t: W(15, 'title'), pose: 'shrug' },
    { t: W(15, 'archetype'), pose: 'mind-blown' },
    { t: W(16, 'Four'), pose: 'point-up' },
    { t: W(16, 'Explain'), pose: 'wave' },
    { t: W(16, 'Design'), pose: 'think' },
    { t: W(16, 'Build'), pose: 'typing' },
    { t: W(17, 'one'), pose: 'point-up' },
    { t: W(17, 'four'), pose: 'flex' },
    { t: W(17, 'replace'), pose: 'double-thumbs' },
    { t: W(18, 'title'), pose: 'nope' },
    { t: W(18, 'acting'), pose: 'thumbs-up' },
    { t: W(19, 'Send'), pose: 'phone' },
  ],
  audio: {
    voice: 'fde-archetype/voice.mp3',
    bed: { file: 'shared/bed/harp-dsharp-minor.mp3', volume: 0.06 },
    sfx: cues(),
  },
};

// Few and quiet. Each one marks the visual event on its word.
function cues() {
  const S = 'shared/sfx';
  return [
    { t: W(1, 'wanted'), file: `${S}/whoosh-soft.wav`, volume: 0.16 },
    { t: W(2, 'eight') - 0.1, file: `${S}/counter-roll.wav`, volume: 0.2 },
    { t: W(4, 'two'), file: `${S}/pop.wav`, volume: 0.2 },
    { t: W(5, 'Except'), file: `${S}/error-buzz.wav`, volume: 0.1 },
    { t: W(6, 'slide'), file: `${S}/thud.wav`, volume: 0.24 },
    { t: W(7, 'gap'), file: `${S}/whoosh-fast.wav`, volume: 0.18 },
    { t: W(7, 'die'), file: `${S}/thud.wav`, volume: 0.22 },
    { t: W(8, 'inside'), file: `${S}/whoosh-soft.wav`, volume: 0.16 },
    { t: W(9, 'forward'), file: `${S}/shimmer.wav`, volume: 0.16 },
    { t: W(10, 'hears'), file: `${S}/pop.wav`, volume: 0.18 },
    { t: W(10, 'designs'), file: `${S}/pop.wav`, volume: 0.18 },
    { t: W(10, 'ships'), file: `${S}/success-chime.wav`, volume: 0.18 },
    { t: W(11, 'deploys'), file: `${S}/success-chime.wav`, volume: 0.16 },
    { t: W(12, 'built'), file: `${S}/shimmer.wav`, volume: 0.16 },
    { t: W(13, 'agents'), file: `${S}/zap.wav`, volume: 0.12 },
    { t: W(15, 'archetype'), file: `${S}/whoosh-fast.wav`, volume: 0.18 },
    { t: W(16, 'business'), file: `${S}/click.wav`, volume: 0.28 },
    { t: W(16, 'Explain'), file: `${S}/click.wav`, volume: 0.28 },
    { t: W(16, 'Design'), file: `${S}/click.wav`, volume: 0.28 },
    { t: W(16, 'Build'), file: `${S}/click.wav`, volume: 0.28 },
    { t: W(17, 'four'), file: `${S}/success-chime.wav`, volume: 0.18 },
    { t: W(18, 'acting'), file: `${S}/shimmer.wav`, volume: 0.16 },
  ];
}
