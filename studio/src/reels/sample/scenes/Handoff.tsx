import React from 'react';
import { interpolate } from 'remotion';
import { pop, ramp } from '../../../lib';
import { T } from '../timing';
const { at, total } = T;
import { Callout, Camera, Footnote } from '../../../components/Stage';
import { C, MONO, SANS } from '../../../theme';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

/**
 * Mechanism scene. Pattern 2 (system pulled apart) with a message drawn as a card that travels.
 * "The model only writes a request. Your harness runs it, and pastes the result back."
 */
export const Handoff: React.FC<{ t: number; from: number }> = ({ t, from }) => {
  const writes = at('writes');
  const runs = at('runs');
  const result = at('result');
  const back = at('back');

  const modelOn = ramp(t, at('model'), at('model') + 0.2) * (1 - ramp(t, runs - 0.1, runs + 0.1));
  const harnessOn = ramp(t, at('harness'), at('harness') + 0.2);

  const reqY = interpolate(t, [writes - 0.1, writes + 0.35, runs - 0.1, runs + 0.3], [560, 660, 660, 850], clamp);
  const reqOpacity = interpolate(t, [writes - 0.1, writes + 0.1, runs + 0.1, runs + 0.4], [0, 1, 1, 0], clamp);
  const resY = interpolate(t, [result - 0.15, back + 0.35], [850, 640], clamp);
  const resOpacity = ramp(t, result - 0.15, result + 0.05);

  const cmd = '$ npm test';
  const typed = cmd.slice(0, Math.floor(ramp(t, runs, runs + 0.3) * cmd.length));

  return (
    <Camera t={t} from={from} to={total} s0={1} s1={1.05}>
      {/* rail the messages travel on */}
      <div style={{ position: 'absolute', left: 539, top: 580, width: 0, height: 460, borderLeft: `2px dashed ${C.faint}` }} />

      <Box top={390} height={190} title="MODEL" sub="text in → text out" glow={modelOn} enter={pop(t, from)} />
      <Box top={1040} height={230} title="HARNESS" sub="runs on your machine" glow={harnessOn} enter={pop(t, from + 0.1)}>
        <div style={{ fontFamily: MONO, fontSize: 28, marginTop: 14, color: C.white }}>
          {typed}
          <span style={{ color: C.green, opacity: ramp(t, runs + 0.5, runs + 0.6) }}>{'   ✓ 41 passed'}</span>
        </div>
      </Box>

      <Card y={reqY} opacity={reqOpacity} color={C.amber}>
        {'{\n  "type": "tool_use",\n  "name": "Bash",\n  "input": { "command": "npm test" }\n}'}
      </Card>
      <Card y={resY} opacity={resOpacity} color={C.blue}>
        {'{\n  "type": "tool_result",\n  "content": "41 passed, 0 failed"\n}'}
      </Card>

      <Callout t={t} start={writes} x={230} y={440} dx={-30} dy={-60} label="text only" />
      <Callout t={t} start={runs} x={230} y={1090} dx={-30} dy={-60} label="runs it" color={C.amber} />
      <Footnote>Simplified. Block names as in the Anthropic Messages API.</Footnote>
    </Camera>
  );
};

const Box: React.FC<{ top: number; height: number; title: string; sub: string; glow: number; enter: number; children?: React.ReactNode }> = ({
  top,
  height,
  title,
  sub,
  glow,
  enter,
  children,
}) => (
  <div
    style={{
      position: 'absolute',
      left: 230,
      top,
      width: 620,
      height,
      boxSizing: 'border-box',
      padding: '26px 34px',
      borderRadius: 24,
      background: C.panel,
      border: `2px solid ${glow > 0.01 ? C.amber : C.faint}`,
      boxShadow: `0 0 ${60 * glow}px rgba(245,180,55,${0.35 * glow}), 0 30px 80px rgba(0,0,0,0.5)`,
      opacity: enter,
      transform: `scale(${0.92 + 0.08 * enter})`,
    }}
  >
    <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 40, letterSpacing: '0.08em', color: C.white }}>{title}</div>
    <div style={{ fontFamily: MONO, fontSize: 24, color: C.dim, marginTop: 6 }}>{sub}</div>
    {children}
  </div>
);

const Card: React.FC<{ y: number; opacity: number; color: string; children: string }> = ({ y, opacity, color, children }) => (
  <pre
    style={{
      position: 'absolute',
      left: 270,
      top: y,
      width: 540,
      margin: 0,
      boxSizing: 'border-box',
      padding: '18px 24px',
      borderRadius: 16,
      background: '#0F1014',
      border: `2px solid ${color}`,
      boxShadow: `0 0 40px ${color}33`,
      fontFamily: MONO,
      fontSize: 22,
      lineHeight: 1.45,
      color: C.white,
      opacity,
    }}
  >
    {children}
  </pre>
);
