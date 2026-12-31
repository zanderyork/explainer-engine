import React from 'react';
import { Img, interpolate, staticFile } from 'remotion';
import { pop, ramp } from '../../../lib';
import { SANS } from '../../../theme';
import { P, Shot } from '../parts';
import type { SceneProps } from '../parts';
import { Tick } from '../parts/pin';
import { T } from '../timing';

// Lines 21-22. "So A.I. never read your question. Electrons flipped switches, and words came out.
//               Follow for the next one."
// The picture is the Blender shot `payoff` (blender/ask-ai/payoff.py): the phone with the question and the whole
// answer; on "Electrons" its screen turns clear and the chip is working under the words; on "words" it is solid
// again and the answer glows; on "Follow" the phone slides away and leaves the stage clear. The ending is drawn
// here as a real app screen: a profile card with the host's face, his name and a Follow button, pressed on "next".

const BLUE = P.blue;

export const Payoff: React.FC<SceneProps> = ({ t, from }) => {
  const follow = T.inLine(22, 'Follow') + 0.2; // the phone is on its way out
  const next = T.inLine(22, 'next');
  const inn = pop(t, follow);
  const press = ramp(t, next - 0.1, next) - ramp(t, next, next + 0.14); // the button dips, then springs back
  const done = t >= next;
  const flip = pop(t, next);
  const ring = ramp(t, next, next + 0.5);
  return (
    <>
      <Shot file="payoff" from={from} />
      {t >= follow && (
        <div
          style={{
            position: 'absolute',
            left: 190,
            top: 540,
            width: 700,
            height: 700,
            borderRadius: 56,
            background: '#FFFFFF',
            boxShadow: '0 40px 90px rgba(20,22,30,0.16), 0 6px 18px rgba(20,22,30,0.08)',
            opacity: Math.min(1, inn * 2),
            transform: `translateY(${(1 - inn) * 70}px) scale(${0.9 + 0.1 * inn})`,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
          }}
        >
          <div
            style={{
              marginTop: 70,
              width: 280,
              height: 280,
              borderRadius: 140,
              overflow: 'hidden',
              background: '#E7ECF3',
              boxShadow: '0 0 0 8px #FFFFFF, 0 0 0 11px rgba(20,22,30,0.08), 0 16px 36px rgba(20,22,30,0.14)',
              position: 'relative',
            }}
          >
            {/* the host's head: idle.png is 600 px square with the face centred near (300, 275) */}
            <Img src={staticFile('host/idle.png')} style={{ position: 'absolute', width: 620, height: 620, left: -170, top: -134 }} />
          </div>
          <div style={{ marginTop: 44, fontFamily: SANS, fontWeight: 700, fontSize: 68, color: P.ink, letterSpacing: '-0.01em' }}>
            Zander York
          </div>
          <div style={{ position: 'relative', marginTop: 54 }}>
            {done && (
              <div
                style={{
                  position: 'absolute',
                  inset: -6,
                  borderRadius: 70,
                  border: `4px solid ${BLUE}`,
                  opacity: (1 - ring) * 0.55,
                  transform: `scale(${1 + 0.22 * ring})`,
                }}
              />
            )}
            <div
              style={{
                width: 460,
                height: 116,
                borderRadius: 58,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontFamily: SANS,
                fontWeight: 700,
                fontSize: 48,
                background: done ? '#FFFFFF' : BLUE,
                color: done ? P.ink : '#FFFFFF',
                border: `3px solid ${done ? 'rgba(20,22,30,0.16)' : BLUE}`,
                boxSizing: 'border-box',
                boxShadow: done ? '0 6px 16px rgba(20,22,30,0.06)' : '0 14px 30px rgba(47,107,255,0.32)',
                transform: `scale(${(1 - 0.07 * press) * (done ? interpolate(flip, [0, 1], [0.94, 1]) : 1)})`,
              }}
            >
              {done ? (
                <>
                  Following
                  <Tick size={46} />
                </>
              ) : (
                'Follow'
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
};
