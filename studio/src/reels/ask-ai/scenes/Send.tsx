import React from 'react';
import { Shot } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/pin';
import { T } from '../timing';
import raw from '../shots/send.markers.json';

// Line 4. "You hit send. Your question lands in a data center, on a rack of GPUs."
// The picture is the Blender shot `send` (blender/ask-ai/send.py): the phone, the send button pressed on "send",
// the question leaving as a pulse of orange light; cut on "lands" to a white data hall, the pulse racing along a
// cable tray and dropping into one rack; on "rack" the camera pushes in and on "GPUs" a sled slides out with eight
// GPU modules, their lights coming on in a ripple. Two labels, each on its word.

const M = raw as unknown as Markers;

export const Send: React.FC<SceneProps> = ({ t, from }) => {
  const data = T.inLine(4, 'data');
  const rack = T.inLine(4, 'rack');
  const gpus = T.inLine(4, 'GPUs');
  return (
    <>
      <Shot file="send" from={from} />
      <Pin m={M} name="hall" t={t} from={from} at={data} out={rack - 0.5} size={38} dy={0}>
        Data center
      </Pin>
      <Pin m={M} name="gpu" t={t} from={from} at={gpus + 0.2} size={38} dy={96}>
        GPU
      </Pin>
    </>
  );
};
