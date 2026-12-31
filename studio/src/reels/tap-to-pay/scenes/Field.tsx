import React from 'react';
import { pop, ramp } from '../../../lib';
import { Counter } from '../../../components/Stage';
import { C, MONO, SANS } from '../../../theme';
import { Shot, Tag, marker } from '../parts';
import type { Markers, SceneProps } from '../parts';
import { T } from '../timing';
import markers from '../shots/field.markers.json';

// Lines 8-9. "Then the reader makes a magnetic field, flipping thirteen million times a second.
//             A coil in your phone feels it. That's why you have to be inches away."
// The picture is the Blender shot `field` (blender/tap-to-pay/field.py); this adds the number and the labels.

const M = markers as unknown as Markers;

export const Field: React.FC<SceneProps> = ({ t, from }) => {
  const thirteen = T.inLine(8, 'thirteen');
  const coil = T.inLine(9, 'coil');
  const thats = T.inLine(9, "That's");
  const inches = T.inLine(9, 'inches');

  // the counter leaves as the phone's coil takes over
  const counterIn = pop(t, thirteen);
  const counterOut = 1 - ramp(t, coil - 0.25, coil);

  const phone = marker(M, 'phone_coil', t, from);
  const tagIn = pop(t, coil);
  const tagOut = 1 - ramp(t, thats + 0.2, thats + 0.5);

  // the gap bracket: bottom on the reader, top on the phone, and a mark at one and a half inches
  const bot = marker(M, 'brk_bottom', t, from);
  const top = marker(M, 'brk_top', t, from);
  const lim = marker(M, 'brk_limit', t, from);
  const brIn = pop(t, inches);
  const tooFar = top.y < lim.y;
  const col = tooFar ? C.red : C.white;
  const x = bot.x;
  const yTop = Math.max(top.y, 250);

  return (
    <>
      <Shot file="field" from={from} />

      {counterIn > 0 && counterOut > 0 && (
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 338,
            width: 1080,
            textAlign: 'center',
            opacity: Math.min(1, counterIn) * counterOut,
            transform: `scale(${0.85 + 0.15 * counterIn})`,
            transformOrigin: '540px 70px',
            textShadow: '0 4px 30px rgba(0,0,0,0.9)',
          }}
        >
          <Counter t={t} start={thirteen} from={0} to={13_560_000} dur={1.05} size={104} color={C.amber} />
          <div style={{ marginTop: -6, fontFamily: SANS, fontWeight: 700, fontSize: 32, letterSpacing: '0.16em', color: C.white }}>FLIPS PER SECOND</div>
        </div>
      )}

      {tagIn > 0 && tagOut > 0 && (
        <Tag x={phone.x} y={phone.y - 168} center color={C.amber} size={32} opacity={Math.min(1, tagIn) * tagOut} scale={0.7 + 0.3 * tagIn}>
          Phone coil
        </Tag>
      )}

      {brIn > 0 && (
        <div style={{ position: 'absolute', left: 0, top: 0, opacity: Math.min(1, brIn) }}>
          <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
            <g stroke={col} strokeWidth={5} strokeLinecap="round" fill="none" style={{ filter: 'drop-shadow(0 0 10px rgba(0,0,0,0.9))' }}>
              <line x1={x} y1={bot.y} x2={x} y2={Math.max(lim.y, 250)} strokeWidth={2} opacity={0.45} />
              <line x1={x} y1={bot.y} x2={x} y2={yTop} />
              <line x1={x - 20} y1={bot.y} x2={x + 20} y2={bot.y} />
              <line x1={x - 20} y1={yTop} x2={x + 20} y2={yTop} />
              <line x1={x - 34} y1={lim.y} x2={x + 34} y2={lim.y} strokeDasharray="2 12" />
            </g>
          </svg>
          <div
            style={{
              position: 'absolute',
              left: x - 54,
              top: lim.y,
              transform: `translate(-100%, -50%) scale(${0.8 + 0.2 * brIn})`,
              transformOrigin: '100% 50%',
              padding: '4px 18px',
              borderRadius: 14,
              background: 'rgba(8,8,11,0.82)',
              border: `2px solid ${col}`,
              boxShadow: `0 0 24px ${col}55`,
              fontFamily: MONO,
              fontWeight: 700,
              fontSize: 44,
              color: col,
              whiteSpace: 'nowrap',
            }}
          >
            1.5 IN
          </div>
        </div>
      )}
    </>
  );
};
