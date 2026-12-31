import React from 'react';
import { AbsoluteFill, Composition, useCurrentFrame } from 'remotion';
import { Character, POSES, type Pose } from './components/Host';
import { C, SANS } from './theme';

/** Every pose in a labelled grid, for review. Set `light` to check the figure on the white flip. */
export const HostSheet: React.FC<{ light?: boolean }> = ({ light }) => {
  const cols = 4;
  const cellW = 1080 / cols;
  const cellH = 1920 / Math.ceil(POSES.length / cols);
  const size = 250;
  return (
    <AbsoluteFill style={{ backgroundColor: light ? '#F6F6F4' : C.bg }}>
      {POSES.map((pose, i) => (
        <div
          key={pose}
          style={{
            position: 'absolute',
            left: (i % cols) * cellW,
            top: Math.floor(i / cols) * cellH,
            width: cellW,
            height: cellH,
            boxSizing: 'border-box',
            borderRight: `1px solid ${light ? 'rgba(0,0,0,0.08)' : C.faint}`,
            borderBottom: `1px solid ${light ? 'rgba(0,0,0,0.08)' : C.faint}`,
          }}
        >
          <div style={{ position: 'absolute', left: (cellW - size) / 2, top: 18, width: size, height: size }}>
            <Character pose={pose} t={1} />
          </div>
          <div
            style={{
              position: 'absolute',
              left: 0,
              right: 0,
              bottom: 12,
              textAlign: 'center',
              fontFamily: SANS,
              fontWeight: 600,
              fontSize: 22,
              color: light ? 'rgba(0,0,0,0.6)' : C.dim,
            }}
          >
            {pose}
          </div>
        </div>
      ))}
    </AbsoluteFill>
  );
};

/** One pose, 600 x 600, transparent. With no `pose` prop, frame n shows POSES[n], for exporting the pack. */
export const HostPose: React.FC<{ pose?: Pose }> = ({ pose }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Character pose={pose ?? POSES[Math.min(frame, POSES.length - 1)]} t={1} />
    </AbsoluteFill>
  );
};

/** As it appears in a reel: 330 px tall at the bottom of a 1080 wide frame, on black and on white. */
export const HostInContext: React.FC = () => {
  const row: Pose[] = ['idle', 'point-up', 'shrug'];
  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      <AbsoluteFill style={{ top: 960, height: 960, backgroundColor: '#F6F6F4' }} />
      {[0, 1].map((half) =>
        row.map((pose, i) => (
          <div key={`${half}-${pose}`} style={{ position: 'absolute', left: 30 + i * 345, top: half * 960 + 560, width: 330, height: 330 }}>
            <Character pose={pose} t={1} />
          </div>
        )),
      )}
    </AbsoluteFill>
  );
};

export const HostRoot: React.FC = () => (
  <>
    <Composition id="HostSheet" component={HostSheet} durationInFrames={1} fps={30} width={1080} height={1920} />
    <Composition id="HostSheetLight" component={HostSheet} durationInFrames={1} fps={30} width={1080} height={1920} defaultProps={{ light: true }} />
    <Composition id="HostInContext" component={HostInContext} durationInFrames={1} fps={30} width={1080} height={1920} />
    <Composition id="HostPose" component={HostPose} durationInFrames={POSES.length} fps={30} width={600} height={600} />
  </>
);
