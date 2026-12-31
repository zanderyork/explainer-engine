import React from 'react';
import { pop, ramp, typed } from '../../../lib';
import { Callout, Camera } from '../../../components/Stage';
import { Panel } from '../../../components/Kit';
import { C, MONO, SANS } from '../../../theme';
import { T } from '../timing';

const TOKENS = ['The', ' test', ' fails', ' because', ' the', ' total', ' is', ' rounded', ' twice', '.', ' I', ' will', ' fix', ' it'];

/**
 * Lines 5-6. The thesis, then the scenario.
 * "Because the model can only do one thing: write text. Say you ask it to fix a failing test."
 */
export const Writer: React.FC<{ t: number; from: number; to: number }> = ({ t, from, to }) => {
  const model = T.inLine(5, 'model');
  const text = T.inLine(5, 'text');
  const ask = T.line(6);
  const sent = T.inLine(6, 'test') + 0.25;
  const out = 1 - ramp(t, ask - 0.1, ask + 0.15);
  const msg = 'fix the failing test';

  return (
    <Camera t={t} from={from} to={to} s0={1} s1={1.05}>
      <Panel x={190} y={390} w={700} h={170} title="MODEL" sub="text in → text out" glow={ramp(t, model, model + 0.2) * out} enter={pop(t, from)} />

      {/* tokens leave the model one at a time */}
      <div style={{ position: 'absolute', left: 110, top: 640, width: 860, display: 'flex', flexWrap: 'wrap', gap: 12, opacity: out }}>
        {TOKENS.map((tok, i) => {
          const start = model + 0.1 + i * 0.16;
          const p = pop(t, start);
          const newest = t >= start && t < start + 0.16;
          const all = ramp(t, text, text + 0.15);
          return (
            <span
              key={i}
              style={{
                fontFamily: MONO,
                fontSize: 40,
                padding: '10px 18px',
                borderRadius: 10,
                border: `2px solid ${newest || all > 0.5 ? C.amber : C.faint}`,
                background: newest ? 'rgba(245,180,55,0.2)' : 'rgba(255,255,255,0.04)',
                color: C.white,
                whiteSpace: 'pre',
                opacity: p,
                transform: `translateY(${(1 - p) * -30}px)`,
              }}
            >
              {tok}
            </span>
          );
        })}
      </div>
      <div style={{ opacity: out }}>
        <Callout t={t} start={T.inLine(5, 'one')} x={170} y={640} dx={-30} dy={-40} label="tokens" />
      </div>

      {/* the scenario: a chat box, typed and sent */}
      <div
        style={{
          position: 'absolute',
          left: 110,
          top: 800,
          width: 860,
          height: 130,
          boxSizing: 'border-box',
          display: 'flex',
          alignItems: 'center',
          padding: '0 18px 0 34px',
          borderRadius: 55,
          background: C.panel,
          border: `2px solid ${C.faint}`,
          boxShadow: '0 30px 80px rgba(0,0,0,0.5)',
          opacity: pop(t, ask) * (1 - ramp(t, sent, sent + 0.2)),
          transform: `translateY(${(1 - pop(t, ask)) * 60 - ramp(t, sent, sent + 0.25) * 160}px)`,
        }}
      >
        <span style={{ flex: 1, fontFamily: SANS, fontSize: 46, color: C.white }}>
          {typed(msg, t, T.inLine(6, 'ask'), 22)}
          <span style={{ color: C.amber, opacity: Math.floor(t * 3) % 2 }}>|</span>
        </span>
        <span
          style={{
            width: 76,
            height: 76,
            borderRadius: 38,
            background: t >= sent - 0.25 ? C.amber : 'rgba(255,255,255,0.12)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontFamily: SANS,
            fontWeight: 700,
            fontSize: 40,
            color: C.bg,
          }}
        >
          ↑
        </span>
      </div>
    </Camera>
  );
};
