import React from 'react';
import { Composition } from 'remotion';
import { ReelView } from './components/ReelView';
import { reels } from './reels';
import { FPS, H, W } from './theme';

// One composition per reel. Render with: npm run render -- <reel id>
export const Root: React.FC = () => (
  <>
    {reels.map((r) => (
      <Composition
        key={r.id}
        id={r.id}
        component={ReelView}
        defaultProps={{ id: r.id }}
        durationInFrames={Math.round(r.timing.total * FPS)}
        fps={FPS}
        width={W}
        height={H}
      />
    ))}
  </>
);
