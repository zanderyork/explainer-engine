import React from 'react';
import { Pin } from '../parts/pin';
import { Shot } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { T } from '../timing';
import raw from '../shots/tokens.markers.json';

const M = raw as unknown as Markers;

// Line 5. "First, it's chopped into pieces called tokens. And every piece becomes a number."
// The picture is the Blender shot `tokens` (blender/ask-ai/tokens.py): the question as one ceramic bar; five blades
// of orange light cut it into six tiles on "chopped"; they regroup into two rows of three and, on "number", tumble
// one after another to their ids. The only overlay is the label.

export const Tokens: React.FC<SceneProps> = ({ t, from }) => (
  <>
    <Shot file="tokens" from={from} />
    <Pin m={M} name="top" t={t} from={from} at={T.inLine(5, 'tokens')} dy={44} size={36}>
      Tokens
    </Pin>
  </>
);
