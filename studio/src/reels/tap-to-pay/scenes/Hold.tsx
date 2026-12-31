import React from 'react';
import { pop, ramp } from '../../../lib';
import { Counter } from '../../../components/Stage';
import { C, FPS, MONO, SANS } from '../../../theme';
import { Shot, marker, startFrame } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { Pin } from '../parts/bankPin';
import { T } from '../timing';
import raw from '../shots/hold.markers.json';

// Lines 17-19. "But here's the weird part. The store hasn't been paid. / Your bank just put a hold on the money. /
//               The real money moves later. It can take up to three days."
// The picture is the Blender shot `hold` (blender/tap-to-pay/hold.py): the cafe's empty cash drawer, the money
// under a glass dome in the vault, then three days passing over the miniature city before the money moves.

const M = raw as unknown as Markers;

export const Hold: React.FC<SceneProps> = ({ t, from }) => {
  const paid = T.inLine(17, 'paid');
  const vault = T.line(18);
  const hold = T.inLine(18, 'hold');
  const later = T.inLine(19, 'later');
  const three = T.inLine(19, 'three');
  // The shot's day length: DAY 2 lands half-way between "later" and "three" (hold.py, DAYLEN).
  const f0 = startFrame(from);
  const fLater = Math.round(later * FPS) - f0;
  const fThree = Math.round(three * FPS) - f0;
  const dayStart = [later, (f0 + (fLater + fThree) / 2) / FPS, three];
  const day = t >= dayStart[2] ? 2 : t >= dayStart[1] ? 1 : 0;

  const tray = marker(M, 'drawer', t, from);
  const paidOn = t >= paid && t < vault;
  return (
    <>
      <Shot file="hold" from={from} />

      {paidOn ? (
        <div
          style={{
            position: 'absolute',
            left: tray.x - 400,
            top: tray.y + 340,
            width: 800,
            textAlign: 'center',
            opacity: Math.min(1, pop(t, paid) * 2),
            transform: `scale(${0.7 + 0.3 * pop(t, paid)})`,
            transformOrigin: '50% 40%',
          }}
        >
          <div style={{ textShadow: '0 6px 40px rgba(0,0,0,0.9)', lineHeight: 1 }}>
            <Counter t={t} start={paid - 1} from={0} to={0} dur={0.01} size={124} format={() => '$0.00'} />
          </div>
          <div
            style={{
              marginTop: 14,
              fontFamily: SANS,
              fontWeight: 700,
              fontSize: 34,
              letterSpacing: '0.12em',
              color: C.white,
              opacity: 0.8 * ramp(t, paid + 0.12, paid + 0.3),
            }}
          >
            PAID TO THE STORE
          </div>
        </div>
      ) : null}

      <Pin m={M} name="money" t={t} from={from} at={hold} out={later - 0.15} color={C.amber} size={38} dy={30}>
        On hold
      </Pin>

      {t >= later ? (
        <div
          style={{
            position: 'absolute',
            left: 76,
            top: 352,
            fontFamily: MONO,
            fontWeight: 700,
            fontSize: 96,
            lineHeight: 1,
            color: day === 2 ? C.amber : C.white,
            textShadow: '0 6px 36px rgba(0,0,0,0.95)',
            opacity: Math.min(1, pop(t, later) * 2),
            transform: `scale(${0.82 + 0.18 * pop(t, dayStart[day])})`,
            transformOrigin: '0% 50%',
          }}
        >
          DAY {day + 1}
        </div>
      ) : null}
    </>
  );
};
