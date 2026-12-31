import React from 'react';
import { pop, ramp } from '../../../lib';
import { C } from '../../../theme';
import { Shot, Tag, marker } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { T } from '../timing';
import raw from '../shots/vault.markers.json';

// Lines 6-7. "That unlocked a tiny vault inside your phone. A chip built to keep secrets.
//             Inside is not your card number. It's a stand-in, made for this phone only."
// The picture is the Blender shot `vault` (blender/tap-to-pay/vault.py): the phone comes apart, one chip lights and
// opens like a vault, the real card's ghost is struck out, and the glass stand-in rises and is tied to the phone.
// This adds the three labels. Each hangs just outside its part: under the chip, over the card, under the phone.

const M = raw as unknown as Markers;
const TOP = 362; // highest and lowest a label's centre may sit and stay inside the stage
const BOTTOM = 1262;

export const Vault: React.FC<SceneProps> = ({ t, from }) => {
  const chipAt = T.inLine(6, 'chip');
  const chipOut = T.inLine(7, 'Inside') - 0.3;
  const cardAt = T.inLine(7, 'stand-in') + 0.2; // the card has cleared the vault by then
  const onlyAt = T.inLine(7, 'only');

  const at = (name: string) => marker(M, name, t, from);
  const show = (start: number) => Math.min(1, pop(t, start) * 2);
  const grow = (start: number) => 0.6 + 0.4 * pop(t, start);

  const chipO = t >= chipAt ? show(chipAt) * (1 - ramp(t, chipOut, chipOut + 0.2)) : 0;
  const cardO = t >= cardAt ? show(cardAt) : 0;
  const onlyO = t >= onlyAt ? show(onlyAt) : 0;

  return (
    <>
      <Shot file="vault" from={from} />
      {chipO > 0.001 && (
        <Tag
          x={at('chip').x}
          y={Math.min(BOTTOM, at('chip_low').y + 56)}
          center
          color={C.amber}
          size={34}
          opacity={chipO}
          scale={grow(chipAt)}
        >
          Secure element
        </Tag>
      )}
      {cardO > 0.001 && (
        <Tag
          x={at('card').x}
          y={Math.max(TOP, at('card_top').y - 46)}
          center
          color={C.amber}
          size={32}
          opacity={cardO}
          scale={grow(cardAt)}
        >
          Stand-in number
        </Tag>
      )}
      {onlyO > 0.001 && (
        <Tag
          x={at('phone').x - 276}
          y={Math.min(BOTTOM, at('phone').y + 216)}
          center
          color={C.white}
          size={32}
          opacity={onlyO}
          scale={grow(onlyAt)}
        >
          This phone only
        </Tag>
      )}
    </>
  );
};
