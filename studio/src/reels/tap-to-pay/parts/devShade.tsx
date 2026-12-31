import React from 'react';

/** Keeps the caption strip and the host's area calm over a Blender shot: the picture sinks into the background colour there. */
export const DevShade: React.FC<{ top?: number; bottom?: number }> = ({ top = 1, bottom = 1 }) => (
  <>
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: 0,
        width: 1080,
        height: 430,
        opacity: top,
        background:
          'linear-gradient(180deg, rgba(11,11,14,0.9) 0px, rgba(11,11,14,0.74) 170px, rgba(11,11,14,0.5) 310px, rgba(11,11,14,0) 430px)',
      }}
    />
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: 1300,
        width: 1080,
        height: 620,
        opacity: bottom,
        background: 'linear-gradient(180deg, rgba(11,11,14,0) 0px, rgba(11,11,14,0.45) 300px, rgba(11,11,14,0.7) 620px)',
      }}
    />
  </>
);
