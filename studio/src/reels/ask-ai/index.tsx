import React from 'react';
import type { ReelDef, Scene } from '../types';
import type { SceneProps } from './parts';
import { T } from './timing';
import { Hook } from './scenes/Hook';
import { Send } from './scenes/Send';
import { Tokens } from './scenes/Tokens';
import { Vector } from './scenes/Vector';
import { Weights } from './scenes/Weights';
import { Multiply } from './scenes/Multiply';
import { Chip } from './scenes/Chip';
import { Switch } from './scenes/Switch';
import { Bits } from './scenes/Bits';
import { Adder } from './scenes/Adder';
import { Parallel } from './scenes/Parallel';
import { Heat } from './scenes/Heat';
import { Scores } from './scenes/Scores';
import { Pick } from './scenes/Pick';
import { Stream } from './scenes/Stream';
import { Wrong } from './scenes/Wrong';
import { Payoff } from './scenes/Payoff';

const L = T.line;
const W = T.inLine;

const scene = (C: React.FC<SceneProps>, from: number, to: number): Scene => ({
  from,
  to,
  render: (t, a, b) => <C t={t} from={a} to={b} />,
});

// "A.I. has never read a single word you typed." One question followed from the phone down to the electrons in one
// transistor, and back up. A light reel: every scene is a white-studio Blender shot with overlays.
// See script.txt, beats.md, research.md.
export const askAi: ReelDef = {
  id: 'ask-ai',
  timing: T,
  finish: true,
  light: true,
  captionDrop: 110,
  scenes: [
    scene(Hook, 0, L(4)), // lines 1-3
    scene(Send, L(4), L(5)), // line 4
    scene(Tokens, L(5), L(6)), // line 5
    scene(Vector, L(6), L(7)), // line 6
    scene(Weights, L(7), L(8)), // line 7
    scene(Multiply, L(8), L(9)), // line 8
    scene(Chip, L(9), L(11)), // lines 9-10
    scene(Switch, L(11), L(13)), // lines 11-12
    scene(Bits, L(13), L(14)), // line 13
    scene(Adder, L(14), L(15)), // line 14
    scene(Parallel, L(15), L(16)), // line 15
    scene(Heat, L(16), L(17)), // line 16
    scene(Scores, L(17), L(18)), // line 17
    scene(Pick, L(18), L(19)), // line 18
    scene(Stream, L(19), L(20)), // line 19
    scene(Wrong, L(20), L(21)), // line 20
    scene(Payoff, L(21), T.total), // lines 21-22
  ],
  // No host in the hook. He enters on "send" and changes pose on a word every 2 to 5 seconds.
  hostCues: [
    { t: W(4, 'send'), pose: 'phone' },
    { t: W(4, 'data'), pose: 'point-up' },
    { t: W(4, 'GPUs'), pose: 'point-up-left' },
    { t: W(5, 'chopped'), pose: 'magnifier' },
    { t: W(5, 'number'), pose: 'mind-blown' },
    { t: W(6, 'list'), pose: 'point-up' },
    { t: W(6, 'means'), pose: 'think' },
    { t: W(7, 'numbers'), pose: 'shrug' },
    { t: W(7, 'four'), pose: 'mind-blown' },
    { t: W(8, 'multiplies'), pose: 'typing' },
    { t: W(8, 'Hundreds'), pose: 'scared' },
    { t: W(8, 'one'), pose: 'point-up' },
    { t: W(9, 'what'), pose: 'shrug' },
    { t: W(10, 'This'), pose: 'point-up' },
    { t: W(10, 'Eighty'), pose: 'mind-blown' },
    { t: W(11, 'switch'), pose: 'magnifier' },
    { t: W(11, 'voltage'), pose: 'point-up-left' },
    { t: W(11, 'flow'), pose: 'thumbs-up' },
    { t: W(12, 'one'), pose: 'point-up' },
    { t: W(12, 'Blocked'), pose: 'stop' },
    { t: W(13, 'number'), pose: 'think' },
    { t: W(13, 'zeros'), pose: 'two' },
    { t: W(14, 'Wire'), pose: 'typing' },
    { t: W(14, 'add'), pose: 'thumbs-up' },
    { t: W(14, 'thousands'), pose: 'point-up' },
    { t: W(14, 'multiply'), pose: 'flex' },
    { t: W(15, 'once'), pose: 'mind-blown' },
    { t: W(15, 'lives'), pose: 'point-up-left' },
    { t: W(16, 'all'), pose: 'shrug' },
    { t: W(16, 'Trillions'), pose: 'stopwatch' },
    { t: W(16, 'seven'), pose: 'scared' },
    { t: W(17, 'one'), pose: 'point-up' },
    { t: W(17, 'score'), pose: 'magnifier' },
    { t: W(18, 'one'), pose: 'thumbs-up' },
    { t: W(18, 'screen'), pose: 'phone' },
    { t: W(18, 'again'), pose: 'coffee' },
    { t: W(19, 'types'), pose: 'typing' },
    { t: W(19, 'made'), pose: 'point-up' },
    { t: W(20, 'sure'), pose: 'flex' },
    { t: W(20, 'wrong'), pose: 'facepalm' },
    { t: W(20, 'looking'), pose: 'nope' },
    { t: W(20, 'predicting'), pose: 'think' },
    { t: W(21, 'never'), pose: 'nope' },
    { t: W(21, 'Electrons'), pose: 'point-up' },
    { t: W(21, 'words'), pose: 'double-thumbs' },
    { t: W(22, 'Follow'), pose: 'wave' },
  ],
  audio: {
    voice: 'ask-ai/voice.mp3',
    bed: { file: 'shared/bed/harp-dsharp-minor.mp3', volume: 0.06 },
    sfx: cues(),
  },
};

// Few and quiet. Each one marks the visual event on its word.
function cues() {
  const S = 'shared/sfx';
  return [
    { t: 0.05, file: `${S}/typing.wav`, volume: 0.14 },
    { t: W(1, 'word') + 0.1, file: `${S}/whoosh-fast.wav`, volume: 0.2 },
    { t: W(2, 'electrons'), file: `${S}/zap.wav`, volume: 0.12 },
    { t: W(2, 'virus'), file: `${S}/pop.wav`, volume: 0.2 },
    { t: W(3, 'down') - 0.1, file: `${S}/riser.wav`, volume: 0.12 },
    { t: W(4, 'send'), file: `${S}/send.wav`, volume: 0.22 },
    { t: W(4, 'lands'), file: `${S}/whoosh-soft.wav`, volume: 0.16 },
    { t: W(4, 'GPUs'), file: `${S}/click.wav`, volume: 0.26 },
    { t: W(5, 'chopped'), file: `${S}/paper.wav`, volume: 0.2 },
    { t: W(5, 'number'), file: `${S}/counter-tick.wav`, volume: 0.22 },
    { t: W(6, 'list'), file: `${S}/whoosh-soft.wav`, volume: 0.16 },
    { t: W(6, 'sixteen') - 0.1, file: `${S}/counter-roll.wav`, volume: 0.18 },
    { t: W(7, 'four') - 0.1, file: `${S}/counter-roll.wav`, volume: 0.2 },
    { t: W(8, 'multiplies'), file: `${S}/zap.wav`, volume: 0.1 },
    { t: W(8, 'Hundreds') - 0.1, file: `${S}/counter-roll.wav`, volume: 0.2 },
    { t: W(8, 'one'), file: `${S}/pop.wav`, volume: 0.2 },
    { t: W(10, 'This'), file: `${S}/thud.wav`, volume: 0.2 },
    { t: W(10, 'One'), file: `${S}/click.wav`, volume: 0.26 },
    { t: W(10, 'Eighty') - 0.1, file: `${S}/whoosh-fast.wav`, volume: 0.18 },
    { t: W(11, 'voltage'), file: `${S}/zap.wav`, volume: 0.12 },
    { t: W(11, 'flow'), file: `${S}/shimmer.wav`, volume: 0.14 },
    { t: W(12, 'one'), file: `${S}/click.wav`, volume: 0.28 },
    { t: W(12, 'zero'), file: `${S}/click.wav`, volume: 0.28 },
    { t: W(13, 'row'), file: `${S}/counter-tick.wav`, volume: 0.2 },
    { t: W(14, 'add'), file: `${S}/success-chime.wav`, volume: 0.14 },
    { t: W(14, 'multiply'), file: `${S}/success-chime.wav`, volume: 0.16 },
    { t: W(15, 'once'), file: `${S}/impact.wav`, volume: 0.16 },
    { t: W(16, 'Trillions') - 0.1, file: `${S}/counter-roll.wav`, volume: 0.18 },
    { t: W(16, 'seven'), file: `${S}/thud.wav`, volume: 0.2 },
    { t: W(17, 'score'), file: `${S}/whoosh-soft.wav`, volume: 0.16 },
    { t: W(18, 'one'), file: `${S}/pop.wav`, volume: 0.22 },
    { t: W(18, 'screen'), file: `${S}/send.wav`, volume: 0.18 },
    { t: W(19, 'types'), file: `${S}/typing.wav`, volume: 0.14 },
    { t: W(20, 'wrong'), file: `${S}/error-buzz.wav`, volume: 0.12 },
    { t: W(21, 'Electrons'), file: `${S}/zap.wav`, volume: 0.12 },
    { t: W(21, 'words'), file: `${S}/shimmer.wav`, volume: 0.16 },
    { t: W(22, 'Follow'), file: `${S}/pop.wav`, volume: 0.2 },
  ];
}
