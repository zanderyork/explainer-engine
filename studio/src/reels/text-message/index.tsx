import React from 'react';
import type { ReelDef, Scene } from '../types';
import type { SceneProps } from './parts';
import { T } from './timing';
import { Hook } from './scenes/Hook';
import { GlobeIntro } from './scenes/GlobeIntro';
import { Lock } from './scenes/Lock';
import { Room } from './scenes/Room';
import { WallBox } from './scenes/WallBox';
import { Laser } from './scenes/Laser';
import { Fibre } from './scenes/Fibre';
import { Server } from './scenes/Server';
import { Dive } from './scenes/Dive';
import { Cable } from './scenes/Cable';
import { SeaFloor } from './scenes/SeaFloor';
import { Arrive } from './scenes/Arrive';
import { Payoff } from './scenes/Payoff';
import { Delivered } from './scenes/Delivered';

const L = T.line;
const W = T.inLine;

const scene = (C: React.FC<SceneProps>, from: number, to: number, light?: boolean): Scene => ({
  from,
  to,
  light,
  render: (t, a, b) => <C t={t} from={a} to={b} />,
});

// "You just sent a text." A blue-bubble message over Wi-Fi, New York to London. See script.txt, beats.md, research.md.
export const textMessage: ReelDef = {
  id: 'text-message',
  timing: T,
  scenes: [
    scene(Hook, 0, L(4)), // lines 1-3
    scene(GlobeIntro, L(4), L(5)), // line 4
    scene(Lock, L(5), L(6)), // line 5
    scene(Room, L(6), L(8)), // lines 6-7
    scene(WallBox, L(8), L(10)), // lines 8-9
    scene(Laser, L(10), L(12)), // lines 10-11
    scene(Fibre, L(12), L(14)), // lines 12-13
    scene(Server, L(14), L(15), true), // line 14, the white section
    scene(Dive, L(15), W(15, 'in')), // line 15, first half
    scene(Cable, W(15, 'in'), L(16)), // line 15, second half
    scene(SeaFloor, L(16), L(19)), // lines 16-18
    scene(Arrive, L(19), L(21)), // lines 19-20
    scene(Payoff, L(21), L(23)), // lines 21-22
    scene(Delivered, L(23), T.total), // lines 23-24
  ],
  // No host in the hook. He enters on line 3 and changes pose on a word every 2 to 4 seconds.
  hostCues: [
    { t: W(3, 'whole'), pose: 'wave' },
    { t: L(4), pose: 'point-up' },
    { t: W(4, 'send'), pose: 'phone' },
    { t: W(5, 'locks'), pose: 'flex' },
    { t: W(5, 'open'), pose: 'thumbs-up' },
    { t: W(6, 'address'), pose: 'point-up' },
    { t: W(6, 'throws'), pose: 'wave' },
    { t: W(7, 'Wi-Fi'), pose: 'think' },
    { t: W(7, 'five'), pose: 'mind-blown' },
    { t: W(8, 'router'), pose: 'point-up-left' },
    { t: W(8, 'wall'), pose: 'point-right' },
    { t: W(9, 'light'), pose: 'double-thumbs' },
    { t: W(10, 'laser'), pose: 'magnifier' },
    { t: W(10, 'billion'), pose: 'scared' },
    { t: W(11, 'one'), pose: 'two' },
    { t: W(12, 'glass'), pose: 'magnifier' },
    { t: W(12, 'eight'), pose: 'mind-blown' },
    { t: W(13, 'escape'), pose: 'nope' },
    { t: W(13, 'bounces'), pose: 'point-up' },
    { t: W(14, 'server'), pose: 'laptop' },
    { t: W(14, 'not'), pose: 'stop' },
    { t: W(15, 'dives'), pose: 'point-up' },
    { t: W(15, 'hose'), pose: 'shrug' },
    { t: W(16, 'million'), pose: 'mind-blown' },
    { t: W(17, 'Satellites'), pose: 'think' },
    { t: W(17, 'one'), pose: 'nope' },
    { t: W(18, 'booster'), pose: 'flex' },
    { t: W(19, 'Thirty'), pose: 'stopwatch' },
    { t: W(20, 'radio'), pose: 'point-up' },
    { t: W(20, 'buzzes'), pose: 'phone' },
    { t: W(21, 'dies'), pose: 'facepalm' },
    { t: W(21, 'fades'), pose: 'shrug' },
    { t: W(22, 'Glass'), pose: 'thumbs-up' },
    { t: W(22, 'ocean'), pose: 'double-thumbs' },
    { t: W(23, 'Delivered'), pose: 'point-up' },
    { t: W(23, 'light'), pose: 'mind-blown' },
    { t: W(24, 'Send'), pose: 'wave' },
    { t: W(24, 'same'), pose: 'phone' },
  ],
  audio: {
    voice: 'text-message/voice.mp3',
    bed: { file: 'shared/bed/harp-dsharp-minor.mp3', volume: 0.06 },
    sfx: cues(),
  },
};

// Few and quiet. Each one marks the visual event on its word.
function cues() {
  const S = 'shared/sfx';
  return [
    { t: W(1, 'sent'), file: `${S}/send.wav`, volume: 0.22 },
    { t: W(2, 'radio'), file: `${S}/whoosh-soft.wav`, volume: 0.16 },
    { t: W(2, 'light'), file: `${S}/shimmer.wav`, volume: 0.14 },
    { t: W(2, 'ocean') - 0.1, file: `${S}/whoosh-fast.wav`, volume: 0.15 },
    { t: W(5, 'locks') + 0.2, file: `${S}/click.wav`, volume: 0.28 },
    { t: W(6, 'address'), file: `${S}/thud.wav`, volume: 0.26 },
    { t: W(7, 'five') - 0.1, file: `${S}/counter-roll.wav`, volume: 0.2 },
    { t: W(9, 'light'), file: `${S}/shimmer.wav`, volume: 0.18 },
    { t: W(12, 'eight'), file: `${S}/pop.wav`, volume: 0.2 },
    { t: W(14, 'not'), file: `${S}/error-buzz.wav`, volume: 0.1 },
    { t: W(15, 'dives'), file: `${S}/whoosh-soft.wav`, volume: 0.18 },
    { t: W(16, 'million') - 0.1, file: `${S}/counter-roll.wav`, volume: 0.2 },
    { t: W(18, 'bright'), file: `${S}/shimmer.wav`, volume: 0.16 },
    { t: W(19, 'Thirty') + 0.35, file: `${S}/tick.wav`, volume: 0.26 },
    { t: W(20, 'unlocks'), file: `${S}/success-chime.wav`, volume: 0.16 },
    { t: W(23, 'Delivered'), file: `${S}/pop.wav`, volume: 0.2 },
    { t: W(24, 'same'), file: `${S}/send.wav`, volume: 0.22 },
  ];
}
