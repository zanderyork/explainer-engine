import React from 'react';
import { pop, ramp } from '../../../lib';
import { Counter } from '../../../components/Stage';
import { C, SANS } from '../../../theme';
import { Shot, Tag, marker } from '../parts';
import { DevShade } from '../parts/devShade';
import type { Markers, SceneProps } from '../parts';
import { T } from '../timing';
import markers from '../shots/hook.markers.json';

// Lines 1-4. "You just tapped to pay. Your card number never left your phone.
//             And no money has moved. Not a cent. Here's what actually happened."
// The picture is the Blender shot `hook` (blender/tap-to-pay/hook.py): the tap, the approval, the rewind.

const M = markers as unknown as Markers;

export const Hook: React.FC<SceneProps> = ({ t, from }) => {
  const left = T.inLine(2, 'left');
  const and = T.inLine(3, 'And');
  const no = T.inLine(3, 'no');
  const cent = T.inLine(3, 'cent');
  const heres = T.inLine(4, "Here's");

  // "NEVER LEFT THE PHONE", riding on the dark lower half of the phone's screen
  const phone = marker(M, 'phone', t, from);
  const tagIn = pop(t, left);
  const tagOp = Math.min(1, tagIn * 1.5) * (1 - ramp(t, and - 0.05, and + 0.2));

  // "$0.00 MONEY MOVED" under the approved reader
  const zeroIn = pop(t, no);
  const zeroOp = Math.min(1, zeroIn * 1.5) * (1 - ramp(t, heres - 0.1, heres + 0.15));
  const k = t - cent;
  const bump = k > 0 && k < 0.45 ? Math.sin((k / 0.45) * Math.PI) * 0.09 : 0;

  return (
    <>
      <Shot file="hook" from={from} />
      <DevShade />

      {tagOp > 0 ? (
        <Tag x={phone.x} y={phone.y + 350} center color={C.amber} size={38} opacity={tagOp} scale={0.6 + 0.4 * tagIn}>
          Never left the phone
        </Tag>
      ) : null}

      {zeroOp > 0 ? (
        <div
          style={{
            position: 'absolute',
            left: 215,
            top: 1040,
            width: 650,
            height: 236,
            boxSizing: 'border-box',
            borderRadius: 34,
            background: 'linear-gradient(180deg, rgba(21,22,26,0.92), rgba(8,8,11,0.92))',
            border: '2px solid rgba(255,255,255,0.14)',
            boxShadow: `0 30px 80px rgba(0,0,0,0.6), 0 0 70px ${C.amber}26`,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            opacity: zeroOp,
            transform: `scale(${(0.86 + 0.14 * zeroIn) * (1 + bump)})`,
          }}
        >
          <div style={{ height: 128, lineHeight: '128px', display: 'flex', alignItems: 'center' }}>
            <Counter t={t} start={no} from={0} to={0} dur={0.01} size={124} color={C.amber} format={() => '$0.00'} />
          </div>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 38, lineHeight: '48px', letterSpacing: '0.16em', color: C.white, marginTop: 6 }}>
            MONEY MOVED
          </div>
        </div>
      ) : null}
    </>
  );
};
