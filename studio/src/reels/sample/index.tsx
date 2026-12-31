import React from 'react';
import type { ReelDef } from '../types';
import { T } from './timing';
import { Terminal } from './scenes/Terminal';
import { Handoff } from './scenes/Handoff';

// The smallest complete reel: two scenes, four host cues, no sound. Copy this folder to start a new one.
export const sample: ReelDef = {
  id: 'sample',
  timing: T,
  scenes: [
    { from: 0, to: T.at('The'), render: (t) => <Terminal t={t} /> },
    { from: T.at('The'), to: T.total, render: (t, from) => <Handoff t={t} from={from} /> },
  ],
  hostCues: [
    { t: T.at('So'), pose: 'shrug' },
    { t: T.at('The'), pose: 'point-up' },
    { t: T.at('harness'), pose: 'thumbs-up' },
    { t: T.at('result'), pose: 'mind-blown' },
  ],
  audio: { voice: null, bed: null, sfx: [] },
};
