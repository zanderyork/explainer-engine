import React from 'react';
import { pop, ramp, typed } from '../../../lib';
import { Callout, Camera, Counter, Footnote, Window } from '../../../components/Stage';
import { Chip, Note, Panel, Stamp, fly } from '../../../components/Kit';
import { C, MONO, SANS } from '../../../theme';
import { T } from '../timing';

const X = 170; // left edge of travelling cards
const CW = 740; // card width
const TOP = 555; // resting place just under the model
const LOW = 770; // resting place just above the harness

/**
 * Lines 7-15. The mechanism, on one diagram that keeps changing (pattern 2, then 6 and 7).
 * Model on top, harness below, and every message a card that travels between them.
 */
export const System: React.FC<{ t: number; from: number; to: number }> = ({ t, from, to }) => {
  const L = T.line;
  const W = T.inLine;

  // line 8: the request goes up
  const msgUp = W(8, 'message');
  const toolsUp = W(8, 'tools');
  const absorbed = L(9) - 0.15;
  // line 9: no access to files
  const never = W(9, 'never');
  // line 10-11: the note, then the stop
  const writes = W(10, 'writes');
  const stops = W(11, 'stops');
  const waits = W(11, 'waits');
  // line 12: the hand-off
  const reads = W(12, 'reads');
  const runs = W(12, 'runs');
  const pastes = W(12, 'pastes');
  const back = W(12, 'back');
  // line 13-14: the loop
  const reads2 = W(13, 'reads');
  const next = W(13, 'next');
  const trips = [
    { at: W(14, 'Read'), label: 'Read(src/cart.ts)', out: 'export function total(…' },
    { at: W(14, 'Edit'), label: 'Edit(src/cart.ts)', out: 'updated 1 line' },
    { at: W(14, 'Run'), label: 'Bash(npm test)', out: '✓ 42 passed' },
  ];
  // line 15: scale
  const dozens = W(15, 'dozens');
  const grid = ramp(t, dozens - 0.2, dozens + 0.1);

  const modelBusy =
    ramp(t, writes, writes + 0.15) * (1 - ramp(t, waits, waits + 0.15)) + ramp(t, reads2, reads2 + 0.15) * (1 - ramp(t, trips[0].at, trips[0].at + 0.1));
  const modelDim = ramp(t, waits, waits + 0.2) * (1 - ramp(t, reads2, reads2 + 0.15));
  const harnessOn = ramp(t, runs, runs + 0.15);

  const note = '{ "type": "tool_use",\n  "name": "Bash",\n  "input": { "command": "npm test" } }';
  const noteY = fly(t, [writes, reads, reads + 0.35, runs + 0.1], [TOP, TOP, LOW, LOW + 90]);
  const noteO = fly(t, [writes - 0.05, writes + 0.1, runs - 0.05, runs + 0.2], [0, 1, 1, 0]);
  const resY = fly(t, [pastes, back + 0.3], [LOW, TOP]);
  const resO = fly(t, [pastes - 0.05, pastes + 0.1, reads2 + 0.1, reads2 + 0.3], [0, 1, 1, 0]);

  const tripCount = 1 * (t >= back ? 1 : 0) + trips.filter((x) => t >= x.at + 0.75).length;
  const count = t < dozens ? tripCount : 4 + Math.round(33 * ramp(t, dozens, dozens + 0.9));

  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.04}>
      {/* rail the messages travel on */}
      <div style={{ position: 'absolute', left: 539, top: 530, height: 400, borderLeft: `2px dashed ${C.faint}`, opacity: pop(t, L(8)) }} />

      <Panel x={170} y={360} w={740} h={170} title="MODEL" sub="text in → text out" glow={Math.min(1, modelBusy)} dim={modelDim} enter={pop(t, W(8, 'model'))}>
        <div style={{ position: 'absolute', right: 24, top: 26, opacity: pop(t, stops) * (1 - ramp(t, reads2, reads2 + 0.15)), transform: `scale(${pop(t, stops)})` }}>
          <Chip label={'stop_reason: "tool_use"'} color={C.blue} on={1} style={{ fontSize: 23 }} />
        </div>
        <div style={{ position: 'absolute', right: 34, bottom: 22, fontFamily: SANS, fontWeight: 700, fontSize: 30, color: C.white, opacity: modelDim }}>❚❚ waiting</div>
      </Panel>

      <Window title="harness  ·  your machine" style={{ left: 110, top: 930, width: 860, height: 360, opacity: pop(t, from), border: `2px solid ${harnessOn > 0.5 ? C.amber : C.faint}` }}>
        <div style={{ color: C.dim }}>❯ fix the failing test</div>
        <div style={{ color: C.amber }}>{typed('$ npm test', t, runs, 30)}</div>
        <div style={{ color: C.red, opacity: ramp(t, runs + 0.5, runs + 0.6) }}>✗ 1 failed, 41 passed</div>
        {trips.map((x) => (
          <div key={x.label} style={{ fontSize: 25, lineHeight: 1.35, opacity: ramp(t, x.at + 0.3, x.at + 0.4) }}>
            <span style={{ color: C.amber }}>{x.label}</span> <span style={{ color: C.dim }}>{x.out}</span>
          </div>
        ))}
        {/* the files live down here, with the harness */}
        <div style={{ position: 'absolute', right: 26, top: 78, textAlign: 'right', opacity: pop(t, never - 0.3) * (1 - ramp(t, trips[0].at - 0.2, trips[0].at)) }}>
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 18, letterSpacing: '0.12em', color: C.dim, marginBottom: 8 }}>YOUR FILES</div>
          {['cart.ts', 'cart.test.ts', 'package.json'].map((f) => (
            <div key={f} style={{ marginBottom: 6 }}>
              <Chip label={f} style={{ fontSize: 20 }} />
            </div>
          ))}
        </div>
      </Window>
      <Callout t={t} start={W(7, 'harness')} x={330} y={930} dx={-30} dy={-46} label="harness" color={C.amber} />

      {/* line 8: what the harness sends up */}
      <Note x={X} y={fly(t, [msgUp, msgUp + 0.35, absorbed, absorbed + 0.25], [LOW + 40, TOP, TOP, 430])} w={CW} color={C.white} opacity={fly(t, [msgUp, msgUp + 0.1, absorbed, absorbed + 0.25], [0, 1, 1, 0])}>
        {'user: "fix the failing test"'}
      </Note>
      <div
        style={{
          position: 'absolute',
          left: X,
          top: fly(t, [toolsUp, toolsUp + 0.35, absorbed, absorbed + 0.25], [LOW + 40, TOP + 78, TOP + 78, 430]),
          width: CW,
          boxSizing: 'border-box',
          padding: '14px 22px',
          borderRadius: 16,
          background: '#0F1014',
          border: `2px solid ${C.amber}`,
          opacity: fly(t, [toolsUp, toolsUp + 0.1, absorbed, absorbed + 0.25], [0, 1, 1, 0]),
        }}
      >
        <span style={{ fontFamily: MONO, fontSize: 22, color: C.dim, marginRight: 14 }}>tools:</span>
        {['Read', 'Edit', 'Bash'].map((n, i) => (
          <Chip key={n} label={n} color={C.amber} on={ramp(t, toolsUp + 0.3 + i * 0.12, toolsUp + 0.35 + i * 0.12)} style={{ marginRight: 10 }} />
        ))}
      </div>

      {/* line 9: the model cannot reach the files */}
      <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible', opacity: ramp(t, never, never + 0.15) * (1 - ramp(t, writes - 0.2, writes)) }} width={1} height={1}>
        <path d="M 910 445 H 940 V 1010" fill="none" stroke={C.red} strokeWidth={3} strokeDasharray="10 10" />
        <path d="M 918 720 l 44 44 m 0 -44 l -44 44" stroke={C.red} strokeWidth={7} strokeLinecap="round" />
      </svg>
      <Stamp x={560} y={700} label="NO ACCESS" color={C.red} p={pop(t, W(9, 'files')) * (1 - ramp(t, writes - 0.2, writes))} />

      {/* lines 10-12: the note goes down, the result comes back */}
      <Note x={X} y={noteY} w={CW} opacity={noteO}>
        {typed(note, t, writes, 60)}
      </Note>
      <Note x={X} y={resY} w={CW} color={C.blue} opacity={resO}>
        {'{ "type": "tool_result",\n  "content": "1 failed, 41 passed" }'}
      </Note>

      {/* line 13: the next note */}
      <Note x={X} y={TOP} w={CW} opacity={fly(t, [next, next + 0.1, trips[0].at - 0.1, trips[0].at], [0, 1, 1, 0])} scale={0.9 + 0.1 * pop(t, next)}>
        {'{ "type": "tool_use", "name": "Read", … }'}
      </Note>

      {/* line 14: three fast round trips */}
      {trips.map((x) => (
        <React.Fragment key={x.label}>
          <Note x={X} y={fly(t, [x.at, x.at + 0.3], [TOP, LOW + 60])} w={CW} opacity={fly(t, [x.at, x.at + 0.05, x.at + 0.25, x.at + 0.35], [0, 1, 1, 0])} size={28}>
            {x.label}
          </Note>
          <Note x={X} y={fly(t, [x.at + 0.4, x.at + 0.7], [LOW + 60, TOP])} w={CW} color={C.blue} opacity={fly(t, [x.at + 0.4, x.at + 0.45, x.at + 0.65, x.at + 0.75], [0, 1, 1, 0])} size={28}>
            {x.out}
          </Note>
        </React.Fragment>
      ))}

      {/* line 15: dozens of them */}
      <div style={{ position: 'absolute', left: X, top: 565, width: CW, display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: 10, opacity: grid }}>
        {Array.from({ length: 42 }, (_, i) => {
          const on = i < count;
          return <div key={i} style={{ height: 46, borderRadius: 8, border: `2px solid ${on ? C.amber : C.faint}`, background: on ? (i % 2 ? 'rgba(76,141,255,0.35)' : 'rgba(245,180,55,0.35)') : 'transparent' }} />;
        })}
      </div>

      <div style={{ position: 'absolute', right: 110, top: 1300, textAlign: 'right', opacity: pop(t, back) }}>
        <span style={{ fontFamily: SANS, fontWeight: 600, fontSize: 20, letterSpacing: '0.12em', color: C.dim, marginRight: 14 }}>ROUND TRIPS</span>
        {t < dozens ? (
          <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: 44, color: C.white }}>{tripCount}</span>
        ) : (
          <Counter t={t} start={dozens} from={4} to={37} dur={0.9} size={44} color={C.amber} />
        )}
      </div>
      <Footnote>Illustrative run. Loop per the Claude API docs.</Footnote>
    </Camera>
  );
};
