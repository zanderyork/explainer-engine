import React from 'react';
import { pop, ramp } from '../../../lib';
import { Camera } from '../../../components/Stage';
import { Bar, Chip, Note, Stamp, fly } from '../../../components/Kit';
import { C, MONO, SANS } from '../../../theme';
import { T } from '../timing';

/**
 * Lines 18-20. Pattern 8 (side by side with a winner), then a refused request.
 * "It's why the same model feels smart in one app, and clumsy in another.
 *  Different harness, different tools. And it can't do anything you didn't hand it a tool for."
 */
export const TwoApps: React.FC<{ t: number; from: number; to: number }> = ({ t, from, to }) => {
  const same = T.inLine(18, 'same');
  const smart = T.inLine(18, 'smart');
  const clumsy = T.inLine(18, 'clumsy');
  const harnessWord = T.inLine(19, 'harness');
  const toolsWord = T.inLine(19, 'tools');
  const anything = T.inLine(20, 'anything');
  const tool = T.inLine(20, 'tool');

  const apps = [
    { x: 50, name: 'App A', tools: ['Read', 'Edit', 'Bash', 'Search'], value: ramp(t, smart, smart + 0.8), color: C.green, verdict: 'done' },
    { x: 550, name: 'App B', tools: [], value: 0.12 * ramp(t, smart, smart + 0.3), color: C.red, verdict: 'stuck' },
  ];
  const frame = ramp(t, harnessWord, harnessWord + 0.15) * (1 - ramp(t, toolsWord, toolsWord + 0.1));
  const chipsOn = ramp(t, toolsWord, toolsWord + 0.15);
  const bounce = fly(t, [anything, anything + 0.3, tool - 0.1, tool + 0.2], [1040, 1120, 1120, 1120]);

  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.05}>
      {/* one model, feeding both */}
      <div
        style={{
          position: 'absolute',
          left: 370,
          top: 370,
          width: 340,
          padding: '14px 0',
          textAlign: 'center',
          borderRadius: 18,
          background: C.panel,
          border: `2px solid ${t >= same ? C.amber : C.faint}`,
          fontFamily: SANS,
          fontWeight: 700,
          fontSize: 38,
          letterSpacing: '0.08em',
          color: C.white,
          opacity: pop(t, from),
        }}
      >
        SAME MODEL
      </div>
      <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible', opacity: pop(t, from + 0.15) }} width={1} height={1}>
        <path d="M 470 446 C 470 500 290 480 290 540" fill="none" stroke={C.faint} strokeWidth={3} />
        <path d="M 610 446 C 610 500 790 480 790 540" fill="none" stroke={C.faint} strokeWidth={3} />
      </svg>

      {apps.map((a, i) => {
        const p = pop(t, from + 0.1 + i * 0.1);
        const judged = i === 0 ? pop(t, smart + 0.8) : pop(t, clumsy);
        return (
          <div
            key={a.name}
            style={{
              position: 'absolute',
              left: a.x,
              top: 540,
              width: 480,
              height: 540,
              boxSizing: 'border-box',
              padding: 26,
              borderRadius: 24,
              background: C.panel,
              border: `2px solid ${frame > 0.5 ? C.amber : C.faint}`,
              boxShadow: '0 30px 80px rgba(0,0,0,0.5)',
              opacity: p,
              transform: `translateY(${(1 - p) * 50}px)`,
            }}
          >
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 48, color: C.white }}>{a.name}</div>
            <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 22, letterSpacing: '0.12em', color: C.dim, margin: '16px 0 12px' }}>TOOLS IT HANDS OVER</div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, minHeight: 110 }}>
              {a.tools.length ? (
                a.tools.map((n) => <Chip key={n} label={n} color={C.amber} on={chipsOn} />)
              ) : (
                <span style={{ fontFamily: MONO, fontSize: 30, color: chipsOn > 0.5 ? C.red : C.dim }}>none. chat only.</span>
              )}
            </div>
            <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 22, letterSpacing: '0.12em', color: C.dim, margin: '22px 0 14px' }}>FIX THE FAILING TEST</div>
            <Bar value={a.value} color={a.color} width={310} />
            <div style={{ marginTop: 26, fontFamily: SANS, fontWeight: 700, fontSize: 60, color: a.color, opacity: judged, transform: `scale(${judged})`, transformOrigin: '0 50%' }}>
              {i === 0 ? '✓ ' : '✗ '}
              {a.verdict}
            </div>
          </div>
        );
      })}

      {/* a request for a tool nobody handed over */}
      <Note x={230} y={bounce} w={620} color={t >= tool ? C.red : C.amber} opacity={fly(t, [anything, anything + 0.1, to - 0.2, to], [0, 1, 1, 1])} size={34}>
        {'send_email(to: "boss")'}
      </Note>
      <Stamp x={520} y={1190} label="NO SUCH TOOL" color={C.red} p={pop(t, tool)} />
    </Camera>
  );
};
