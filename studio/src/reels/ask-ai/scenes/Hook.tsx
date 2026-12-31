import React from 'react';
import { Shot } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/pin';
import { T } from '../timing';
import markers from '../shots/hook.markers.json';

const M = markers as unknown as Markers;

// Lines 1-3. "A.I. has never read a single word you typed. Deep down, there are no words. Just electrons, flowing
//             through switches smaller than a virus. Let's follow one question all the way down."
// The picture is the Blender shot `hook` (blender/ask-ai/hook.py): a macro of the phone with the question still
// being typed; on "word" the camera goes through the glass and falls, with the question's letters, past the logic
// board, onto the chip and down to its rows of fins; on "words" the letters break up; on "electrons" every gate
// opens and the electrons stream along the fins; on "switches" the gates open and close and the streams stop and
// start with them; on "virus" the camera lifts to a virus particle resting on the switches; on "Let's" a hard cut
// back to the whole phone, the question lights orange on "question", and the camera starts in on "down".
// No host in this scene. The only overlays are the two labels on "virus".

export const Hook: React.FC<SceneProps> = ({ t, from }) => {
  const virus = T.inLine(2, 'virus');
  const out = T.inLine(3, "Let's") - 0.24; // gone before the cut to the phone
  return (
    <>
      <Shot file="hook" from={from} />
      <Pin m={M} name="virus" t={t} from={from} at={virus} out={out} dy={36} size={36}>
        Virus
      </Pin>
      <Pin m={M} name="switch" t={t} from={from} at={virus + 0.2} out={out} dy={40} size={32}>
        Switch
      </Pin>
    </>
  );
};
