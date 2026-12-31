import React from 'react';
import { Counter } from '../../../components/Stage';
import { pop, ramp } from '../../../lib';
import { P, Tag } from '../parts';

/**
 * A big counting number with its label above it, centred on the frame: the one way builder "num" shows a number.
 * It pops in at `at`, counts for `dur` seconds, and fades from `out`. `size` is the digit height in px; pick it so
 * the final number fits the stage width (x 60..1020). `y` is the top of the block: overlays stay below y 460, under
 * the captions (y 280..440). Without a label the number itself starts at `y`.
 */
export const BigNumber: React.FC<{
  t: number;
  at: number;
  dur: number;
  to: number;
  label?: string;
  out?: number;
  y?: number;
  size?: number;
  color?: string;
}> = ({ t, at, dur, to, label, out = Infinity, y = 462, size = 150, color = P.ink }) => {
  if (t < at) return null;
  const leave = Number.isFinite(out) ? 1 - ramp(t, out, out + 0.2) : 1;
  const opacity = Math.min(1, pop(t, at) * 2) * leave;
  if (opacity <= 0.001) return null;
  return (
    <>
      {label && (
        <Tag x={540} y={y + 24} center size={34} opacity={opacity} scale={0.6 + 0.4 * pop(t, at)}>
          {label}
        </Tag>
      )}
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: label ? y + 54 : y,
          width: 1080,
          textAlign: 'center',
          lineHeight: 1.15,
          opacity,
          transform: `scale(${0.82 + 0.18 * pop(t, at)})`,
          transformOrigin: `540px ${size * 0.6}px`,
          // a soft paper halo, so the digits stay clean over whatever the shot has behind them
          filter: 'drop-shadow(0 0 14px rgba(244,243,240,0.95)) drop-shadow(0 0 30px rgba(244,243,240,0.8))',
        }}
      >
        <Counter t={t} start={at} from={0} to={to} dur={dur} size={size} color={color} />
      </div>
    </>
  );
};
