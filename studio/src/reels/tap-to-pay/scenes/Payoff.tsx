import React from 'react';
import { pop, ramp } from '../../../lib';
import { C } from '../../../theme';
import { Shot, Tag, marker } from '../parts';
import { DevShade } from '../parts/devShade';
import type { Markers, SceneProps } from '../parts';
import { T } from '../timing';
import markers from '../shots/payoff.markers.json';

// Lines 20-21. "So the cashier never saw your card number. The store never had it.
//               And that beep was just a promise."
// The picture is the Blender shot `payoff` (blender/tap-to-pay/payoff.py): the counter from the cashier's side,
// then a push into the reader's tick, which warms from green to amber on "promise".

const M = markers as unknown as Markers;

export const Payoff: React.FC<SceneProps> = ({ t, from }) => {
  const saw = T.inLine(20, 'saw');
  const had = T.inLine(20, 'had');
  const and = T.inLine(21, 'And');
  const promise = T.inLine(21, 'promise');

  const out = 1 - ramp(t, and - 0.05, and + 0.2); // both labels leave as the camera goes in
  const a = pop(t, saw);
  const b = pop(t, had);
  const p = pop(t, promise);
  const reader = marker(M, 'reader', t, from);

  return (
    <>
      <Shot file="payoff" from={from} />
      <DevShade />
      {/* once the camera is in on the screen, the reader's own symbol sits under the caption strip: sink it */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 0,
          width: 1080,
          height: 400,
          opacity: ramp(t, and + 0.35, and + 1.15),
          background: 'linear-gradient(180deg, rgba(11,11,14,0.9) 0px, rgba(11,11,14,0.86) 250px, rgba(11,11,14,0) 400px)',
        }}
      />

      {a > 0 && out > 0 ? (
        <Tag x={540} y={1166} center size={34} opacity={Math.min(1, a * 1.5) * out} scale={0.6 + 0.4 * a}>
          Cashier: never saw it
        </Tag>
      ) : null}
      {b > 0 && out > 0 ? (
        <Tag x={540} y={1248} center size={34} opacity={Math.min(1, b * 1.5) * out} scale={0.6 + 0.4 * b}>
          Store: never had it
        </Tag>
      ) : null}

      {p > 0 ? (
        <div
          style={{
            position: 'absolute',
            left: 540 - 235,
            top: reader.y + 520 - 36,
            width: 470,
            height: 72,
            borderRadius: 999,
            opacity: Math.min(1, p * 1.5),
            background: 'rgba(8,8,11,0.94)',
            boxShadow: '0 0 46px 34px rgba(8,8,11,0.9)',
            transform: `scale(${0.6 + 0.4 * p})`,
          }}
        />
      ) : null}
      {p > 0 ? (
        <Tag x={540} y={reader.y + 520} center color={C.amber} size={40} opacity={Math.min(1, p * 1.5)} scale={0.6 + 0.4 * p}>
          Just a promise
        </Tag>
      ) : null}
    </>
  );
};
