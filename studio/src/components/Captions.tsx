import React from 'react';
import { interpolate } from 'remotion';
import { ramp } from '../lib';
import type { Word } from '../lib';
import { C, SANS, W, Z } from '../theme';

/**
 * Word-by-word caption. The phrase builds as it is spoken; the word being spoken is bold white,
 * earlier words are dim; key words get a design-tool selection box. `drop` moves the strip down by that many pixels.
 */
export const Captions: React.FC<{ t: number; phrases: Word[][]; light?: boolean; drop?: number }> = ({ t, phrases, light, drop = 0 }) => {
  let cur = phrases[0];
  for (const p of phrases) if (p[0].t <= t) cur = p;
  const shown = cur.filter((w) => w.t <= t);
  if (!shown.length) return null;
  const active = shown[shown.length - 1];
  const strong = light ? C.bg : C.white;
  const dim = light ? 'rgba(0,0,0,0.45)' : C.dim;

  return (
    <div
      style={{
        position: 'absolute',
        top: Z.captionTop + drop,
        left: 110,
        width: W - 220,
        height: Z.stageTop - Z.captionTop,
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        alignContent: 'center',
        columnGap: 16,
        rowGap: 6,
        fontFamily: SANS,
        fontSize: 58,
        lineHeight: 1.15,
      }}
    >
      {shown.map((w) => {
        const age = t - w.t;
        const isActive = w === active;
        const box = ramp(age, 0, 0.13);
        return (
          <span
            key={w.t}
            style={{
              position: 'relative',
              padding: w.key ? '2px 12px' : '2px 0',
              color: isActive || w.key ? strong : dim,
              fontWeight: isActive || w.key ? 700 : 400,
              opacity: ramp(age, 0, 0.08),
              filter: `blur(${interpolate(age, [0, 0.1], [6, 0], { extrapolateRight: 'clamp' })}px)`,
              transform: `translateY(${interpolate(age, [0, 0.12], [12, 0], { extrapolateRight: 'clamp' })}px)`,
            }}
          >
            {w.key ? (
              <span
                style={{
                  position: 'absolute',
                  inset: 0,
                  border: `2px solid ${C.blue}`,
                  background: 'rgba(76,141,255,0.16)',
                  borderRadius: 8,
                  opacity: box,
                  transform: `scale(${0.92 + 0.08 * box})`,
                }}
              >
                <Handle style={{ left: -6, top: -6 }} />
                <Handle style={{ right: -6, bottom: -6 }} />
              </span>
            ) : null}
            <span style={{ position: 'relative' }}>{w.w}</span>
          </span>
        );
      })}
    </div>
  );
};

const Handle: React.FC<{ style: React.CSSProperties }> = ({ style }) => (
  <span
    style={{
      position: 'absolute',
      width: 10,
      height: 10,
      borderRadius: 5,
      background: C.white,
      border: `2px solid ${C.blue}`,
      boxSizing: 'border-box',
      ...style,
    }}
  />
);
