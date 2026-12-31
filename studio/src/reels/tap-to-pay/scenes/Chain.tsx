import React from 'react';
import { C } from '../../../theme';
import { Shot } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/bankPin';
import { T } from '../timing';
import raw from '../shots/chain.markers.json';

// Lines 13-14. "The reader passes them to the store's bank, then the card network, then your bank.
//               Only there, deep inside the banking system, is the stand-in matched to your real card."
// The picture is the Blender shot `chain` (blender/tap-to-pay/chain.py): a pulse runs the miniature city from the
// cafe to your bank, then the camera goes through the bank's door into the vault where the two cards meet.

const M = raw as unknown as Markers;

export const Chain: React.FC<SceneProps> = ({ t, from }) => {
  const there = T.inLine(14, 'there');
  return (
    <>
      <Shot file="chain" from={from} />
      <Pin m={M} name="b2" t={t} from={from} at={T.inLine(13, "store's")} out={there - 0.1}>
        Store&apos;s bank
      </Pin>
      <Pin m={M} name="b3" t={t} from={from} at={T.inLine(13, 'network')} out={there - 0.1} dy={150}>
        Card network
      </Pin>
      <Pin m={M} name="b4" t={t} from={from} at={T.inLine(13, 'your')} out={there - 0.1} color={C.amber}>
        Your bank
      </Pin>
      <Pin m={M} name="token" t={t} from={from} at={T.inLine(14, 'stand-in') + 0.4} color={C.amber} dy={40}>
        Stand-in
      </Pin>
      <Pin m={M} name="real" t={t} from={from} at={T.inLine(14, 'real')} dy={40}>
        Real card
      </Pin>
    </>
  );
};
