import React from 'react';
import { Counter } from '../../../components/Stage';
import { pop, ramp } from '../../../lib';
import { MONO } from '../../../theme';
import { P, Shot, Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';

// Line 16. "That's all this chip does. Trillions of times a second. And it burns seven hundred watts doing it."
// The picture is the Blender shot `heat` (blender/ask-ai/heat.py): close on the die firing in fast waves, a pull
// back to the whole module on "Trillions", the cold plate with its two coolant hoses coming down on "burns", heat
// rising off it. Overlays: an odometer spinning too fast to read (it shows speed, never a figure) with PER SECOND,
// then the power climbing to 700 W. The overlays sit at the foot of the stage, under the module.

const card: React.CSSProperties = {
  borderRadius: 30,
  background: 'rgba(255,255,255,0.95)',
  boxShadow: '0 14px 36px rgba(20,22,30,0.18), 0 2px 8px rgba(20,22,30,0.10)',
};

const WHEELS = 16;
const CELL_W = 48;
const CELL_H = 104;
const DIGITS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 1];
// What one frame's exposure looks like: the wheel drawn at several moments inside the frame, on top of each other.
const SUB = [0, 0.5];

/** Sixteen digit wheels, every one turning more than a digit per frame, smeared along their travel: speed, no value. */
const Odometer: React.FC<{ t: number; start: number }> = ({ t, start }) => (
  <div style={{ display: 'flex', gap: 4, padding: '10px 22px' }}>
    <svg width={0} height={0} style={{ position: 'absolute' }}>
      <filter id="odo-smear" x="-10%" y="-40%" width="120%" height="180%">
        <feGaussianBlur stdDeviation="0 5" />
      </filter>
    </svg>
    {Array.from({ length: WHEELS }, (_, i) => {
      const speed = 33 + 5 * i + ((i * 7) % 5) * 2; // digits per second: always more than one a frame, so no value can be read
      return (
        <div key={i} style={{ width: CELL_W, height: CELL_H, overflow: 'hidden', position: 'relative', borderRadius: 8, background: 'rgba(11,11,14,0.045)' }}>
          {SUB.map((s) => {
            const pos = ((t - start + s / 30) * speed + i * 3.7) % 10;
            return (
              <div
                key={s}
                style={{
                  position: 'absolute',
                  left: 0,
                  top: 0,
                  width: CELL_W,
                  transform: `translateY(${-pos * CELL_H}px)`,
                  opacity: 0.55,
                  filter: 'url(#odo-smear)',
                  fontFamily: MONO,
                  fontWeight: 700,
                  fontSize: 84,
                  lineHeight: `${CELL_H}px`,
                  textAlign: 'center',
                  color: P.ink,
                }}
              >
                {DIGITS.map((d, k) => (
                  <div key={k} style={{ height: CELL_H }}>
                    {d}
                  </div>
                ))}
              </div>
            );
          })}
        </div>
      );
    })}
  </div>
);

export const Heat: React.FC<SceneProps> = ({ t, from }) => {
  const trillions = T.inLine(16, 'Trillions');
  const second = T.inLine(16, 'second');
  const and = T.inLine(16, 'And');
  const seven = T.inLine(16, 'seven');
  const watts = T.inLine(16, 'watts');
  const odoIn = pop(t, trillions);
  const odoOut = 1 - ramp(t, and - 0.1, and + 0.15);
  const pwr = pop(t, seven);
  return (
    <>
      <Shot file="heat" from={from} />
      {t >= trillions && odoOut > 0 && (
        <>
          <div style={{ position: 'absolute', left: 0, top: 1100, width: 1080, display: 'flex', justifyContent: 'center', opacity: Math.min(1, odoIn * 2) * odoOut }}>
            <div style={{ ...card, transform: `scale(${0.85 + 0.15 * odoIn})` }}>
              <Odometer t={t} start={from} />
            </div>
          </div>
          {t >= second - 0.5 && (
            <Tag x={540} y={1058} center size={38} opacity={Math.min(1, pop(t, second - 0.5) * 2) * odoOut} scale={0.6 + 0.4 * pop(t, second - 0.5)}>
              Per second
            </Tag>
          )}
        </>
      )}
      {t >= seven && (
        <>
          <div style={{ position: 'absolute', left: 0, top: 1078, width: 1080, display: 'flex', justifyContent: 'center', opacity: Math.min(1, pwr * 2) }}>
            <div style={{ ...card, padding: '30px 52px 2px', transform: `scale(${0.85 + 0.15 * pwr})`, transformOrigin: '50% 0%', whiteSpace: 'nowrap' }}>
              <Counter t={t} start={seven} from={0} to={700} dur={watts - seven} size={128} color={P.orange} format={(n) => `${Math.round(n)} W`} />
            </div>
          </div>
          <Tag x={540} y={1078} center size={36} color={P.orange} solid opacity={Math.min(1, pwr * 2)} scale={0.6 + 0.4 * pwr}>
            Power
          </Tag>
        </>
      )}
    </>
  );
};
