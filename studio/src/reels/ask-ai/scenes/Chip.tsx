import React from 'react';
import { Counter } from '../../../components/Stage';
import { pop } from '../../../lib';
import { localFrame, P, Shot, Tag } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';

// Lines 9-10. "So what actually does the math? This. One chip. Eighty billion transistors."
// The picture is the Blender shot `chip` (blender/ask-ai/chip.py): the camera slides along the sled of eight GPU
// modules and settles on one on "This"; on "One" its lid lifts off the bare die; on "Eighty" the camera dives into
// the die, whose surface resolves into blocks, finer blocks and then an endless field of transistors.
// Overlay: the count, racing to eighty billion from "Eighty", and its unit on "transistors". Both sit at the foot
// of the stage (the caption shade reaches down to y 580, so nothing is put near the top).

export const Chip: React.FC<SceneProps> = ({ t, from }) => {
  const eighty = T.inLine(10, 'Eighty');
  const trans = T.inLine(10, 'transistors');
  const k = pop(t, eighty);
  // The dive cuts through the die's surface around local frame 157: a short white flash covers the cut.
  const lf = localFrame(t, from);
  const flash = Math.max(0, 1 - Math.abs(lf - 157) / 9);
  return (
    <>
      <Shot file="chip" from={from} />
      {flash > 0 && <div style={{ position: 'absolute', left: 0, top: 400, width: 1080, height: 960, background: P.paper, opacity: Math.min(1, flash * 1.25) }} />}
      {t >= eighty && (
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 1100,
            width: 1080,
            display: 'flex',
            justifyContent: 'center',
            opacity: Math.min(1, k * 2),
            transform: `scale(${0.8 + 0.2 * k})`,
            transformOrigin: '540px 70px',
          }}
        >
          <div
            style={{
              padding: '6px 34px 10px',
              borderRadius: 30,
              background: 'rgba(255,255,255,0.95)',
              boxShadow: '0 14px 36px rgba(20,22,30,0.20), 0 2px 8px rgba(20,22,30,0.10)',
              whiteSpace: 'nowrap',
            }}
          >
            {/* 14 characters of 96 px mono are about 806 px: inside x 60..1020 with the card's padding */}
            <Counter t={t} start={eighty} from={0} to={80_000_000_000} dur={trans - eighty} size={96} color={P.ink} />
          </div>
        </div>
      )}
      {t >= trans && (
        <Tag x={540} y={1058} center size={40} color={P.orange} opacity={Math.min(1, pop(t, trans) * 2)} scale={0.6 + 0.4 * pop(t, trans)}>
          Transistors
        </Tag>
      )}
    </>
  );
};
