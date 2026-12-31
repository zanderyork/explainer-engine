import React from 'react';
import type { ReelDef, Scene } from '../types';
import type { SceneProps } from './parts';
import { T } from './timing';
import { Hook } from './scenes/Hook';
import { FaceId } from './scenes/FaceId';
import { Vault } from './scenes/Vault';
import { Field } from './scenes/Field';
import { TwoThings } from './scenes/TwoThings';
import { Chain } from './scenes/Chain';
import { Check } from './scenes/Check';
import { Hold } from './scenes/Hold';
import { Payoff } from './scenes/Payoff';
import { Swipe } from './scenes/Swipe';

const L = T.line;
const W = T.inLine;

const scene = (C: React.FC<SceneProps>, from: number, to: number): Scene => ({
  from,
  to,
  render: (t, a, b) => <C t={t} from={a} to={b} />,
});

// "You just tapped to pay." Every scene is a Blender shot with overlays. See script.txt, beats.md, research.md.
export const tapToPay: ReelDef = {
  id: 'tap-to-pay',
  timing: T,
  captionDrop: 110, // captions clear Instagram's top tabs
  stageDrop: 110, // this reel was composed for the old caption position
  finish: true,
  scenes: [
    scene(Hook, 0, L(5)), // lines 1-4
    scene(FaceId, L(5), L(6)), // line 5
    scene(Vault, L(6), L(8)), // lines 6-7
    scene(Field, L(8), L(10)), // lines 8-9
    scene(TwoThings, L(10), L(13)), // lines 10-12
    scene(Chain, L(13), L(15)), // lines 13-14
    scene(Check, L(15), L(17)), // lines 15-16
    scene(Hold, L(17), L(20)), // lines 17-19
    scene(Payoff, L(20), L(22)), // lines 20-21
    scene(Swipe, L(22), T.total), // line 22
  ],
  // No host in the hook. He enters on line 4 and changes pose on a word every 2 to 4 seconds.
  hostCues: [
    { t: W(4, 'actually'), pose: 'point-up' },
    { t: W(5, 'double-clicked'), pose: 'phone' },
    { t: W(5, 'thirty'), pose: 'mind-blown' },
    { t: W(6, 'vault'), pose: 'magnifier' },
    { t: W(6, 'secrets'), pose: 'stop' },
    { t: W(7, 'not'), pose: 'nope' },
    { t: W(7, 'stand-in'), pose: 'point-up' },
    { t: W(8, 'reader'), pose: 'point-up-left' },
    { t: W(8, 'thirteen'), pose: 'scared' },
    { t: W(9, 'feels'), pose: 'think' },
    { t: W(9, 'inches'), pose: 'stopwatch' },
    { t: W(10, 'two'), pose: 'two' },
    { t: W(11, 'code'), pose: 'point-up' },
    { t: W(12, 'Steal'), pose: 'shrug' },
    { t: W(12, 'nothing'), pose: 'nope' },
    { t: W(13, 'bank'), pose: 'point-up' },
    { t: W(13, 'network'), pose: 'point-right' },
    { t: W(14, 'there'), pose: 'magnifier' },
    { t: W(14, 'real'), pose: 'mind-blown' },
    { t: W(15, 'code'), pose: 'think' },
    { t: W(15, 'yes'), pose: 'thumbs-up' },
    { t: W(16, 'races'), pose: 'point-left' },
    { t: W(16, 'beeps'), pose: 'double-thumbs' },
    { t: W(17, 'weird'), pose: 'stop' },
    { t: W(17, 'paid'), pose: 'shrug' },
    { t: W(18, 'hold'), pose: 'stopwatch' },
    { t: W(19, 'later'), pose: 'coffee' },
    { t: W(19, 'three'), pose: 'three' },
    { t: W(20, 'saw'), pose: 'nope' },
    { t: W(20, 'had'), pose: 'facepalm' },
    { t: W(21, 'promise'), pose: 'thumbs-up' },
    { t: W(22, 'Send'), pose: 'wave' },
    { t: W(22, 'swipes'), pose: 'phone' },
  ],
  audio: {
    voice: 'tap-to-pay/voice.mp3',
    bed: { file: 'shared/bed/harp-dsharp-minor.mp3', volume: 0.06 },
    sfx: cues(),
  },
};

// Few and quiet. Each one marks the visual event on its word.
function cues() {
  const S = 'shared/sfx';
  return [
    { t: W(1, 'tapped'), file: `${S}/whoosh-soft.wav`, volume: 0.16 },
    { t: W(1, 'pay'), file: `${S}/success-chime.wav`, volume: 0.2 },
    { t: W(3, 'no'), file: `${S}/thud.wav`, volume: 0.24 },
    { t: W(4, 'actually'), file: `${S}/whoosh-fast.wav`, volume: 0.18 },
    { t: W(5, 'double-clicked'), file: `${S}/click.wav`, volume: 0.3 },
    { t: W(5, 'double-clicked') + 0.18, file: `${S}/click.wav`, volume: 0.3 },
    { t: W(5, 'thirty') - 0.1, file: `${S}/counter-roll.wav`, volume: 0.2 },
    { t: W(6, 'secrets'), file: `${S}/thud.wav`, volume: 0.22 },
    { t: W(7, 'stand-in'), file: `${S}/shimmer.wav`, volume: 0.16 },
    { t: W(8, 'thirteen') - 0.1, file: `${S}/counter-roll.wav`, volume: 0.2 },
    { t: W(11, 'once'), file: `${S}/zap.wav`, volume: 0.14 },
    { t: W(12, 'nothing'), file: `${S}/error-buzz.wav`, volume: 0.1 },
    { t: W(13, 'reader'), file: `${S}/whoosh-soft.wav`, volume: 0.16 },
    { t: W(14, 'matched'), file: `${S}/shimmer.wav`, volume: 0.16 },
    { t: W(15, 'yes'), file: `${S}/success-chime.wav`, volume: 0.18 },
    { t: W(16, 'races'), file: `${S}/whoosh-fast.wav`, volume: 0.18 },
    { t: W(16, 'beeps'), file: `${S}/success-chime.wav`, volume: 0.2 },
    { t: W(18, 'hold'), file: `${S}/thud.wav`, volume: 0.24 },
    { t: W(19, 'three'), file: `${S}/tick.wav`, volume: 0.24 },
    { t: W(21, 'promise'), file: `${S}/pop.wav`, volume: 0.2 },
  ];
}
