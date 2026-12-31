import React from 'react';
import { pop } from '../../../lib';
import { Counter } from '../../../components/Stage';
import { C, SANS } from '../../../theme';
import { Shot } from '../parts';
import type { SceneProps } from '../parts';
import { T } from '../timing';

// Line 5. "When you double-clicked, your phone scanned your face with over thirty thousand invisible dots."
// The picture is the Blender shot `faceid` (blender/tap-to-pay/faceid.py): the side button clicks twice, the camera
// swings behind the phone, a cone of light leaves it and thousands of dots bloom across the face. This adds the count.

export const FaceId: React.FC<SceneProps> = ({ t, from }) => {
  const thirty = T.inLine(5, 'thirty');
  const thousand = T.inLine(5, 'thousand');
  const invisible = T.inLine(5, 'invisible');
  const numIn = pop(t, thirty);
  const labelIn = pop(t, invisible);

  return (
    <>
      <Shot file="faceid" from={from} />

      {numIn > 0 && (
        <div
          style={{
            position: 'absolute',
            left: 64,
            top: 1090,
            opacity: Math.min(1, numIn * 2),
            transform: `scale(${0.8 + 0.2 * numIn})`,
            transformOrigin: '0% 60%',
            textShadow: '0 4px 30px rgba(0,0,0,0.95), 0 0 12px rgba(0,0,0,0.8)',
            whiteSpace: 'nowrap',
          }}
        >
          {/* the count runs from "thirty" and lands on "thousand" */}
          <Counter
            t={t}
            start={thirty}
            from={0}
            to={30000}
            dur={thousand - thirty}
            size={108}
            color={C.amber}
            format={(n) => `${Math.round(n).toLocaleString('en-US')}+`}
          />
          <div
            style={{
              marginTop: -10,
              fontFamily: SANS,
              fontWeight: 700,
              fontSize: 34,
              letterSpacing: '0.16em',
              color: C.white,
              opacity: Math.min(1, labelIn * 2),
              transform: `translateY(${(1 - Math.min(1, labelIn)) * 14}px)`,
            }}
          >
            INVISIBLE DOTS
          </div>
        </div>
      )}
    </>
  );
};
